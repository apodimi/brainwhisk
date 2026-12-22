"""Private project-native evidence and shared public provider preparation."""
from pathlib import Path
import librarian as lib
import providers
import installed

ROOT = Path(__file__).resolve().parents[1]


def reusable(rec, saved):
    if not saved or rec.get("check_error") or not rec.get("upstream_commit"):
        return False
    if saved.get("repo") != rec["repo"] or saved.get("upstream_commit") != rec["upstream_commit"]:
        return False
    try:
        root=Path(saved["distribution_path"])
        entry=Path(saved["entrypoint"])
        return (saved.get("reviewed") is True and root in entry.parents and
                lib.valid_bundle({"name":rec.get("name") or saved.get("skill_name")},entry.parent) and
                lib.digest(root)==saved["sha256"])
    except (OSError,ValueError,KeyError):
        return False


def native_records(project, state=None):
    if state is None:
        root=lib.workspace_root(project)
        if not root.exists() and not root.is_symlink():return {}
        lib.private_dir(root)
        state=lib.project_state(project)
        if not state.exists() and not state.is_symlink():return {}
        lib.private_dir(state)
    path=state/"native-providers.json"
    lib.demand(not path.is_symlink(),"Symlink in native evidence")
    return lib.read_json(path,{})


def reuse_native(report, project, *, allow_shared=True, state=None, store=None):
    records=native_records(project,state)
    global_records=lib.read_json(lib.shared_state()/"native-user.json",{}) if allow_shared and lib.readable_store(lib.shared_state()) else {}
    versions=lib.read_json(store/"provider-versions.json",{}) if store and lib.readable_store(store) else {}
    for key,rec in report["dependencies"].items():
        if rec["status"]!="external-setup":
            continue
        for saved in (records.get(key),global_records.get(key)):
            if reusable(rec,saved):
                package={"impeccable":"impeccable","codex-security":"@openai/codex-security"}.get(key)
                latest=rec.get("required_native_version") or versions.get(package,{}).get("version")
                if latest and str(saved.get("version","")).lstrip("v")!=latest:
                    rec["native_update_required"]=latest
                    continue
                rec.update(status="external-verified",approved=saved,reused_native=True)
                break


def remember_native(project,key,record,*,allow_shared=False,state=None):
    # Native verification may contain private project paths or operational evidence.
    # Never share project-specific evidence. Re-probe global runtime for each project.
    path=(state or lib.open_project_state(project))/"native-providers.json"
    lib.demand(not path.is_symlink(),"Symlink in native evidence")
    if record.get("scope")=="user" and allow_shared:
        root=Path(record["distribution_path"])
        bases=[Path.home()/".agents/skills",Path.home()/".codex/skills"]
        lib.demand(any(root.is_relative_to(base.resolve()) and root!=base.resolve() for base in bases),
                   "User-wide reuse requires a verified distribution inside a standard user skill directory")
        # No client evidence, project paths, or arbitrary operator text in shared state.
        fields=("repo","upstream_commit","version","distribution_path","entrypoint","sha256","reviewed","scope","skill_name")
        shared_record={k:record[k] for k in fields if k in record}
        shared_record.update(authorization="Explicitly authorized user-wide native reuse",
                             verification="Previously observed reviewed native distribution; re-check actual runtime in the active host.")
        shared=lib.shared_state()/"native-user.json"
        global_records=lib.read_json(shared,{})
        global_records[key]=shared_record
        lib.atomic_json(shared,global_records)
    records=lib.read_json(path,{})
    records[key]=record
    lib.atomic_json(path,records)


def stage_native(report,state,project,*,refresh=False):
    """Stage an exact missing Impeccable package, never run it during resolution."""
    reuse_native(report,project,allow_shared=state==lib.shared_state(),store=state)
    rec=report["dependencies"].get("impeccable")
    if rec and (rec["status"]=="external-setup" or refresh):
        spec=lib.read_json(ROOT/"providers.json")["providers"]["impeccable"]
        npm=providers.Npm()
        try:
            report["native_setup"]={"impeccable":providers.prepare(state,"impeccable",spec,npm,fresh=True,refresh=refresh)}
        finally:
            npm.close()
        latest=report["native_setup"]["impeccable"].get("available_version")
        if rec.get("approved") and latest and str(rec["approved"]["version"]).lstrip("v")!=latest:
            rec.pop("approved");rec.pop("reused_native",None)
            rec.update(status="external-setup",native_update_required=latest)
        # Paths are hints only, not proofs; do not load or execute automatically.
        candidates=[Path(project)/".agents/skills/impeccable/SKILL.md",
                    Path(project)/".codex/skills/impeccable/SKILL.md",
                    Path.home()/".agents/skills/impeccable/SKILL.md",
                    Path.home()/".codex/skills/impeccable/SKILL.md"]
        report["native_setup"]["impeccable"]["installed_candidates"]=[str(p) for p in candidates if p.is_file()]
    if report["dependencies"].get("codex-security",{}).get("status")=="external-setup":
        spec=lib.read_json(ROOT/"providers.json")["providers"]["codex-security"]
        npm=providers.Npm()
        try:report.setdefault("native_setup",{})["codex-security"]=providers.prepare(state,"codex-security",spec,npm,fresh=True,refresh=refresh)
        finally:npm.close()
    failures={key:err for key,rec in report["dependencies"].items()
              if (err:=rec.get("error") or rec.get("check_error"))}
    native=report.get("native_setup",{}).get("impeccable",{})
    if native.get("error"):
        failures["impeccable-package"]=native["error"]
    if failures:
        report["recovery"]={"failures":failures,
          "action":"Use host-approved network access to github.com and, for missing npm providers, registry.npmjs.org. Retry prepare on the existing run after access is available. If necessary prewarm from the same user account in a network-enabled terminal. Never bypass TLS or sandbox controls.",
          "probe":"git ls-remote https://github.com/anthropics/skills.git HEAD"}
    return report

def host_prepare(manifest,plan,state,project,*,offline=False,fresh=True,refresh=False):
    """One host-side prerequisite preparation path, called under the store lock."""
    source=lib.GitSource()
    try:
        report=lib.prepare(manifest,plan,state,source,offline,fresh=fresh,refresh=refresh)
    finally:
        source.close()
    if not offline:
        stage_native(report,state,project,refresh=refresh)
    report["store"]=str(state)
    return report


def prerequisite_command(project, plan, scope):
    """A copyable, narrowly scoped host command for the *actual* selected route."""
    import shlex
    if not all(key in plan for key in ("mode","stack","depth")):return None
    argv=["python3",str(ROOT/"tools/librarian.py"),"--project",str(Path(project).resolve()),
          "--scope",scope,"prepare","--mode",plan["mode"],"--stack",plan["stack"],"--depth",plan["depth"]]
    # The plan retains selected conditional stages; never broaden a download to all skills.
    features={s["feature"] for s in plan.get("stages",[]) if s.get("feature")}
    for feature in lib.FEATURES:
        if feature in features:argv.extend(["--feature",feature])
    return shlex.join(argv)


def cached_runtime_preflight(manifest,plan,project,project_state,scope,offline=False):
    """Pin only installed approved dependencies; persist all reports in the project."""
    import uuid
    store,scope=lib.dependency_state(project,scope)
    report=lib.cached_prepare(manifest,plan,store,offline)
    report["scope"]=scope
    reuse_native(report,project,allow_shared=scope=="global",state=project_state,store=store)
    blocked={k:v["status"] for k,v in report["dependencies"].items()
             if v["status"] not in ("approved-current","approved-recent","approved-identical-update","external-verified")}
    if blocked:
        report["recovery"]={"dependencies":blocked,
            "prerequisite_command":prerequisite_command(project,plan,scope),
            "action":"No separate BrainWhisk CLI installation is required. If bytes are missing or freshness expired, use the displayed Librarian prerequisite command in the normal network-enabled terminal; if already staged, inspect the candidates and consolidate exact approval instead of downloading again. Verify native providers separately. Retry prepare on this existing run; never write the global store from the project agent."}
    path=project_state/"preflights"/(uuid.uuid4().hex+".json")
    report["run_lock"]=str(path)
    lib.atomic_json(path,report)
    return report


def installed_native(report, project, state=None):
    """Reuse actual reviewed native runtime evidence, independent of Git staging."""
    records=native_records(project,state)
    # Optional migration from the old explicitly authorized user-wide native record.
    # Do not require the legacy store to exist or be accessible.
    try:
        global_records=lib.read_json(lib.shared_state()/"native-user.json",{}) if lib.readable_store(lib.shared_state()) else {}
    except (OSError,ValueError):
        global_records={}
    for key,rec in report["dependencies"].items():
        if rec["status"]!="external-setup":continue
        for saved in (records.get(key),global_records.get(key)):
            if not isinstance(saved,dict) or saved.get("reviewed") is not True or saved.get("repo")!=rec["repo"]:continue
            try:
                root=Path(saved["distribution_path"]).resolve(strict=True)
                entry=Path(saved["entrypoint"]).resolve(strict=True)
                lib.demand(root in entry.parents and entry.name=="SKILL.md", "Invalid native distribution")
                lib.demand(any(installed.inside_skill_scope(root,project,s) for s in ("global","project")), "Native distribution outside installed scope")
                lib.demand(all(isinstance(saved.get(k),str) and saved[k].strip() for k in ("version","authorization","verification")), "Missing native evidence")
                lib.valid_bundle({"name":rec.get("name") or saved.get("skill_name")},entry.parent)
                lib.demand(lib.digest(root)==saved["sha256"],"Native distribution changed")
                rec.update(status="external-verified",approved=saved,reused_native=True)
                break
            except (OSError,ValueError,KeyError,RuntimeError):continue


def installed_report(manifest,plan,project,scope="auto",state=None):
    report=installed.inspect(manifest,plan,project,scope)
    installed_native(report,project,state)
    blocked={k:v["status"] for k,v in report["dependencies"].items() if v["status"] not in installed.READY}
    if blocked:
        report["recovery"]={"dependencies":blocked,"install_commands":report["install_commands"],
            "native_install_commands":{k:v["install_command"] for k,v in report["dependencies"].items() if k in blocked and v.get("install_command")},
            "action":"Use the exact standard Skills CLI commands only for missing or invalid installations in the operator terminal. Reload the agent if needed. Verify native providers separately from the actual installed runtime. Retry prepare on the existing run. No BrainWhisk download/cache/approval step is required."}
    return report


def runtime_preflight(manifest,plan,project,project_state,scope,offline=False,*,source="installed"):
    if source=="cache":
        report=cached_runtime_preflight(manifest,plan,project,project_state,scope,offline)
        report["dependency_source"]="cache"
        lib.atomic_json(Path(report["run_lock"]),report)
        return report
    lib.demand(source=="installed","Unknown dependency source")
    import uuid
    report=installed_report(manifest,plan,project,scope,project_state)
    # No upstream check or network call is performed by this validator. Local
    # validation is not a fallback or a claim that research can work offline.
    report.update(offline=offline,network="not-used")
    path=project_state/"preflights"/(uuid.uuid4().hex+".json")
    report["run_lock"]=str(path)
    lib.atomic_json(path,report)
    return report
