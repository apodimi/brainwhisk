# Dependencies — installed skills first

[skills.json](skills.json) remains the single source of truth for all 43 specialist identities, prerequisites, ordered stages, stacks and features. BrainWhisk is an orchestrator, not a package manager. Install or update ordinary skills with the standard Skills CLI (or Find Skills) in the authorized operator terminal. The generated [install-dependencies.sh](install-dependencies.sh) lists all 40 Git-based skills. The same setup includes the official Impeccable installer (without optional hooks); WooCommerce native packs and Codex Security remain provider-specific.

## Normal operation

1. Install BrainWhisk and required specialist skills once using the repository quickstart. Already installed? Do not reinstall.
2. Invoke the chosen skill. The normal route uses the read-only Librarian check below once for the relevant phase as needed, then consumes actual installed skills. No runner or manual setup needed. The older runner start/prepare workflow remains available for explicitly tracked runs.
3. The Librarian reads standard Skills CLI metadata and exact installed directories. Global scope is the default (`~/.agents/skills`, or the compatible `~/.codex/skills` link/copy; global lock at `~/.agents/.skill-lock.json` or `$XDG_STATE_HOME/skills/.skill-lock.json`). Explicitly authorize project scope (`--scope project` for check; `--dependency-scope project` for tracked runs) before selecting project installations; the project lock and installed content hash must match. Never trust a project lock solely because it exists.
4. Check declared GitHub source, exact registered path/name, frontmatter, required relative resources, safe installed location and actual file-tree SHA-256. Reject missing metadata, source mismatches, escaping links, conflicting copies and invalid bundles. Do not invoke arbitrary similarly named skills. Standard CLI installation is the operator's authorization to use the installed ordinary skill within the project scope; no second review-cache approval is required. Inspect unexpected scripts, license requirements and permissions before executing them.
5. The read-only check resolves actual installed paths and fingerprints. Normal work rechecks when installation changes; tracked mode additionally pins the phase ledger and rechecks stage claims and usage completion. No updates midway through a phase. This is a digest snapshot, not a second copy of the skill or a GitHub signature. The global CLI lock's upstream tree hash is metadata, not a cryptographic checksum of local installed files; the validator does not claim a fresh upstream check or a guarantee against pre-existing global tampering. Use the Skills CLI audit/check/update workflow and trusted installation sources. Project lock v2 additionally has a local content hash. Updates are operator actions between phases. A real failure blocks mandatory selected Picasso skills; other Directors retain explicit verified fallback rules.

For normal read-only skill selection/inspection without starting a run:

```sh
python3 tools/librarian.py --project /path/to/project check --mode studio
python3 tools/librarian.py --project /path/to/project plan --mode design
python3 tools/librarian.py --project /path/to/project plan --mode creative-brief
```

The creative-brief profile selects only relevant research/UX/concept specialists (optional `--feature motion` for motion direction); it does not select Impeccable or prototype/production stages. Invoke Picasso directly for that lightweight workflow. Use `--scope project` before `check` only for an authorized project installation. The report lists targeted standard install commands for missing/unverified Git skills and native setup requirements for external providers. There are no downloads or writes to skill directories. The project runner saves private evidence only under `.brainwhisk-runtime/state/`. Dependency validation may succeed with no network; live research and rendering must still pass their real evidence gates.

| Status | Meaning |
| --- | --- |
| installed-verified | Expected standard installation, valid files and recorded phase fingerprint |
| missing-lock / invalid-lock / not-installed-or-untracked | Standard installation metadata missing or unsupported; repair through Skills CLI |
| missing-files / source-mismatch / invalid-installation | Repair the exact installation, do not use lookalikes or modified bytes |
| external-setup | Actual native provider evidence is required |
| external-verified | Reviewed native distribution fingerprint; still probe actual runtime/activity in the current host |

## Native Impeccable prerequisite

An ordinary skill install alone cannot satisfy the native Impeccable Live gate. For a selected deep design route, use the official installed native Impeccable distribution, observe its version and runtime, actual detector/Live reference and later the real operator-accessible interactive Live session. Taste is a standard installed `design-taste-frontend` skill; verify its required scripts and guides using Node 22+. Do not replace a missing mandatory skill with manual HTML.

If Impeccable is absent, run the official pinned installer in the normal authorized terminal: `npx impeccable@4.13.16 install --providers=codex --scope=global --no-hooks` (or `--scope=project` from the target project directory). Skip installation if the native skill is already present; verify that installation instead. Reload Codex. The version is the operator-reported pinned setup version, not a claim of latest upstream. See [INTEGRATIONS.md](INTEGRATIONS.md). The optional versioned provider manager can prepare, inspect, approve and activate a specific native package; it is not an ordinary-skill dependency installer. Obtain authorization for actual version, command, scope and permissions before any activation or hooks. Reuse an existing installation rather than installing again.

Supply native evidence during the tracked phase validation:

```sh
python3 tools/runner.py --project /path/to/project prepare RUN_ID picasso --external-evidence impeccable=/private/verified-impeccable.json
```

Record the actual `repo`, installed `version`, `reviewed: true`, actual `authorization`, actual `verification`, complete `distribution_path`, actual `entrypoint` and `skill_name` if not specified in the registry. Include `upstream_commit` if known; no Git HEAD check is required to verify an installed distribution. The actual skill directory must be within the installed user or explicitly authorized project scope. Its fingerprint is stored privately and reused while unchanged. If authorized for user-wide reuse, the optional legacy-compatible `cli.py register-native impeccable --file verified-impeccable.json --user-wide` publishes only reviewed native metadata, not extra Git skill downloads. Re-probe operational runtime/Live in every active project. See [DESIGN_GATES.md](DESIGN_GATES.md).

WooCommerce and optional Codex Security retain their respective provider-specific install, permission and evidence requirements. Native activation is not automatic. Never use a package name/version alone as proof that a real tool is operational.

## Optional maintenance and installation methods

Use the standard Skills CLI to update normal skills and the BrainWhisk catalog; the README contains the commands. Roll back or repair an installation using a trusted explicitly selected upstream version through the same standard installer, then revalidate. The previous optional launcher, checkout installer, versioned provider manager and quarantined snapshot tooling remain available only for backward compatibility or explicitly chosen native setup. Read [LEGACY_DEPENDENCIES.md](LEGACY_DEPENDENCIES.md) for previous cache commands, approvals, rollback, migration and diagnosis.

New runs use installed skills by default. Previous ledgers without a dependency source continue their pinned cache mode; the exact earlier manifest policy change is accepted without changing the workflow graph. To deliberately use the legacy cache for a new run, select `--dependency-source cache` before `start`; maintain it under the previous policy, including its 24-hour Picasso freshness requirement. No migration/deletion of old state is performed automatically.

## Evolve the registry

Add a skill only after identifying the problem, exact registered upstream and skill name/path, license, maintainers, compatibility, permissions and stage or feature. Assess whether it overlaps an existing capability; prefer the smallest graph. Update tests, generated Director entrypoints, prerequisite table and standard install script together. Do not self-install discovered sources or change global policy from a client brief.

Deep Picasso automatically selects its existing Emil motion and focused prototype specialists in addition to Live. Install them through the same README prerequisite command; no additional package manager/setup. Motion review can conclude deliberate stillness. Components remain feature-selected for relevant authorized service use. Quick design retains explicit feature selection.
