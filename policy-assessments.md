# Invoice approvals and contractual incident notices

> **Version scope:** This public copy preserves the guide’s release and development labels. Features marked unreleased are not available in an older installed binary. Private-source links require repository access.

These two fictional matters show how Spine assesses an original document against a dated rule. Alder Markets asks whether an invoice needs a second approval. Quartz Hosting asks whether its recorded incident notice met a customer contract deadline. Each example uses its own governing clause, client and document.

## Run with Spine v0.3

Place these five files together in one directory.

- [Replay script](replay.py)
- [Fictional policy and rule register](rules.json)
- [Original invoice](invoice-issued.txt)
- [Corrected invoice](invoice-corrected.txt)
- [Incident register entry](incident-log.txt)

From that directory, run the following with Python 3 and the installed Spine binary.

```sh
python3 -I -B replay.py "$(command -v spine)"
```

The script runs the public `matter intake`, `matter build` and `matter check-rule` commands in a temporary directory. It verifies the original file hashes before admitting exact byte ranges, pins the resulting database digest and replays each receipt with `--verify`. On success, it prints one JSON report containing each outcome and receipt digest. It requires no network connection, model or credentials.

## Expected results

| Matter | Effective date | Known date | Expected assessment |
| --- | --- | --- | --- |
| Invoice INV-702 | 2026-02-15 | 2026-02-15 | Unresolved. The register had yet to receive the invoice. |
| Invoice INV-702 | 2026-02-15 | 2026-02-19 | Second approval unnecessary under §4.2. The invoice lists 499999 USD cents, one cent below the floor. |
| Invoice INV-702 | 2026-02-15 | 2026-02-20 | Second approval required. The corrected invoice lists exactly 500000 USD cents, the inclusive floor. |
| Incident INC-61 | 2026-02-15 | 2026-02-16 | Unresolved. The log entered the register on February 17. |
| Incident INC-61 | 2026-02-14 | 2026-02-17 | Unresolved. The log entry is effective from February 15. |
| Incident INC-61 | 2026-02-15 | 2026-02-17 | Notice was late under Annex B, clause 7. The log records 25 elapsed hours against a 24-hour deadline. |

The script also checks that changing an original document outside the cited passage invalidates its digest. Submitting an invoice receipt under a different client or an earlier knowledge cutoff fails verification, as does changing the cited clause in the incident receipt.

The calculation establishes what the encoded clause yields for the supplied figures. The incident example reads the elapsed-hours field directly from the log. A reviewer still determines whether the register reflects actual events, whether the cited clauses govern the matter and whether any exceptions apply.
