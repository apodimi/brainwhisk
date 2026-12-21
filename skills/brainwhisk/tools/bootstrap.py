"""Private project-native evidence and shared public provider preparation."""
from pathlib import Path
import librarian as lib
import providers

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
                lib.valid_bundle({"name":rec["name"]},entry.parent) and
                lib.digest(root)==saved["sha256"])
    except (OSError,ValueError,KeyError):
        return False


def native_records(project):
    return lib.read_json(lib.project_state(project)/"native-providers.json",{})


def reuse_native(report, project, *, allow_shared=True):
    records=native_records(project)
    global_records=lib.read_json(lib.shared_state()/"native-user.json",{}) if allow_shared else {}
    for key,rec in report["dependencies"].items():
        if rec["status"]!="external-setup":
            continue
        for saved in (records.get(key),global_records.get(key)):
            if reusable(rec,saved):
                rec.update(status="external-verified",approved=saved,reused_native=True)
                break


def remember_native(project,key,record):
    # Native verification may contain private project paths or operational evidence.
    # Never share project-specific evidence. Re-probe global runtime for each project.
    path=lib.project_state(project)/"native-providers.json"
    if record.get("scope")=="user":
        root=Path(record["distribution_path"])
        bases=[Path.home()/".agents/skills",Path.home()/".codex/skills"]
        lib.demand(any(root.is_relative_to(base.resolve()) and root!=base.resolve() for base in bases),
                   "User-wide reuse requires a verified distribution inside a standard user skill directory")
        # No client evidence, project paths, or arbitrary operator text in shared state.
        fields=("repo","upstream_commit","version","distribution_path","entrypoint","sha256","reviewed","scope")
        shared_record={k:record[k] for k in fields}
        shared_record.update(authorization="Explicitly authorized user-wide native reuse",
                             verification="Previously observed reviewed native distribution; re-check actual runtime in the active host.")
        shared=lib.shared_state()/"native-user.json"
        global_records=lib.read_json(shared,{})
        global_records[key]=shared_record
        lib.atomic_json(shared,global_records)
    records=lib.read_json(path,{})
    records[key]=record
    lib.atomic_json(path,records)


def stage_native(report,state,project):
    """Stage an exact missing Impeccable package, never run it during resolution."""
    reuse_native(report,project,allow_shared=state==lib.shared_state())
    rec=report["dependencies"].get("impeccable")
    if rec and rec["status"]=="external-setup":
        spec=lib.read_json(ROOT/"providers.json")["providers"]["impeccable"]
        npm=providers.Npm()
        try:
            report["native_setup"]={"impeccable":providers.prepare(state,"impeccable",spec,npm,fresh=True)}
        finally:
            npm.close()
        # Paths are hints only, not proofs; do not load or execute automatically.
        candidates=[Path(project)/".agents/skills/impeccable/SKILL.md",
                    Path(project)/".codex/skills/impeccable/SKILL.md",
                    Path.home()/".agents/skills/impeccable/SKILL.md",
                    Path.home()/".codex/skills/impeccable/SKILL.md"]
        report["native_setup"]["impeccable"]["installed_candidates"]=[str(p) for p in candidates if p.is_file()]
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
