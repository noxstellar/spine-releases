# ACP integration

> **Version scope:** This public copy preserves the guide’s release and development labels. Features marked unreleased are not available in an older installed binary. Private-source links require repository access.

Use ACP to put Spine's grounded advice, evidence replay and human review
controls into an editor or another application. Start an advisory matter
with a decision question in the CLI, then open that workspace in ACP.
[Ask for advice](GROUNDED_REVIEW.md#ask-for-advice)

In the v0.3 development workflow a reviewer can inspect
a matter, hold a nested investigation and resume after a correction. A
scripted installed-client test exercised these controls during a child's
in-flight return. The separate stdio MCP server lets agents read or verify
evidence and rule results for one pinned database, scope and pair of dates.
[Grounded review and MCP](GROUNDED_REVIEW.md) · [Consultant controls](REGTECH.md#the-consultant-can-step-in-throughout-a-review)

Spine v0.2.1 implements stable **Agent Client Protocol (ACP) v1** over
stdin/stdout. It uses the official Rust SDK pinned to `5.3.0` and the same
execution core, provider budgets, task policies and MCP adapters as the CLI.
The published package includes ACP and embedded project memory. Protocol and
lifecycle controls, together with the separate two-task AUTO qualification, are
recorded in [the integration release proof (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/proofs/2026-11-15-v0.2-integration/README.md).
Those two AUTO coding passes do not establish matched AUTO parity or broad reliability.
The separately frozen [general-purpose study (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/proofs/2026-11-15-general-tasks/README.md)
adds research/operations CLI evidence with explicit benchmark limits; it is not a
paid ACP trial.

The [0.3 release plan (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/NEXT_RELEASE_PLAN.md) records qualification results.
The 0.3 host preserves a genuine model-declared root blocker as
`root_blocker: {task_id, reason}` in the private execution report and as bounded
text in the ACP final answer. That answer survives session reload and appears in
later-turn history. It is explicitly model-authored and does not grant permission
to resume. Cancellation/quota stop reasons and uncertain-effect fences retain
precedence. That blocker alone is not a typed question/answer API. The separate
[Spine 0.3 durable goal extension](GOALS.md#acp-integration) adds explicit
questions, event waits, optional shared lifetime limits, explicit completion
acceptance and continuous session supervision. The v0.2.1 binary retains its
earlier generic safe-failure message and does not advertise the goal extension.

For a trusted operator's review, a client can call `_spine/goal` with
`op: "hold"`, `goalId`, `expectedRevision` and `reason`. The call works from
another session bound to the same workspace while a prompt is pending. Use
`show` to inspect the current revision, hold, active period and status. An
active period can still settle after the hold request. A quiescent hold admits
no new period. Use `amend` to correct the goal, then `resume` with the latest
revision to release the hold. Final acceptance and reconciliation of uncertain
effects retain their separate controls. [Wire fields, hold phases and operator guide](GOALS.md#hold-a-recursive-review)

The 0.3 host also accepts `SPINE_TRACE=1` or `details` in its environment
for [optional local execution traces](TRACING.md). Each invocation writes beside
its private report; `spine trace` reviews the graph and timeline offline without
adding protocol messages to stdout.

Experimental `SPINE_RETURN_VERIFICATION=consumer` and `adaptive` also support
attached assessed durable goals through `_spine/goal` in Spine 0.3. The default
is `off`. The profile
requires built-in native tools, no custom `SPINE_TOOL_SERVER`, the concrete ACP
session client, `require_acceptance`, owned session history, and an explicit root
scope containing both `goal_history` and `session.history`.

The historical attached lifecycle profile exercised concrete client-supplied
stdio and loopback Streamable HTTP MCP servers when the root scope explicitly
contained **every name in the complete discovered external catalog**. The current
Unix assessed attached-goal guardian path is intentionally narrower: it accepts
no MCP descriptor or one local stdio descriptor. HTTP and multiple descriptors
reject rather than being presented as guardian-protected. Configured client
file/terminal capabilities remain existing behavior, but they are outside this
guardian qualification. Generic, unassessed attached, and unattached ACP MCP
handling retain broader direct stdio/HTTP surfaces, but do not inherit the
guardian hard-kill or dispatch-fence claims. This does not enable assessed execution for arbitrary
trait-supplied or injected providers, custom native servers, SSE, or
server-selected scope expansion. Non-Unix behavior is outside the guardian
qualification.

Client read/write/terminal actions use the existing exact permission and cleanup
paths. Their returned data has no inspection authority: native adaptive evidence
refers to current persisted local files, not unsaved editor buffers or remote
client state. The client still receives public progress and permission requests.
In particular,
`workspace.inspect_artifact` requires the client's exact approval. Inspection
uses the native workspace reader, not a client filesystem operation. Parent
assessment and independent review retain the same goal account and acceptance
boundaries described in [the goal guide](GOALS.md#adaptive-verification-03-development).

The native attached profile captures the public session-history prefix that
existed before its initiating prompt. Its execution profile and report bind the
session directory, session ID, goal ID, workspace, message/update counts and exact
prefix hash. Reload reuses that same view. Appended session records remain stored
and replayable, but are outside this retained execution's `session.history`
view. New authoritative corrections and answered questions belong to the goal's
input history, retrievable through `goal_history`. Session history is context
data; its tool name or contents cannot confer an evidence-inspection grant.

A changed or missing prefix, different session, changed client capability/catalog,
changed external configuration or discovered external catalog, or missing required
history tool rejects retained work. The external profile binds SHA-256 equality
digests of the supplied configuration and the complete discovered catalog. Raw
commands, environment values and HTTP headers are not serialized into retained
history or diagnostics; a digest identifies a configuration, it is not a secret
vault. Configuration drift rejects before provider startup, correction acceptance
or model work. Catalog drift is detected after fresh discovery, then rejects before
correction/model work. Migrating a retained execution requires an explicit
eligible `goal rebase`, preserving spend and review consumption; it cannot broaden
scope, refund spending or skip external configuration/catalog admission.
See [the exact rebase restrictions](GOALS.md#explicitly-supersede-a-retained-execution-03-development).

External results remain ordinary context. Their name, annotation, output or a
server-written file cannot create native inspection/evidence authority, semantic
support, or acceptance. Literal configured stdio environment values and HTTP
header values are withheld from the catalog and tool output, but this is not a
general transformed-secret detector.

Connections close at completed periods, question/wait boundaries, refusals,
cancellation and errors; a later period reconnects from live configuration and
revalidates the retained binding. The historical deterministic lifecycle control
verified bounded stdio process-root/group reaping and Streamable-HTTP session
`DELETE` cleanup. It did not treat a stdio EOF observation or an exactly-once
external side effect as the cleanup contract.

The historical [external assessed ACP lifecycle proof (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/proofs/2026-11-17-acp-external-adaptive/README.md)
binds its former narrow exception to scripted local responses, one stdio and one
loopback HTTP external call, catalog/configuration drift refusals, and cleanup.
It records no real model generation, public-network MCP, Linux, editor-GUI,
default-policy, efficacy or production-readiness claim. The current
[external-child guardian proof (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/proofs/2026-11-17-acp-external-child-guardian/README.md)
qualifies only one local Darwin/Unix stdio child after discovery and before
`tools/call`: the controller observes the guardian and exact child group absent
after ACP hard kill, while a fresh load remains fenced. That predecessor is not
a durable closure receipt, actual `EPIPE`, or generic dispatch/reply/persistence
coverage. The later [guarded external-dispatch fence (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/proofs/2026-11-18-acp-external-dispatch-fence/README.md)
qualifies one D-to-A crash window in that guarded local-stdio path: durable intent
precedes one `tools/call`, its controlled effect is observed without a reply, and
fresh recovery fences the active reservation as `needs_attention` without replay.
An exact first-publication collision produces zero `tools/call` events before
transport. It still does not qualify observed reply-to-persistence or
persistence-to-closure behavior, exactly-once/reconciliation, HTTP/multi-server
or escaped-child topology, Linux, generic supervision, production readiness, or
a release. The earlier [concrete-client ACP control (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/proofs/2026-11-17-acp-client-adaptive/README.md)
retains its own narrower historical scope.

The later [uncertain external-effect fence (private source)](https://github.com/noxstellar/spine/blob/c73b6b61204d044c055fd9bef21e98f9da0d3cec/rust/proofs/2026-11-17-acp-uncertain-effect/README.md)
exercises one already admitted local stdio tool whose effect is durably observed
but whose reply is deliberately lost. Cancellation leaves the attached goal
`needs_attention` with its reservation and exact unsettled call, while reload
retains the active turn and rejects a new prompt before provider or MCP replay.
It is a conservative cancellation/reload fence, not an exactly-once,
reconciliation, crash-recovery, HTTP, generic-provider, Linux or production
qualification.

## Start the agent

Configure the installed launcher once, then let the editor or application spawn
`spine acp`. Provider keys use hidden terminal input or an already provisioned
`SPINE_API_KEY`; keep them out of arguments and workspace files.

```sh
# Default native tools use Docker. Setup prepares the pinned worker.
spine setup --provider ollama --model qwen3:8b
spine acp

# An integration that supplies tools through ACP/MCP can skip Docker entirely.
spine setup --provider openai --model gpt-6.1-sol --tools external
spine acp
```

Use a model actually available from your provider. Ollama Cloud models use the
signed-in Ollama gateway; the local model route requires a locally pulled model.
`--tools external` saves the integration's tool choice. `SPINE_NATIVE_TOOLS=0`
or `1` overrides that choice for a process. Setup makes no model calls. The
launcher also supports OpenRouter and custom OpenAI-compatible endpoints; the
native Anthropic API is not implemented.

For a source build, enable `acp`. The 0.3 host includes project memory:

```sh
cd rust
cargo build --release --features acp,embedded-rag --bin spine
# Configure SPINE_MODEL, SPINE_MODEL_ENDPOINT and SPINE_MODEL_API, and the key
# in the process environment. The direct binary does not read launcher profiles.
SPINE_NATIVE_TOOLS=0 target/release/spine acp
```

`SPINE_MODEL_ENDPOINT` is the complete Responses or Chat Completions URL;
`SPINE_MODEL_API` is `responses` or `chat_completions`. Native Docker execution
additionally needs the configured worker image and Docker context. Prefer the
installed setup flow for that configuration. Logs use stderr; stdout contains
only newline-delimited JSON-RPC. ACP does not implement a separate login or
credential-entry protocol: configure the provider before starting the process.

## Connection and session flow

Initialize once with protocol version `1` and the client's actual file-system
and terminal capabilities. Then use the following methods. Wire message shapes
follow the [official initialization specification](https://agentclientprotocol.com/protocol/v1/initialization)
and [session specification](https://agentclientprotocol.com/protocol/v1/session-setup).

| Method | Spine behavior |
| --- | --- |
| `initialize` | Negotiates v1; advertises session loading/closing, embedded context and HTTP MCP. Images, audio and SSE are unsupported. |
| `session/new` | Creates a private session for an existing absolute `cwd`; defaults to `auto`. Accepts client MCP descriptors. |
| `session/load` | Acquires the saved session, validates the same canonical workspace, replays public history before responding, and accepts fresh MCP descriptors. |
| `session/prompt` | Runs one bounded ordinary turn and returns its actual stop reason after cleanup and final updates. In 0.3, attached goals supervise successive periods and waits until accepted/cancelled. |
| `session/cancel` | Cancels the active turn without replaying or refunding charged work. |
| `session/set_mode` | Selects `auto`, `direct` or `recursive` while idle. Cancel an active turn before changing mode. |
| `session/close` | Cancels active work, waits for bounded cleanup and releases session ownership. |
| `session/update` | Agent notifications carry public assistant text and tool states/results. Tool IDs remain unique across turns. |

In the 0.3 host, loading a session with an incomplete prior turn
returns `_meta["com.spine.recovery"]`. The object includes `status` set to
`needs_attention`, `reason` set to `incomplete_prior_turn`, the saved `turnId`,
the attached `goalId` (or null), and an operator message. Clients can display
the message immediately on reconnect. Inspect the retained turn and verify
possible tool effects before repeating work. Use the goal's `show` operation
to read its own authoritative status.

A session already loaded by this connection must be closed before loading it
again. Another process cannot load it while its ownership lock is held.
Additional workspace roots and system-prompt overrides are rejected. There is
no session listing, fork, ACP resource server, rich plan stream, image/audio
input, private-reasoning stream or ACP v2 implementation. Text, resource links
and embedded text resources are accepted. Binary embedded resources are
rejected before execution. Links and resource metadata are provided as data,
with no automatic URI fetch.
MCP tool results can supply RAG data; Spine does not itself subscribe to MCP
resource changes or expose MCP resources/prompts as additional agent tools.

`auto` lets the model work directly or delegate bounded subtasks. It does not
require a separate classifier model. `direct` disables delegation;
`recursive` starts with coordination. Children share the turn's step, tool,
depth, task, time and provider-request limits. Each new prompt is a new turn;
loading a session does not silently resume a failed execution checkpoint.

## Read and verify matter evidence

In the 0.3 development build, check
`agentCapabilities._meta["com.spine.evidence"]` in the `initialize` response.
It advertises `method`, `version` and `operations`. Version 1 lets an
application search the matter's sources, inspect its advisory report and replay
the evidence for an answer. These reads use the same verification code as the
CLI and make zero model requests.

Start the matter with `spine matter start` and keep its goal ID. Open or load
an ACP session in that matter's workspace. An attached session can read only
its attached goal. An unattached session can read a matter in its exact
workspace using the goal ID. Every call authenticates the saved selection
against the goal's receipt, which pins the corpus, subject, jurisdiction,
effective date and knowledge cutoff. The client supplies identifiers for that
session and goal. Source paths and date overrides are rejected.
[Start a matter](GROUNDED_REVIEW.md#ask-for-advice)

For example, an application can check a recorded rule in the bundled
metrology example using its rule ID.

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "_spine/evidence",
  "params": {
    "sessionId": "SESSION_ID_FROM_NEW_OR_LOAD",
    "goalId": "GOAL_ID_FROM_MATTER_START",
    "operation": {"op": "check_rule", "ruleId": "minute-check"}
  }
}
```

Read the host document from the JSON-RPC response at `result.result`.

| `operation.op` | Other operation fields | Host result |
| --- | --- | --- |
| `search` | `query`, optional `limit` from 1 to 32 (default 8), optional `rankingJson` from a retriever bound to the same query and source view | Matching records with citations from the selected sources. |
| `read_proof` | None | The entire authenticated source selection with its records, dates and digests. |
| `check_rule` | `ruleId` | Replay of an encoded calculation with its authority, inputs and outcome. |
| `trace` | `rootFactId` | Bounded recursive trace of recorded references from that authority, with exact passages and any unresolved dependencies. |
| `verify_proof` | `proofJson`, optionally one of `ruleId` or `rootFactId` | Replays the supplied source selection, rule receipt or reference trace. Omit both selectors for a source selection. |
| `report` | None | The matter's decision question, source statements, provisional findings and operator review state. A saved submission adds `answer_proof` and `answer_proof_sha256`. |
| `verify_answer` | `proofJson`, optional `expectedSha256` | Replays an answer package for this matter's decision question, including its citations, recorded dependencies and calculations. |

For either verification operation, `proofJson` is a **string containing the
submitted JSON**. Pass the original proof text when available so the verifier
can detect duplicate keys. To check the identity of an answer received from
another party, supply a digest obtained from a trusted source in
`expectedSha256`. Read the returned `status` even when replay succeeds.
`needs_review` flags unresolved support and `judgment_verified` stays
`false`. The consultant assesses the advice and coverage of the law.

The ACP transport accepts one frame of up to 1 MiB including its newline.
An oversized evidence response returns a JSON-RPC error. The application
can request fewer search hits or export the full proof with the matter CLI.
Use the separate `_spine/goal` controls to hold work, correct the objective
or confirm acceptance. [Human intervention](GOALS.md#hold-a-recursive-review)

## Steering an active turn

The `initialize` response advertises the `_spine/steer` extension in
`agentCapabilities._meta["com.spine.steering"]`. Send it as a JSON-RPC request:

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "_spine/steer",
  "params": {
    "sessionId": "SESSION_ID_FROM_NEW_OR_LOAD",
    "message": "Preserve the public interface and add a regression check."
  }
}
```

For an ordinary prompt, `{"accepted":true}` means the running turn has stored the
exact correction in its public journal and admitted it to the runtime inbox.
The runtime applies it at a safe decision boundary and reports the applied revision.
If normal completion wins the race, the extension rejects the correction before
writing a user entry. An accepted correction remains in session history if the
turn is cancelled before its next decision. An in-progress external effect can
still finish. A turn accepts at most 64 messages and 64 KiB of steering text, with
16 KiB per message. Empty messages, inactive sessions and full queues are
rejected. A concurrent ordinary `session/prompt` is rejected as busy; clients
must use this advertised extension for in-flight steering or cancel and submit
a new prompt. These semantics complement the standard
[prompt/cancellation lifecycle](https://agentclientprotocol.com/protocol/v1/prompt-turn).

## Client MCP and RAG tools

Supply MCP servers in `session/new` and supply them again in `session/load`.
Descriptors are process memory only: commands, environment credentials and HTTP
headers are not stored in session transcripts. For example, the relevant
`session/new` parameters can be:

```json
{
  "cwd": "/absolute/project",
  "mcpServers": [
    {
      "name": "project_rag",
      "command": "/absolute/path/to/rag-mcp-server",
      "args": ["--stdio"],
      "env": [{"name": "RAG_TOKEN", "value": "REPLACE_IN_CLIENT_SECRET_STORE"}]
    },
    {
      "type": "http",
      "name": "knowledge",
      "url": "https://mcp.example.invalid/mcp",
      "headers": [{"name": "Authorization", "value": "Bearer REPLACE_IN_CLIENT_SECRET_STORE"}]
    }
  ]
}
```

The placeholders above are not usable credentials. Have the embedding client
resolve its own secrets when constructing the request. For a deliberately
local HTTP server, use an explicit loopback URL such as
`http://127.0.0.1:4312/mcp`; other remote endpoints require HTTPS. Streamable HTTP
supports the existing transport's session lifecycle and bounded shutdown. SSE
transport is unsupported. Connection errors omit supplied headers and URLs.

At most 16 client servers and 128 KiB of serialized MCP configuration are
accepted. Names must be unique, 1–64 ASCII letters, digits, `_` or `-`.
`workspace`, `client` and `session` are reserved. Tool names are routed as
`SERVER_NAME.TOOL_NAME`, so several servers may expose the same raw tool name.
Stdio commands must be absolute and run directly, without an added shell, in
the session workspace. They receive the supplied environment plus a small
process-runtime allowlist; they do not inherit Spine's provider keys.

These descriptor limits describe generic, unassessed attached, and unattached
direct ACP MCP handling. The current Unix assessed attached-goal guardian gate is
stricter: zero or one local stdio server only, with HTTP and multiple descriptors
rejected; it is the only path covered by the external-child hard-kill and
dispatch-fence controls.

MCP server startup is client configuration, not a model-selected command.
Client-supplied stdio servers execute under the host account. Their own tools
may reach systems outside the workspace. The native Docker worker's sandbox
does not cover those servers or remote services.

## Permissions, client files and terminals

Spine emits pending tool updates, requests approval for external/client and
effectful native operations, then emits progress and observed results. Only
the exact `allow-once` choice grants approval; a cancelled, denied or unknown
choice does not dispatch the operation. Known native read-only tools and the
session-history reader omit a permission prompt. An external MCP server cannot
make itself privileged by claiming a read-only annotation.

When advertised by the client, `client.read`, `client.write` and `client.run`
use ACP file/terminal callbacks. File reads can therefore see the editor's
unsaved buffer. Paths are scoped to the session workspace and rechecked at
dispatch after permission. Terminal arguments remain literal; the integration
owns terminal execution and its security boundary. Created terminals are
released after completion, or killed and released during cancellation; release
is still attempted when kill times out. See the official
[permission/tool-call rules](https://agentclientprotocol.com/protocol/v1/tool-calls),
[file callbacks](https://agentclientprotocol.com/protocol/v1/file-system) and
[terminal lifecycle](https://agentclientprotocol.com/protocol/v1/terminals).

Provider/tool cancellation returns through the execution state machine; it
does not abort and discard the running core step. A known result is retained
even if cancellation arrives at the same time. Safe cancellation and a lost
client connection can be followed by loading the session and starting a new
turn. An unknown tool outcome, incomplete cleanup or failed durable storage
keeps the old turn fenced: further prompts are refused, retained artifacts
remain available for inspection, and the operation is never retried
automatically. Cancellation still returns `cancelled`; it is not a success
claim. Session close and disconnect cleanup share a 90-second outer deadline for
all four concurrent turns; this does not extend their execution or provider
budgets. A dispatched native container create gets up to 30 seconds to settle
before cancellation cleanup. Owned cleanup has one 10-second deadline, with a
five-second emergency fallback. Recovery removes only a full container ID bound
to the attempt's ownership label. Unconfirmed creation or removal retains the
private ownership descriptor and session fence; the deadline does not establish
that an uncertain Docker operation left no resource behind. These rules implement
the [ACP cancellation contract](https://agentclientprotocol.com/protocol/v1/cancellation)
while preserving Spine's stronger execution-accounting requirements.

## Persistence, memory and limits

Public sessions live under `$XDG_STATE_HOME/spine/sessions`, or
`~/.local/state/spine/sessions`. Directories are `0700`; records, ownership locks
and public update journals are `0600`. Session IDs are generated UUIDs. Storage
rejects unsafe permissions, symlinks, hard-linked artifacts and workspaces that
overlap private session or Spine credential directories. A turn's pending
marker is persisted before execution begins. Progress is journaled before it
is sent to the client, enabling replay after a disconnect without duplicating
the final answer. Provider credentials and client MCP descriptors are excluded;
user messages and returned tool content remain the user's public conversation
data and should be treated accordingly.

The next turn gets bounded recent user/final messages and observed tool/progress
updates. Older public entries remain available through the model's paged
`session.history` tool, scoped to this session's prior turns. It accepts
`kind` (`message` or `update`), `index`, a UTF-8 byte `offset` and `max_bytes`
(1–16,384; default 8,192). It cannot read another session, arbitrary files,
credentials or private model reasoning.

Project memory is separate: `spine memory init PROJECT` creates Markdown memory
under `.spine/memory/`. `spine memory refresh PROJECT` rebuilds its disposable
SQLite FTS index in `.spine/cache/`; `spine memory search PROJECT QUERY` searches
without a provider. With the `embedded-rag` feature and an initialized memory
directory, the v0.2.1 host can retrieve that memory into workspace context.
In Spine 0.3 every ACP model request carries all current project notes
after the host cross-checks their contents with SQLite. This includes resumed
goals and independent reviews. A new workspace starts with an empty store. Session
transcripts are not automatically copied into project memory. RAG supplied by
an external system can instead stay entirely behind that system's MCP tools.

| Bound | Limit |
| --- | --- |
| Loaded sessions per process | 32 |
| Concurrent prompt turns per process | 4 |
| Stored sessions | At most 1,024 entries; creation is serialized across processes |
| Public session record | 8 MiB and 256 user/final messages |
| Prompt/final message | 256 KiB, 1–64 content blocks |
| Public updates per turn | 2 MiB and 1,024 updates, reserving capacity for final output |
| Incoming JSON-RPC frame | 1 MiB, newline-delimited UTF-8 |

Input/output queues are bounded. A client that stops reading stdout is
disconnected after a five-second frame-delivery deadline; the pipe writer
cannot hold Tokio's blocking pool open during shutdown.

Limits reject additional work before starting it where possible; they do not
silently forget earlier turns or reset spent budgets. Start a new session when
its history is full. Execution/provider caps remain separately configurable
through the existing `SPINE_MAX_*`, timeout and request-limit settings.

The pinned SDK is documented at
[agent-client-protocol 5.3.0](https://docs.rs/agent-client-protocol/5.3.0/agent_client_protocol/),
with source in the [official Rust SDK repository](https://github.com/agentclientprotocol/rust-sdk).
The frontend follows the official [stdio transport](https://agentclientprotocol.com/protocol/v1/transports)
and [content formats](https://agentclientprotocol.com/protocol/v1/content).

For a matter created with CLI or MCP focus roots, evidence operations use that
exact saved working set. Its proof identifies the full dated source digest, the
selected roots and excluded record count.
