---
name: brainwhisk-sherlock
description: Conduct business, competitor, customer, search intent and market research; deliver a sourced discovery brief, not code.
---
# BrainWhisk — Sherlock

This is an independently invocable Director of BrainWhisk. The shared core is a separate installed skill named `brainwhisk`; it contains the only copy of the runner, registry, provider manager, playbooks and supporting files.

Resolve the directory of this loaded SKILL.md, then look for the sibling `../brainwhisk/SKILL.md` in the same skills directory. If this path is a symlink, resolve the installed sibling or its real path. Use the core from this same installation scope. Verify that `RUNBOOK.md`, `skills.json`, `tools/runner.py` and `directors/sherlock.md` actually exist before proceeding. If the sibling is missing, stop and tell the operator to install the core plus this Director with `npx skills add apodimi/brainwhisk --global --agent codex --skill brainwhisk brainwhisk-sherlock` (or install all eight as documented). Do not download silently or mix installations from different scopes.

Read the core's SKILL.md, RUNBOOK.md and directors/sherlock.md. Default to the **discovery** route; respect the explicit request. Do not start unrelated phases. For maintenance roles do only requested maintenance; for substantive runs follow the core execution ledger and dependency preflight. Use absolute paths derived from the verified core location. Never install unreviewed external code or launch paid services without authorization.
