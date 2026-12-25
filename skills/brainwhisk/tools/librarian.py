#!/usr/bin/env python3
"""BrainWhisk's approval-gated public skill resolver. Python 3.10+ and Git."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
STACKS = ("undecided", "wordpress", "woocommerce", "payload", "react", "custom")
FEATURES = ("components", "blocks", "api", "bug", "security-scan", "motion", "variants", "live")
FRESH_SECONDS = 24 * 60 * 60
MAX_BYTES = 64 * 1024 * 1024
ID = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")


def demand(ok, msg):
    if not ok:
        raise ValueError(msg)


def validate(m):
    demand(m["schema_version"] == 1, "Unsupported manifest schema")
    skills = m["skills"]
    for key, s in skills.items():
        demand(ID.fullmatch(key) and REPO.fullmatch(s["repo"]), f"Invalid skill/repo: {key}")
        demand(all(x not in (".", "..") for x in s["repo"].split("/")), "Invalid repo")
        demand(s["kind"] in ("git-skill", "external"), f"Invalid provider: {key}")
        if s["kind"] == "git-skill":
            p = PurePosixPath(s["path"])
            demand(not p.is_absolute() and p.parts and ".." not in p.parts and not p.parts[0].startswith("-"), f"Unsafe path: {key}")
            demand(ID.fullmatch(s["name"]), f"Invalid skill name: {key}")
            demand(type(s.get("max_bytes",MAX_BYTES)) is int and 0<s.get("max_bytes",MAX_BYTES)<=192*1024*1024,"Invalid bounded archive size")
            for required in s.get("required_files", []):
                r = PurePosixPath(required)
                demand(r.parts and not r.is_absolute() and ".." not in r.parts, "Unsafe required resource")
        for dep in s["depends_on"]:
            demand(dep in skills, f"Unknown dependency: {dep}")
    resolve(skills, list(skills))  # checks cycles even off the selected route
    for director, stages in m["workflows"].items():
        seen = set()
        for stage in stages:
            demand(stage["id"] not in seen, f"Duplicate stage in {director}")
            seen.add(stage["id"])
            demand(all(i in skills for i in stage["skills"]+stage.get("deep_skills",[])), f"Unknown skill in {director}")
            demand(set(stage.get("stacks", [])) <= set(STACKS), "Invalid stack condition")
            demand(stage.get("feature", "") in ("", *FEATURES), "Invalid feature condition")
            demand(stage.get("depth", "quick") in ("quick", "deep"), "Invalid depth condition")
    for mode, directors in m["profiles"].items():
        demand(all(d in m["workflows"] for d in directors), f"Invalid profile: {mode}")


def resolve(skills, ids):
    result, visiting, done = [], set(), set()
    def visit(i):
        demand(i not in visiting, f"Dependency cycle at {i}")
        if i in done:
            return
        visiting.add(i)
        for dep in skills[i]["depends_on"]:
            visit(dep)
        visiting.remove(i)
        done.add(i)
        result.append(i)
    for i in ids:
        visit(i)
    return result


def make_plan(m, mode, stack, depth, features):
    stages, deferred, ids = [], [], []
    # Deep creative work includes deliberate motion exploration/review and a
    # focused interaction experiment, not mandatory animation effects. External
    # component-library services remain selected only when appropriate/authorized.
    features=set(features)
    if mode == "creative-brief":
        demand(features <= {"motion"}, "Creative brief supports only optional motion direction; use design for prototypes/Live or development for implementation")
    elif depth=="deep" and "picasso" in m["profiles"][mode]:features.update(("live","motion","variants"))
    for director in m["profiles"][mode]:
        for step in m["workflows"][director]:
            # A portable brief is an evidence-led concept, not a local design run.
            if mode == "creative-brief" and step["id"] not in ("references","ux","creative","motion-direction"):
                continue
            if step.get("depth") == "deep" and depth != "deep":
                continue
            if step.get("feature") and step["feature"] not in features:
                continue
            if director == "macgyver" and stack == "undecided" and step["id"] != "target":
                deferred.append(f"{director}.{step['id']}")
                continue
            if step.get("stacks") and stack not in step["stacks"]:
                continue
            entry = dict(step, director=director, id=f"{director}.{step['id']}")
            if mode == "creative-brief":
                entry.pop("design_evidence", None)
                entry["output"] = "One creative brief / portable prompt handoff"
            entry["after"] = [stages[-1]["id"]] if stages else []
            # Business context is the common input. Search and market research can
            # overlap; AI visibility consumes search evidence; content joins all.
            if director == "sherlock" and step["id"] in ("market", "search", "ai-visibility"):
                entry["after"] = ["sherlock.search" if step["id"] == "ai-visibility" else "sherlock.context"]
                entry["parallel_read"] = True
            if director == "sherlock" and step["id"] == "content":
                entry["after"] = [s["id"] for s in stages if s["director"] == "sherlock" and s["id"].split(".")[-1] in ("market", "search", "ai-visibility")]
            # Public visual discovery and an already-authorized local provider
            # readiness probe are independent. UX joins them before art direction.
            # Never overlap activation/configuration changes with read-only work.
            if director == "picasso" and step["id"] == "references":
                entry["parallel_read"] = True
            if director == "picasso" and step["id"] == "live-ready":
                refs = next(s for s in stages if s["id"] == "picasso.references")
                entry["after"] = list(refs["after"])
                entry["parallel_read"] = True
            if director == "picasso" and step["id"] == "ux":
                entry["after"] = [s["id"] for s in stages if s["id"] in ("picasso.references", "picasso.live-ready")]
            # Inspector audits read the same frozen build, and can run in parallel.
            # The final gate joins every selected audit, including optional security.
            if director == "inspector" and step["id"] not in ("baseline", "final"):
                entry["after"] = ["inspector.baseline"]
                entry["parallel_read"] = True
            if director == "inspector" and step["id"] == "final":
                entry["after"] = [s["id"] for s in stages if s["director"] == "inspector"]
            if step["id"] == "approval" and director == "picasso":
                entry["gate"] = "design"
            if step["id"] == "target" and director == "macgyver":
                entry["gate"] = "stack"
            entry["skills"] = resolve(m["skills"], step["skills"] + (step.get("deep_skills",[]) if depth=="deep" else []))
            stages.append(entry)
            ids.extend(entry["skills"])
        if director == "macgyver" and stack == "undecided":
            # Inspector cannot certify a build until stack and implementation are known.
            break
    return {"mode":mode, "stack":stack, "depth":depth, "stages":stages,
            "deferred":deferred, "skills":resolve(m["skills"], ids), "effective_features":sorted(features)}


def digest(bundle):
    """Fingerprint ordinary files; do not follow links or read special files."""
    bundle=Path(bundle)
    demand(bundle.is_dir() and not bundle.is_symlink(),"Bundle must be a real directory")
    h=hashlib.sha256()
    for path in sorted(bundle.rglob("*")):
        st=path.lstat()
        demand(not stat.S_ISLNK(st.st_mode),"Symlink in bundle")
        if stat.S_ISDIR(st.st_mode):
            continue
        demand(stat.S_ISREG(st.st_mode),"Nonregular file in bundle")
        rel=path.relative_to(bundle).as_posix().encode()
        h.update(len(rel).to_bytes(8,"big")+rel+st.st_size.to_bytes(8,"big"))
        fd=os.open(path,os.O_RDONLY | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_NONBLOCK",0))
        with os.fdopen(fd,"rb") as f:
            current=os.fstat(f.fileno())
            demand(stat.S_ISREG(current.st_mode) and (current.st_dev,current.st_ino,current.st_size)==(st.st_dev,st.st_ino,st.st_size),"Bundle file changed during review")
            count=0
            for chunk in iter(lambda:f.read(1024*1024),b""):
                count+=len(chunk)
                demand(count<=st.st_size,"Bundle file changed during review")
                h.update(chunk)
            demand(count==st.st_size,"Bundle file changed during review")
    return h.hexdigest()


def read_json(p, default=None):
    return json.loads(p.read_text()) if p.is_file() else default


def atomic_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextlib.contextmanager
def locked(state):
    # POSIX flock releases on process exit; never silently bypass concurrent writers.
    import fcntl
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    demand(not state.is_symlink() and state.is_dir(),"State directory must be a real directory")
    st=state.stat()
    demand(st.st_uid==os.geteuid() and not (st.st_mode & 0o022),"State directory must be owned by this user and not writable by others")
    fd=os.open(state/".lock",os.O_RDWR|os.O_CREAT|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_NONBLOCK",0),0o600)
    with os.fdopen(fd,"a") as f:
        lock_stat=os.fstat(f.fileno())
        demand(stat.S_ISREG(lock_stat.st_mode) and lock_stat.st_uid==os.geteuid() and not (lock_stat.st_mode & 0o022),"Unsafe state lock")
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def error_code(error):
    # Never print raw subprocess stderr: it can contain credentials or local paths.
    raw = getattr(error, "stderr", b"") or str(error)
    message = (raw.decode(errors="replace") if isinstance(raw, bytes) else str(raw)).lower()
    if any(x in message for x in ("could not resolve", "enotfound", "eai_again", "name resolution", "nodename nor servname")):
        return "DNS_FAILURE"
    if any(x in message for x in ("certificate", "ssl", "tls", "self signed")):
        return "TLS_FAILURE"
    if isinstance(error, subprocess.TimeoutExpired) or any(x in message for x in ("timed out", "etimedout", "timeout")):
        return "NETWORK_TIMEOUT"
    if any(x in message for x in ("failed to connect", "network", "connection refused", "econnrefused", "econnreset", "operation not permitted", "permission denied")):
        return "NETWORK_UNAVAILABLE"
    if any(x in message for x in ("authentication", "403", "401", "repository not found")):
        return "ACCESS_OR_REPO_ERROR"
    if isinstance(error, subprocess.CalledProcessError):
        return "COMMAND_FAILED"
    if isinstance(error, ValueError):
        return str(error)
    return type(error).__name__


class GitSource:
    """Never check out or execute upstream code during retrieval."""
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix="brainwhisk-fetch-")
        self.base = Path(self.temp.name)
        home = self.base / "home"
        home.mkdir()
        self.env = {"PATH":os.environ.get("PATH", "/usr/bin:/bin"), "HOME":str(home),
                    "GIT_CONFIG_NOSYSTEM":"1", "GIT_CONFIG_GLOBAL":os.devnull,
                    "GIT_TERMINAL_PROMPT":"0", "GIT_LFS_SKIP_SMUDGE":"1",
                    "LC_ALL":"C"}
        self.heads, self.repos = {}, {}
        self.host_error = None

    def close(self):
        self.temp.cleanup()

    def git(self, *args, cwd=None, timeout=90, output=None):
        p = subprocess.run(["git", "-c", "protocol.allow=never", "-c", "protocol.https.allow=always", "-c", "protocol.file.allow=never", "-c", "protocol.ext.allow=never",
                            "-c", "core.hooksPath=" + os.devnull, "-c", "http.followRedirects=false", *args],
                           cwd=cwd if cwd is not None else self.base, env=self.env, stdout=output or subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=timeout, check=True)
        return p.stdout

    def head(self, repo):
        demand(isinstance(repo,str) and REPO.fullmatch(repo) and all(c not in (".","..") for c in repo.split("/")),"Invalid upstream repository")
        if repo not in self.heads:
            if self.host_error is not None:
                raise self.host_error
            try:
                result = self.git("ls-remote", "--exit-code", f"https://github.com/{repo}.git", "HEAD", timeout=30)
                parts = result.decode().split()
                demand(parts and SHA.fullmatch(parts[0]), "Invalid upstream ref")
                self.heads[repo] = parts[0]
            except (OSError, ValueError, subprocess.SubprocessError) as e:
                self.heads[repo] = e
                if error_code(e) in ("DNS_FAILURE", "TLS_FAILURE", "NETWORK_UNAVAILABLE", "NETWORK_TIMEOUT"):
                    self.host_error = e
        if isinstance(self.heads[repo], Exception):
            raise self.heads[repo]
        return self.heads[repo]

    def snapshot(self, spec, sha, dest):
        repo = spec["repo"]
        demand(REPO.fullmatch(repo) and all(c not in (".","..") for c in repo.split("/")) and SHA.fullmatch(sha),"Invalid exact source revision")
        key = (repo, sha)
        if key not in self.repos:
            tmp = Path(tempfile.mkdtemp(dir=self.base,prefix="repo-"))
            self.git("init", "--bare", cwd=tmp)
            self.git("fetch", "--no-tags", "--depth=1", f"https://github.com/{repo}.git", sha, cwd=tmp)
            demand(self.git("rev-parse", "FETCH_HEAD", cwd=tmp).decode().strip() == sha, "Fetched unexpected revision")
            self.repos[key] = tmp
        src = self.repos[key]
        archive = self.base / "bundle.tar"
        with archive.open("wb") as f:
            self.git("archive", "--format=tar", sha, "--", spec["path"], cwd=src, output=f)
        limit=spec.get("max_bytes",MAX_BYTES)
        demand(archive.stat().st_size <= limit, "Skill archive too large")
        prefix = PurePosixPath(spec["path"])
        files, total = set(), 0
        with tarfile.open(archive, "r:") as tar:
            for member in tar:
                if member.isdir():
                    continue
                demand(member.isfile(), "Non-regular archive member")
                p = PurePosixPath(member.name)
                demand(not p.is_absolute() and ".." not in p.parts, "Unsafe archive path")
                rel = p.relative_to(prefix)
                demand(rel.parts and str(rel) not in files, "Duplicate/invalid member")
                files.add(str(rel))
                total += member.size
                demand(total <= limit and len(files) <= 5000, "Skill bundle too large")
                out = dest.joinpath(*rel.parts)
                out.parent.mkdir(parents=True, exist_ok=True)
                with tar.extractfile(member) as rf, out.open("xb") as wf:
                    shutil.copyfileobj(rf, wf)
        demand((dest / "SKILL.md").is_file(), "Missing SKILL.md")
        # Capture common root license files for operator review as part of the fingerprint.
        for license_name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"):
            try:
                license_data = self.git("show", f"{sha}:{license_name}", cwd=src)
            except subprocess.CalledProcessError:
                continue
            demand(len(license_data) <= MAX_BYTES, "License too large")
            (dest / f".upstream-{license_name}").write_bytes(license_data)


def valid_bundle(spec, bundle):
    fingerprint=digest(bundle)
    for required in spec.get("required_files", []):
        demand((bundle/required).is_file(), "Missing required skill resource: "+required)
    entry=bundle/"SKILL.md"
    demand(entry.is_file() and not entry.is_symlink() and entry.stat().st_size<=MAX_BYTES,"Invalid skill entrypoint")
    raw=entry.read_text(encoding="utf-8")
    demand(raw.startswith("---\n") and "\n---\n" in raw, "Invalid SKILL.md front matter")
    header = raw.split("\n---\n", 1)[0]
    name = re.search(r"^name:\s*['\"]?([a-z0-9-]+)['\"]?\s*$", header, re.M)
    demand(name and name.group(1) == spec["name"], "Skill identity changed")
    return fingerprint


def bundle_path(state, key, sha):
    demand(ID.fullmatch(key) and SHA.fullmatch(sha), "Invalid cache identifier")
    path=state/"cache"/key/sha
    demand(not any(p.is_symlink() for p in (state,state/"cache",state/"cache"/key,path)),"Symlink in managed skill cache")
    return path


def approved(state, key, spec, lock):
    rec = lock.get("active", {}).get(key)
    if not rec:
        return None
    if rec["repo"] != spec["repo"] or rec["path"] != spec["path"]:
        return None
    try:
        path = bundle_path(state, key, rec["commit"])
        demand(valid_bundle(spec, path) == rec["sha256"], "Approved cache integrity mismatch")
    except (OSError, ValueError):
        return None
    return dict(rec, entrypoint=str(path / "SKILL.md"))


def head_with_freshness(source, repo, heads, fresh, refresh):
    prior = heads.get(repo, {})
    age = time.time() - prior.get("checked_at", 0)
    recent = isinstance(prior.get("commit"), str) and SHA.fullmatch(prior["commit"]) and 0 <= age < FRESH_SECONDS
    if fresh and recent and not refresh:
        return prior["commit"], {"head_check":"recent", "checked_at":prior["checked_at"]}
    try:
        sha = source.head(repo)
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        if fresh and recent:
            return prior["commit"], {"head_check":"recent", "checked_at":prior["checked_at"], "network_error":error_code(e)}
        raise
    demand(SHA.fullmatch(sha), "Invalid upstream ref")
    checked = time.time()
    heads[repo] = {"commit":sha,"checked_at":checked}
    return sha, {"head_check":"online", "checked_at":checked}


def prepare(m, plan, state, source, offline=False, *, fresh=False, refresh=False):
    lock = read_json(state / "skills.lock.json", {"active":{}, "reviewed":{}})
    results = {}
    heads = read_json(state/"heads.json",{}) if fresh else {}
    for key in plan["skills"]:
        spec = m["skills"][key]
        if spec["kind"] == "external":
            results[key] = {"status":"external-setup", "repo":spec["repo"], "setup":spec["setup"], "url":spec["url"], "name":spec.get("name")}
            if not offline:
                try:
                    sha, proof = head_with_freshness(source,spec["repo"],heads,fresh,refresh)
                    results[key].update(proof,upstream_commit=sha)
                except (ValueError, OSError, subprocess.SubprocessError) as e:
                    results[key]["check_error"] = error_code(e)
            continue
        old = approved(state, key, spec, lock)
        result = {"status":"approved-offline" if old else "unavailable-offline"}
        if old:
            result["approved"] = old
        if not offline:
            try:
                sha, proof = head_with_freshness(source,spec["repo"],heads,fresh,refresh)
                result.update(proof,upstream_commit=sha)
                path = bundle_path(state, key, sha)
                if old and old["commit"] == sha:
                    result["status"] = "approved-recent" if proof["head_check"] == "recent" else "approved-current"
                else:
                    if not path.exists():
                        path.parent.mkdir(parents=True, exist_ok=True)
                        with tempfile.TemporaryDirectory(dir=path.parent, prefix=".stage-") as temp:
                            dest = Path(temp) / "bundle"
                            dest.mkdir()
                            source.snapshot(spec, sha, dest)
                            fingerprint = valid_bundle(spec, dest)
                            os.replace(dest, path)
                            atomic_json(state / "staged" / key / (sha + ".json"),
                                        {"repo":spec["repo"],"path":spec["path"],"sha256":fingerprint})
                    fingerprint = valid_bundle(spec, path)
                    staged = read_json(state / "staged" / key / (sha + ".json"), {})
                    demand(staged == {"repo":spec["repo"],"path":spec["path"],"sha256":fingerprint},
                           "Staged cache integrity/provenance mismatch; inspect and remove the corrupted cache manually")
                    if old and old["sha256"] == fingerprint:
                        # No bundle or captured license bytes changed; reuse its existing review.
                        rec = {"repo":spec["repo"],"path":spec["path"],"commit":sha,"sha256":fingerprint}
                        lock["active"][key] = rec
                        lock["reviewed"].setdefault(key,{})[sha] = rec
                        atomic_json(state / "skills.lock.json", lock)
                        result.update(status="approved-identical-update",approved=dict(rec,entrypoint=str(path/"SKILL.md")))
                    else:
                        result.update(status="update-pending-review" if old else "pending-review",
                                      candidate={"commit":sha,"sha256":fingerprint,"path":str(path)})
            except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError) as e:
                result.update(status="approved-stale" if old else "unavailable", error=error_code(e))
        results[key] = result
    if fresh and not offline:
        atomic_json(state/"heads.json",heads)
    run_path = state / "runs" / (uuid.uuid4().hex + ".json")
    report = {"plan":plan,"dependencies":results,"run_lock":str(run_path),"offline":offline}
    atomic_json(run_path, report)
    atomic_json(state / "last-prepare.json", report)
    return report


def validate_selection(m, state, lock, key, sha, expected_digest=None, rollback=False):
    demand(key in m["skills"], "Unknown skill")
    spec = m["skills"][key]
    demand(spec["kind"] == "git-skill", "External providers must use their own reviewed installer")
    actual = valid_bundle(spec, bundle_path(state, key, sha))
    record = {"repo":spec["repo"], "path":spec["path"], "commit":sha, "sha256":actual}
    history = lock["reviewed"].setdefault(key, {})
    if rollback:
        demand(history.get(sha) == record, "Revision was never approved or has changed")
    else:
        demand(expected_digest == actual, "Reviewed hash is missing or changed")
        staged = read_json(state/"staged"/key/(sha+".json"),{})
        demand(staged == {"repo":spec["repo"],"path":spec["path"],"sha256":actual}, "Staged cache provenance mismatch")
        report = read_json(state / "last-prepare.json", {})
        candidate = report.get("dependencies", {}).get(key, {}).get("candidate", {})
        demand(candidate.get("commit") == sha and candidate.get("sha256") == actual, "Prepare and review this exact candidate first")
        history[sha] = record
    lock["active"][key] = record
    return record


def select_revision(m, state, key, sha, expected_digest=None, rollback=False):
    lock_path = state / "skills.lock.json"
    lock = read_json(lock_path, {"active":{}, "reviewed":{}})
    record = validate_selection(m,state,lock,key,sha,expected_digest,rollback)
    atomic_json(lock_path, lock)
    return record


def approve_batch(m,state,entries):
    """Approve an explicitly listed set of reviewed candidates atomically."""
    demand(isinstance(entries,list) and 0<len(entries)<=len(m["skills"]), "Expected a nonempty JSON array of reviewed entries")
    lock_path=state/"skills.lock.json"
    lock=read_json(lock_path,{"active":{},"reviewed":{}})
    records={}
    for entry in entries:
        demand(isinstance(entry,dict) and set(entry)=={"id","commit","sha256"} and all(isinstance(v,str) for v in entry.values()), "Each entry requires id, commit, sha256")
        key=entry["id"]
        demand(key not in records,"Duplicate reviewed entry")
        records[key]=validate_selection(m,state,lock,key,entry["commit"],entry["sha256"])
    atomic_json(lock_path,lock)
    return records


def shared_state():
    # Keep the existing location to retain all previously reviewed bundles.
    return Path.home()/".cache"/"brainwhisk"/"public-dependencies-v1"


def legacy_project_state(project):
    return Path.home()/".cache"/"brainwhisk"/hashlib.sha256(str(Path(project).resolve()).encode()).hexdigest()[:24]


def workspace_root(project):
    return Path(project).resolve()/".brainwhisk-runtime"


def project_state(project):
    return workspace_root(project)/"state"


def local_dependency_state(project):
    return workspace_root(project)/"dependencies"


def private_dir(path, *, create=False):
    """Reject symlinks, tracked-looking/public directories and unsafe permissions."""
    path=Path(path)
    if create:
        path.mkdir(mode=0o700,exist_ok=True)
    demand(path.is_dir() and not path.is_symlink(),"Expected a real private state directory: "+str(path))
    st=path.stat()
    demand(st.st_uid==os.geteuid() and not (st.st_mode & 0o077),
           "Unsafe workspace state directory (must be owned by user, mode 0700): "+str(path))
    return path


def ensure_workspace(project):
    project=Path(project).resolve()
    demand(project.is_dir(),"Project directory does not exist")
    root=private_dir(workspace_root(project),create=True)
    ignore=root/".gitignore"
    if not ignore.exists() and not ignore.is_symlink():
        with ignore.open("x") as f:f.write("*\n")
    demand(not ignore.is_symlink() and ignore.is_file() and ignore.read_text()=="*\n",
           "Unexpected .brainwhisk-runtime/.gitignore; inspect workspace state before use")
    return root


def open_project_state(project, *, legacy=False):
    if legacy:return legacy_project_state(project)
    ensure_workspace(project)
    return private_dir(project_state(project),create=True)


def dependency_state(project, scope="auto", *, create=False):
    demand(scope in ("auto","global","project","legacy"),"Invalid dependency scope")
    local=local_dependency_state(project)
    if scope=="auto":
        # Explicit project setup is sticky. Do not select an arbitrary directory from a repo.
        scope="project" if local.exists() or local.is_symlink() else "global"
    if scope=="global":return shared_state(),scope
    if scope=="legacy":return legacy_project_state(project),scope
    if create:ensure_workspace(project)
    else:private_dir(workspace_root(project))
    return private_dir(local,create=create),scope


def readable_store(state):
    if not state.exists():
        demand(not state.is_symlink(),"Symlink in dependency store")
        return False
    demand(state.is_dir() and not state.is_symlink(),"Invalid dependency store")
    st=state.stat()
    demand(st.st_uid==os.geteuid() and not(st.st_mode&0o022),"Unsafe dependency store ownership or permissions")
    for marker in ("skills.lock.json","heads.json","native-user.json","providers.lock.json","provider-versions.json"):
        demand(not (state/marker).is_symlink(),"Symlink in dependency metadata")
    return True


def cached_prepare(m,plan,state,offline=False):
    """Read-only runtime resolution. No network, locks, staging, or global writes."""
    exists=readable_store(state)
    lock=read_json(state/"skills.lock.json",{"active":{},"reviewed":{}}) if exists else {"active":{},"reviewed":{}}
    heads=read_json(state/"heads.json",{}) if exists else {}
    versions=read_json(state/"provider-versions.json",{}) if exists else {}
    results={}
    for key in plan["skills"]:
        spec=m["skills"][key]
        current=heads.get(spec["repo"],{})
        checked=current.get("checked_at",0)
        sha=current.get("commit","")
        recent=isinstance(checked,(float,int)) and 0<=time.time()-checked<FRESH_SECONDS and isinstance(sha,str) and SHA.fullmatch(sha)
        proof={"upstream_commit":sha,"checked_at":checked,"head_check":"recent"} if recent and not offline else {}
        if spec["kind"]=="external":
            rec={"status":"external-setup","repo":spec["repo"],"setup":spec["setup"],
                 "url":spec["url"],"name":spec.get("name"),**proof}
            if not proof:rec["check_error"]="UPSTREAM_CHECK_REQUIRED"
            package={"impeccable":"impeccable","codex-security":"@openai/codex-security"}.get(key)
            latest=versions.get(package,{}).get("version")
            if isinstance(latest,str) and latest:rec["required_native_version"]=latest
        else:
            old=approved(state,key,spec,lock) if exists else None
            rec={"status":"unavailable-offline" if offline else "setup-required",**proof}
            if old:
                rec["approved"]=old
                rec["status"]="approved-offline" if offline else "approved-stale"
                if proof and old["commit"]==sha:rec["status"]="approved-recent"
            if proof and (not old or old["commit"]!=sha):
                try:
                    path=bundle_path(state,key,sha)
                    if path.exists():
                        fingerprint=valid_bundle(spec,path)
                        staged=read_json(state/"staged"/key/(sha+".json"),{})
                        demand(staged=={"repo":spec["repo"],"path":spec["path"],"sha256":fingerprint},"Staged cache integrity/provenance mismatch")
                        rec.update(status="update-pending-review" if old else "pending-review",
                                   candidate={"commit":sha,"sha256":fingerprint,"path":str(path)})
                except (OSError,ValueError) as e:
                    rec["error"]=error_code(e)
            if not proof and not offline:rec["check_error"]="UPSTREAM_CHECK_REQUIRED"
        results[key]=rec
    return {"plan":plan,"dependencies":results,"offline":offline,"store":str(state),"read_only":True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="Target project; private execution state is isolated per resolved path")
    parser.add_argument("--project-only", action="store_true", help="Use legacy isolated home cache")
    parser.add_argument("--scope",choices=("auto","global","project","legacy"),default="auto",help="Dependency store (host-side maintenance)")
    sub = parser.add_subparsers(dest="command", required=True)
    m = read_json(ROOT / "skills.json")
    validate(m)
    for command in ("plan", "check", "prepare"):
        p = sub.add_parser(command)
        p.add_argument("--mode", choices=m["profiles"], default="full")
        p.add_argument("--stack", choices=STACKS, default="undecided")
        p.add_argument("--depth", choices=("quick","deep"), default="deep")
        p.add_argument("--feature", choices=FEATURES, action="append", default=[])
        if command == "prepare":
            p.add_argument("--offline", action="store_true")
            p.add_argument("--refresh", action="store_true", help="Check upstream now even within the 24-hour freshness window")
    for command in ("approve","rollback"):
        p = sub.add_parser(command)
        p.add_argument("id", choices=m["skills"])
        p.add_argument("commit")
        if command == "approve":
            p.add_argument("--sha256", required=True, help="Hash of the exact manually reviewed bundle")
            p.add_argument("--reviewed", required=True, action="store_true", help="Assert license, contents, scripts and compatibility were actually reviewed")
    p = sub.add_parser("approve-batch")
    p.add_argument("--file",type=Path,required=True,help="Explicitly authorized JSON array of id, commit, sha256")
    p.add_argument("--reviewed",action="store_true",required=True)
    sub.add_parser("status")
    args = parser.parse_args()
    try:
        if args.command == "plan":
            output = make_plan(m,args.mode,args.stack,args.depth,args.feature)
        elif args.command == "check":
            import bootstrap
            output=bootstrap.installed_report(m,make_plan(m,args.mode,args.stack,args.depth,args.feature),args.project,args.scope)
        elif args.command == "status":
            state,scope=dependency_state(args.project,"legacy" if args.project_only else args.scope)
            readable_store(state)
            output = {"state":str(state),"scope":scope,"lock":read_json(state/"skills.lock.json",{}),
                      "last_prepare":read_json(state/"last-prepare.json",{})}
        else:
            state,scope=dependency_state(args.project,"legacy" if args.project_only else args.scope,create=True)
            with locked(state):
                if args.command == "prepare":
                    import bootstrap
                    output=bootstrap.host_prepare(m,make_plan(m,args.mode,args.stack,args.depth,args.feature),
                                                 state,args.project,offline=args.offline,fresh=scope!="legacy",refresh=args.refresh)
                    output["scope"]=scope
                elif args.command == "approve-batch":
                    output = approve_batch(m,state,read_json(args.file))
                else:
                    output = select_revision(m,state,args.id,args.commit,getattr(args,"sha256",None),args.command=="rollback")
        print(json.dumps(output,indent=2))
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        print(f"brainwhisk: {e}",file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
