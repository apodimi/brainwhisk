#!/usr/bin/env python3
"""Optional advanced host maintenance and backwards-compatible launcher. Not required by BrainWhisk skills."""
import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import uuid

import librarian as lib
import bootstrap
import providers
import runner
import installed

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=lib.read_json(ROOT/"skills.json")
PROVIDERS=lib.read_json(ROOT/"providers.json")["providers"]
READY={"approved-current","approved-recent","approved-identical-update","external-verified","installed-verified"}


def emit(value):
    print(json.dumps(value,indent=2))


def make_plan(args):
    if args.all:
        return {"mode":"all","stack":"all","depth":"deep","skills":lib.resolve(MANIFEST["skills"],list(MANIFEST["skills"])),"stages":[],"deferred":[]}
    return lib.make_plan(MANIFEST,args.mode,args.stack,args.depth,args.feature)


def install_cli(project,scope,remove=False):
    """Managed executable launcher, no shell profile changes."""
    target=(Path.home()/".local/bin" if scope=="global" else lib.ensure_workspace(project)/"bin")/"brainwhisk"
    content="#!/bin/sh\n# BrainWhisk CLI managed launcher\nexec "+shlex.quote(sys.executable)+" "+shlex.quote(str(ROOT/"tools/cli.py"))+' "$@"\n'
    if target.exists() or target.is_symlink():
        lib.demand(not target.is_symlink() and target.is_file() and target.read_text()==content,
                   "Existing unmanaged or different launcher; inspect it first: "+str(target))
        if remove:target.unlink()
    elif not remove:
        target.parent.mkdir(parents=True,exist_ok=True)
        fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o700)
        with os.fdopen(fd,"w") as f:f.write(content)
    return {"launcher":str(target),"removed":remove,"path_hint":str(target.parent),"note":"Optional convenience only; normal skill invocation needs no launcher. Add this directory to PATH yourself if necessary; no shell profiles modified."}


def command_version(name):
    exe=shutil.which(name)
    if not exe:return {"available":False}
    try:
        p=subprocess.run([exe,"--version"],capture_output=True,text=True,timeout=5,check=True)
        return {"available":True,"version":(p.stdout or p.stderr).splitlines()[0][:200]}
    except (OSError,subprocess.SubprocessError,IndexError):
        return {"available":True,"version":"could not verify"}


def doctor(project,scope,network=False):
    # No staging and no profile changes. A temporary file tests the actual write boundary.
    store,selected=lib.dependency_state(project,scope) if scope!="project" or lib.local_dependency_state(project).exists() else (lib.local_dependency_state(project),"project")
    info={"project":str(project),"workspace_state":str(lib.project_state(project)),"store":str(store),"scope":selected,
          "python":sys.version.split()[0],"tools":{n:command_version(n) for n in ("git","node","npm","codex")}}
    try:
        info["store_readable"]=lib.readable_store(store)
        if store.is_dir():
            with tempfile.NamedTemporaryFile(dir=store,prefix=".doctor-"):pass
            info["store_writable"]=True
        else:info["store_writable"]="not yet created"
    except (OSError,ValueError) as e:
        info["store_writable"]=False;info["store_error"]=str(e)
    try:
        state=lib.open_project_state(project)
        with tempfile.NamedTemporaryFile(dir=state,prefix=".doctor-"):pass
        info["workspace_writable"]=True
    except (OSError,ValueError) as e:
        info["workspace_writable"]=False;info["workspace_error"]=str(e)
    if network:
        git=lib.GitSource();npm=providers.Npm()
        try:
            try:info["github"]={"status":"ok","commit":git.head("anthropics/skills")}
            except (OSError,ValueError,subprocess.SubprocessError) as e:info["github"]={"status":lib.error_code(e)}
            try:info["npm"]={"status":"ok","impeccable":npm.latest(PROVIDERS["impeccable"]["package"])}
            except (OSError,ValueError,subprocess.SubprocessError) as e:info["npm"]={"status":lib.error_code(e)}
        finally:git.close();npm.close()
    info["guidance"]="Global store writes belong to operator setup/update. The runner needs only read access plus writable project state. If global setup is unavailable, explicitly setup --scope project in a network-enabled workspace."
    return info


def quarantine_corrupt(state,plan,confirm):
    """Preserve suspect bytes by moving only known exact managed snapshots."""
    if not confirm:return []
    lock=lib.read_json(state/"skills.lock.json",{"active":{}})
    heads=lib.read_json(state/"heads.json",{})
    moved=[]
    for key in plan["skills"]:
        spec=MANIFEST["skills"][key]
        if spec["kind"]!="git-skill":continue
        sha=heads.get(spec["repo"],{}).get("commit","")
        if not lib.SHA.fullmatch(sha):continue
        path=lib.bundle_path(state,key,sha)
        if not path.exists():continue
        active=lock.get("active",{}).get(key,{})
        expected=active if active.get("commit")==sha else lib.read_json(state/"staged"/key/(sha+".json"),{})
        try:
            actual=lib.valid_bundle(spec,path)
            if expected.get("sha256")==actual and expected.get("repo")==spec["repo"] and expected.get("path")==spec["path"]:continue
        except (OSError,ValueError):pass
        q=state/"quarantine"
        lib.private_dir(q,create=True)
        dest=q/(key+"-"+sha+"-"+uuid.uuid4().hex)
        os.replace(path,dest)
        moved.append({"id":key,"quarantine":str(dest)})
    npm_lock=lib.read_json(state/"providers.lock.json",{})
    npm_heads=lib.read_json(state/"provider-versions.json",{})
    for key in plan["skills"]:
        spec=PROVIDERS.get(key,{})
        if spec.get("kind")!="npm":continue
        active=npm_lock.get(key,{})
        version=active.get("version") or npm_heads.get(spec["package"],{}).get("version","")
        if not providers.VER.fullmatch(version):continue
        path=providers.provider_root(state,key,version)
        if not path.exists():continue
        expected=active or lib.read_json(state/"provider-staged"/key/(version+".json"),{})
        try:
            providers.check_record(state,key,expected,spec)
            continue
        except (OSError,ValueError,KeyError):pass
        q=lib.private_dir(state/"quarantine",create=True)
        dest=q/(key+"-"+version+"-"+uuid.uuid4().hex)
        os.replace(path,dest)
        moved.append({"id":key,"kind":"provider","version":version,"quarantine":str(dest)})
    return moved


def host_prepare(project,scope,plan,refresh=False,repair=False):
    state,selected=lib.dependency_state(project,scope,create=True)
    lib.readable_store(state)
    with lib.locked(state):
        quarantined=quarantine_corrupt(state,plan,repair)
        report=bootstrap.host_prepare(MANIFEST,plan,state,project,fresh=True,refresh=refresh)
        for moved in quarantined:
            if moved.get("kind")!="provider" or moved["id"] in report.get("native_setup",{}):continue
            key=moved["id"];npm=providers.Npm()
            try:report.setdefault("native_setup",{})[key]=providers.prepare(state,key,PROVIDERS[key],npm,moved["version"])
            finally:npm.close()
    report.update(scope=selected,store=str(state),quarantined=quarantined,
                  ready=all(d["status"] in READY for d in report["dependencies"].values()))
    report["next"]="Review exact candidate files/hashes and authorize with brainwhisk approve; review and activate native packages separately. Once ready, run studio or use the agent in the project." if not report["ready"] else "Dependencies verified. Native runtime availability and Live still need actual in-host verification."
    return report


def readiness(project,scope,plan):
    state,selected=lib.dependency_state(project,scope)
    report=lib.cached_prepare(MANIFEST,plan,state)
    bootstrap.reuse_native(report,project,allow_shared=selected=="global",store=state)
    report.update(scope=selected,ready=all(d["status"] in READY for d in report["dependencies"].values()))
    return report


def plan_options(p,default="studio",all_flag=True):
    p.add_argument("--mode",choices=MANIFEST["profiles"],default=default)
    p.add_argument("--stack",choices=lib.STACKS,default="undecided")
    p.add_argument("--depth",choices=("deep","quick"),default="deep")
    p.add_argument("--feature",choices=lib.FEATURES,action="append",default=[])
    if all_flag:p.add_argument("--all",action="store_true",help="Stage all declared public specialist dependencies, including optional packages; no activation")
    else:p.set_defaults(all=False)


def main(argv=None):
    lib.validate(MANIFEST)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project",type=Path,default=Path.cwd())
    parser.add_argument("--scope",choices=("auto","global","project","legacy"),default="auto")
    sub=parser.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("install-cli");p.add_argument("--remove",action="store_true")
    p=sub.add_parser("doctor");p.add_argument("--network",action="store_true")
    for cmd in ("setup","update","status","repair","studio"):
        p=sub.add_parser(cmd);plan_options(p,all_flag=cmd!="studio")
        if cmd in ("setup","update","repair","studio"):p.add_argument("--refresh",action="store_true")
        if cmd=="update":p.add_argument("--catalog",action="store_true",help="Explicitly update this Skills CLI catalog before dependency refresh")
        if cmd=="repair":p.add_argument("--confirm-quarantine",action="store_true",help="Preserve and move corrupt selected Git/npm snapshots before restaging")
        if cmd in ("studio","status"):
            p.add_argument("--legacy-cache",action="store_true",help="Use previous reviewed snapshot workflow instead of standard installed skills")
        if cmd=="studio":
            p.add_argument("--launch",action="store_true",help="After successful setup, start the actual Codex CLI in this project")
            p.add_argument("--brief",default="",help="Optional project brief")
    p=sub.add_parser("approve");p.add_argument("--file",type=Path,required=True);p.add_argument("--reviewed",action="store_true",required=True)
    p=sub.add_parser("provider");p.add_argument("args",nargs=argparse.REMAINDER)
    p=sub.add_parser("register-native");p.add_argument("id",choices=[k for k,s in MANIFEST["skills"].items() if s["kind"]=="external"]);p.add_argument("--file",required=True,type=Path)
    p.add_argument("--user-wide",action="store_true",help="Explicitly authorize reuse of this verified global native distribution")
    a=parser.parse_args(argv);project=a.project.resolve()
    try:
        if a.cmd=="install-cli":
            lib.demand(a.scope in ("auto","global","project"),"Choose global or project CLI scope")
            out=install_cli(project,"project" if a.scope=="project" else "global",a.remove)
        elif a.cmd=="doctor":out=doctor(project,a.scope,a.network)
        elif a.cmd=="status":
            out=readiness(project,a.scope,make_plan(a)) if a.legacy_cache or a.scope=="legacy" else bootstrap.installed_report(MANIFEST,make_plan(a),project,a.scope)
            out["ready"]=all(d["status"] in READY for d in out["dependencies"].values())
        elif a.cmd=="approve":
            store,scope=lib.dependency_state(project,a.scope)
            lib.demand(lib.readable_store(store),"No staged dependency store")
            with lib.locked(store):out=lib.approve_batch(MANIFEST,store,lib.read_json(a.file))
        elif a.cmd=="provider":
            lib.demand(a.args,"Specify provider subcommand, e.g. prepare impeccable")
            return subprocess.call([sys.executable,str(ROOT/"tools/providers.py"),"--project",str(project),"--dependency-scope",a.scope,*a.args])
        elif a.cmd=="register-native":
            state=lib.open_project_state(project)
            scope=installed.scope_for(a.scope) if a.scope!="legacy" else "global"
            rec=installed.inspect(MANIFEST,{"skills":[a.id]},project,scope)["dependencies"][a.id]
            verified=runner.external_evidence(rec,a.file,project)
            with lib.locked(state):
                if a.user_wide:
                    lib.demand(scope=="global","User-wide native evidence requires global scope")
                    verified["scope"]="user"
                    # Only optional native metadata, not specialist downloads.
                    with lib.locked(lib.shared_state()):
                        bootstrap.remember_native(project,a.id,verified,allow_shared=True,state=state)
                else:
                    verified["scope"]="project"
                    bootstrap.remember_native(project,a.id,verified,state=state)
            out={"registered":a.id,"version":verified["version"],"scope":verified["scope"]}
        else:
            if a.cmd=="update" and a.catalog:
                catalog_locations=[(Path.home()/".agents/skills/brainwhisk","--global"),(project/".agents/skills/brainwhisk","--project")]
                match=next((flag for path,flag in catalog_locations if not path.is_symlink() and path.resolve()==ROOT),None)
                lib.demand(match,"Catalog update is only supported for the current standard Skills CLI installation; use the documented checkout update otherwise")
                subprocess.run(["npx","skills","update",match,"--source","apodimi/brainwhisk"],cwd=project,check=True)
                # Re-enter the just-updated core, never mix the old manifest with new code.
                argv=[sys.executable,str(ROOT/"tools/cli.py"),"--project",str(project),"--scope",a.scope,"update","--mode",a.mode,"--stack",a.stack,"--depth",a.depth,"--refresh"]
                if a.all:argv.append("--all")
                for feature in a.feature:argv.extend(["--feature",feature])
                return subprocess.call(argv,cwd=project)
            plan=make_plan(a)
            if a.cmd=="studio":
                lib.demand(a.mode=="studio","studio command uses Studio (discovery + design); choose setup --mode for other routes")
            legacy=a.cmd!="studio" or a.legacy_cache or a.scope=="legacy"
            if legacy:
                out=host_prepare(project,a.scope,plan,refresh=a.refresh or a.cmd in ("update","repair"),
                                 repair=a.cmd=="repair" and a.confirm_quarantine)
            else:
                lib.demand(not a.refresh,"Use standard Skills CLI check/update before Studio")
                out=bootstrap.installed_report(MANIFEST,plan,project,a.scope)
                out["ready"]=all(d["status"] in READY for d in out["dependencies"].values())
            if a.cmd=="studio":
                if not out["ready"]:
                    emit(out)
                    return 3
                state=lib.open_project_state(project)
                with lib.locked(state):
                    r=runner.new_run(MANIFEST,"studio",a.stack,a.depth,a.feature)
                    r.update(dependency_scope=out["scope"],dependency_source="cache" if legacy else "installed")
                    r["setup"]=bootstrap.runtime_preflight(MANIFEST,r["plan"],project,state,out["scope"],source=r["dependency_source"])
                    lib.atomic_json(state/"executions"/r["id"]/"ledger.json",r)
                prompt="Use $brainwhisk-ringleader Studio and RESUME run "+r["id"]+". Follow its mandatory dependency and design gates; preserve existing artifacts. Stop at design approval."
                if a.brief:prompt+="\nProject brief: "+a.brief
                out={"run":runner.report(r),"prompt":prompt}
                if a.launch:
                    emit(out)
                    lib.demand(shutil.which("codex"),"Codex CLI not installed; use the printed prompt in your Codex app")
                    return subprocess.call(["codex",prompt],cwd=project)
        emit(out)
    except (ValueError,OSError,KeyError,subprocess.SubprocessError) as e:
        print("brainwhisk: "+str(e),file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
