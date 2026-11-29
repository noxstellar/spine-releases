# Durable goals in Spine 0.3

> **Version scope:** This public copy preserves the guide’s release and development labels. Features marked unreleased are not available in an older installed binary. Private-source links require repository access.

<a name="durable-goals--unreleased-03-development"></a>

The goal commands require Spine 0.3. Run `spine --version` to check your
installation. [Release qualification (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/NEXT_RELEASE_PLAN.md) · [Configuration and defaults](CONFIGURATION.md)

A goal records its objective and acceptance requirements **before any model
work**, plus user corrections, retained reports and an optional lifetime budget.
No overall turn, period or elapsed-calendar-time cap is imposed by default.
Each work period uses the ordinary recursive execution core. The default path
replans from retained public state. The opt-in native consumer profile retains
its exact safely closed recursive state across periods. Uncertain interrupted
work is never automatically replayed.
Ordinary `spine run` incurs no goal-store or mandatory planner calls.

The model finishes a period with typed progress: `continue`, `needs_input`,
`wait` or `complete`. The host checks field combinations and preserves remaining
obligations. A completion declaration creates a candidate; default acceptance
requires configured checks or an explicit user decision. Invalid progress receives
repair feedback within the period's existing limits, without an extra allowance.

```mermaid
flowchart LR
    G[Objective, requirements and retained progress] --> P[Bounded recursive period]
    P -->|More work| G
    P --> W[Question or event wait: no model calls]
    W -->|Answer or observed event| G
    P --> D[Completion candidate and evidence]
    D -->|Repair required| G
    D -->|Configured checks or explicit acceptance| A[Accepted within recorded scope]
    P --> F[Uncertain effects: retain ownership and await reconciliation]
```

## Start and control a goal

With Spine 0.3 and a configured provider, create a specification outside the
model workspace. This example uses the existing read tools with a prepared
snapshot. In `brief.md`, a compliance consultant specifies the client activity,
jurisdiction, date under review and cutoff for records the reviewer may use.
Supply dated obligation versions and evidence approved for this engagement and
provider. The consultant reviews the findings and signs off. [RegTech scope](REGTECH.md)

```json
{
  "objective": "Use brief.md and the supplied records to identify the obligations applicable to the client activity at the effective date. Assess the client evidence available by the stated cutoff and return the findings for consultant review.",
  "acceptance": [
    "For each applicable obligation, identify the relevant client fact and cite the provision and version in force on the effective date, using only sources recorded by the cutoff.",
    "Cite the dated client records that support or contradict each finding and reconcile any corrections available by the cutoff.",
    "State where evidence is insufficient and name the record the consultant needs to resolve it."
  ],
  "allowed_tools": ["goal_history", "workspace.list", "workspace.read"],
  "completion": {"mode": "require_acceptance"}
}
```

```sh
spine goal create /absolute/workspace /outside/workspace/goal.json
spine goal run GOAL_ID
spine goal show GOAL_ID
```

Creation returns an ID and revision. `run` supervises successive periods until
accepted or explicitly cancelled. Questions, waits, blockers and attention states
remain pending; it reports the reason and waits without model calls. Answer or
amend the goal to resolve missing information. A recorded timer deadline wakes
automatically; an external event requires explicit input.

Use `SPINE_GOAL_DRIVE=until_wait` to return at a wait/attention boundary for an
external scheduler, or `run GOAL_ID --once` for at most one period. Final JSON
includes the goal and its status. `started` identifies admission of the last
requested period; configuration rejection does not spend the goal allowance.

Control operations require the current revision from `show`; stale updates fail:

```sh
spine goal amend GOAL_ID REVISION 'Include the activity described in the annex to brief.md.'
spine goal answer GOAL_ID REVISION QUESTION_ID 'Use the evidence cutoff in brief.md.'
spine goal wake GOAL_ID REVISION EVENT_ID 'The dated control record is available.'
spine goal accept GOAL_ID REVISION CANDIDATE_ID
spine goal cancel GOAL_ID REVISION 'The request has been withdrawn.'
```

### Hold a recursive review

In the v0.3.0 CLI, a consultant can inspect the goal or request a
review hold from another terminal while the supervisor is running. Matter
goals record their task tree and tool timeline automatically. Use
`SPINE_TRACE=1` for the same summary on an ordinary goal.
The example below uses a current revision from `show` before each change.

```sh
spine goal show GOAL_ID
spine goal hold GOAL_ID REVISION 'Check which subsidiary the child reviewed.'
spine goal show GOAL_ID
# After inspecting the source, record a correction if one is needed.
spine goal amend GOAL_ID REVISION 'Use the subsidiary identified in the signed scope.'
spine goal resume GOAL_ID REVISION
```

A hold applies to the whole goal, including a child that is already working.
The goal retains its underlying lifecycle status. Both CLI and ACP `show`
return `operator_hold` with the reason and the revision that recorded the
request. Use the goal's current `revision` for the next control.

| What `show` contains | What the operator can rely on |
| --- | --- |
| No `operator_hold` | No operator hold is in effect. The ordinary lifecycle governs work. |
| Hold present and `status` is `needs_attention` | An uncertain outcome still needs reconciliation. Inspect the retained evidence. |
| Hold present, another status, and `active` is present | The hold is pending. Work already in progress can still settle. |
| Hold present, another status, and `active` is null | The goal is held. No new period is admitted, including after restart. |

Recording a hold fences new periods immediately. The active supervisor polls
the store and requests a checkpoint on detecting the hold. A fast step can
start before detection, and an operation in flight can settle later. A legacy
`model_declared` goal can finish its bounded period. Its declaration cannot
close a held goal. Inspect `active` to tell when the period actually closed.

The host refuses to resume an active period. A correction uses `amend` and
leaves the hold in place. Resumption releases the hold and preserves spending
and any question, event wait or confirmation requirement. A continuous
supervisor can then run eligible work. With `until_wait`, invoke `goal run`
again after the hold is released. Final acceptance is a separate owner action.

After resumption, `review_control_revision.sha256` in `goal show` identifies
the latest private `operator-review-<sha256>.json` in the goal directory.
The receipt links to the preceding receipt and binds the goal, operation and
revisions. A hold receipt retains its reason. These records identify activity
through the trusted operator interface. A consultant's authenticated identity
and engagement signoff require a separate binding.

For an active traced period, read `active.id` from `goal show`. The live trace
is under the goal store at `GOAL_ID/PERIOD_ID/report.json.trace.jsonl`.
For a settled period, append `.trace.jsonl` to its `report_path`. Use
`spine trace PATH` to inspect parent and child tasks and observed calls.
An incomplete trace describes work observed so far. To check a model claim,
open the cited record in the engagement's authorized source snapshot and
compare the actual passage, entity and dates. The task tree alone cannot
establish what a provision means. The consultant accepts the current completion
candidate only after reviewing the evidence. [Trace guide](TRACING.md)
· [RegTech review](REGTECH.md)

When the goal asks for a text response, the complete work period returns that
response in `summary`, in the requested format. Artifact-only completions and
unfinished periods use it to describe observed work. An explicit confirmation
prompt displays the submitted text as a quoted literal from the bound period
report. Its acceptance remains a separate decision. The goal JSON keeps the
original string in the corresponding `periods[].model_result.summary`.

Question, event and acceptance-candidate IDs are distinct. `amend` records a
correction, including during active execution. The host queues it for a safe
boundary; a late correction remains available to the next period. Results based
on an earlier revision cannot complete a revised goal. An explicit amendment
reopens an accepted/model-completed goal under its existing limits.

New answer records retain the exact question ID and text with the unchanged
answer, including after history compaction. This keeps short replies such as
“Option B” interpretable through `goal_history`. Older records without question
context remain readable; missing text is not reconstructed or invented.

In CLI supervision, stdin text answers the current pending question, or records
a correction if none is pending. `/accept CANDIDATE_ID` explicitly accepts a
candidate; ordinary text such as “yes” is an answer, not acceptance. Text at a
terminal state is rejected: reopening requires the explicit amendment command.

Storage/control commands make no provider calls. Keep the supervising process
running, or have an application restart it for the stored goal. Spine does not
install an OS daemon. A configuration flag cannot guarantee arbitrary task
success, machine uptime or provider availability; unavailable dependencies remain
visible as unfinished work. Calendar waiting does not spend active-work time.

## Limits and accounting

### Creation-bound auto verification

Set `SPINE_RETURN_VERIFICATION=auto` on `spine goal create WORKSPACE SPEC_FILE` to choose this policy. Use `require_acceptance` and explicitly list `goal_history` and the ordinary workspace tools the task needs in `allowed_tools`. The configured sender and shared goal allowance apply. A custom tool server, an unsupported sender, an attached ACP execution or a conflicting explicit mode is refused before work starts.

| Root scope and contract at creation | Execution |
|---|---|
| DIRECT, nonempty predicates cover the entire original contract, inspector omitted | The host checks current artifact bytes using the DIRECT checks protocol. It adds zero inspection tools and makes zero reviewer requests. |
| Root scope explicitly includes `workspace.inspect_artifact` | The host uses adaptive child and root assessment. Complete, current machine coverage can settle the root with zero reviewer requests. |

An uncovered goal or a goal capable of delegation needs an explicit inspector grant. A DIRECT goal has no child returns. For a goal that can delegate, a declared requirement for independent child review remains binding.

```sh
SPINE_RETURN_VERIFICATION=auto spine goal create /absolute/workspace goal.json
spine goal run GOAL_ID
```

The creation record retains `native_goal_auto_v1`. A later native run can omit the environment setting. Historical goals retain their original verification profiles. `mode` in the goal spec independently selects direct, automatic or recursive task execution.

At root completion the host checks declared predicates first. A failure requests repair. New authoritative input withdraws original-contract coverage. The predicate-only route stays on the DIRECT checks protocol and asks the owner to accept the new candidate after the declared checks pass. The adaptive route uses a bounded reviewer for uncovered work, then requests owner acceptance. Use `spine goal accept ID REVISION CANDIDATE_ID` after inspecting the result. The store reobserves the declared and cited artifacts at settlement and on owner acceptance. Changed bytes invalidate the candidate.

<a name="checks-only-verification-03-development"></a>

## Checks-only verification

For a fresh native CLI goal with `mode: "direct"` and
`completion.mode: "require_acceptance"`, start the supervisor with:

```sh
SPINE_NATIVE_TOOLS=1 SPINE_RETURN_VERIFICATION=checks spine goal run GOAL_ID
```

The root must cite each configured artifact path once when it claims the goal
is complete. The host evaluates the declared predicates and observes any other
cited files. A failed check returns a repair reason using the ordinary remaining
decision allowance. The host rereads the artifact bytes at final settlement.
No reviewer call is needed. A matching artifact can automatically accept the
goal only when its owner declared `check_coverage: "entire_original_contract"`
and subsequent input has preserved that authority. With partial or unspecified
coverage, review the remaining obligations and use `spine goal accept` on the
exact candidate. The supervisor retains this mode across subsequent periods.
The scope is native CLI root completions using built-in workspace tools.

<a name="consumer-verification-03-development"></a>

### Consumer verification

With Spine 0.3, enable parent assessment and retained same-child repair:

```sh
SPINE_NATIVE_TOOLS=1 SPINE_RETURN_VERIFICATION=consumer spine goal run GOAL_ID
```

This opt-in profile requires built-in native tools, no custom native server or
external/client tool providers, and the `require_acceptance` completion policy.
Include `goal_history` if the goal declares an explicit tool scope. Configuration
and source-profile changes are checked before a period is reserved. Keep the
original model, endpoint, effort, context and tool configuration when continuing
a retained execution. Questions survive supervisor restart with zero model calls
while waiting. An answer resumes the same child; old evidence becomes historical
and current sources must be reread before relying on them.

Those are CLI/standalone restrictions. The separately bound, narrower attached
ACP exception is described in [assessed durable goals through ACP](#assessed-durable-goals-through-acp);
it does not broaden this path or admit arbitrary providers.

The [actual CLI controls (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-native-consumer-goals/README.md) cover
restart, correction, inspection and explicit rebase. Parent assessment remains
fallible model judgment. The separate adaptive mode below adds independent review;
neither assessment nor review substitutes for final goal acceptance.

<a name="adaptive-verification-03-development"></a>

### Adaptive verification

With a native macOS/Linux build of Spine 0.3, enable independent review alongside
parent assessment:

```sh
SPINE_NATIVE_TOOLS=1 SPINE_RETURN_VERIFICATION=adaptive \
  SPINE_REVIEW_MAX_OUTPUT_TOKENS=1024 spine goal run GOAL_ID
```

This opt-in profile has the same built-in-only,
`require_acceptance` and `goal_history` restrictions described above. Keep the
recorded model and tool profile when resuming. See [configuration and review costs](CONFIGURATION.md#native-adaptive-verification).

A parent may escalate a pending child to independent review, inspect the cited
artifacts and repair that same child before consuming its result. Complete goal
candidates require a separate judgment. Valid unfinished period yields bypass
whole-goal review; they remain unfinished work. Reviews consume the existing
allowance, and unchanged attempted judgments are not automatically retried.

For a complete adaptive period, `output.evidence` contains exact workspace-relative
file paths, for example `["sources/prices.txt", "report.json"]`. Include the
authoritative sources and generated artifacts needed to support completion. Put
descriptions, hashes and work notes in `summary` only when the requested response
format permits them. Finish writes and other tool activity before gathering
evidence. The built-in `workspace.inspect_artifact` reads each listed file and
supports inspection-only batches. A later write invalidates earlier observations.

For a newly created goal with uncovered acceptance criteria and access to both
file tools, a full built-in `workspace.read` with only a `path` argument can also
supply root evidence. Cite that path in `output.evidence`. Before review, the
host reads the file again and checks that it still matches every byte the worker
returned. After a range read, use either full-file tool to obtain evidence.
Goals saved before this policy was introduced use their original inspection
rules, including on their first run after an upgrade. Deliverables follow their
own evidence schema.

The host distinguishes invalid references from valid paths with missing or stale
inspections, so repair feedback identifies the actual problem. Reference validation
does not read file content, issue a receipt or waive a fresh inspection.

An unresolved review question uses the ordinary durable question/answer path.
While waiting, the supervisor spends no model calls; an exact accepted answer
resumes work and requires the current scope and evidence to be checked again.
A positive model judgment still leads to the goal’s configured acceptance checks
or explicit `goal accept` decision. It cannot establish every natural-language
requirement by itself. The default remains `off` pending efficacy evaluation.

The [integrated native adaptive controls (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-native-adaptive-goals/README.md)
pass 1,062 default / 1,591 all-feature test invocations, strict Clippy and formatting.
An actual CLI control uses 13 scripted requests and three file reads to exercise
independent child review, same-child repair, root uncertainty, restart and short-answer
resumption. This establishes lifecycle behavior, not live model repair efficacy.
The later [evidence-contract correction (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-goal-evidence-contract/README.md)
passes 1,069 default / 1,605 all-feature invocations and the same actual CLI
control. Its motivating live trial produced correct artifacts but exhausted its
cap before reviewed completion; that failed result is retained.

<a name="provider-failures-03-development"></a>

### Provider failures

For a newly configured native adaptive goal, an experimental option prevents
HTTP 500/502/503/504 responses from consuming repeated fresh decisions:

```sh
SPINE_NATIVE_TOOLS=1 SPINE_RETURN_VERIFICATION=adaptive \
  SPINE_PROVIDER_FAILURE_MODE=suspend spine goal run GOAL_ID
```

The current execution closes with a typed provider-failure record. A durable
consumer/adaptive goal keeps its exact unfinished state and consumed allowance,
and remains `blocked` with service-specific attention. Showing or restarting it
makes no further requests. This is distinct from a model's declared task blocker
or a question about the task. Missing provider usage remains unknown.

The setting is bound to the saved execution profile; configure it before the
first run and retain it when restarting. Recovery currently uses the existing
explicit operator correction path. Automatic provider resumption is not
implemented, and a failed independent review key remains consumed. The default
is `repair`, preserving earlier server-error behavior. Successful responses with
malformed decisions still receive ordinary repair feedback under either setting.

### Period and lifetime settings

The optional `mode` is `auto` (default), `direct` or `recursive`. `allowed_tools`
restricts exact tool names and is inherited by descendants. Model/provider
configuration follows ordinary runs; the stored goal controls its own limits.

The default lifetime is `null`: **no overall maximum turn/period count**. Bounded
periods limit each execution slice, not the total number of slices. The default
period is:

```json
{
  "requests": 16,
  "max_request_bytes": 1048576,
  "total_request_bytes": 8388608,
  "output_tokens": 65536,
  "steps": 32,
  "tasks": 8,
  "tools": 32,
  "depth": 4,
  "active_seconds": 300
}
```

Supply a complete `period` object to change it. DIRECT fixes one task/depth zero.
A finite overall cap is optional; this example deliberately enables one:

```json
{
  "objective": "Reconcile the weekly operating reports.",
  "lifetime": {
    "requests": 320,
    "request_bytes": 167772160,
    "output_tokens": 1310720,
    "steps": 640,
    "tasks": 160,
    "tools": 640,
    "active_seconds": 6000,
    "periods": 20
  }
}
```

Omit `lifetime` to leave it unlimited. Zero is not an unlimited marker. Explicit
limits are retained and cannot reset on restart, reconnect or amendment. Reaching
an explicit lifetime cap keeps the goal unfinished and waiting for direction.

Before dispatch, the host reserves a period within any remaining finite allowance.
It settles consumed counters only against an owned closed report and durable
request journal. Unused capacity is released; spent requests, rejected decisions
and uncertain effects are not refunded. Each started period charges its full
active-time slice conservatively. This is an accounting policy, not CPU or model
elapsed time. Output reservations are not actual token counts or currency costs.

The older `SPINE_VERIFICATION_POLICY` and `SPINE_PUBLIC_CHECK_SET` Task policies
are rejected before goal admission or prompt correction: they lack a nonfinal
pause contract. Goal completion predicates below use a separate goal contract;
no verification policy is silently bypassed.

## Completion acceptance

New goals default to `{"mode":"require_acceptance","checks":[]}`. A valid
completion without checks creates a `needs_input` candidate. Review the retained
report and use `goal accept` with its exact ID/current revision. Confirmation
rechecks the report, contract and listed artifact snapshots. It does not verify
unlisted workspace files independently.

To accept a machine-checkable result automatically, include a policy such as:

```json
{
  "objective": "Count the supplied records and write result.json.",
  "completion": {
    "mode": "require_acceptance",
    "checks": [{
      "id": "expected-count",
      "path": "result.json",
      "expected": {"kind": "json_equals", "value": {"count": 3}}
    }]
  }
}
```

`sha256` is also supported, using a lowercase 64-digit hex value. These are exact
file predicates, not semantic judges. Expected values stay outside model context;
failed checks return bounded repair feedback. Limits are 64 checks, 2 MiB per
file and 32 MiB total artifact bytes. Paths must be regular workspace files,
without traversal, symlinks or hardlinks. Keep specifications containing private
expectations outside the model's workspace.

For the opt-in adaptive profile, the owner can additionally set
`"check_coverage": "entire_original_contract"` inside `completion`. Use this only
when the nonempty configured predicates fully define the original objective and
acceptance requirements. The host freshly checks those files and can settle a
complete root without a separate reviewer request. A model flag or passing tool
output cannot supply this declaration. Host checks are recorded separately from
model review; final goal acceptance still rereads the files and binds the actual
report. Omitting the field retains the independent complete-root review gate.
Later user instructions withdraw the original coverage, so semantic review and
explicit confirmation remain necessary. Verification remains off by default.

When every delegated result is consequential, set
`"completion": {"mode":"require_acceptance","child_review":"required"}` in the goal
specification. For AUTO and recursive goals, select `SPINE_RETURN_VERIFICATION=adaptive`
before running. The parent can inspect or request repair while the child is pending.
Acceptance requires independent support for the current candidate at any delegation
depth. Review requests use the same goal allowance. DIRECT goals have no delegated
children. The existing coverage and period-yield rules continue to govern root returns.

Corrections, answers and human wake messages can change requirements. They prevent
old predicates from automatically accepting revised work; passing checks then
require explicit confirmation. Mechanical scheduled wakes do not change this
scope. The initial ACP prompt for a ready attached goal is also a user correction;
it therefore requires confirmation after passing checks. CLI supervision does
not insert an initial correction. Immutable acceptance receipts retain the candidate identity. Stale
confirmations and changed reports/artifacts are rejected.

Amendments do not rewrite configured predicates or budgets. If changed requirements
conflict with an old exact predicate, explicit acceptance cannot override that
failure. Create a goal with the revised contract and explicitly cancel the old
one; Spine does not infer a new machine-checkable predicate from free text.

Explicit `{"mode":"model_declared"}` preserves the legacy declaration-only
behavior, terminating at `model_completed`. Legacy records keep their policy and
finite limits. Model evidence references, summaries and diagnoses remain labeled
declarations, not independent proof of every natural-language requirement.

## ACP integration

Initialization advertises `com.spine.goals`. `_spine/goal` is a Spine extension
to ACP v1, not a standard ACP goal protocol. Requests use `sessionId` and a strict
`operation` object:

```json
{
  "sessionId": "SESSION_ID",
  "operation": {
    "op": "create",
    "goal": {
      "cwd": "/absolute/workspace",
      "objective": "Prepare the supplier comparison."
    }
  }
}
```

The returned goal matches CLI `show`. Attach with
`{"op":"attach","goalId":"GOAL_ID"}`. A normal session prompt then supervises
successive periods and waits, keeping its request pending. A prompt for a ready
goal is retained as a correction; for a waiting goal it starts supervision without
inventing an answer. Typed operations can resolve the dependency while that prompt
is pending. Load/attach start no work. `SPINE_GOAL_DRIVE=until_wait` enables the
external-scheduler behavior.

| Operation | Fields |
| --- | --- |
| `show`, `attach` | `goalId` |
| `detach` | None; idle session only |
| `hold` | `goalId`, `expectedRevision`, `reason` |
| `resume` | `goalId`, `expectedRevision` |
| `amend` | `goalId`, `expectedRevision`, `message` |
| `answer` | `goalId`, `expectedRevision`, `questionId`, `answer` |
| `accept` | `goalId`, `expectedRevision`, `candidateId` |
| `wake` | `goalId`, `expectedRevision`, `eventId`, `message` |
| `cancel` | `goalId`, `expectedRevision`, `reason` |

A client can send `hold` or `resume` while a prompt is pending, including from
another session bound to the same workspace. These are trusted operator
operations outside the model tool catalog. They use the same goal revision
as the CLI. A hold request neither grants tool permission nor authorizes
replay of an uncertain effect. A prompt received while the goal is held does
not record an implicit amendment. Use `amend` for the correction. [Hold phases and trace inspection](#hold-a-recursive-review)

An explicit matching event wakes a wait. `eventId: null` requires a recorded
scheduled time that has arrived according to the host clock. Client permissions,
tools, session cancellation and `_spine/steer` remain in use. Attached-goal
steering is persisted before acknowledgment. CLI and ACP share storage, revisions
and accounting; an OS lock prevents concurrent supervisors for one goal.

`session/cancel` ends supervision or the active period without implicitly
cancelling the stored goal. Use goal `cancel` for that. An idle goal can be watched
by a later prompt, with no model call until its dependency resolves. Work periods
and goal-input updates have separate bounded journals, so a long prompt does not
accumulate an unlimited in-memory transcript or inherit an ordinary turn's total
steering-message cap. The per-message input limit remains.

Generic editor clients need UI support for these extensions; use the CLI for
goal control until then. See [editors](EDITORS.md) and [ACP](ACP.md).

### Assessed durable goals through ACP

Use the configured provider with the experimental native goal profile:

```sh
SPINE_NATIVE_TOOLS=1 SPINE_RETURN_VERIFICATION=adaptive spine acp
```

For a native-only attached goal, initialize with this minimal capability subset
and pass `"mcpServers": []` to session creation and loading:

```json
{
  "protocolVersion": 1,
  "clientCapabilities": {
    "fs": {"readTextFile": false, "writeTextFile": false},
    "terminal": false
  }
}
```

The configured session can also enable `readTextFile`, `writeTextFile` and
`terminal`. Add `client.read`, `client.write` and `client.run` to an explicit root
scope only as needed. These actions retain exact client permissions and terminal
cleanup, but their outputs are ordinary context. Native inspection still reads
persisted local workspace files; it cannot certify unsaved editor state. The
complete enabled catalog is bound across restarts. Changing capabilities requires
explicit eligible recovery rather than silently altering retained work. See the
[client lifecycle proof (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-acp-client-adaptive/README.md).

The historical assessed attached lifecycle profile used concrete client-supplied
stdio and loopback Streamable HTTP MCP servers. The current Unix assessed
attached-goal guardian path is deliberately narrower: it admits no MCP descriptor
or one local stdio descriptor and rejects HTTP and multiple descriptors. It still
requires built-in native tools, no custom
`SPINE_TOOL_SERVER`, `require_acceptance`, owned session history and an explicit
root scope. The scope must include **every** name discovered from the external
servers; the host never widens it. The retained profile binds a SHA-256 digest of
both the supplied external configuration and the complete discovered catalog. It
retains neither raw stdio commands/environment values nor HTTP header values. A
configuration mismatch rejects before a provider is started, new input is
accepted or a period is reserved; a catalog mismatch is discovered on connection
and rejects before correction/model work. A digest is an equality binding, not a
secret store. Generic, unassessed attached, and unattached direct MCP handling
are broader but do not inherit the guardian hard-kill or dispatch-fence claims. Client filesystem/
terminal capabilities, custom/native injected providers, SSE, general external-
MCP admission, and non-Unix guardian qualification remain outside this narrow
assessed exception.

The attached goal uses `"completion": {"mode": "require_acceptance"}`. A minimal
read-and-assess root scope is:

```json
"allowed_tools": ["workspace.inspect_artifact", "goal_history", "session.history"]
```

Add other built-in tools only when the task needs them; the host does not widen
a declared scope. `consumer` assesses child returns through the parent;
`adaptive` also supports child escalation and independent complete-goal review.
All requests and tools use the recorded goal allowance. Model support still
precedes the goal's configured checks or explicit user acceptance.

For an external configuration, add every discovered external tool explicitly.
For example, the frozen local lifecycle control used this complete root scope:

```json
"allowed_tools": [
  "workspace.inspect_artifact", "goal_history", "session.history",
  "client.read", "client.write", "client.run",
  "remote.echo", "web.echo", "web.nested.lookup"
]
```

External output is ordinary context, not native inspection evidence. Tool names,
MCP annotations, returned text and server-written files cannot establish an
inspection receipt, semantic support or acceptance. Literal configured stdio
environment values and HTTP headers are withheld from catalog/output records;
that exclusion is not a general transformed-secret detector.

When a question is pending, load the original session and start supervision
while the goal is still `needs_input`. Loading itself dispatches no work. Send
the exact typed `answer` operation with the current revision and question ID;
the pending supervisor then resumes. A short answer keeps its original question
context. When the resumed period can delegate, the child inherits the quoted
question and the operator’s verbatim answer with the original goal requirements. Starting a new prompt after an answer has already made the goal ready
instead adds that prompt as another authoritative correction.

`session.history` reads the execution's fixed, owned pre-prompt session prefix.
`goal_history` supplies current accepted goal instructions and retained work.
Keeping these views separate prevents a reload from silently changing the
meaning of an unfinished child or reviewer decision. The profile accepts up to
8 MiB of serialized message/update content at capture; each history read returns
at most 16 KiB of UTF-8 text. Missing history or a changed session/provider
configuration requires explicit recovery or rebase rather than an automatic
reset of the retained work. External connections close at completed periods,
questions/waits, refusals, cancellation and errors. A resumed period reconnects
from live configuration and checks the retained binding; it does not revive an
old process or replay an external action. The historical deterministic local
lifecycle control checks stdio process-root/group reaping and HTTP-session
`DELETE`, not observed stdio EOF or exactly-once remote effects. The current
[external-child guardian control (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-acp-external-child-guardian/README.md)
separately qualifies one local Darwin/Unix stdio child after discovery and before
`tools/call`: an ACP hard kill leaves the fresh load fenced while the controller
observes the guardian and exact child group absent. That predecessor does not
qualify a durable closure receipt, actual `EPIPE`, or general dispatch/reply/
persistence behavior. The later [guarded external-dispatch fence (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-18-acp-external-dispatch-fence/README.md)
qualifies one D-to-A crash window in this guarded local-stdio path: durable intent
precedes one `tools/call`, its controlled effect is observed without a reply, and
fresh recovery keeps the active reservation `needs_attention` without replay. An
exact first-publication collision produces zero `tools/call` events before
transport. It does not establish observed reply-to-persistence or
persistence-to-closure behavior, exactly-once/reconciliation, HTTP/multiple or
escaped servers, Linux, generic supervision, production readiness or a release.

The later [uncertain-effect fence (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-acp-uncertain-effect/README.md)
adds a concrete lost-reply cancellation control within that admitted stdio scope.
In this control, a local effect is observed by the fixture but its receipt is
unknown; the active period remains `needs_attention` with its full reservation
and exact unsettled call. The ACP session retains its active turn; loading can
inspect it but a new prompt is rejected before replay. This does not provide a
general recovery or exactly-once contract.

## Recovery and retained context

Spine checks whether the complete task for a fresh work period fits the 512 KiB serialized context limit. The task includes the original objective, inherited acceptance requirements, recent progress and applicable operator input. For delegating goals with required child review, the size includes the mandatory review instructions from the first period. When a first-time optional verification setting exceeds the limit, the run names the setting and leaves the goal available with its existing contract. A specification can fit the CLI input file limit and still exceed this context limit. In that case `goal create` reports the problem before creating the goal.

If an answer would exceed this limit, the question stays open at the same revision and you can submit a shorter answer. The same size check applies to a proposed amendment or manual wake for a fresh period. When an already-stored ready goal cannot fit, running it records a blocked state with guidance for creating a more concise replacement. A scheduled wake that encounters the limit records the event once and retains its reference. Previously committed work and charges remain available in the original goal.

On Unix, the host records a claim-release receipt before it commits a work
period. The committed period summary names the receipt by hash. After a crash
between that commit and release of the workspace claim, loading the attached
ACP session or starting `spine goal run GOAL_ID` checks the receipt, report,
summary, original claim and ownership locks. Guarded external periods also
require the recorded dispatch and reply ledger. When those checks pass,
recovery removes the original claim and keeps
the committed status and spend. Admission of a new period of the same goal
performs the same check if the claim is still present. For a blocked goal,
`spine goal run GOAL_ID --once` can finish the claim release and return the
stored state in one invocation.

A crash before commitment leaves the active reservation in place. A missing
receipt, conflicting ownership or changed evidence keeps the workspace fenced.
Older summaries can still be read and require their original recovery procedure.

Records live outside the workspace under `$XDG_STATE_HOME/spine/goals`, normally
`~/.local/state/spine/goals`. Reports retain paths, hashes and accounting. Exact
older periods and user input remain in immutable hash-bound archives; only recent
records and bounded indexes remain in the active view. The hot input window holds
at most eight entries and 128 KiB serialized; unusually escaped input can use
fewer entries. Current work receives the
original requirements, recent input, history locators and latest progress with
remaining obligations. An archive locator is not a semantic summary of old input.

The scoped `goal_history` tool retrieves exact settled progress, user input and
safe work-slice checkpoints in UTF-8 pages:

```json
{"index": 0, "record": "progress", "max_bytes": 4096}
```

```json
{"index": 0, "record": "user_input", "input_kind": "correction", "max_bytes": 4096}
```

```json
{"index": 0, "record": "execution", "max_bytes": 4096}
```

`progress` is the default. For user input, `index` is the zero-based global
input index, or the ordinal within the optional `input_kind`. Execution records
contain observed public work and explicitly unexecuted pending actions; a
`prior_continuation` locator preserves the chain to earlier slices. Follow
`next_offset` to read later pages. The page request defaults to 4,096 bytes and
permits at most 8,192, within the 16 KiB encoded output bound.

It costs one ordinary tool unit, obeys ancestor restrictions and must appear in
an explicit `allowed_tools` list. Reads verify report identity, hashes and settled
accounting. Pages are capped at 16 KiB including JSON escaping. Arbitrary paths,
other goals and private reports are inaccessible. External MCP names are
namespaced and cannot impersonate the internal tool.

New acceptance-based goals may continue after a typed limit reached between
completed steps, or an accounted pre-dispatch request-limit refusal that can fit
a fresh period. The host first verifies closed resources, exact checkpoint and
accounting, then replans from the retained observations under the same goal
account. It never resumes a failed task stack with reset limits. Required history
retrieval must remain permitted and affordable. Repeated identical public work
asks for direction instead of spinning.

Generic provider errors, malformed returns and unmarked tool/task/depth failures
are not silently classified as safe work slices. They remain explicit blockers;
in-flight uncertain effects retain their ownership fence. Explicit legacy
`model_declared` execution preserves its original limit behavior.

A missing report, uncertain action, damaged accounting or failed cleanup keeps
the active period and reservation fenced. Restart or elapsed time does not grant
retry permission. There is no recovery command that simply clears that fence;
reconciliation requires evidence of what happened. The supervisor reports the
attention state and awaits resolution instead of marking success.

<a name="explicitly-supersede-a-retained-execution-03-development"></a>

### Explicitly supersede a retained execution

An unfinished recursive execution can be archived explicitly when its retained
tree needs replacement. This admits an already-settled source or an active
period with verified closed resources and unchanged original ownership. The
native consumer profile supports this path; live or uncertain periods reject.

```sh
# Prepare exact source hashes, size, current input head and read allowance.
spine goal rebase-plan GOAL_ID > /outside/workspace/rebase.json
# Review that payload; use the current goal revision.
spine goal rebase GOAL_ID REVISION /outside/workspace/rebase.json
spine goal run GOAL_ID
```

`max_state_bytes` is an explicit one-time read allowance in that request, not a
new default state limit or a lifetime budget. The objective, acceptance rules,
accepted input and spent allowance remain unchanged. The old tree, candidate,
question and observed effects are archived as `superseded_unfinished`; none is
accepted or automatically replayed. The replacement root consumes ordinary
remaining task allowance. A repeated identical committed request is idempotent.

For a closed active source, recovery settles its previously uncommitted observed
consumption exactly once. Its closure receipt must bind the original Unix lock
and directory identities; copied/imported directories or legacy receipts cannot
authorize this path. The ordinary state reader stays limited to 32 MiB, while
the explicit recovery may read the exact larger state approved in the request.
Reports and journals keep their existing bounds. Missing state, uncertain effects
or incomplete cleanup remain fenced. See the [closed-active recovery controls (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-closed-active-recovery/README.md).

The captured `goal_history` schema then additionally offers:

```json
{"record":"execution_archive","index":0,"view":"obligations","page":0,"max_bytes":4096}
```

Follow its exact frame/section locators for candidate output or individual
observations, `next_offset` within a page and `next_page` between archive pages.
`view=full` retains the complete public projection. Retrieval verifies the
captured hash roots and uses bounded index/page reads; it does not make old
checks fresh. These fields are absent from ordinary goals without an archive.
See the [scoped qualification (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-17-execution-supersession/README.md).

After three settled periods with identical declared progress, no tool/child work
and unchanged input, the host asks what should change. It records `blocked` while
supervision remains pending; an explicit amendment can continue under the same
limits. This detects exact repetition without observed action. Changed wording
or tool activity does not itself prove progress. Repeated rejected completion
without action is also subject to this safeguard.

To record graph and timeline diagnostics for an ordinary goal, use
`SPINE_TRACE=1 spine goal run ID`. Matter goals record the summary by
default. Each traced period has its own file. Open it with
`spine trace REPORT.trace.jsonl --html review.html`.
Details and coverage limits are in [tracing](TRACING.md). Scripted lifecycle
controls do not prove week-scale model competence or superiority over other agents.

One [real Kimi goal qualification (private source)](https://github.com/noxstellar/spine/blob/f8fe4259c1faa9202e5cb6215edd24d2075efc72/rust/proofs/2026-11-16-kimi-goal-live/README.md)
passes three explicitly instructed work periods, a question wait with zero model
calls, automatic resumption after the answer and independently accepted artifacts.
It used 10 requests and 57.485 seconds. This small lifecycle observation does not
establish long-term reliability or comparison with another harness.
