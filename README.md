# Spine

Spine is a **recursive Rust agent harness for law, regulation and compliance**.
It answers questions and reviews documents against a bitemporal knowledge base
that records when each rule applied and when it was known. A review can trace a
definition or exception through referenced rules and return the exact passages
and calculations behind an answer. AI recommendations stay provisional and
available for human review. [Ask for advice](GROUNDED_REVIEW.md#ask-for-advice)

| Part of an answer or assessment | What can be verified |
| --- | --- |
| Source fact | Replay a pinned bitemporal database and reproduce the eligible issuer, edition, locator and exact quoted passage. Missing or overlapping records stay visible. |
| Encoded rule result | Replay the supported operation with its pinned rule and cited inputs. The result depends on the supplied rule and the accuracy of its encoding. |
| AI judgment | Inspect the proposed action, the rationale and the sources cited. A human decides whether to adopt the recommendation and can sign off on the exact candidate. |

**Spine v0.3.0 is the stable release for Apple Silicon macOS.** Use the CLI
for local matters, MCP to query and verify evidence from another agent, and
ACP to supervise a recursive review from an application. Run `spine --version`
to check your installation.
[Download the latest stable release](https://github.com/noxstellar/spine-releases/releases/latest) · [Replay a filing answer offline](GROUNDED_REVIEW.md#replay-an-example-answer-offline) · [Compliance example](REGTECH.md)

[Why Spine?](#why-use-spine) · [Install](#install) · [Setup](#set-up-once) · [Measurements](#qualification)

## Why use Spine?

Suppose an organization corrects a policy in August with effect from May.
Someone reviewing a June decision needs the June rule as recorded in June.
Someone reopening the same decision in September may need the correction.
Spine keeps the effective date and the recorded cutoff independent and can
reproduce both views of the same source database.

### The core: recursive call and return

The parent can ask a child to trace a disputed clause or edition. The child
works under the same source scope, dates and budget and returns findings,
evidence references and open questions. The parent can use that result
without copying the child's entire working transcript. Simple lookups can go
directly to SQLite. The reviewer can inspect either branch, request a hold
and revise the assignment. [Durable review controls](GOALS.md#hold-a-recursive-review)

### Does that make long work more reliable?

A hold and a recorded answer survive a restart in the tested review
workflow. The host tracks the task tree, spending and outstanding effects.
Model accuracy still needs independent assessment on each proposed use.

### What about mathematical proofs?

Formal proof search is on the roadmap. The proposed workflow would delegate
lemmas to child tasks, reuse checked lemmas and have Lean verify the final
theorem. v0.3.0 ships evidence replay and encoded rule checks for regulatory
matters. [Mathematical proof search on the roadmap](GROUNDED_REVIEW.md#mathematical-proof-search-on-the-roadmap)

### How does it compare with Codex and Claude Code?

The published comparisons measured coding, research or operations tasks.
A comparison for legal or policy review would also need dated source
versions, independently graded findings and the cost of obtaining a correct
review. [Historical measurements and their limits](#qualification)

## Configuration and editors

Use the v0.3 MCP server when another agent needs verified source evidence.
Use ACP when an application needs sessions, steering and human review.
The deployment controls which external tools ordinary Spine runs can use.
A grounded matter grants only its scoped evidence reader and goal history to
recursive work. [Configuration](CONFIGURATION.md) · [ACP integration](ACP.md) · [Editor setup](EDITORS.md)

## Install

**Apple Silicon macOS.** Install the latest stable binary with the following
commands, then check the installed version.

```sh
curl -fsSL https://raw.githubusercontent.com/noxstellar/spine-releases/main/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
spine --version
```

No Rust toolchain, GitHub login or administrator access is needed for the CLI.
The installer verifies checksums and installs under `~/.local`. Add that PATH line
to your shell profile to make the command available in future terminals.

With v0.3 installed, you can rebuild the fictional filing register and verify
its submitted answer locally before configuring a provider or starting Docker.
For native tools that use the default container worker, start Docker before
running provider setup. Direct execution on a trusted Mac and ACP clients with
external tools have separate setup instructions.
[Verify the filing example](GROUNDED_REVIEW.md#replay-an-example-answer-offline) · [Docker for Mac](https://docs.docker.com/desktop/setup/install/mac-install/) · [Tool host settings](OPERATIONS.md)

## Set up once

```sh
spine setup
```

Choose a provider and model. Default setup downloads the pinned Rust/Python worker once
(542 MB) and asks for an API key with hidden input when needed. Settings and keys
are stored in a private user configuration file, outside your project. Setup
makes no model requests. Run it again to switch providers.

Or select a provider directly:

```sh
# Local Ollama: use a tool-capable model shown by `ollama list`.
spine setup --provider ollama --model qwen3:8b

# OpenAI: enter your API key when prompted.
spine setup --provider openai --model gpt-6.1-sol

# Claude through OpenRouter: enter an OpenRouter key.
spine setup --provider openrouter --model anthropic/claude-sonnet-4
```

[Ollama](https://docs.ollama.com/api/openai-compatibility) runs locally without an
API key; cloud models through its local server require Ollama sign-in.
[OpenAI](https://developers.openai.com/api/docs/quickstart) uses the Responses API.
[OpenRouter](https://openrouter.ai/docs/quickstart) provides Claude through an
OpenAI-compatible endpoint. Direct Anthropic Messages is not supported.
Model access depends on your provider account; examples are not quality guarantees.

## Run

Try the fictional filing matter. Download the example register as
`filing-register.json` and run these commands in a fresh directory. They
show which rules and client records applied on March 31 using only what the
register knew on April 1. [Filing register](filing-register.json)

```sh
spine matter build filing-register.json filing.sqlite
spine matter view filing.sqlite example-subsidiary EXAMPLE 2026-03-31 2026-04-01 \
  --expect-sha256 64b07f30da82a1f6becd0106206b68f7f31ace2bf608f1a60514e3e74a7e82af
```

To replay the submitted advice, check its two cited passages and the recorded
25-day interval against the handbook's 30-day limit. [Verify the filing answer](GROUNDED_REVIEW.md#replay-an-example-answer-offline)

## Recursive work and native tools

A child task can delegate again within shared depth, task, time and provider
limits. Each child receives a focused assignment, explicit inputs and the original
goal, then returns its result, artifact references, observed validation and
unresolved issues. Its parent resumes to integrate and check the work. Parent and
sibling transcripts are not inherited wholesale; workspace files remain shared.

For a regulatory review, a parent could assign a disputed amendment to a
child, then inspect the cited paragraph before relating it to a client record.
Spine v0.3.0 executes children sequentially. The parent resumes after the
child returns its evidence. AUTO allows simple tasks to stay direct.

The native Docker tools list, read, search, write and edit files and run commands
as explicit argv arrays. Use Bash explicitly, such as `bash -lc`, when a shell is
needed. These tools calculate from local data and produce reports as well as
build and test code.
The worker has no network. Supply source files, or connect appropriate external
MCP search/RAG tools through ACP for web or company information.

## Execution modes and limits

The run interface is
`spine run [--mode auto|direct|recursive] WORKSPACE 'YOUR GOAL'`:

```sh
spine run ./work "Analyze the supplied records and deliver a checked report"
spine run --mode direct ./work "Summarize this incident timeline"
spine run --mode recursive ./work "Compare the supplied proposals, investigate tradeoffs and recommend a plan"
```

The default is **AUTO**, introduced in v0.2. The ordinary model chooses direct
actions or scoped child tasks, without a mandatory classifier or extra initial
model call. Direct disables delegation; recursive requires initial delegation
when tool work and available task capacity permit it. An explicit `--mode`
overrides `SPINE_EXECUTION_MODE`.

Children share `SPINE_MAX_STEPS` (default 64), `SPINE_MAX_TOOLS` (48), and
`SPINE_RUN_TIMEOUT_SECS` (600). AUTO/recursive also use `SPINE_MAX_TASKS`
(default 16, range 1–1024) and `SPINE_MAX_DEPTH` (4, range 1–64); direct keeps one
task at depth zero. `SPINE_REQUEST_LIMITS` caps shared provider requests, bytes
and reserved output tokens. Delegation and steering do not reset spent budgets.

### ACP, sessions and external tools

Configure an ACP client to launch `spine acp`, using the same private provider
setup as `spine run`. Stdout carries only the protocol. Docker remains the default;
to use tools supplied by the ACP client or external MCP servers without Docker:

```sh
spine setup --tools external
spine acp
```

External setup skips Docker downloads and inspection while retaining the provider,
model and hidden-key prompts. `spine setup --tools docker` prepares the worker.
The saved choice applies to runs and ACP; `SPINE_NATIVE_TOOLS=0|1` overrides it.
Old configurations keep the Docker default. Setup makes no model request.

An ACP session can connect multiple namespaced MCP tool servers over stdio or
Streamable HTTP, including external retrieval/RAG tools. Remote connections
require HTTPS; explicitly supplied loopback HTTP URLs are accepted. Legacy SSE
transport is not supported. The client can also supply file read/write and
terminal capabilities. External MCP calls and client operations request permission
before dispatch. They run under their client's or server's permissions, outside
the native Docker worker, and receive no native workspace verification receipt.

Sessions persist public messages and tool/progress updates, with separate run
reports, under `${XDG_STATE_HOME:-$HOME/.local/state}/spine/sessions` (directories
0700, files 0600). Provider credentials and MCP connection configurations are not
copied into session records; supply MCP configurations again on session load.
Records are bounded to 256 messages and 8 MiB, and public updates to 2 MiB per
turn. Model context includes a bounded snapshot of prior turns, with older records
available through `session.history`; current parent/sibling execution transcripts
are excluded. Uncertain interrupted effects block further execution and are never
automatically replayed on load.

Use your ACP client's session mode, load and cancel controls. Clients supporting
the advertised `_spine/steer` request can update an active turn with these params:

```json
{"sessionId":"YOUR_SESSION_ID","message":"Preserve the existing API"}
```

Steering keeps the same budgets. It accepts at most 64 messages per turn,
16 KiB per message and 64 KiB in total. Ordinary terminal runs still accept
steering lines on stdin.

### Project memory

```sh
spine memory init ./my-project
# Add or edit Markdown notes in ./my-project/.spine/memory/.
spine memory refresh ./my-project
spine memory search ./my-project "build and test commands"
```

Memory commands work without provider setup or Docker. Markdown holds the
project notes and the local SQLite full-text index can be rebuilt. In v0.2.1, initialized
workspaces default to `embedded` retrieval. Spine 0.3 defaults to `workspace`
retrieval and checks the current Markdown notes against SQLite before each
model request, for every `SPINE_CONTEXT` setting. ACP conversation history
is stored separately. Recording a conversation does not add facts to project
memory.

## Versions

- **v0.3.0** adds dated regulatory questions, document assessment and detached
  evidence replay. Work through the statute, standard, invoice and contract
  examples with the installed CLI. [Law and standards](public-rules.md) · [Invoice and incident assessments](policy-assessments.md)
- **[v0.2.1](https://github.com/noxstellar/spine-releases/releases/tag/v0.2.1):**
  AUTO/recursive execution, ACP sessions, MCP and client tools, project memory;
  published with passing release and installed-runtime checks.
- **[v0.1.1](https://github.com/noxstellar/spine-releases/releases/tag/v0.1.1):**
  first automated Rust binary release with installer, provider setup and CI gates.
- **v0.2.0:** source tag retained after a macOS test-fixture startup failure;
  no public binary was published. v0.2.1 contains the fixture repair. Historical
  v0.2.0 candidate task evidence keeps its original identity.

Official releases use `vX.Y.Z` tags. The installer selects the latest official
release by default. To pin a version:

```sh
curl -fsSL https://raw.githubusercontent.com/noxstellar/spine-releases/main/install.sh | sh -s -- 0.3.0
```

Stable releases are published from source tags. To install a published
prerelease, pass its full version to the installer. Published releases and
their assets are immutable. [Release list](https://github.com/noxstellar/spine-releases/releases)

## Qualification

The v0.3.0 release passed all seven build, test and publication jobs. The four
Linux and macOS test jobs covered exact source quotations, dated rule selection,
document intake, deterministic calculations and recursive supervision. A clean
installation from the public release reproduced the law, measurement, filing,
invoice and contract examples. Independent professional grading of advice on
unfamiliar matters remains open. [v0.3.0 release](https://github.com/noxstellar/spine-releases/releases/tag/v0.3.0) · [Filing example](GROUNDED_REVIEW.md#replay-an-example-answer-offline) · [Invoice and incident assessments](policy-assessments.md)

On eight fictional dated searches on candidate `ea4c01f7`, lexical retrieval
found 8 of 24 required provision occurrences. Following declared references
from the search results found all 24. The private macOS ARM64 package also
passed a fresh installation, a v0.2.1 upgrade and nine scripted regulatory workflows.

The following results measure specific historical tasks. Grounded review
requires exact source and rule replay plus independent assessment of the
interpretations delivered for each domain. [Review workflow](GROUNDED_REVIEW.md)

**Closed development pilot, 16 November:** Spine AUTO accepted lookup, research
and operations (**3/4**); Codex and Claude Code each accepted research and
operations (**2/4**). All three failed the workflow's complete delivery contract
within its frozen request cap. Spine DIRECT accepted both complex diagnostics
(2/2), excluded from the primary sample. Only AUTO operations used an actual
child review. All 14 attempts, including five failures, consumed 129 requests,
118 tools, 1,294,333 input / 72,132 output tokens and 1,259.403 summed seconds
including setup and cleanup.

Spine covered the union of peer-passed instances (**2/2**). On the two jointly
accepted pairs per peer, AUTO/peer input geometric means were **0.902463 versus
Codex** and **1.104696 versus Claude**. Neither met the fixed 10% improvement
threshold; AUTO was slower on both tasks than either peer. These four authored
instances do not establish general parity, production readiness or a broad
efficiency advantage.

This study used frozen development runtime `6ff0ba8`, not the v0.2.1 package or
the ongoing verification changes. Every harness used the same Sol model with
high effort requested, common public inputs/tools and bounded accounts. The
gateway sent full public history with `store=false`, omitting private reasoning;
native prompts, tool presentation and internal delegation limits remained
distinct. It was a controlled comparison, not unrestricted vendor defaults.
Original grades, a separately stopped permission-profile study, uniform generic
read-evidence corrections and independent acceptance supplements are retained.
The renewed first nine rows and five never-launched continuation rows form the
14 observations; no completed row was retried or replenished. The immutable
analysis SHA-256 is `5e815bf746d4101f26422231e78cad13ec60d829046d583d00851a6acc21412c`.

Public builds target macOS ARM64, with Docker as the default native tool host.
The published v0.2.1 release passed hosted checks, anonymous installation and
installed ACP/MCP/native-tool controls. The historical scoped Rust 0.1.0 same-model
DIRECT comparison covered all 67 comparator-passed checks. Two separately frozen
v0.2 AUTO coding tasks passed all 59 historical Python target groups with actual
child delegation and independent acceptance. Their original candidate identities
remain unchanged; the published binary has separate installation/runtime evidence.

These results are limited to the recorded tasks and conditions. They do not
establish matched AUTO peer parity, broad harness parity or reliability. Automated
build and protocol checks alone do not prove model task competence.

<!-- GENERAL_TASK_RESULTS_START -->
**AUTO completed both complex tasks with actual delegation:** research synthesis
and operational analysis each used one child at depth one and passed independent
artifact review. The operations parent wrote its outputs, had a child review them
against the original records, received that review, and validated the final files.

| Harness / mode | Research synthesis | Operational analysis |
| --- | --- | --- |
| Codex DIRECT | Pass | Pass |
| Claude Code DIRECT | Pass | Pass after citation-check repair¹ |
| Spine DIRECT | Pass | Fail: unsupported independent-review claim |
| Spine AUTO | Pass; one child | Pass; one child |

¹ The original checker rejected valid grouped citations and real action IDs.
Its failed grade is retained; a separately reviewed offline correction was applied
to all four operations outputs. Original acceptance was 6/8; adjudicated acceptance
is 7/8. Spine DIRECT's real reporting failure remains disqualifying.

Every row used GPT-6.1 Sol/high and a common bounded tool bridge; Spine used the
published v0.2.1 binary. The research task used a frozen real-source packet; operations
used synthetic records. This was not live-web research. The study allowed 8,192
output tokens per call (the CLI default is 4,096). DIRECT disabled peer delegation;
the two AUTO rows are separate within-Spine observations, not matched peer AUTO
parity or a general quality, speed or cost advantage.
<!-- GENERAL_TASK_RESULTS_END -->

<details>
<summary>Measured usage, historical coding comparison and evaluation conditions</summary>

**Research and operations, published v0.2.1 (15 November 2026):**

| Task | Harness / mode | Requests | Tools | Input tokens | Output tokens | Seconds |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Research | Codex DIRECT | 10 | 9 | 196,532 | 14,478 | 238.0 |
| Research | Claude Code DIRECT | 9 | 11 | 151,170 | 13,730 | 253.5 |
| Research | Spine DIRECT | 13 | 12 | 223,923 | 14,384 | 249.2 |
| Research | Spine AUTO | 13 | 10 | 202,955 | 15,607 | 251.6 |
| Operations | Codex DIRECT | 9 | 8 | 154,873 | 10,606 | 152.7 |
| Operations | Claude Code DIRECT | 9 | 9 | 128,592 | 9,102 | 119.7 |
| Operations | Spine DIRECT (failed) | 10 | 9 | 130,468 | 10,994 | 150.1 |
| Operations | Spine AUTO | 16 | 13 | 209,790 | 18,029 | 216.7 |

Spine used the installed v0.2.1 binary; comparator clients were Codex
0.164.0-alpha.11.1 and Claude Code 2.1.319. The common limits were 32 requests,
64 workspace calls, 900 seconds and 8,192 output tokens per call. AUTO shared
these limits across at most 16 tasks/depth four. Each observed AUTO run used
one child at depth one. Provider settings were GPT-6.1 Sol/high; the provider
does not expose an immutable model digest. Client prompts/history formats
remain part of each harness. Peer delegation was disabled in DIRECT.

**Earlier Python coding tasks, historical Rust 0.1.0 qualification binary:**

All three DIRECT harnesses accepted both `dependency_plan` and `layered_config`
tasks and all 59 target groups under matched Sol/high conditions. Totals for
those two tasks:

| Harness, DIRECT | Requests | Tools | Input tokens | Output tokens |
| --- | ---: | ---: | ---: | ---: |
| Codex | 16 | 14 | 150,073 | 12,253 |
| Claude Code | 13 | 11 | 50,759 | 11,177 |
| Spine | 15 | 13 | 106,011 | 10,059 |

Spine used 29.36% fewer input and 17.91% fewer output tokens than Codex.
Against Claude, it used 10.00% fewer output tokens but 108.85% more input tokens.
The third, harder Rust task failed in all three harnesses. These older DIRECT
results do not establish an advantage for current AUTO.

**Evidence scope:** each row is one attempt, with no retries or budget resets.
Project-reported acceptance combines mechanical checks and separate independent
assistant reviews of artifacts and evidence; it is not third-party certification.
Full traces, assessors and reference solutions remain private. Counts are reported
usage, not invoices or reliability estimates. Different release/policy cohorts
are not combined into a single success rate.

</details>

Public packages include setup scripts, runtime helpers and third-party notices;
they do not contain the Rust source checkout or internal benchmark evidence.

## License

Spine is proprietary software. The [binary-use license](LICENSE) permits free
personal and internal business use of official builds. Bundled dependencies
retain their own licenses in `THIRD_PARTY_NOTICES` and the worker image.
