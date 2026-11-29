"""Replay two fictional policy assessments using an installed Spine binary."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


EXAMPLES = Path(__file__).resolve().parent
INVOICE = "alder-invoice-702"
INCIDENT = "quartz-incident-61"
EFFECTIVE = "2026-02-15"


def exercise(spine, work):
    if not __debug__:
        raise RuntimeError("Run the example with Python assertions enabled.")

    def cli(*args, error=None):
        command = [spine, "matter", *args]
        result = subprocess.run(command, cwd=work, env={"HOME": str(work)},
                                capture_output=True, timeout=30)
        if error:
            assert result.returncode != 0 and not result.stdout, command
            assert error.encode() in result.stderr, (command, result.stderr)
        else:
            assert result.returncode == 0, (command, result.stderr)
        return result.stdout

    manifest = work / "sources.json"
    manifest.write_bytes((EXAMPLES / "rules.json").read_bytes())

    def admit(filename, digest, begin, end, quote, client, fact, source, version, issuer, known, until=None):
        original = EXAMPLES / filename
        metadata = dict(client=client, jurisdiction="FICTIONAL", fact_id=fact, source_id=source,
                        source_version=version, issuer=issuer, valid_from=EFFECTIVE, valid_to=None,
                        recorded_from=known, recorded_to=until,
                        recorded_basis=f"Fictional register received {filename} on {known}.")
        (work / "intake.json").write_text(json.dumps(metadata))
        args = [digest, "intake.json", "--bytes", str(begin), str(end)]
        # A change outside the cited excerpt still invalidates the original.
        (work / "changed.txt").write_bytes(original.read_bytes() + b"Reissued.\n")
        cli("intake", manifest, "changed.txt", *args, error="does not match its expected SHA-256")
        admitted = cli("intake", manifest, original, *args)
        row = json.loads(admitted)["records"][-1]
        assert row == dict(metadata, kind="client_evidence", passage=quote,
                           locator=f"UTF-8 SHA-256 {digest}; bytes [{begin},{end})",
                           passage_sha256=hashlib.sha256(quote.encode()).hexdigest())
        manifest.write_bytes(admitted)
        return row

    issued = admit("invoice-issued.txt", "83aa394b7e8942e34190d70ac1daf3373400335daadf92d6e8e3331633c21d92",
                   137, 175, "Gross invoice total: 499999 USD cents.", INVOICE, "invoice-total",
                   "INV-702", "issued", "Linden Works (fictional)", "2026-02-16", "2026-02-20")
    corrected = admit("invoice-corrected.txt", "00988b64c94567200f98ede339232ba4f5c70d5d5ee1a9588b5dbbb75b8fe95c",
                      162, 200, "Gross invoice total: 500000 USD cents.", INVOICE, "invoice-total",
                      "INV-702", "corrected", "Linden Works (fictional)", "2026-02-20")
    incident = admit("incident-log.txt", "cf91151e4f2a54927a90e44491830814712d74379094acdc542db4e1c94d0d12",
                     144, 195, "Elapsed time from confirmation to notice: 25 hours.", INCIDENT,
                     "incident-duration", "INC-61", "issued", "Quartz Hosting (fictional)", "2026-02-17")

    build = json.loads(cli("build", manifest, "sources.db"))
    pin = build["database_sha256"]
    assert build["manifest_sha256"] == hashlib.sha256(manifest.read_bytes()).hexdigest()
    receipt_path = work / "receipt.json"
    cases = []

    def check(client, rule, date, *args, effective=EFFECTIVE, error=None):
        return cli("check-rule", "sources.db", pin, client, "FICTIONAL", effective, date,
                   rule, *args, error=error)

    def assess(client, rule, date, fact_id, row=None, values=None, cited=None, effective=EFFECTIVE):
        raw = check(client, rule, date, effective=effective)
        receipt = json.loads(raw)
        assert (receipt["client"], receipt["jurisdiction"], receipt["effective_date"],
                receipt["known_date"], receipt["database_sha256"]) == (client, "FICTIONAL", effective, date, pin)
        assert receipt["judgment_verified"] is False
        if row is None:
            assert receipt["status"] == "unresolved" and receipt["result"] is None
            assert receipt["checked_inputs"][-1] == {"fact_id": fact_id, "eligible_references": []}
        else:
            assert receipt["status"] == "verified_calculation" and receipt["result"] is values[0]
            assert (receipt["left_value"], receipt["right_value"], receipt["unit"]) == values[1:]
            # A historical view hides the later date when the invoice was superseded.
            assert receipt["left_source"] == dict(row, recorded_to=None)
            authority = receipt["authority"]
            assert (authority["source_id"], authority["locator"], authority["passage"]) == cited
            assert authority["source_version"] == "2026-01" and authority["kind"] == "binding_text"
            assert authority["passage_sha256"] == hashlib.sha256(cited[2].encode()).hexdigest()
            assert receipt["right_source"] == authority and receipt["rule"]["fact_id"] == rule
        receipt_path.write_bytes(raw)
        replay = json.loads(check(client, rule, date, "--verify", receipt_path, effective=effective))
        assert replay["verified"] == "rule_replay" and replay["result"] is receipt["result"]
        assert replay["receipt_sha256"] == hashlib.sha256(raw).hexdigest()
        summary = {key: receipt[key] for key in ("client", "rule_id", "effective_date", "known_date", "status", "result")}
        if row is None:
            summary["missing_fact"] = fact_id
        else:
            summary.update(left_value=receipt["left_value"], right_value=receipt["right_value"], unit=receipt["unit"],
                           document_locator=receipt["left_source"]["locator"], authority_locator=receipt["authority"]["locator"])
        cases.append(dict(summary, receipt_sha256=replay["receipt_sha256"]))
        return receipt

    approval = "second-approval-required"
    policy = ("Alder Purchase Approval Policy", "Section 4.2, second approval",
              "A second approval is required for a gross invoice total at or above 500000 USD cents.")
    assess(INVOICE, approval, "2026-02-15", "invoice-total")
    assess(INVOICE, approval, "2026-02-19", "invoice-total", issued, (False, 499999, 500000, "USD cents"), policy)
    assess(INVOICE, approval, "2026-02-20", "invoice-total", corrected, (True, 500000, 500000, "USD cents"), policy)
    rejected = "submitted result differs from replay"
    check(INVOICE, approval, "2026-02-19", "--verify", receipt_path, error=rejected)
    check(INCIDENT, approval, "2026-02-20", "--verify", receipt_path, error=rejected)

    timely = "notice-within-deadline"
    annex = ("Quartz Customer Data Agreement", "Annex B, clause 7, notification deadline",
             "The processor must notify the customer within 24 hours of incident confirmation.")
    assess(INCIDENT, timely, "2026-02-16", "incident-duration")
    assess(INCIDENT, timely, "2026-02-17", "incident-duration", effective="2026-02-14")
    late = assess(INCIDENT, timely, "2026-02-17", "incident-duration", incident, (False, 25, 24, "hours"), annex)
    late["authority"]["locator"] = "Annex B, clause 8"
    receipt_path.write_text(json.dumps(late))
    check(INCIDENT, timely, "2026-02-17", "--verify", receipt_path, error=rejected)

    print(json.dumps(dict(format=1, corpus="fictional-policy-assessments", jurisdiction="FICTIONAL",
                          database_sha256=pin, manifest_sha256=build["manifest_sha256"], cases=cases,
                          rejected=["changed invoice original", "changed corrected invoice original",
                                    "changed incident log original", "wrong invoice cutoff", "wrong client",
                                    "changed incident authority locator"], judgment_verified=False), indent=2))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run Python without -O so all example checks execute.")
    if len(sys.argv) != 2 or not sys.argv[1]:
        sys.exit("Usage: python3 -I -B replay.py /path/to/spine")
    with TemporaryDirectory() as root:
        exercise(Path(sys.argv[1]).resolve(strict=True), Path(root))
