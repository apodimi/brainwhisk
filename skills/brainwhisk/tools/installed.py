"""Read-only validation of standard Skills CLI installations (no downloads or cache)."""
import hashlib
import os
from pathlib import Path
import shlex

import librarian as lib

READY = {"installed-verified", "external-verified"}
# Pinned operator-reported installer version; native installation is explicit.
IMPECCABLE_INSTALL_VERSION = "4.13.16"


def impeccable_command(scope="global"):
    lib.demand(scope in ("global","project"),"Invalid native installer scope")
    return f"npx impeccable@{IMPECCABLE_INSTALL_VERSION} install --providers=codex --scope={scope} --no-hooks"



def scope_for(scope):
    # A project's repository may contain arbitrary skills and lockfiles. Do not
    # silently grant them the trust of a user-installed global distribution.
    lib.demand(scope in ("auto", "global", "project"), "Use cache compatibility for legacy scope")
    return "global" if scope == "auto" else scope


def lock_path(project, scope):
    if scope == "project":
        return Path(project).resolve() / "skills-lock.json"
    xdg = os.environ.get("XDG_STATE_HOME")
    return Path(xdg) / "skills/.skill-lock.json" if xdg else Path.home() / ".agents/.skill-lock.json"


def lock_records(path, scope):
    if not path.exists():
        return {}, "missing-lock"
    try:
        lib.demand(path.is_file() and not path.is_symlink() and path.stat().st_size <= 16*1024*1024,
                   "Invalid Skills CLI lockfile")
        data = lib.read_json(path)
        lib.demand(isinstance(data, dict) and isinstance(data.get("skills"), dict), "Invalid Skills CLI lockfile")
        # Project v1 is migrated by Skills CLI, not by BrainWhisk.
        lib.demand(data.get("version") in ((2,) if scope == "project" else (1, 2, 3)),
                   "Unsupported Skills CLI lockfile version; use Skills CLI to update")
        return data["skills"], None
    except (OSError, ValueError, TypeError):
        return {}, "invalid-lock"


def skill_roots(project, scope):
    base = Path(project).resolve() if scope == "project" else Path.home().resolve()
    return (base / ".agents/skills", base / ".codex/skills")


def inside_skill_scope(path, project, scope):
    base = Path(project).resolve() if scope == "project" else Path.home().resolve()
    return any(root.resolve().is_relative_to(base) and path.is_relative_to(root.resolve()) and path != root.resolve()
               for root in skill_roots(project, scope))


def project_lock_hash(root, record):
    """Skills CLI's documented project lock v2 framing; ordinary files only.

    We already reject symlinks/special files with valid_bundle; no hidden
    exclusions are made from BrainWhisk's stronger per-run whole-tree digest.
    """
    h = hashlib.sha256()
    files = [root / "SKILL.md"] if record.get("computedHashScope") == "skill-file" else [
        p for p in root.rglob("*") if p.is_file() and p.name != "metadata.json"
        and not any(part in (".git", "__pycache__", "__pypackages__") for part in p.relative_to(root).parts[:-1])]
    for p in sorted(files, key=lambda x: x.relative_to(root).as_posix().encode()):
        data = p.read_bytes()
        if b"\x00" not in data:
            data = data.replace(b"\r\n", b"\n")
        h.update(p.relative_to(root).as_posix().encode() + b"\x00" + str(len(data)).encode() + b"\x00" + data)
    return h.hexdigest()


def validate_skill(spec, records, project, scope):
    name = spec["name"]
    record = records.get(name)
    if not isinstance(record, dict):
        return {"status":"not-installed-or-untracked"}
    # Do not accept lookalikes, renamed packages, raw downloads or local paths.
    repo = record.get("source")
    path = record.get("skillPath")
    if (record.get("sourceType") != "github" or not isinstance(repo, str) or repo.lower() != spec["repo"].lower()
        or path not in (spec["path"], spec["path"] + "/SKILL.md") or record.get("skillName", name) != name):
        return {"status":"source-mismatch"}
    try:
        candidates = []
        for base in skill_roots(project, scope):
            directory = base / name
            if not directory.exists() and not directory.is_symlink():
                continue
            root = directory.resolve(strict=True)
            lib.demand(inside_skill_scope(root, project, scope) and root.name == name,
                       "Skill link escapes its installed scope or aliases another skill")
            if root not in candidates:
                candidates.append(root)
        if not candidates:
            return {"status":"missing-files"}
        fingerprints = [lib.valid_bundle(spec, root) for root in candidates]
        lib.demand(len(set(fingerprints)) == 1, "Conflicting installed copies; choose one consistent installation")
        if scope == "project":
            expected = record.get("computedHash")
            lib.demand(isinstance(expected,str) and len(expected)==64 and project_lock_hash(candidates[0],record)==expected,
                       "Installed project skill differs from its Skills CLI lock")
        root = candidates[0]
        # The global lock's folder hash is an upstream Git tree ID, not a local
        # content checksum. Do not represent it as a verified upstream match.
        a = {"repo":spec["repo"],"path":spec["path"],"entrypoint":str(root/"SKILL.md"),
             "distribution_path":str(root),"sha256":fingerprints[0],"scope":scope,
             "skill_name":name,"source":"skills-cli", "trust":"operator-installed"}
        for field in ("commit","skillFolderHash","ref","updatedAt"):
            if isinstance(record.get(field),str) and record[field]:
                a[field]=record[field]
        return {"status":"installed-verified","approved":a}
    except (OSError, ValueError, RuntimeError) as e:
        return {"status":"invalid-installation", "reason":str(e)}


def inspect(manifest, plan, project, scope="auto"):
    scope = scope_for(scope)
    path = lock_path(project, scope)
    records, error = lock_records(path, scope)
    results, missing = {}, {}
    for key in plan["skills"]:
        spec = manifest["skills"][key]
        if spec["kind"] == "external":
            results[key] = {"status":"external-setup", "repo":spec["repo"],"name":spec.get("name"),
                            "url":spec["url"],"setup":spec["setup"],"dependency_source":"installed"}
            if key == "impeccable":
                candidates=[]
                for native_scope in ("project","global"):
                    for base in skill_roots(project,native_scope):
                        entry=base/"impeccable/SKILL.md"
                        if entry.is_file():candidates.append(str(entry))
                results[key]["installed_candidates"]=candidates
                results[key]["setup"]="Verify existing native distribution and actual runtime first. If absent, ask the operator to run the official installer in the normal terminal (no hooks); reload and verify Live."
                if not candidates:
                    results[key]["install_command"]=impeccable_command(scope)
                    results[key]["project_install_command"]=impeccable_command("project")
            continue
        rec = validate_skill(spec, records, project, scope) if not error else {"status":error}
        results[key] = {"repo":spec["repo"],"name":spec["name"],**rec}
        if rec["status"] != "installed-verified":
            missing.setdefault(spec["repo"], []).append(spec["name"])
    commands = [shlex.join(["npx","skills","add",repo,"--"+scope,"--agent","codex","--full-depth","--audit","--skill",*names])
                for repo,names in missing.items()]
    return {"plan":plan,"dependencies":results,"scope":scope,"dependency_source":"installed",
            "read_only":True,"offline":False,"lockfile":str(path),"upstream_freshness":"not-checked; use Skills CLI check/update",
            "install_commands":commands}
