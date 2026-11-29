# RegTech for compliance consultants

> **Version scope:** This public copy preserves the guide’s release and development labels. Features marked unreleased are not available in an older installed binary. Private-source links require repository access.

Regulatory advice and document assessment are Spine’s v0.3 specialization. A compliance
consultant asks which obligations applied to a client on a given date, what
the available evidence supported at a particular knowledge cutoff, and
which questions require a decision. The consultant can also ask which
evidence to obtain or what action to consider before signing off.
[Start with a decision question](GROUNDED_REVIEW.md#ask-for-advice)

Source passages and supported encoded
rule results can be replayed. The consultant assesses the AI's interpretation,
checks its citations and signs off on the reviewed candidate.
[Cross-domain workflow and proof format](GROUNDED_REVIEW.md)

**Version requirements.** The regulatory workflow requires Spine v0.3.0.
It includes durable review holds, a bitemporal SQLite lookup and a
consultant report that reproduces the selected source passages. In installed
tests, a second terminal and an ACP client each held a running review after a
child had read an eligible source, while its return request was in flight. The
hold survived restart. The CLI recorded acceptance of the corrected candidate.
The amendment command traces affected findings through the consultant's
declared dependencies. The released CLI passed automated cases in law,
measurement, procurement and contractual notice. Independent professional
assessment of advice on unfamiliar engagements remains open.
[Release qualification (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-29-v0.3.0/README.md) · [Evaluation plan (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/evaluation/NEXT_VERSION_PLAN.md)

## One engagement

1. The consultant selects the client entity, activities, jurisdiction, question,
   effective date and knowledge cutoff. Record the authorized corpus, client
   evidence and reviewer. An unknown entity classification or missing jurisdiction
   is a question for the consultant.
2. Select the eligible versions of the provisions, amendments, client facts
   and evidence at those two dates. For each obligation, retain the exact
   source passage and the conditions, exemptions and dates that affect its
   applicability. Distinguish binding text, official guidance and client
   assertions by source type.
3. Link each applicable requirement to the client's evidence. The consultant
   receives the cited facts, any reproducible checks, a proposed interpretation,
   unresolved evidence, and the next specific question. For example, a policy
   can document a required control while a dated execution record may still
   be needed to establish that the control operated.
4. The consultant accepts, corrects or leaves the finding open. The goal
   records the reviewed candidate and operator decision. Record the
   authenticated reviewer in the engagement's approval system. Retain
   the previous candidate and its source proof after a correction.

## The consultant can step in throughout a review

During a nested assignment, use the matter report for both dates, source
passages and review status. Its active trace identifies the parent and child
tasks and observed tool activity. The durable goal records open questions.
Export the checked passages with `spine matter report GOAL_ID --proof`.
Final signoff identifies the exact candidate and its supporting evidence.

A consultant can request a hold from another terminal or editor while a child
is working. A hold request becomes visible once the host records it. If an
operation is already in flight, show that it is settling. Report uncertain
effects explicitly and preserve their reservations across restart. After the
host reaches a safe boundary, further investigation waits for the consultant
to resume. Holding or resuming a review conveys no signoff.

Suppose a consultant spots that a child used a parent company's license for
a subsidiary. The consultant can inspect the source, hold the review and
record the entity correction. On resumption, the parent must revisit that
child's finding and any conclusion that relied on it. Findings with unchanged
scope and verified inputs are candidates for reuse. Keep their citations and
record why they still apply. A prior signoff cannot approve a changed report.
The matter-level dependency tracking and selective reuse in this example
require qualification. [Hold, inspect and resume a recursive review](GOALS.md#hold-a-recursive-review)

## The two dates

| Coordinate | Question it answers |
| --- | --- |
| **Valid time** (effective time) | When did this provision or client fact apply in the world covered by the review? |
| **Recorded time** (system or transaction time) | When did the upstream register admit this version, and until when was it on record there? The frozen packet supplies these coordinates. |

Keep publication, commencement, collection and recording dates distinct.
Retain versions and supersession or withdrawal events. For a version with
half-open intervals, select it when `valid_from <= effective_at < valid_to`
and `recorded_from <= known_at < recorded_to`, with an open end treated as
unbounded. Record the time zone and precision used by each source. Use an
authority's cited effective date and any transitional terms when setting
valid time. Contradictory sources and uncertain effective dates remain
visible for adjudication. [Bitemporal tables](https://mariadb.com/docs/server/reference/sql-structure/temporal-tables/bitemporal-tables)

### A fictional late correction

An invented handbook sets a 30-calendar-day limit in §4. The store records it
on January 2, effective January 1. On April 10 the store receives a correction
to §4 that explicitly sets a 20-day limit effective January 1. A dated client
receipt, already recorded in March, shows a 25-day interval. Assume the rule
and the receipt cover the same activity.

| Effective date | Knowledge cutoff | Result the evidence permits |
| --- | --- | --- |
| March 31 | April 1 | Original §4 supplies 30 days. The observed 25 days falls within that limit. |
| March 31 | April 11 | Corrected §4 supplies 20 days. The same 25 days exceeds that limit by five. |

Both results cite the handbook version and client receipt available at their
respective cutoffs. Rerunning the April 1 view after April 10 must still give
the first result. The consultant can now inspect what changed and determine
the consequence for the client.

### Try the two-date lookup

The v0.3 CLI can build a private SQLite database from a frozen passage
manifest and query it offline. Download the example manifest as
`matter-handbook.json`, or use `rust/examples/matter-handbook.json` from the
source checkout. It supplies both §4 editions and the subsidiary's filing
receipt. [Fictional source packet](matter-handbook.json)

```sh
spine matter build matter-handbook.json handbook.sqlite
spine matter view handbook.sqlite example-subsidiary EXAMPLE 2026-03-31 2026-04-01
spine matter view handbook.sqlite example-subsidiary EXAMPLE 2026-03-31 2026-04-11
```

The April 1 query returns the 30-day passage and the receipt. April 11 returns
the 20-day passage and the same receipt. The JSON includes source ID, edition,
issuer, locator, exact passage, SHA-256 and its dates as known at the cutoff.
An eligible row was still on record at the cutoff, so its recorded end is
shown as open. The full corpus retains the later closure for historical audit.
The consultant can reproduce the five-day difference from those two facts.
The CLI performs the version selection. The consequence for the engagement
is a separate decision.

Use a new database path for each intake. Preserve the original manifest and
the build receipt separately under consultant control. Each passage carries
its upstream recording reference, and the importer verifies its supplied
checksum. A manifest author must establish the source's authenticity,
completeness and recorded dates. Preserve full source documents separately for
inspection of context. This format uses civil dates with exclusive upper bounds.

The result flags a fact ID with multiple eligible rows in `conflicts` and
returns every matching passage so the consultant can assess agreement or
contradiction. An empty result identifies a gap in this packet. Client and
jurisdiction selectors scope the query. Access to the underlying database
grants access to the corpus, so keep it in consultant-controlled storage
outside any model workspace.

### Start and supervise the engagement

Retain the build receipt's `database_sha256` separately. Supply that exact
digest when starting a review. To reproduce an authenticated standalone lookup,
append `--expect-sha256 DIGEST` to `matter view`. A changed database fails the
check, including when an eligible row has been removed.

```sh
spine matter start handbook.sqlite DIGEST example-subsidiary EXAMPLE 2026-03-31 2026-04-01 ./march-review
spine matter report GOAL_ID
SPINE_NATIVE_TOOLS=1 spine goal run GOAL_ID
```

`start` creates a new private workspace and returns the goal ID. It performs
no model work. An optional trailing `--limits LIMITS.json` sets `period` and
`lifetime` budgets using the durable goal's existing fields. Without that
option each period is bounded and the goal has no overall turn limit.
[Goal limits](GOALS.md)

For a private installation, first configure the approved model using
`spine setup --tools external`. On the matter run above, `SPINE_NATIVE_TOOLS=1`
enables the built-in reader for the selected evidence. The matter runs that
reader inside Spine. It can open only the pinned source note.

The sole evidence note contains the selected records and both
date coordinates. Each model dispatch rereads that note and checks it against
SQLite and the goal's pinned digest. The narrow inspector opens that source
path. Keep the original corpus in the consultant's custody. Start a new review
when the authorized client, jurisdiction, effective date or cutoff changes.

Open a second terminal under the same account during the run. `spine matter report GOAL_ID`
shows the source statements directly from the pinned evidence, overlapping
records, coverage gaps and the operator review state. During an active period
it also returns `consultant_review.active_trace_path`. Run `spine trace PATH`
on that file once published to see the parent and child tasks observed so far.
Matter goals record the compact trace even with `SPINE_TRACE=off`. It shows
the task tree and tool names. Read the source passages in the matter report
and the model's provisional analysis in the period report. A consultant can
hold the tree, inspect a child, amend the instructions and resume. The
default matter goal requires
explicit acceptance of the current candidate. Its receipt records the
operator decision through the trusted interface. For named signoff, retain
the authenticated reviewer and decision in the engagement's own approval
system alongside the goal ID, reviewed revision, candidate ID and period
report digest. Keep the client, jurisdiction, both dates, database digest and
open qualifications with that record. The CLI reports the operator receipt;
the organization's approval record identifies the person who made the decision.
[Review controls and commands](GOALS.md#hold-a-recursive-review)

```sh
spine matter report GOAL_ID
spine goal hold GOAL_ID REVISION 'Check whether the receipt identifies this subsidiary.'
spine matter report GOAL_ID
spine goal amend GOAL_ID REVISION 'Verify the receipt issuer before assessing the filing.'
spine goal resume GOAL_ID REVISION
```

Read the current revision before each change. A hold covers the parent and
all its children. Work already in flight can settle. The report distinguishes
a pending hold from a settled hold and identifies uncertain effects that need
attention.

For an open question about the matter, run `spine goal show GOAL_ID`.
Read `question.text`, `question.id` and the current `revision`. In
a compatible ACP client, the `show` operation on `_spine/goal` returns the
same fields under `goal`. Use
`spine goal answer GOAL_ID REVISION QUESTION_ID 'Answer'` to record the
answer. You can do this while the matter is held. The answer survives a
restart and reaches the task when you resume. If a draft is already awaiting
signoff, holding it preserves the report for inspection. Resume before
accepting it. If an instruction or the conclusion needs correction, use
`amend`, resume, and inspect the revised submission. Accept the reviewed
candidate with `spine goal accept GOAL_ID REVISION CANDIDATE_ID`.

### Review the effect of an amendment

Start another matter with the same original question, client, jurisdiction,
corpus, effective date and focus roots. Use the later knowledge cutoff. Supply the dependencies the consultant
has verified for the earlier findings. In this example, the filing assessment
relies on both the governing limit and the elapsed days.

```json
{
  "format": 1,
  "findings": [
    {"id":"applicable-limit","fact_ids":["filing-limit"],"depends_on":[]},
    {"id":"time-to-file","fact_ids":["elapsed-days"],"depends_on":[]},
    {"id":"filing-assessment","fact_ids":[],"depends_on":["applicable-limit","time-to-file"]}
  ]
}
```

```sh
spine matter changes EARLIER_GOAL LATER_GOAL dependencies.json
```

An application can perform the same comparison over the later workspace's
MCP matter connection. At server startup, supply `--compare-from EARLIER_GOAL`.
Call `compare_matter` with the later `goal_id` and `dependencies_json`, the
exact UTF-8 contents of the file above. The operator selects the earlier
goal and the later workspace. The client receives the same report as the CLI.

The consultant can give the parent the affected findings as the next
assignment. A change to §4 reopens the governing limit and filing assessment.
The receipt-only finding can be considered for reuse when the earlier review
was accepted and its evidence is still exact and unambiguous. Unmapped changes
and missing support stay visible. The command authenticates both views and
identifies affected findings from the supplied dependencies. The consultant
is responsible for the completeness of those dependencies and final acceptance.

## Grounding and deterministic facts

The store retains each supplied passage, its SHA-256, issuer, edition,
locator, jurisdiction and both date intervals. The custodian retains the
full original document. The source proof includes every eligible passage
for the requested scope. Supply the trusted database digest and the
intended coordinates separately when checking it with `spine matter verify`.
The verifier reports the number of matching records and any overlapping fact
IDs. Signoff on the model's interpretation remains a separate human decision.

An approved rule can encode a signed whole-number comparison with exact
source references. `spine matter check-rule` produces its result and a
receipt for replay. Absent, conflicting or unusable operands leave the
result unresolved. A consultant must determine whether the encoded
comparison captures the intended legal condition and exceptions.
[Rule replay](GROUNDED_REVIEW.md)

Use database queries and deterministic checks to select versions, reproduce
quoted text, compare values and evaluate explicitly encoded conditions.
Release acceptance requires **100% exact agreement** on the declared
machine-checkable facts in the frozen test corpus. An identical snapshot,
query and rule version must reproduce those factual results and citations.
Source accuracy, completeness and legal meaning still require evidence and
professional judgment. A digest establishes which bytes were reviewed.

Retrieval-augmented generation (RAG) helps locate relevant passages. Apply the
engagement boundary and both time filters **before** ranking or model access.
Require each factual finding to resolve to the eligible source version and
locator. A low-ranked or missing search result leaves coverage open. When two
sources disagree, cite both and identify what would settle the issue.

The existing project-memory mechanism reads saved Markdown and verifies it
against SQLite on each model dispatch. For a historical review, bind the run
to an isolated, eligible matter snapshot before that lookup. This applies to
notes, cached passages, child tasks, reviewers and resumed periods. A later
note or another client's data must never enter the model view for that
engagement and cutoff. A failure to construct that view stops dispatch.
[Current memory behavior (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/HARNESS.md#use-during-execution)

## Why use a recursive harness here?

Keep exact lookups and simple checks direct. If an amendment changes one
definition used by three obligations, a child can trace the definition through
its cited versions under the same client scope and two dates. The parent checks
the returned sources, revisits each affected obligation and records which
findings survive. The reviewer can stop when each in-scope obligation has a
supported finding or an explicit gap and the consultant has the evidence
needed to decide. The [qualification plan (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/evaluation/NEXT_VERSION_PLAN.md)
sets out how to measure factual replay, unsupported conclusions, missed
obligations and effort per accepted review.
