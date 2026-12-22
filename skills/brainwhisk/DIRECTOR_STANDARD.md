# Director development standard

Every director is an operational playbook, not a persona prompt. Keep the repository flat and load only relevant instructions. The operator is technical, not necessarily a designer; own reversible creative and technical decisions.

## Required coverage
Each Director must concisely define the decisions it owns, relevant specialist selection, inputs, expected outcome and boundaries. Use references for detailed examples and exceptional cases rather than repeating them in every entrypoint. Cover greenfield, existing projects, incomplete briefs, unavailable tools, conflicting evidence, interrupted work and scope changes where relevant.

## Shared principles
Research real competitors and diverse references before substantial design. Extract individual principles, synthesize original ideas, recommend a direction, and avoid template imitation. Reuse existing skills rather than duplicating them. Verify tool availability and licensing; prefer economical options and terminal-first workflows. Do not require design expertise from the operator. Ask only blocking or consequential questions. Preserve accessibility, usability, performance, security and existing functionality.

## Evaluation
For each scenario define input, available capabilities, expected decisions, prohibited behavior and observable pass criteria. Compare baseline and BrainWhisk on equivalent tasks and budgets. Record actual evidence, not assumed success. Every discovered failure should produce a reproducible regression case and a targeted instruction improvement. Avoid overfitting to one project or adding rules without a demonstrated purpose.

## Definition of done
A director is drafted when its playbook and scenario coverage exist; integrated when the orchestrator routes to it; validated only after real host-agent evaluations. Report these states separately. No claim of exhaustive coverage or guaranteed quality.

## Dependency contract
Declare all third-party dependencies centrally in skills.json (upstream, identity, provider, prerequisites and stage/stack/feature constraints). Route via the bundled Librarian before execution and use its immutable approved versions. New or changed dependency content requires review and approval; unchanged approved content may advance. Add regression tests for a dependency feature or changed selection rule. No provider-specific installer, hook or MCP may be implicitly trusted. See DEPENDENCIES.md.

## Change control and execution evidence

For every new shared feature, describe the actual user problem, smallest viable change, affected stages, dependency and data/permission implications, acceptance criteria, regression case and rollback. Keep the registry and playbooks consistent. Do not introduce global abstractions for one client; preserve existing behavior and use the smallest applicable Director. For feature changes during an active run, invalidate only dependent stages and any affected approval; do not silently mix manifest versions. Normal execution captures concise verifiable outcomes and a handoff, not a stage ledger. Explicit tracked/audit mode retains the existing runner and detailed per-stage proof. Explicitly record limitations and never treat a command exit code or presence of a skill as proof of quality. Provider setup is separate from specialist approval. Feedback is project-local by default; only explicitly approved generalized signals may be shared.

## Entry point completeness and distribution

Each independent Director SKILL.md contains the compact actual role workflow and boundaries, not only a pointer. The registry resolves detailed stage/skill order on demand rather than embedding tables in every entrypoint. The canonical playbooks and dependency graph remain in the shared core. From the repository root, regenerate the seven full entrypoints using `python3 tools/render_entrypoints.py`, then run `python3 tools/render_entrypoints.py --check` and the catalog regression tests. Never hand-edit generated files; preserve one canonical source of truth. Shared executable tools and state remain in the core. Loading core instructions from a Director does not override the selected standalone route.
