# Regulatory advice and document assessment with Spine

> **Version scope:** This public copy preserves the guide’s release and development labels. Features marked unreleased are not available in an older installed binary. Private-source links require repository access.

Spine is a recursive Rust agent harness for questions about laws, regulations
and compliance rules. It can assess a submitted invoice, contract or assessment
against those same rules. Its bitemporal knowledge base records when each
version applied and when it entered the source register.
Standards and policies enter the matter when they govern that decision or
are cited by a governing provision. The person asking supplies the authoritative corpus,
the subject, the jurisdiction or rule set, the effective date and the cutoff
for what was known. The commands in this guide require Spine v0.3. Check
your installation with `spine --version`.

| Output | What the machine establishes | Evidence to retain |
| --- | --- | --- |
| Source selection | Exactly which supplied passages were eligible at both dates, including gaps and overlaps | Trusted database digest, scope, dates, issuer, version, locator and original passage |
| Rule result | True, false or unresolved under a particular version of a curator-encoded rule | Rule record, cited authority, operand passages, integer values and replay receipt |
| AI advice or assessment | The host checks the cited passages and any claimed rule results. The model proposes a next step and explains why. | The question, recommendation, rationale, exact citations, open questions and the human decision |

An application that promises only verified results should render the first
two outputs and inspect their status. Preserve `unresolved` as an outcome
with no Boolean value. Keep generated prose in the assessment area even
after a reviewer accepts it. The trust chain starts with the curator who
identifies authentic, complete sources and records when they were known.
Replaying the wrong corpus or a mistaken interpretation of a rule can
produce a perfectly repeatable error.

For a submitted recursive review, `spine matter report GOAL_ID` checks
the individual references in the current candidate's structured findings.
Read `provisional_analysis.finding_review`. A matched citation identifies
the exact source edition, locator, passage digest and byte range of its
quotation. A claimed rule verdict must agree with host replay. A missing,
ambiguous or altered citation marks that finding unverified. The report
keeps the model's interpretation visible, including mixed submissions with
both matched and unverified findings. `entailment_verified` remains false.
An accurate quotation alone cannot prove the model's conclusion follows.

## Ask for advice

A matter can start with a decision to make. Build the database in
[Reproduce a finding](#reproduce-a-finding) and keep the shell with its
`digest` variable. Configure an approved model with `spine setup --tools external`
if needed. The following run enables the in-process evidence reader for this
matter and asks what the lab should do about its corrected reading.

```sh
spine matter start sources.sqlite "$digest" metrology US 2019-09-01 2019-09-22 \
  lab-advice --question 'What should the lab do before signing off on the corrected reading?' > goal.json
goal_id=$(python3 -c 'import json; print(json.load(open("goal.json"))["id"])')
SPINE_NATIVE_TOOLS=1 spine goal run "$goal_id" --once
spine matter report "$goal_id"
```

The example register shows a corrected reading of 61 seconds against a
60-second reference. An advisor could recommend checking the original bench
log before signoff and asking which tolerance policy applies. The comparison
is reproducible. A tolerance policy and the cause of the discrepancy would
need their own evidence. A subsequent work period or a reply from the person
asking may be needed to finish the consultation.

The ordinary report includes the original `objective`. A submitted
finding can include `recommendation` for the proposed action and
`interpretation` for its rationale, alongside `citations` and any checked
`rules`. A recommendation is provisional even when every cited reference
matches. A human can hold the work, answer a question, amend the assignment
or accept a specific candidate. Export the factual evidence independently
with `spine matter report "$goal_id" --proof`.

## Reproduce a finding

Download the [public source packet](public-rules.json) as
`public-rules.json`. It includes a U.S. statute and two editions of a NIST
standard. The lab readings, encoded comparison and recording dates are
invented for the exercise. The provenance guide gives the publisher, exact
locator and full-document digest. [Sources and dates](public-rules.md)

```sh
spine matter build public-rules.json sources.sqlite > intake.json
digest=$(python3 -c 'import json; print(json.load(open("intake.json"))["database_sha256"])')
spine matter view sources.sqlite federal-holidays US 2021-06-17 2021-06-21 \
  --expect-sha256 "$digest" > passages.json
spine matter verify sources.sqlite "$digest" federal-holidays US \
  2021-06-17 2021-06-21 passages.json
spine matter check-rule sources.sqlite "$digest" metrology US \
  2019-09-01 2019-09-15 minute-check > result.json
spine matter check-rule sources.sqlite "$digest" metrology US \
  2019-09-01 2019-09-15 minute-check --verify result.json
```

In the lab example the effective date stays September 1. At the September 14
cutoff, the encoded rule cites an edition the register has yet to admit. The
result is unresolved. At the September 15 cutoff the observation equals
the referenced value. At the September 22 cutoff a corrected observation
makes the same comparison false. Replaying September 15 still returns true.

Use the digest retained at intake and the scope chosen by the caller when
verifying a submitted proof. A checksum supplied only by the author of the
answer cannot identify the trusted database. Lookups use half-open intervals
for both dates. A later transaction closure is omitted from an earlier
snapshot. Both coordinates use Gregorian civil dates. They cannot order two
changes within the same day. For compatibility the CLI and JSON call the scope fields `client`
and `jurisdiction`. They can also name a laboratory and its rule set.

## Retrieve governing passages and follow references

Build once from the approved manifest. Every query selects the subject,
jurisdiction, effective date and knowledge cutoff **before ranking**. Search
prioritizes exact identifiers and locators, then ranks literal terms with
SQLite FTS5 BM25. Each hit includes its original source row. An empty result
means the search found no match. It cannot establish the absence of a duty.
[SQLite ranking semantics](https://www.sqlite.org/fts5.html#the_bm25_function)

```sh
spine matter search sources.sqlite "$digest" federal-holidays US 2021-06-17 2021-06-21 Juneteenth
```

A curator can admit a `rule_reference` record for a cross-reference. Give the
link its own fact ID, issuer, edition, source locator and both date intervals.
Its exact JSON passage names the stable IDs of the two provisions, for example
`{"from":"filing-duty","to":"filing-exception"}`. When a reference changes,
admit a new dated edition. Scope the link to the periods in which that source
actually connects the two provisions. A client document referring to a law
does not automatically establish a governing relationship.

`spine matter trace DATABASE DIGEST CLIENT JURISDICTION EFFECTIVE KNOWN ROOT_FACT_ID`
follows the recorded links from a provision. Append `--verify FILE` to replay
a saved trace. Missing or ambiguous targets, cycles and traversal limits
are visible. A successful walk covers the links actually admitted to this
register. Whether the curator captured all amendments, exceptions, precedence
rules and incorporated material requires independent review.

Search also follows recorded links from its leading authority hits. The optional
`related` section returns the root provision, the link used and the original
source for each related hit. Inspect its issues and truncation flag. This can
find an exception or definition whose wording never appears in the question.

### Connect an embedding index or reranker

An application can use its own local embeddings, reranker or enterprise search
service. Index only the eligible `records` returned by the fixed view. Retain
its `view_sha256` from `matter verify` and the zero-based positions of those
records. For a query, submit a ranking file with precisely these four fields:

```json
{"view_sha256":"<verified view digest>","query":"filing deadline","retriever":"local-encoder-v1","rows":[3,0]}
```

Pass `--ranking FILE` to `matter search`, `ranking_json` to MCP `search_sources`,
or `rankingJson` to ACP `search`. The adapters accept up to 32 distinct positions
in an 8 KiB ranking. Spine checks the exact query and view, keeps exact identifier
matches first, then combines lexical and application ranks using reciprocal rank
fusion. Every hit is reconstructed from the pinned view. Stale rankings, repeated
positions and positions outside that view are rejected. Relevance and legal
coverage require independent evaluation. Installing the binary does not download
an embedding model or send documents to an external service.
[Reciprocal rank fusion](https://doi.org/10.1145/1571941.1572114)

### Review selected obligations in a large register

Use ordinary dated search to discover relevant provisions. For a native goal,
choose up to 16 focus fact IDs. Name the governing rule and any client records
that bear on the question. Spine includes their recorded cross-references and
the authority and inputs of any chosen encoded comparison. A related exception
or definition travels with the rule under both dates. Overlaps and missing
references remain visible. A closure beyond the size or traversal bounds needs
a narrower assignment. Splitting a long source into cited clauses preserves
the original document digest and byte ranges or page locators.

```sh
spine matter start sources.sqlite "$digest" metrology US 2019-09-01 2019-09-22 \
  lab-focused --focus minute-check --question 'What should the lab verify before signoff?'
```

Each recursive model call reloads the same file and SQLite-checked source
note. Its `focus` object identifies the requested roots, the digest of the
complete eligible view, the selected and excluded record counts, and issues.
For detached verification supply the same independently chosen `--focus` flags
on `matter verify` or `matter verify-answer`. Keep the original corpus available
to reproduce the closure. A focused answer assesses only those roots and their
recorded dependencies. Discovering other obligations across the entire document
is a separate completeness question. A reference to a fixed historic edition
should use an edition-specific fact ID when curated into the register.

## Replay an example answer offline

Can a subsidiary close a filing recorded 25 days after the event? In this
fictional example the March 31 decision uses the handbook as recorded on
April 1. Section 4 gave a 30-day limit. The example advisor recommended
retaining the receipt and confirming that section 4 applied before closure.

With v0.3 installed, download the [filing register](filing-register.json)
as `filing-register.json` and the [submitted answer](filing-answer.json)
as `filing-answer.json`. Place them in a fresh directory and run the following
there. These commands run locally and need no model configuration.

```sh
spine matter build filing-register.json filing.sqlite
spine matter verify-answer filing.sqlite \
  64b07f30da82a1f6becd0106206b68f7f31ace2bf608f1a60514e3e74a7e82af \
  example-subsidiary EXAMPLE 2026-03-31 2026-04-01 filing-answer.json \
  --expect-answer-sha256 1002824f8b8db5d2e34366929249b94456266c83da5a7527734e32281c56963f
```

Expect `status` to be `references_matched` and `matches_external_answer_digest`
to be `true`. Open the answer file to inspect both quoted passages, their
editions and byte ranges, and the calculation using 25 and 30. The verifier
reports `coverage_verified: false` and `judgment_verified: false`. The
consultant still needs to establish that section 4 governs this filing.
For your own matters, keep the database and answer digests in the reviewer's
records so they can identify the exact corpus and submission at replay.

## Verify a submitted answer

After the model submits a candidate, the ordinary matter report includes
`answer_proof` and its SHA-256. The package contains the question, model
submission, selected source passages and their dates, finding checks, claimed
calculation receipts, and traces for the authorities cited in supported findings.
An application can display a short answer and keep that package beside it.
Source-only `report --proof` remains available for ordinary evidence interchange.

```sh
spine matter report "$goal_id" > report.json
python3 -c 'import json; print(json.dumps(json.load(open("report.json"))["answer_proof"]))' > answer.json
spine matter verify-answer sources.sqlite "$digest" metrology US 2019-09-01 2019-09-22 answer.json
```

Supply `--expect-answer-sha256 HASH` with a digest retained independently to
verify the exact submitted wording as well. An honest package with missing
support or unresolved references replays to `needs_review`. A forged citation
receipt fails replay. When a rule uses an authority as a numeric operand, the
answer also traces the definitions and exceptions attached to that authority. A recommendation supported only by a client document also
returns `needs_review`. The finding can still identify an exact quote in that
document. `references_matched` establishes citation and calculation
agreement with the fixed corpus. Source authenticity, completeness and the
soundness of a legal interpretation still depend on the curator and the human
reviewer. An invoice establishes what the submitted document says. A verified
quotation from it alone cannot establish that goods were delivered.

## Encode a rule

A curator may admit a `comparison_rule` record in the same bitemporal
database. Its JSON passage identifies the governing record by fact ID,
source ID, issuer, authority type, edition, locator and passage digest. Each operand names a fact ID
and the exact prefix and suffix surrounding one signed whole number in that
record. Its operator is `lt`, `le`, `eq`, `ge` or `gt`. The curator specifies
a common unit and checks that the operand templates use it. There is no
implicit unit conversion or rounding. The public packet contains a complete
`minute-check` record.

The host selects the rule, authority and operands at the same two dates.
A missing or ambiguous source, changed authority or unexpected operand text
leaves the result unresolved. Its receipt identifies the requested facts
and eligible references checked up to the point of failure. Retrieve the
full view to inspect the available passages. The model can suggest a comparison to a
curator. Only rules admitted to the caller's pinned corpus can produce a
verified calculation. Assessments of competing interpretations, exceptions
and whether a law applies to a specific person remain reviewer decisions.

## Use from another agent or application

For an MCP client, set the server command to `spine` and pass these arguments
as separate strings. Use an absolute database path and the actual intake
digest in the client configuration.

```text
mcp sources.sqlite DIGEST metrology US 2019-09-01 2019-09-15
```

The stdio server advertises read-only tools. `read_proof({})` returns
the complete selected view. `read_proof({"rule_id":"minute-check"})` returns
the comparison. Pass the returned JSON text to `verify_proof` in
`proof_json`, supplying the independently chosen `rule_id` for a calculation.
Use `root_fact_id` to read or verify a reference trace. `search_sources`
retrieves candidates from the dated selection, and `verify_answer` replays a
detached answer package. The server reopens and checks the pinned database for each call. Its requests
cannot select a different database, subject or cutoff. The CLI handles large
proofs that exceed the MCP transport's message limit. [MCP tool protocol](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)

The source importer accepts up to 16 MiB per manifest and 256 KiB per
passage. The CLI accepts a database or detached proof up to 96 MiB. Native
recursive review requires the complete selected note to fit in 32 KiB.
The MCP stdio limit is 16 MiB for the entire encoded message. For a larger eligible corpus, choose the provisions and client records to
review using repeated `--focus FACT_ID`.

For interactive work, create a durable review with `spine matter start`.
Straightforward lookups run directly. A parent can delegate a contested
source or exception to a child under the same evidence boundary. A scoped
review uses the built-in evidence reader and goal history. The reader
returns the host's comparison results alongside the source note when encoded
rules are present. Each model request reloads the authorized note and checks
the memory index. Other Spine sessions can use operator-configured external
MCP tools. The proof server requires no model, Docker or external tool.

A compatible application launches `spine acp` for interactive sessions.
The Spine goal extension lets a human inspect, hold, amend and resume work.
A request already in flight may settle under a hold. Signoff names the exact
candidate and revision. Store the authenticated reviewer's identity in the
application's approval system. Bind the ACP session to the matter workspace
to search sources, inspect a recorded rule or replay a submitted answer with
`_spine/evidence`. Use the operator's `_spine/goal` action for signoff.
External tools granted to a general ACP session do not become tools of the
recursive matter. `spine matter report GOAL_ID --proof` exports
the selected evidence separately for offline verification. [Review controls](GOALS.md#hold-a-recursive-review) · [ACP integration](ACP.md)

For an MCP application that also runs engagements, launch `spine mcp matter
DATABASE DIGEST CLIENT JURISDICTION EFFECTIVE_DATE KNOWN_DATE WORKSPACE`.
The operator fixes the workspace and evidence scope. This profile can prepare
a prospective client document record, start a matter with a question, run a
bounded work period, hold or amend the goal, and return the answer with its
evidence. Run and control calls use the expected goal revision. Model execution
uses the configured provider and budget. The human accepts a specific candidate
through the operator CLI or ACP session. Supplying the MCP work controls to
an agent grants neither human signoff nor permission to publish a corpus.
The curator can grant publication separately for one approved database path.

To trace the impact of an amendment, the operator can also grant read access
to the earlier matter with `--compare-from EARLIER_GOAL` at startup. The
`compare_matter` tool compares the same question at two knowledge cutoffs
and returns the cited changes and their effects on declared findings.
[Dependency map and comparison](REGTECH.md#review-the-effect-of-an-amendment)

## Implementation scope

The **Rust runtime** owns the task stack, parent/child return contracts,
accounting, and model, context and tool interfaces. The **host** owns durable
goals, workspace grants, holds and revision-specific acceptance. The
**regulatory knowledge module** owns the bitemporal SQLite schema, source
admission, scoped retrieval, recorded reference graph, rule evaluation and
proof replay. It ships in the same executable. CLI, MCP and ACP call the
same host functions. An application can use MCP at a process boundary.
The local runtime can call the module directly.

For large collections, measure clause recall and missed exceptions on
unfamiliar matters before enabling a new retrieval strategy. The SDK already
has optional embedding, graph-fusion and reranking interfaces. The regulatory
search supports lexical ranking, dated reference expansion and fusion with a
caller-supplied ranking. A vector candidate or graph
suggestion must resolve to an eligible source and exact citation before it
can support an answer. The complete note for a native work period must fit 32 KiB. An operator can
select a smaller dependency closure from a larger authenticated corpus.
Offline search and trace can use the full eligible selection.

| Component | Responsibility in a grounded review |
| --- | --- |
| Recursive runtime | Assign a question to a child, return a compact finding, retain shared budgets and resume the parent. Each role uses the same source boundary. |
| SQLite corpus and note | Select exactly what was valid and recorded, retain source identities and verify the saved evidence before model dispatch. |
| Host verifier | Replay the source selection or explicitly encoded rule. CLI and MCP clients use the same code. |
| Human review | Inspect the evidence and open questions, hold or correct the whole tree and accept the exact revision. ACP and the CLI address the same goal. |

The recursive stack, shared budgets, durable goals and human revision checks
remain in the existing core. The CLI, MCP server and native inspector share
the host's selection or calculation functions. This keeps legal rules,
client-specific policy and standard-specific logic in versioned data. The
specialist workflow starts without a shell, editor, network crawler, separate
vector service or general-purpose rule interpreter. Existing integrations
remain available to applications that explicitly configure them.

The regression suite covers public-source replay, earlier and later
cutoffs, missing authority, tampered citations and verdicts, MCP calls over
stdio and human review during a nested task. The public v0.3.0 installation
passed the automated domain examples. Independent evaluation of model
recommendations on unfamiliar matters remains open.
[Release qualification (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-29-v0.3.0/README.md) · [Regulatory application](REGTECH.md)

From the Rust source directory, run the public examples and integration
controls locally. The recursive scenario uses scripted responses over
loopback. The source and rule checks run offline. The policy examples include
document intake for a corrected purchase invoice and an incident notice with
a contractual deadline. [Replay the policy assessments](policy-assessments.md)

```sh
cargo test --locked --all-features --test public_rules_cli --test evidence_mcp \
    --test matter_cli --test matter_goal_cli --test matter_report_cli
cargo test --locked --all-features --bin spine matter_
```

## Admit a page from an invoice, assessment or contract

A local curator can add an original UTF-8 document, or a single page from a
PDF text layer, to a source manifest. Start with the SHA-256 of the original
received through a trusted channel. Keep the original file and the accession
record. For example, this metadata identifies a fictional invoice as it was
known to the buyer on January 20.

```json
{
  "client": "example-buyer",
  "jurisdiction": "EXAMPLE",
  "fact_id": "freight-charge",
  "source_id": "invoice-42",
  "source_version": "issued",
  "issuer": "Example Freight",
  "recorded_basis": "Buyer registered the invoice on receipt.",
  "valid_from": "2026-01-10",
  "valid_to": null,
  "recorded_from": "2026-01-20",
  "recorded_to": null
}
```

Save the metadata as `invoice-meta.json`. With Poppler's `pdftotext` available
on the curator's PATH, admit the second page and build a new database. Choose
fresh output names so shell redirection preserves your earlier manifest.

```sh
spine matter intake register.json invoice.pdf "$REGISTERED_INVOICE_SHA256" \
  invoice-meta.json --pdf-page 2 > with-invoice.json
spine matter build with-invoice.json with-invoice.sqlite
```

For an original UTF-8 document up to 256 KiB, supply the digest of the
actual text file. The resulting `client_evidence` record preserves its
whole byte range and original line endings. For a longer contract up to
16 MiB, use `--bytes START END` to cite a specific clause. For example,
`--bytes 1200 1548` selects bytes 1200 through 1547 of the original.
Both offsets must fall on UTF-8 character boundaries and the excerpt must
fit in 256 KiB. The locator carries the complete file's digest and the
offsets. The passage digest covers the exact selected bytes. Supply the
same original and edition when adding subsequent clauses to the manifest.

For a PDF, the record's locator
identifies the original PDF hash, one-based page, converter executable hash
and extraction mode. The passage digest identifies the exact extracted text.
Repeat the command with the same PDF and converter environment to compare the
text and hashes. A matching receipt establishes which bytes were admitted.
A person checking how a number relates to a table heading or signature can
open the cited original page.

PDF intake allows 16 MiB per original, ten seconds for extraction and
256 KiB of UTF-8 output per page. A page with no extractable text requires a
separately sourced transcription. Curate that text under its own identity
and digest, retaining the scanned original for comparison. The PDF converter
runs on the curator's machine through the CLI. MCP document preparation takes
supplied UTF-8 text and returns a proposed record for admission.

### Build a new corpus from an application

An operator can give a local application permission to build one new database
through a separate stdio MCP process. The startup arguments name the approved
base manifest, its independently retained digest, the new output path, and the
client and jurisdiction whose documents the application can admit.

```sh
spine mcp curate /data/approved.json "$APPROVED_MANIFEST_SHA256" \
  /data/new-corpus.sqlite example-buyer EXAMPLE
```

The tool is `build_corpus`. With `{}`, it builds the approved manifest using
its original bytes. To add evidence, pass `{"documents":[...]}`. Up to
32 documents can be submitted together and each must match the operator's
client and jurisdiction. In the matter profile, `prepare_document` takes one
document with the same fields and checks that its dates cover the matter.
It returns a prospective record for the curator to inspect.

Supply `document` as the full UTF-8 text, `expected_sha256` as the independently
retained digest of that whole text and `metadata` in the format above. To cite
only a clause, add `"byte_range":[1200,1548]` to the document object in either
profile. Offsets are zero-based bytes. The end is exclusive, both offsets must
fall on UTF-8 character boundaries, and the selected passage must fit in
256 KiB. With the field absent or null, the entire document is the passage.
Both the original's digest and the selected byte range are retained for a clause.

The 16 MiB MCP frame limit includes the full documents, JSON escaping, metadata
and the JSON-RPC envelope. Use CLI `matter intake --bytes` for a permitted
original that exceeds the transport budget once encoded. The final combined
manifest must also fit in 16 MiB. Spine verifies every document and builds the whole database before publishing
it. The response contains the base and final manifest digests, the database
digest and the number of documents added. A second build at the same output
path is refused. Use the returned database digest and operator-selected dates
to start a scoped evidence or advisory session.

If an application needs a PDF page, the local curator can run the PDF intake
command first, approve and hash the resulting manifest, then start the curator
MCP process with that manifest. `build_corpus({})` publishes the already-pinned
PDF evidence. Raw PDF execution stays with the operator who chose the original
file and extractor.

Run `cargo test --locked --all-features --test matter_documents_cli -- --show-output`
in `rust/` to replay the invoice intake and curator publication controls. The
PDF control reports whether it exercised the installed Poppler executable.

## Mathematical proof search on the roadmap

Spine v0.3.0 verifies that a citation matches the dated source and that an
encoded calculation reproduces its result. A proposed extension would let a
parent split a formal theorem into lemmas, have child tasks propose proofs,
and reuse the lemmas that Lean checks. The final theorem, assumptions, prover
version and library version would be fixed so another person could replay the
proof. This is a post-v0.3 research goal. [Proof-search proposal (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/NEXT_RELEASE_PLAN.md#mathematical-proof-search-after-v03)
