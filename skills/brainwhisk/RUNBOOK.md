# BrainWhisk execution runbook

## Installation

The recommended installation uses the [Skills CLI](https://github.com/vercel-labs/skills) and its ordinary catalog discovery. From any directory, install all eight entrypoints globally:

```bash
npx skills add apodimi/brainwhisk --global --agent codex --skill '*'
```

For a project install, run from that project with `--project` instead of `--global`. To install just a Director, select the core plus the Director (for example `--skill brainwhisk brainwhisk-picasso`). Every Director entrypoint includes its full generated operational playbook and dependency table, and resolves the sibling core from the same scope. The core contains the canonical playbooks, single dependency registry and shared executable tools; generated instructions are synchronized by the catalog build check. If the core is missing, stop and ask to install it, not to fetch untrusted code automatically.

Codex discovers skills under `~/.agents/skills` or `<project>/.agents/skills`. Invoke explicitly using the skill picker or `$brainwhisk`, `$brainwhisk-picasso`, `$brainwhisk-sherlock`, `$brainwhisk-macgyver`, `$brainwhisk-inspector`, `$brainwhisk-librarian`, `$brainwhisk-timekeeper`, or `$brainwhisk-ringleader`.

```bash
npx skills update --global --source apodimi/brainwhisk
npx skills remove apodimi/brainwhisk --global --agent codex
```

The CLI updates the catalog itself; Librarian checks and prepares third-party dependencies on demand. No provider, external installer, hooks, MCP configuration or model calls are activated merely by installing the catalog.

The optional Git/Python installer is still available from a repository checkout:

```bash
git clone https://github.com/apodimi/brainwhisk.git
cd brainwhisk
python3 tools/install.py --scope user --dry-run
python3 tools/install.py --scope user
```

Use `--scope project --project /absolute/project` for one project; `--director picasso` installs the selected entrypoint plus core. Do not mix repo and user installs of the same name or mix CLI and checkout installers. The checkout installer links the actual full Director catalog entrypoints and refuses unmanaged or modified legacy wrappers; updating the checkout updates the linked instructions. Earlier checkout-based installs can be removed with `python3 tools/install.py --scope user --remove` from the updated checkout before switching to the CLI. This only removes verified managed entries. No dependency cache is deleted.

In commands below `BW` means the actual **core skill directory** (installed `brainwhisk/`, or the checkout's `skills/brainwhisk/`), not necessarily the Git repository root. Actual host support must be verified.

Official Codex documentation: https://developers.openai.com/codex/skills and https://developers.openai.com/codex/subagents.

## Run control

**Do not ask the operator to run every command. The active BrainWhisk agent runs the commands below when its permissions permit.** The operator supplies a brief, reviews only consequential choices/unsafe dependency changes, and confirms production direction. The executable manager is a deterministic state ledger, not replacement for the host's own tools or agent runtime. It does not spontaneously execute model calls in the background.

Use absolute paths to the installed core package's scripts and the actual project. In examples `BW` is the core skill directory and `PROJECT` is the target repository. Use normal shell path quoting.

```bash
python3 "$BW/tools/runner.py" --project "$PROJECT" start --mode design --depth deep
# New design from a short business brief: discovery + design, no production
python3 "$BW/tools/runner.py" --project "$PROJECT" start --mode studio --depth deep
python3 "$BW/tools/runner.py" --project "$PROJECT" list
python3 "$BW/tools/runner.py" --project "$PROJECT" status RUN_ID
```

Store the returned run ID in the project conversation; use the same ID for all subsequent actions. Never use another customer's run. The state/outputs are isolated in the local project cache rather than published in a public Git repository. The CLI reports ready stages. Short localized changes do not need a full run; proceed minimally. For full mode start with unknown stack, unless the target is already explicit; the stack gate still occurs before production implementation.

### 1. Prepare each Director on demand

```bash
python3 "$BW/tools/runner.py" --project "$PROJECT" prepare RUN_ID picasso
```

Use the selected Director (sherlock, picasso, macgyver, inspector). Deep design includes two additional Live stages (readiness before prototyping and actual interactive session after critique); quick design includes them when feature live is selected. Follow [DESIGN_GATES.md](DESIGN_GATES.md) for proof, mandatory specialist execution and accessible preview. This calls the existing dependency manager and freezes its report. Inspect resulting approved entrypoints. First review exact new/changed staged bundles and obtain revision-specific operator approval (one consolidated batch review is supported); see DEPENDENCIES.md. Re-prepare before the first stage claim after approvals. Never refresh mid-phase, load quarantined content, or assume a native skill was loaded merely because it was declared. For approved stale revisions, disclose freshness limitations. Where a declared dependency lacks approval or a provider is absent, use only a documented, verified substitute or block if no equivalent. Check relevant provider(s) with providers.py; prior operational setup is not proof of current runtime availability. For Picasso this general fallback policy is forbidden: every selected dependency must be current, approved and actually available before the first claim. Use online preflight and --external-evidence for native providers; resolve blockers before proceeding. Other Directors may use approved offline cache and documented equivalents when allowed.

### 2. Claim, execute, and verify

```bash
python3 "$BW/tools/runner.py" --project "$PROJECT" claim RUN_ID picasso.references
# For an unavailable dependency, explicitly record the verified equivalent:
# Picasso does not accept --fallback; see DESIGN_GATES.md for required skills.
```

Read each approved entrypoint returned by claim and any required relative resources. Use only its permitted capabilities. Follow the stage's description and previous evidence; produce the required deliverable. A stage lease prevents a second worker from claiming the same stage. Claim only once; use the returned lease. For each verified Picasso stage, provide --usage STAGE_USAGE.json with the actual applied instructions, contribution and evidence for each selected specialist. A recorded fallback is not a successful check by itself. Do not use any command to falsely certify work.

```bash
python3 "$BW/tools/research.py" --project "$PROJECT" show RESEARCH_ID > "$PROJECT/design-research.json"
python3 "$BW/tools/runner.py" --project "$PROJECT" finish RUN_ID picasso.references LEASE --outcome verified --artifact "$PROJECT/design-research.json" --usage "$PROJECT/design-research-usage.json" --details "Opened actual pages, recorded source evidence and limitations"
```

Set `--outcome limited` if coverage is incomplete but a documented deliverable exists; Picasso rejects limited outcomes (see [DESIGN_GATES.md](DESIGN_GATES.md)); use blocked or failed when the required outcome cannot be completed. Never mark missing research, tests, security scans or screenshot inspections verified. The runner snapshots evidence and hashes it. Long projects should keep artifacts in the project or a private working area; never commit client screenshots, keys or confidential data to BrainWhisk itself.

### 3. Human and architecture gates

After Picasso's critique and visual QA, show the operator two or three actual meaningful alternatives, recommend one and obtain their explicit selection. Design-only may finish here. Do not start production development before approval.

```bash
python3 "$BW/tools/runner.py" --project "$PROJECT" approve-design RUN_ID --confirm "Operator selected direction B after reviewing mobile and desktop prototypes"
```

Only record confirmation if it actually occurred. When the MacGyver target stage is ready, confirm WordPress, WooCommerce, Payload, React/Next or other custom stack from the operator or unambiguous existing project evidence.

```bash
python3 "$BW/tools/runner.py" --project "$PROJECT" confirm-stack RUN_ID payload --confirm "Operator selected Payload CMS"
```

This expands the deferred development route with the selected stack, preserving completed research/design. Prepare MacGyver only after target confirmation. A development-only run may use the operator's approved design, an established UI or nonvisual requirements; do not force a new art direction.

### 4. Native parallel execution

When the host exposes subagents, **delegate** independent work on substantial tasks; do not emulate agents by blindly launching additional billable CLI sessions. In discovery run customer, competitor and unrelated-reference investigations concurrently when independent. In Picasso assign distinct research questions, not isolated full-site designs that will become a collage. In Inspector run the read-only functional/accessibility/performance/security audits against the same frozen build revision after the baseline; the final stage joins them all. The main agent synthesizes results and owns all production writes. Assign each subagent a narrow question, the minimum necessary context, explicit no-write scope and concrete output. Never send secrets or another client's artifacts. If host lacks delegation, follow the same stages sequentially.

Use native subagent calls to create tasks and record actual agent ID/name if available. Track them inside the parent stage with `delegate`, then `collect` on the real result; no fabricated IDs.

```bash
python3 "$BW/tools/runner.py" --project "$PROJECT" delegate RUN_ID picasso.references cross-industry --owner ACTUAL_AGENT_ID --scope "Read-only visual research outside the industry; return source evidence"
python3 "$BW/tools/runner.py" --project "$PROJECT" collect RUN_ID cross-industry --outcome verified --artifact /private/evidence.md --details "Reviewed actual source findings"
```

The manager limits active leases/subtasks and prohibits concurrent write stages. Do not let subagents modify the same files or the shared build. Close all delegated tasks before closing the stage. Subagents increase token usage; default maximum is three concurrent workers including parent stage leases. Respect lower host limits. A failed subtask does not excuse a required gate: rerun it once or use a documented substitute.

### 5. Resume, retry, and stop

- `status RUN_ID` identifies ready/blocked stages; `ledger RUN_ID` returns the full run including immutable evidence paths and dependency snapshots.
- After actual work interruption, first confirm the old worker/subagent has stopped; collect/cancel active subtask records, then `recover RUN_ID STAGE --reason "confirmed stopped"`. This fails the stale lease rather than guessing it passed.
- `retry RUN_ID STAGE --reason ...` invalidates that stage and dependent work/approvals. Verified unaffected branches remain. Respect retry cap; if a post-design change affects the selected direction, obtain renewed approval.
- `extend RUN_ID --seconds 1800 --confirm ...` only with actual operator agreement. Default active worker budget is 7200 seconds, excluding idle gaps and approval wait; parallel worker time can accumulate faster than elapsed wall time. Tokens/cost require actual host telemetry; never fabricate them.
- `cancel RUN_ID --reason ...` after closing or recovering active work. Never start new actions after cancellation.

If the dependency manifest changes during a run, the current runner refuses new mutations except cancellation. Continue from the reviewed checkout revision or explicitly start a new run reusing verified artifacts, not by mixing incompatible versions.

## Provider setup and continuous version checks

See [INTEGRATIONS.md](INTEGRATIONS.md). Every relevant Director checks its provider versions rather than waiting for old installations to become stale. Approved package versions remain pinned locally. Changed contents stage for review and may be activated only after specific approval. Errors and missing providers do not get silently skipped. Native MCP availability and Impeccable Live must be verified inside the real host, regardless of package approval.

## Research and creative feedback

See [RESEARCH.md](RESEARCH.md). Sherlock and Picasso generate search queries from the brief each time, use real host search and rendered browser sources, evaluate direct competitors and unrelated sectors rather than one template library, collect observations and actual screenshots, then synthesize original brand-specific ideas. The research tool records evidence, source diversity, and operator feedback. Only explicit sanitized shared preferences may be reused across projects. The operator is technical: do enough creative work before presenting alternatives, not another questionnaire about fonts and colors.

## Quality and evaluation

Inspector must independently review actual builds. Use scope-appropriate checks, no fake score or test outcome. Record separate confirmed defects, design preferences and unknowns. Run deterministic tests after changes:

```bash
python3 -m unittest discover -s tests -v
python3 tools/benchmark.py --case hotel-design
```

The benchmark command defaults to a plan. Running `--execute --case hotel-design --confirm-usage` invokes two real Codex sessions in isolated fictional fixtures; this can count against usage. It is not automatically executed. Use comparable model, tools, budget and human visual scoring for both variants. An exit code is not an art-direction score. See evals/cases.json for cases and evals/scenarios.md for additional regression specifications.

## Honest scope

State machine, resolver, installers and evidence validators can be unit/integration tested deterministically. They cannot guarantee that a language model follows every instruction, that an external service is connected, or that a design is exceptional. Live benchmarks and runtime/provider setup are separate verification gates, not represented by fake passing results.
