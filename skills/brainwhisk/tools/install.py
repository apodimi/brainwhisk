#!/usr/bin/env python3
"""Install BrainWhisk and independent entrypoints into a Codex skills directory.

No third-party downloads, hooks, global config edits or model calls.
"""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
ROLES = {
    "sherlock": ("discovery", "Conduct business, competitor, customer, search intent and market research; deliver a sourced discovery brief, not code."),
    "picasso": ("design", "Create original research-led art direction, portable creative prompts, responsive prototypes or scoped Live refinement; stop before production implementation."),
    "macgyver": ("dev", "Implement approved prototypes or requirements with a confirmed stack, visual fidelity, clean structure and independent quality checks; skip unrelated design."),
    "inspector": ("review", "Audit actual builds independently for prototype fidelity, security, accessibility, SEO, functionality, performance and code quality; do not edit without authorization."),
    "librarian": ("librarian", "Resolve, inspect and update BrainWhisk skill dependencies; perform dependency maintenance only."),
    "timekeeper": ("timekeeper", "Inspect run budgets, progress, checkpoints and efficiency; do not start an unrelated workflow."),
    "ringleader": ("full", "Coordinate an end-to-end BrainWhisk project with research, design approval, engineering and quality gates."),
}


def wrapper(root, role):
    mode, description = ROLES[role]
    name = f"brainwhisk-{role}"
    return f"""---
name: {name}
description: {description}
---
# BrainWhisk — {role.title()}

<!-- managed by BrainWhisk tools/install.py -->

Use the shared package at `{root}`. Read its `SKILL.md`, `RUNBOOK.md`, and `directors/{role}.md`. Select **{mode}** as the default independent route. Do not start unrelated phases. For maintenance roles do only the requested maintenance; for substantive runs use the execution and dependency preflight described in RUNBOOK.md. The operator may explicitly change modes. Resolve all paths from the shared package; do not treat this wrapper as the package root. If the package is missing, report that it must be reinstalled. Never install third-party code or launch paid services without required review and authorization.
"""


def install(target, root=ROOT, roles=None, remove=False, dry=False):
    target = target.expanduser().absolute()
    root = root.resolve()
    roles = list(ROLES) if roles is None else list(roles)
    if not remove and (not (root/"SKILL.md").is_file() or not (root/"RUNBOOK.md").is_file()):
        raise ValueError("BrainWhisk checkout is incomplete")
    main=target/"brainwhisk"
    # New checkout installs link the catalog's actual full entrypoints. Legacy
    # minimal wrappers are recognized by exact contents for safe migration.
    sources={target/f"brainwhisk-{role}":root.parent/f"brainwhisk-{role}" for role in roles}
    source_catalog=(root.parent.name=="skills" and root.name=="brainwhisk" and
                    all((p/"SKILL.md").is_file() for p in sources.values()))
    expected={target/f"brainwhisk-{role}":wrapper(root,role) for role in roles}
    if not remove and not source_catalog:
        raise ValueError("Full catalog checkout required; install the catalog with the Skills CLI instead")
    # Validate all destinations before any writes. Never replace unrelated or
    # user-modified files. Recognize old exact managed wrappers only.
    if main.exists() or main.is_symlink():
        if not main.is_symlink() or main.resolve()!=root:
            raise ValueError(f"Existing unmanaged BrainWhisk entry: {main}")
    for path, content in expected.items():
        if path.exists() or path.is_symlink():
            safe_link=(source_catalog and path.is_symlink() and path.resolve()==sources[path].resolve()
                       and path.absolute()!=sources[path].absolute())
            safe_legacy=(path.is_dir() and not path.is_symlink() and list(path.iterdir())==[path/"SKILL.md"]
                  and (path/"SKILL.md").is_file() and not (path/"SKILL.md").is_symlink()
                  and (path/"SKILL.md").read_text()==content)
            if not (safe_link or safe_legacy):
                raise ValueError(f"Existing unmanaged/modified skill: {path}")
    if not dry:
        if remove:
            for path in expected:
                if path.is_symlink():
                    path.unlink()
                elif path.exists():
                    (path/"SKILL.md").unlink()
                    path.rmdir()
            if main.is_symlink() and not any((target/f"brainwhisk-{r}").exists() or (target/f"brainwhisk-{r}").is_symlink() for r in ROLES):
                main.unlink()
        else:
            target.mkdir(parents=True,exist_ok=True)
            if not main.is_symlink():
                main.symlink_to(root,target_is_directory=True)
            for path in expected:
                if path.is_symlink():
                    continue
                if path.exists():
                    (path/"SKILL.md").unlink()
                    path.rmdir()
                path.symlink_to(sources[path].resolve(),target_is_directory=True)
    return [str(path) for path in expected] if remove else [str(main),*[str(p) for p in expected]]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope",choices=["user","project"],default="user")
    parser.add_argument("--project",type=Path,default=Path.cwd())
    parser.add_argument("--director",choices=ROLES,action="append",help="Install only specified entrypoints plus shared engine")
    parser.add_argument("--remove",action="store_true")
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    base=Path.home() if args.scope=="user" else args.project.resolve()
    try:
        target=base/".agents"/"skills"
        # Earlier checkout installs linked the repository root, before the catalog
        # moved the core into skills/brainwhisk. Only remove exact managed entries.
        root=ROOT
        legacy=ROOT.parents[1] if ROOT.parent.name=="skills" else None
        main=target/"brainwhisk"
        if legacy and (legacy/"README.md").is_file() and main.is_symlink() and main.resolve()==legacy:
            if not args.remove:
                raise ValueError("Legacy checkout install detected. Run this installer with --remove first; then use either installation method.")
            root=legacy
        paths=install(target,root=root,roles=args.director,remove=args.remove,dry=args.dry_run)
        print("\n".join(paths))
        print("Dry run; nothing changed." if args.dry_run else "Removed managed skills." if args.remove else "Installed BrainWhisk. Use the skill picker or explicit $brainwhisk[-director].")
    except (ValueError,OSError) as exc:
        print(f"brainwhisk install: {exc}",file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
