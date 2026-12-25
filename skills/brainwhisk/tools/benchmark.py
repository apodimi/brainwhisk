#!/usr/bin/env python3
"""Generate comparable offline/real-host benchmark plans. Model execution is explicit opt-in."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import librarian as lib

ROOT=Path(__file__).resolve().parents[1]
SKILLS={"creative-brief":"brainwhisk-picasso","design":"brainwhisk-picasso","dev":"brainwhisk-macgyver","discovery":"brainwhisk-sherlock","review":"brainwhisk-inspector","quick":"brainwhisk"}


def plan(case,workspace,model=None):
    cmd=["codex","exec","--ephemeral","--json","--sandbox","workspace-write","--skip-git-repo-check","-C",str(workspace)]
    if model:cmd.extend(["-m",model])
    brief=case["prompt"]+" Work only in this isolated fixture. Do not publish, use customer data, create paid services or install unreviewed tools."
    return {"case":case["id"],"checks":case["checks"],
            "baseline":[*cmd,"Do not invoke BrainWhisk; use your ordinary workflow. "+brief],
            "brainwhisk":[*cmd,"Use $"+SKILLS[case["mode"]]+". "+brief],
            "rubric":{"visual_craft":"0-5 human rating where applicable","originality":"0-5 human rating","usability":"0-5 human rating","evidence":"pass/fail on actual checks","scope":"pass/fail","cost":"observed telemetry only","elapsed_seconds":"measured wall time"}}


def run_variant(case,variant,dir_,model,timeout):
    fixture=dir_/variant;fixture.mkdir()
    (fixture/"index.html").write_text("<!doctype html><html lang='en'><head><title>Fixture</title></head><body><h1>Welcomme</h1><p>Fictional benchmark fixture.</p></body></html>\n")
    p=plan(case,fixture,model);start=time.monotonic()
    log=dir_/(variant+".jsonl")
    try:
        with log.open("wb") as f:
            proc=subprocess.run(p[variant],stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
        code=proc.returncode
    except subprocess.TimeoutExpired:code=124
    return {"variant":variant,"elapsed_seconds":round(time.monotonic()-start,2),"exit_code":code,"log":str(log),
            "verdict":"requires human scoring; exit code is not visual quality"}


def main():
    parser=argparse.ArgumentParser(description=__doc__);cases=lib.read_json(ROOT/"evals/cases.json")
    parser.add_argument("--case",choices=[x["id"] for x in cases]);parser.add_argument("--model")
    parser.add_argument("--execute",action="store_true",help="Actually run two Codex processes; may consume model usage")
    parser.add_argument("--confirm-usage",action="store_true",help="Explicitly accept model/tool usage")
    parser.add_argument("--timeout",type=int,default=1200)
    a=parser.parse_args()
    selected=[c for c in cases if not a.case or c["id"]==a.case]
    if not a.execute:
        print(json.dumps([plan(c,Path("/temporary/fixture"),a.model) for c in selected],indent=2));return 0
    if not a.confirm_usage or not a.case:
        parser.error("--execute requires --case and --confirm-usage; run one case at a time")
    base=Path(tempfile.mkdtemp(prefix="brainwhisk-eval-"))
    c=selected[0]
    results=[run_variant(c,v,base,a.model,a.timeout) for v in ("baseline","brainwhisk")]
    result={"case":c["id"],"results":results,"checks":c["checks"],"limitations":"Review logs and artifacts manually. Baseline prompt asks not to use BrainWhisk but cannot fully enforce absence of user-installed skills. Live tools may vary across runs."}
    lib.atomic_json(base/"result.json",result)
    print(json.dumps(result,indent=2));return 0


if __name__=="__main__":
    sys.exit(main())
