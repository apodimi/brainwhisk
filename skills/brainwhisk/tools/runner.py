#!/usr/bin/env python3
"""Persistent BrainWhisk execution ledger. The host agent executes the actual work.

The ledger enforces stage ordering, explicit gates, leases, bounded concurrency,
version snapshots and resumable evidence; it does not pretend to run an LLM.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
sys.dont_write_bytecode=True  # Runtime must not write into the installed catalog.
import time
import uuid
import librarian as lib
import design_contract
import installed

ROOT=Path(__file__).resolve().parents[1]
RID=re.compile(r"[0-9a-f]{32}\Z")
TERM={"verified","limited","approved"}
MAX_ARTIFACT=32*1024*1024
# The installed-first policy changes only registry policy text, not the graph or
# upstream identities. Permit the exact previous registry revision to resume.
POLICY_MIGRATION={"fb594bd783ae74ba809b6705241671dd1d7ddaad973d9a47bc8d98e4e8196fb1":"f794e5a058cb29ff87816958fafa52bbe339078815c6049b9b1ce0393381bffc"}


def compatible_manifest(saved,expected):
    return saved==expected or POLICY_MIGRATION.get(expected)==saved



def now():
    return time.time()


def demand(ok,msg):
    lib.demand(ok,msg)


def item(run, sid):
    demand(sid in run["stages"],f"Unknown stage {sid}")
    return run["stages"][sid]


def event(run, action, **data):
    run["events"].append({"at":now(),"action":action,**data})


def build_plan(manifest, mode, stack, depth, features):
    demand(mode != "creative-brief","Creative brief is lightweight; use $brainwhisk-picasso directly (no tracked prototype run)")
    plan=lib.make_plan(manifest,mode,stack,depth,features)
    demand(plan["stages"],"This mode is maintenance-only; use the relevant Director directly")
    return plan


def new_run(manifest,mode,stack,depth,features,parallel=3,retries=2,max_seconds=7200):
    demand(1<=parallel<=8 and 0<=retries<=5 and max_seconds>0,"Invalid execution limits")
    plan=build_plan(manifest,mode,stack,depth,features)
    r={"id":uuid.uuid4().hex,"schema":1,"manifest_sha256":hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest(),
       "mode":mode,"stack":stack,"depth":depth,"features":features,"created":now(),
       "limits":{"parallel":parallel,"retries":retries,"active_seconds":max_seconds},
       "cancelled":False,"dependency_source":"installed","preflight":{},"events":[],"tasks":{},"plan":plan,
       "stages":{s["id"]:{"spec":s,"status":"pending","attempts":0,"elapsed":0.0} for s in plan["stages"]}}
    event(r,"run-created")
    return r


def elapsed(r):
    return (sum(s["elapsed"]+(max(0,now()-s["started"]) if s["status"]=="running" else 0) for s in r["stages"].values())
            + sum(t.get("elapsed",0.0)+(max(0,now()-t["started"]) if t["status"]=="active" and "started" in t else 0) for t in r["tasks"].values()))


def verified_artifact(stage):
    if stage["status"]=="approved":
        return True
    art=stage.get("artifact")
    if not art:
        return False
    try:
        if hashlib.sha256(Path(art["path"]).read_bytes()).hexdigest()!=art["sha256"]:
            return False
        if stage["spec"]["director"]=="picasso" and stage.get("selected"):
            usage=stage.get("usage")
            return bool(usage and hashlib.sha256(Path(usage["path"]).read_bytes()).hexdigest()==usage["sha256"])
        return True
    except OSError:
        return False


def ready(r,sid,checks=None):
    s=item(r,sid)
    # Share integrity results only inside one read-only report. Every new command
    # rehashes the actual evidence; never persist a stale success cache.
    checked={} if checks is None else checks
    def valid(d):
        if d in checked:return checked[d]
        q=item(r,d)
        checked[d]=(q["status"] in TERM and verified_artifact(q) and all(valid(p) for p in q["spec"]["after"]))
        return checked[d]
    return not r["cancelled"] and s["status"]=="pending" and all(valid(d) for d in s["spec"]["after"])


def report(r):
    states={sid:s["status"] for sid,s in r["stages"].items()}
    checks={}
    ready_ids=[sid for sid in states if ready(r,sid,checks)]
    stamp=now()
    stage_seconds={sid:round(s["elapsed"]+(max(0,stamp-s["started"]) if s["status"]=="running" else 0),2) for sid,s in r["stages"].items()}
    if r["cancelled"]:
        status="cancelled"
    elif all(v in TERM for v in states.values()) and all(verified_artifact(s) for s in r["stages"].values()) and not r["plan"]["deferred"]:
        status="complete-with-limitations" if "limited" in states.values() else "complete"
    elif any(v=="running" for v in states.values()):
        status="running"
    elif ready_ids:
        status="ready"
    else:
        status="blocked"
    return {"id":r["id"],"status":status,"mode":r["mode"],"stack":r["stack"],"phases":states,
            "ready":ready_ids,"deferred":r["plan"]["deferred"],
            "wall_seconds":round(max(0,stamp-r["created"]),2),"stage_seconds":stage_seconds,
            "effective_features":r["plan"].get("effective_features",r["features"]),
            "active_seconds":round(elapsed(r),2),"limits":r["limits"],"preflight":r["preflight"],"tasks":r["tasks"],"setup":r.get("setup"),"dependency_scope":r.get("dependency_scope"),"dependency_source":r.get("dependency_source","cache"),"state_format":"workspace-v1"}


def external_evidence(rec, path, project=None):
    """Record a reviewed, actual native distribution, not a substitute."""
    doc=lib.read_json(Path(path))
    demand(isinstance(doc,dict),"External evidence must be a JSON object")
    demand(rec.get("status")=="external-setup" and doc.get("repo")==rec["repo"],"External evidence must identify the selected provider")
    if rec.get("dependency_source")!="installed":
        demand(rec.get("upstream_commit") and not rec.get("check_error"),"Legacy cache provider requires a successful online upstream check")
        demand(doc.get("upstream_commit")==rec["upstream_commit"],"External evidence must identify the checked upstream")
    demand(doc.get("reviewed") is True,"Review exact native distribution first")
    if rec.get("required_native_version"):
        demand(str(doc.get("version","")).lstrip("v")==rec["required_native_version"],"Native version differs from the checked provider release")
    for field in ("version","verification","authorization","distribution_path","entrypoint"):
        demand(isinstance(doc.get(field),str) and doc[field].strip(),f"Missing native provider {field}")
    root=Path(doc["distribution_path"]).expanduser().resolve()
    entry=Path(doc["entrypoint"]).expanduser().resolve()
    demand(root.is_dir() and entry.is_file() and entry.name=="SKILL.md" and root in entry.parents,
           "Native skill entrypoint must exist inside the reviewed distribution")
    if rec.get("dependency_source")=="installed":
        demand(project is not None and any(installed.inside_skill_scope(root,project,scope) for scope in ("global","project")),
               "Native distribution must be in the actual user or authorized project skill scope")
    name=rec.get("name") or doc.get("skill_name")
    demand(isinstance(name,str) and lib.ID.fullmatch(name),"Identify the actual reviewed native skill name")
    lib.valid_bundle({"name":name},entry.parent)
    return dict(doc,skill_name=name,entrypoint=str(entry),distribution_path=str(root),sha256=lib.digest(root))


def require_picasso_dependencies(r):
    pre=r["preflight"].get("picasso",{})
    demand(pre,"Picasso requires validation of all selected dependencies")
    if pre.get("dependency_source")!="installed":
        demand(pre.get("offline") is False,"Legacy Picasso cache requires a connected or recently verified dependency preflight")
    missing=[]
    verified={}
    for key,rec in pre["dependencies"].items():
        if rec.get("status") in ("approved-current","approved-identical-update","approved-recent","external-verified","installed-verified") and rec.get("approved"):
            a=rec["approved"]
            entry=Path(a["entrypoint"])
            if rec.get("head_check")=="recent":
                checked=rec.get("checked_at",0)
                actual=a.get("upstream_commit",a.get("commit"))
                started=any(s["attempts"] for s in r["stages"].values() if s["spec"]["director"]=="picasso")
                if actual!=rec.get("upstream_commit") or (not started and not 0<=now()-checked<lib.FRESH_SECONDS):
                    missing.append(f"{key} (recent upstream verification expired/mismatched)")
                    continue
            try:
                if entry.is_file() and lib.digest(Path(a.get("distribution_path",entry.parent)))==a["sha256"]:
                    verified[key]=a
                    continue
            except (OSError,ValueError):
                pass
            missing.append(f"{key} (integrity/entrypoint invalid)")
            continue
        missing.append(f"{key} ({rec.get('status')})")
    demand(not missing,"Picasso is blocked: resolve and review ALL selected dependencies before starting design: "+", ".join(missing))
    return verified


def set_preflight(r, director, data):
    demand(not r["cancelled"],"Run cancelled")
    demand(any(s["spec"]["director"]==director and ready(r,sid) for sid,s in r["stages"].items()),
           "Director does not have a ready stage")
    demand(data["plan"]["mode"]==director,"Preflight was for another Director")
    demand(data["plan"]["stack"]==r["stack"],"Preflight stack mismatch")
    demand(data["plan"]["depth"]==r["depth"],"Preflight depth mismatch")
    # Once any stage of a director has started, keep the old snapshot unless an explicit
    # retry invalidates it. This prevents mid-phase version drift.
    phase=[s for s in r["stages"].values() if s["spec"]["director"]==director]
    demand(not any(s["attempts"] and s["status"]!="pending" for s in phase),
           "Director already started; keep the run's pinned versions")
    needed={k for s in phase for k in s["spec"]["skills"]}
    demand(needed<=set(data["dependencies"]),"Preflight did not cover all applicable phase dependencies")
    if director=="picasso" and data.get("dependency_source")!="installed":
        demand(data.get("offline") is False,"Legacy Picasso cache requires current or recently verified preflight; do not use --offline")
    r["preflight"][director]=data
    event(r,"preflight",director=director,run_lock=data.get("run_lock"))


def check_dependencies(r,sid,fallbacks):
    spec=item(r,sid)["spec"]
    if not spec["skills"]:
        return {}
    demand(spec["director"] in r["preflight"],"Prepare this Director's dependencies first")
    records=r["preflight"][spec["director"]]["dependencies"]
    if spec["director"]=="picasso":
        demand(not fallbacks,"Picasso required skills cannot be replaced by fallbacks")
        verified=require_picasso_dependencies(r)
        # Every selected and later dependency was just fingerprinted in this
        # same claim. Avoid hashing the selected subset twice; never cache across
        # claims or bypass checking the remaining required specialists.
        demand(set(spec["skills"])<=set(verified),"Selected Picasso specialist is not verified")
        return {key:verified[key] for key in spec["skills"]}
    selected={}
    for key in spec["skills"]:
        rec=records[key]
        if rec.get("approved"):
            a=rec["approved"]
            entry=Path(a["entrypoint"])
            demand(entry.is_file() and lib.digest(Path(a.get("distribution_path",entry.parent)))==a["sha256"],
                   f"Selected skill installation changed: {key}; do not execute")
            selected[key]=a
        else:
            demand(key in fallbacks and fallbacks[key].strip(),f"{key} unavailable/unverified; install/validate again or document a verified fallback")
            selected[key]={"fallback":fallbacks[key],"dependency_status":rec["status"]}
    demand(set(fallbacks)<=set(spec["skills"]),"Fallback for unrelated skill")
    return selected


def claim(r,sid,owner,fallbacks):
    demand(ready(r,sid),"Stage is not ready")
    s=item(r,sid)
    demand(not s["spec"].get("gate"),"Use the explicit operator gate command")
    demand(s["attempts"]<=r["limits"]["retries"],"Retry budget exhausted")
    demand(elapsed(r)<r["limits"]["active_seconds"],"Active time budget exhausted; request explicit extension")
    active=[x for x in r["stages"].values() if x["status"]=="running"]
    # Audit stages are read-only; never allow parallel build/edit stages.
    demand(len(active)+sum(t["status"]=="active" for t in r["tasks"].values())<r["limits"]["parallel"],"Concurrency limit reached")
    demand(not active or s["spec"].get("parallel_read") and all(x["spec"].get("parallel_read") for x in active),
           "Concurrent write/serial stages are prohibited")
    selected=check_dependencies(r,sid,fallbacks)
    s.update(status="running",owner=owner,lease=uuid.uuid4().hex,started=now(),attempts=s["attempts"]+1,selected=selected)
    event(r,"claimed",stage=sid,owner=owner,attempt=s["attempts"])
    return s


def close_attempt(s):
    s["elapsed"]+=max(0,now()-s["started"])
    s.pop("started",None)
    s.pop("lease",None)


def capture(path, destination):
    path=Path(path).expanduser().resolve()
    demand(path.is_file() and path.stat().st_size<=MAX_ARTIFACT,"Evidence must be an existing regular file <=32 MiB")
    data=path.read_bytes()
    demand(data.strip(),"Empty evidence cannot satisfy a gate")
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open("xb") as f:
        f.write(data)
    return {"path":str(destination), "sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data)}


def record_usage(s,usage,run_dir,sid):
    doc=lib.read_json(Path(usage)) if usage else None
    demand(isinstance(doc,dict) and set(doc)==set(s["selected"]),
           "Provide --usage JSON for every selected specialist, no omissions or substitutions")
    for key,entry in s["selected"].items():
        rec=doc[key]
        demand(isinstance(rec,dict) and rec.get("entrypoint")==entry["entrypoint"] and rec.get("sha256")==entry["sha256"],
               f"{key}: record the exact selected skill entrypoint and digest")
        for field in ("instructions_applied","contribution","evidence"):
            demand(isinstance(rec.get(field),str) and rec[field].strip(),f"{key}: missing {field}")
        p=Path(rec["evidence"]).expanduser()
        demand(p.is_file() and p.stat().st_size>0,f"{key}: missing actual evidence file")
        demand(lib.digest(Path(entry.get("distribution_path",Path(entry["entrypoint"]).parent)))==entry["sha256"],
               f"{key}: selected bundle changed during execution")
    return capture(usage,run_dir/"artifacts"/f"{sid}-{s['attempts']}-{uuid.uuid4().hex}.usage.json")


def finish(r,sid,lease,outcome,artifact,details,run_dir,confirm_fallback=None,usage=None):
    s=item(r,sid)
    demand(s["status"]=="running" and s["lease"]==lease,"Invalid/stale stage lease")
    demand(not any(t["stage"]==sid and t["status"]=="active" for t in r["tasks"].values()),
           "Wait for all delegated work to finish")
    demand(outcome in ("verified","limited","failed","blocked"),"Invalid outcome")
    demand(details.strip(),"Explain result, evidence and limitations")
    strict=s["spec"]["director"]=="picasso"
    if strict:
        demand(outcome!="limited","Picasso cannot pass a stage with reduced coverage; rework or mark blocked/failed")
    rule=design_contract.required(s["spec"],r["depth"])
    if rule and outcome=="verified":
        design_contract.validate(rule,artifact,r)
    if rule and outcome=="limited":
        demand(confirm_fallback and confirm_fallback.strip(),"Explicit operator-approved reduced design/Live coverage required; otherwise mark blocked")
        s["fallback_confirmation"]=confirm_fallback
    if outcome in TERM:
        demand(artifact,"An evidence artifact is required")
    if strict and outcome=="verified" and s["selected"]:
        s["usage"]=record_usage(s,usage,run_dir,sid)
    if artifact:
        s["artifact"]=capture(artifact,run_dir/"artifacts"/f"{sid}-{s['attempts']}-{uuid.uuid4().hex}.evidence")
    close_attempt(s)
    s.update(status=outcome,details=details,finished=now())
    event(r,"stage-"+outcome,stage=sid)


def approve_design(r,details):
    sid="picasso.approval"
    demand(ready(r,sid),"Design is not ready for approval")
    demand(details.strip(),"Record actual explicit operator approval and selection")
    s=item(r,sid)
    s.update(status="approved",details=details,finished=now())
    event(r,"design-approved",stage=sid)


def confirm_stack(r,manifest,stack,details):
    sid="macgyver.target"
    demand(ready(r,sid),"Stack gate is not ready")
    demand(stack in lib.STACKS and stack!="undecided","Select a concrete stack")
    demand(details.strip(),"Record explicit target stack or existing project evidence")
    revised=build_plan(manifest,r["mode"],stack,r["depth"],r["features"])
    old=r["stages"]; new={}
    for spec in revised["stages"]:
        key=spec["id"]
        if key in old:
            prev=old[key]
            if prev["status"]!="pending":
                demand(prev["spec"]==spec,"Cannot change already executed stage definitions")
            new[key]=dict(prev,spec=spec)
        else:
            new[key]={"spec":spec,"status":"pending","attempts":0,"elapsed":0.0}
    demand(all(v["status"]=="pending" or k in new for k,v in old.items()),"Stack change would discard executed work")
    r.update(stack=stack,plan=revised,stages=new)
    # Stack selection changes dependencies; refresh development and review preflight.
    for d in ("macgyver","inspector"):
        r["preflight"].pop(d,None)
    item(r,sid).update(status="approved",details=details,finished=now())
    event(r,"stack-confirmed",stack=stack)


def affected(r,sid):
    found={sid}
    change=True
    while change:
        change=False
        for key,s in r["stages"].items():
            if key not in found and found.intersection(s["spec"]["after"]):
                found.add(key)
                change=True
    return found


def retry(r,sid,reason):
    s=item(r,sid)
    demand(not r["cancelled"] and s["status"] not in ("pending","running"),"Only finished/blocked/failed work can be retried")
    demand(not s["spec"].get("gate") or s["status"]=="approved","Gate must already be approved to invalidate")
    targets=affected(r,sid)
    demand(not any(item(r,k)["status"]=="running" for k in targets),"Stop dependent running work before retry")
    demand(s["attempts"]<=r["limits"]["retries"],"Retry limit reached")
    for k in targets:
        q=item(r,k)
        q["status"]="pending"
        q.pop("artifact",None)
        q.pop("details",None)
        q.pop("fallback_confirmation",None)
        q.pop("usage",None)
    event(r,"retry",stage=sid,invalidated=sorted(targets),reason=reason)


def recover(r,sid,reason):
    s=item(r,sid)
    demand(s["status"]=="running","No interrupted running stage")
    demand(not any(t["stage"]==sid and t["status"]=="active" for t in r["tasks"].values()),
           "Stop/close recorded subtasks first")
    close_attempt(s)
    s.update(status="failed",details=reason)
    event(r,"recovered-interrupted",stage=sid,reason=reason)


def delegate(r,sid,task,owner,scope):
    s=item(r,sid)
    demand(s["status"]=="running","Parent stage not running")
    demand(task not in r["tasks"],"Task ID already used")
    active=[t for t in r["tasks"].values() if t["status"]=="active"]
    demand(len(active)+sum(x["status"]=="running" for x in r["stages"].values())<r["limits"]["parallel"],
           "Global parallel budget reached")
    # Subtasks read only or produce their own evidence artifact; only main stage edits project.
    demand(scope.strip() and owner.strip(),"Task scope and actual native agent identifier required")
    demand(elapsed(r)<r["limits"]["active_seconds"],"Active time budget exhausted")
    r["tasks"][task]={"stage":sid,"owner":owner,"scope":scope,"status":"active","read_only":True,"started":now()}
    event(r,"delegated",task=task,stage=sid)


def collect(r,task,result,details,artifact,run_dir):
    demand(task in r["tasks"] and r["tasks"][task]["status"]=="active","Unknown/inactive subtask")
    demand(result in ("verified","limited","failed","cancelled"),"Invalid task result")
    demand(details.strip(),"Subtask outcome requires evidence/limitations")
    if result in ("verified","limited"):
        demand(artifact,"Subtask result artifact required")
    t=r["tasks"][task]
    if artifact:
        t["artifact"]=capture(artifact,run_dir/"artifacts"/f"task-{uuid.uuid4().hex}.evidence")
    t.update(status=result,details=details,elapsed=max(0,now()-t.get("started",now())))
    t.pop("started",None)
    event(r,"subtask-"+result,task=task)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project",type=Path,default=Path.cwd())
    parser.add_argument("--legacy-state",action="store_true",help="Continue a previous home-cache ledger without migration")
    parser.add_argument("--dependency-scope",choices=("auto","global","project","legacy"),default="auto")
    parser.add_argument("--dependency-source",choices=("installed","cache"),default=None,help="Standard Skills CLI installations (default); cache only for explicit legacy compatibility")
    manifest=lib.read_json(ROOT/"skills.json");lib.validate(manifest)
    subs=parser.add_subparsers(dest="cmd",required=True)
    p=subs.add_parser("start")
    p.add_argument("--mode",choices=manifest["profiles"],default="full")
    p.add_argument("--stack",choices=lib.STACKS,default="undecided")
    p.add_argument("--depth",choices=["quick","deep"],default="deep")
    p.add_argument("--feature",choices=lib.FEATURES,action="append",default=[])
    p.add_argument("--parallel",type=int,default=3);p.add_argument("--retries",type=int,default=2)
    p.add_argument("--active-seconds",type=int,default=7200)
    subs.add_parser("list")
    def command(name):
        p=subs.add_parser(name);p.add_argument("run");return p
    command("status");command("ledger")
    p=command("prepare");p.add_argument("director",choices=manifest["workflows"]);p.add_argument("--offline",action="store_true");p.add_argument("--refresh",action="store_true");p.add_argument("--external-evidence",action="append",default=[],metavar="SKILL=JSON")
    p=command("claim");p.add_argument("stage");p.add_argument("--owner",default="main");p.add_argument("--fallback",action="append",default=[],metavar="SKILL=REASON")
    p=command("finish");p.add_argument("stage");p.add_argument("lease");p.add_argument("--outcome",choices=["verified","limited","failed","blocked"],required=True);p.add_argument("--artifact",type=Path);p.add_argument("--details",required=True);p.add_argument("--confirm-fallback",help="Operator authorization for non-Picasso reduced coverage");p.add_argument("--usage",type=Path,help="Exact skill usage evidence JSON (required for Picasso verified stages)")
    p=command("approve-design");p.add_argument("--confirm",required=True,help="Record actual operator approval")
    p=command("confirm-stack");p.add_argument("stack",choices=lib.STACKS);p.add_argument("--confirm",required=True)
    for name in ("retry","recover"):
        p=command(name);p.add_argument("stage");p.add_argument("--reason",required=True)
    p=command("cancel");p.add_argument("--reason",required=True)
    p=command("extend");p.add_argument("--seconds",type=int,required=True);p.add_argument("--confirm",required=True)
    p=command("delegate");p.add_argument("stage");p.add_argument("task");p.add_argument("--owner",required=True);p.add_argument("--scope",required=True)
    p=command("collect");p.add_argument("task");p.add_argument("--outcome",choices=["verified","limited","failed","cancelled"],required=True);p.add_argument("--details",required=True);p.add_argument("--artifact",type=Path)
    args=parser.parse_args()
    try:
        state=lib.open_project_state(args.project,legacy=args.legacy_state);base=state/"executions"
        with lib.locked(state):
            if args.cmd=="start":
                r=new_run(manifest,args.mode,args.stack,args.depth,args.feature,args.parallel,args.retries,args.active_seconds)
                file=base/r["id"]/"ledger.json"
                lib.atomic_json(file,r)  # Preserve run ID even if the network is unavailable.
                import bootstrap
                try:
                    source=args.dependency_source or ("cache" if args.dependency_scope=="legacy" or args.legacy_state else "installed")
                    scope=lib.dependency_state(args.project,args.dependency_scope)[1] if source=="cache" else installed.scope_for(args.dependency_scope)
                    r.update(dependency_scope=scope,dependency_source=source)
                    r["setup"]=bootstrap.runtime_preflight(manifest,r["plan"],args.project,state,scope,source=source)
                except (OSError,ValueError,KeyError) as e:
                    r["setup"]={"status":"setup-blocked","error":str(e),"action":"See README Prerequisites; install or repair only missing selected skills in the normal terminal. Do not bypass sandbox controls."}
                lib.atomic_json(file,r);out=report(r)
            elif args.cmd=="list":
                out=[report(lib.read_json(p)) for p in sorted(base.glob("*/ledger.json"))]
            else:
                demand(RID.fullmatch(args.run),"Invalid run ID");run_dir=base/args.run
                file=run_dir/"ledger.json";r=lib.read_json(file);demand(r,"Run not found in this project")
                # A manifest update must not silently change a run already in progress.
                expected=hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()
                if args.cmd not in ("status","ledger","cancel"):
                    demand(compatible_manifest(r["manifest_sha256"],expected),"Registry changed; keep old BrainWhisk revision for this run or start a new run")
                    demand(not r["cancelled"],"Run cancelled")
                if args.cmd=="status":out=report(r)
                elif args.cmd=="ledger":out=r
                elif args.cmd=="prepare":
                    demand(any(s["spec"]["director"]==args.director and ready(r,sid) for sid,s in r["stages"].items()),"No ready stage for this Director")
                    demand(not any(s["spec"]["director"]==args.director and s["attempts"] and s["status"]!="pending" for s in r["stages"].values()),"Keep this Director's pinned preflight; do not refresh mid-phase")
                    plan=lib.make_plan(manifest,args.director,r["stack"],r["depth"],r["features"])
                    import bootstrap
                    source=r.get("dependency_source","cache")
                    demand(args.dependency_source is None or args.dependency_source==source,"Dependency source pinned for this run")
                    demand(source=="installed" or args.director!="picasso" or not args.offline,"Legacy Picasso cache requires online dependency preparation")
                    scope=r.get("dependency_scope",args.dependency_scope)
                    demand(args.dependency_scope=="auto" or scope==args.dependency_scope,"Dependency scope pinned for this run")
                    demand(not args.refresh,"Runtime is read-only. Update selected skills through Skills CLI in the normal terminal (legacy cache: host prepare --refresh), then validate again.")
                    data=bootstrap.runtime_preflight(manifest,plan,args.project,state,scope,args.offline,source=source)
                    r["dependency_scope"]=data["scope"]
                    for supplied in args.external_evidence:
                        key,path=supplied.split("=",1)
                        rec=data["dependencies"][key]
                        a=external_evidence(rec,path,args.project)
                        bootstrap.remember_native(args.project,key,a,state=state)
                        rec.update(status="external-verified",approved=a)
                        data.get("recovery",{}).get("dependencies",{}).pop(key,None)
                    if data.get("recovery",{}).get("dependencies")=={}:data.pop("recovery")
                    lib.atomic_json(Path(data["run_lock"]),data)
                    set_preflight(r,args.director,data);out=data
                elif args.cmd=="claim":
                    fallbacks=dict(x.split("=",1) for x in args.fallback);out=claim(r,args.stage,args.owner,fallbacks)
                elif args.cmd=="finish":
                    finish(r,args.stage,args.lease,args.outcome,args.artifact,args.details,run_dir,args.confirm_fallback,args.usage);out=report(r)
                elif args.cmd=="approve-design":approve_design(r,args.confirm);out=report(r)
                elif args.cmd=="confirm-stack":confirm_stack(r,manifest,args.stack,args.confirm);out=report(r)
                elif args.cmd=="retry":retry(r,args.stage,args.reason);out=report(r)
                elif args.cmd=="recover":recover(r,args.stage,args.reason);out=report(r)
                elif args.cmd=="delegate":delegate(r,args.stage,args.task,args.owner,args.scope);out=report(r)
                elif args.cmd=="collect":collect(r,args.task,args.outcome,args.details,args.artifact,run_dir);out=report(r)
                elif args.cmd=="extend":
                    demand(args.seconds>0 and args.confirm.strip(),"Explicit extension required")
                    r["limits"]["active_seconds"]+=args.seconds;event(r,"budget-extended",reason=args.confirm,seconds=args.seconds);out=report(r)
                elif args.cmd=="cancel":
                    demand(not any(s["status"]=="running" for s in r["stages"].values()),"Stop/recover active stages before cancellation")
                    r["cancelled"]=True;event(r,"cancelled",reason=args.reason);out=report(r)
                if args.cmd not in ("status","ledger"):lib.atomic_json(file,r)
        print(json.dumps(out,indent=2))
    except (ValueError,OSError,KeyError) as e:
        print(f"brainwhisk runner: {e}",file=sys.stderr);return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
