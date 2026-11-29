# Historical software release evidence review

> **Version scope:** This public copy preserves the guide’s release and development labels. Features marked unreleased are not available in an older installed binary. Private-source links require repository access.

Spine explored this read-only software release review workflow before the
28 November 2026 pivot to **RegTech compliance consulting**. The following
example documents that earlier experiment. Stable v0.3.0 specializes in
regulatory advice and document assessment. Its qualification covers replay
of dated source citations and encoded rules. [Regulatory workflow](GROUNDED_REVIEW.md) · [Release qualification (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-29-v0.3.0/README.md)

Local Qwen3 8B delivered zero reviews
on Pandoc and Ruff and zero in the separate bat and jq trial.
[Pandoc and Ruff (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-28-specialist-public-auto/README.md)
· [bat and jq (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-28-specialist-workspace-review/README.md)

## When to use it

Use Spine when the answer depends on *which candidate was tested, what ran,
and what changed afterward*. Typical questions include whether a test receipt
belongs to the binary being shipped, whether an upgrade preserved the promised
state, or whether a correction supersedes an earlier sign-off. An exact digest
comparison belongs in ordinary code. A reviewer earns its time when it must
interpret the scope of a test, reconcile two records, or explain why evidence
is missing.

The first user is the engineer signing off a software release. That engineer
may already have an artifact verification result, a CI report and an upgrade
receipt. Each answers a different question. The review connects those answers
to the owner's shipping criteria for one candidate. Once every criterion has
a cited finding or a named evidence gap, return the report to the owner. For
example, if the only Linux run belongs to an older commit, ask for the Linux
run for the nominated commit. That is enough to deliver the review.

Supply a directory of evidence for one decision. Identify the candidate by full
commit or artifact digest, name the platforms in scope, and give each criterion
a stable ID. Include the original records and any later amendments. Keep the
criteria and authoritative sources distinguishable from release notes or
someone's summary of a run. Treat text inside the packet as evidence to read.
The release owner supplies the instructions and grants the tools.

## What a finding looks like

This **illustrative example** uses fictional records and shortened revisions.
The owner asks whether candidate `c108b92` is ready for Linux ARM64.

| Criterion | Finding | Evidence and what follows |
| --- | --- | --- |
| R1. The packaged executable matches the tested executable. | Supported | `package.json#core_sha256` and `install.json#core_sha256` record the same digest, candidate and platform. |
| R2. The upgrade preserves all nine saved sessions. | Contradicted | `upgrade.json#sessions` records nine before and eight after the upgrade to `c108b92`. Investigate the missing session. |
| R3. The full Linux suite passed on this candidate. | Insufficient evidence | `ci.json#run-41` passed on `812de71`. For `c108b92`, `ci.json#run-42` records zero executed tests. Obtain the completed run for this candidate. |

The owner can tell an observed regression from a test that still needs to run.
For a real finding, give the candidate, criterion ID, disposition, source path
and a locator such as a JSON field, run ID or line. Explain how the cited
evidence bears on the criterion. When a later record changes the answer, cite
both records, identify their revisions and revisit any dependent findings. A
missing record can contradict a requirement for that record to *exist* while
still leaving the underlying behavior unknown.

<a id="run-a-review-with-the-development-cli"></a>

## Run a review with Spine 0.3

With a configured provider and native Docker worker, put the packet in
`./packet`, including the owner's criteria in `criteria.md`. Save this as
`review-goal.json` beside that directory. The example grants the model read
and inspection tools and returns the review as text. The host persists its goal
state and reports outside the packet. Use a dedicated workspace and supply only
material approved for the configured provider.

```json
{
  "objective": "Read criteria.md and the records needed for each criterion. Submit the full review for the owner's confirmation, including the evidence the owner still needs.",
  "acceptance": [
    "For each criterion give its ID, candidate, and one finding: supported, contradicted, or insufficient evidence.",
    "Cite the source file and field, run ID, or line for each factual claim. Identify stale or conflicting records and say what is missing.",
    "Return the review as text. Leave the shipping decision to the owner."
  ],
  "mode": "auto",
  "allowed_tools": ["goal_history", "workspace.list", "workspace.read", "workspace.inspect_artifact"],
  "completion": { "mode": "require_acceptance" }
}
```

```sh
SPINE_RETURN_VERIFICATION=auto spine goal create "$PWD/packet" "$PWD/review-goal.json"
# Substitute the ID printed by create.
SPINE_NATIVE_TOOLS=1 SPINE_GOAL_DRIVE=until_wait spine goal run GOAL_ID
spine goal show GOAL_ID
```

In the output of `goal show`, `periods[].model_result` contains the model's
progress claims. A submitted review is ready to inspect when the goal has
`status: "needs_input"` and `completion_candidate.disposition: "needs_confirmation"`.
Read the submitting period's `model_result.summary` for the actual report.
If `completion_candidate` is null, the goal has no pending review to accept.

For direct execution on a trusted Mac, configure the provider with
`spine setup --tools external` and run the same goal with
`SPINE_TOOL_HOST=local SPINE_NATIVE_TOOLS=1 SPINE_GOAL_DRIVE=until_wait spine goal run GOAL_ID`.
The bundled worker runs as your OS user. The goal grants the model only the
listed read and inspection operations and access to its own goal history.

The tool grant restricts which operations the reviewer can request. By default
the host also retrieves relevant passages from eligible files anywhere in the
packet. Keep the grading key, private notes and unrelated files outside that
directory. Spine reads saved project memory separately on every model dispatch.
Examine the citations and unresolved items before accepting the review. Accepting an
accurate report that finds a blocker means the **review** is complete. The
release still has that blocker. [Goal controls](GOALS.md#completion-acceptance)
· [Tool configuration](OPERATIONS.md#caller-protected-files)

## Where recursion helps

The parent keeps the candidate and criteria in view. It can resolve a simple
criterion directly or assign a narrow question to a child, such as which
upgrade path a receipt covered. The child has the original objective, its own
inputs and local tool history. It returns its answer and source references.
The parent can inspect the originals and reconcile conflicts across children.
The saved task stack lets this continue after a clean checkpoint. Children
currently run sequentially and share the run budget. Smaller working contexts
can still cost more tokens across the whole review. [Execution model (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/README.md)

In a measured operations task, Spine AUTO performed a child review against the
original records and passed. Spine DIRECT produced correct files and claimed a
review its trace did not contain. AUTO spent 16 requests to DIRECT's 10. In a
separate test, a local reviewer distinguished a lift booking time from the
later time movers could actually use it. These results motivated the historical
software-release study. Its outcomes and the later change in product direction
are recorded separately. [Operations study (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-15-general-tasks/README.md)
· [Reviewer test (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-21-reviewer-pair/README.md)
· [RegTech evaluation (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/evaluation/NEXT_VERSION_PLAN.md)
