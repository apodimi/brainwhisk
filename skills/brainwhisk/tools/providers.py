#!/usr/bin/env python3
"""Stage pinned npm provider trees without lifecycle scripts; approve and generate explicit activation commands."""
import argparse
import base64
import binascii
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlparse
import librarian as lib

ROOT=Path(__file__).resolve().parents[1]
VER=re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?\Z")
PKG=re.compile(r"(?:@[a-z0-9._-]+/)?[a-z0-9._-]+\Z")


def demand(ok,msg):lib.demand(ok,msg)


def valid_integrity(value):
    if not isinstance(value,str):
        return False
    for part in value.split():
        algorithm,_,encoded=part.partition("-")
        expected={"sha256":32,"sha384":48,"sha512":64}.get(algorithm)
        if expected is None:continue
        try:
            if len(base64.b64decode(encoded,validate=True))==expected:return True
        except (ValueError,binascii.Error):pass
    return False


def provider_root(state,provider,version):
    demand(isinstance(provider,str) and lib.ID.fullmatch(provider) and isinstance(version,str) and VER.fullmatch(version),"Invalid provider identifier/version")
    root=state/"provider-cache"/provider/version
    demand(not any(p.is_symlink() for p in (state,state/"provider-cache",state/"provider-cache"/provider,root)),"Symlink in managed provider cache")
    return root


def validate_lock(lock):
    demand(lock.get("lockfileVersion",0)>=2 and isinstance(lock.get("packages"),dict),"Expected npm lockfile v2+")
    for path, spec in lock["packages"].items():
        if not path:
            continue
        p=PurePosixPath(path)
        demand(not p.is_absolute() and ".." not in p.parts and p.parts[0]=="node_modules","Unsafe package path")
        demand(not spec.get("link"),"Linked dependencies are not eligible")
        uri=urlparse(spec.get("resolved",""))
        demand(uri.scheme=="https" and uri.hostname=="registry.npmjs.org" and uri.port in (None,443)
               and not uri.username and not uri.password and not uri.query and not uri.fragment,
               f"Non-registry dependency source: {path}")
        demand(valid_integrity(spec.get("integrity")),"Missing valid strong integrity digest: "+path)


def tree_hash(root):
    demand(root.is_dir() and not root.is_symlink(),"Provider tree must be a real directory")
    root=root.resolve(); h=hashlib.sha256()
    for p in sorted(root.rglob("*")):
        rel=p.relative_to(root).as_posix().encode()
        h.update(len(rel).to_bytes(8,"big")+rel)
        if p.is_symlink():
            demand(p.resolve().is_relative_to(root),"Provider symlink escapes bundle")
            target=os.readlink(p).encode();h.update(b"L"+len(target).to_bytes(8,"big")+target)
        elif p.is_dir():h.update(b"D")
        elif p.is_file():
            h.update(b"F"+(p.stat().st_mode & 0o111).to_bytes(2,"big")+p.stat().st_size.to_bytes(8,"big"))
            with p.open("rb") as f:
                for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
        else:raise ValueError("Nonregular provider file")
    return h.hexdigest()


class Npm:
    def __init__(self):
        self.temp=tempfile.TemporaryDirectory(prefix="brainwhisk-npm-")
        self.home=Path(self.temp.name)
        self.env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"HOME":str(self.home),
                  "NPM_CONFIG_USERCONFIG":os.devnull,"NPM_CONFIG_GLOBALCONFIG":os.devnull,
                  "NPM_CONFIG_CACHE":str(self.home/"cache"),"NPM_CONFIG_REGISTRY":"https://registry.npmjs.org/",
                  "NPM_CONFIG_IGNORE_SCRIPTS":"true","NPM_CONFIG_AUDIT":"false","NPM_CONFIG_FUND":"false","CI":"true"}
    def close(self):self.temp.cleanup()
    def command(self,args,cwd=None,timeout=300):
        return subprocess.run(["npm",*args],cwd=cwd if cwd is not None else self.home,env=self.env,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout).stdout
    def latest(self,pkg):
        demand(PKG.fullmatch(pkg),"Invalid fixed package name")
        version=json.loads(self.command(["view",pkg,"version","--json"],timeout=30))
        demand(isinstance(version,str) and VER.fullmatch(version),"Unexpected npm version")
        return version
    def stage(self,spec,version,dest):
        demand(PKG.fullmatch(spec["package"]) and VER.fullmatch(version),"Invalid package version")
        lib.atomic_json(dest/"package.json",{"name":"brainwhisk-provider","version":"0.0.0","private":True,"dependencies":{spec["package"]:version}})
        self.command(["install","--package-lock-only","--ignore-scripts","--no-audit","--no-fund"],cwd=dest)
        lock=lib.read_json(dest/"package-lock.json");validate_lock(lock)
        self.command(["ci","--ignore-scripts","--no-audit","--no-fund"],cwd=dest)
        validate_lock(lib.read_json(dest/"package-lock.json"))
        package=lib.read_json(dest/"node_modules"/spec["package"]/"package.json")
        demand(package.get("name")==spec["package"] and package.get("version")==version,"Installed package identity mismatch")
        installed_bin(dest,spec)


def installed_bin(root,spec):
    demand(isinstance(spec.get("bin"),str) and lib.ID.fullmatch(spec["bin"]),"Invalid exact provider executable name")
    p=root/"node_modules"/".bin"/spec["bin"]
    demand(p.is_file() and p.resolve().is_relative_to(root.resolve()),"Missing or unsafe package binary")
    return p


def check_record(state,provider,record,spec):
    root=provider_root(state,provider,record["version"])
    demand(record["package"]==spec["package"],"Provider package changed")
    demand(tree_hash(root)==record["sha256"],"Provider cache integrity mismatch")
    installed_bin(root,spec)
    return root


def prepare(state,provider,spec,npm,version=None,*,fresh=False,refresh=False):
    if spec["kind"]!="npm":
        return {"status":"manual-review",**spec}
    active=lib.read_json(state/"providers.lock.json",{}).get(provider)
    result={"provider":provider,"active_version":active and active["version"],"docs":spec["docs"]}
    try:
        if version is None:
            head_path=state/"provider-versions.json"
            heads=lib.read_json(head_path,{})
            prior=heads.get(spec["package"],{})
            age=time.time()-prior.get("checked_at",0)
            recent=bool(fresh and 0<=age<lib.FRESH_SECONDS and VER.fullmatch(prior.get("version","")))
            if recent and not refresh:
                version=prior["version"]
                result["version_check"]="recent"
            else:
                try:
                    version=npm.latest(spec["package"])
                    heads[spec["package"]]={"version":version,"checked_at":time.time()}
                    if fresh:lib.atomic_json(head_path,heads)
                    result["version_check"]="online"
                except (OSError,ValueError,subprocess.SubprocessError) as e:
                    if not recent:raise
                    version=prior["version"]
                    result.update(version_check="recent",network_error=lib.error_code(e))
        demand(VER.fullmatch(version),"Use an exact semantic version")
        result["available_version"]=version
        root=provider_root(state,provider,version)
        if active and active["version"]==version and root.exists():
            # A damaged active package is never used. Explicit repair quarantines
            # it; a missing package can then be safely restaged, not executed.
            try:
                check_record(state,provider,active,spec)
                return dict(result,status="approved-current",active=active)
            except ValueError:
                # A freshly restaged, materially changed candidate awaits review.
                pass
        marker=state/"provider-staged"/provider/(version+".json")
        if not root.exists():
            root.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=root.parent,prefix=".stage-") as work:
                dest=Path(work)/"tree";dest.mkdir()
                npm.stage(spec,version,dest)
                rec={"version":version,"package":spec["package"],"sha256":tree_hash(dest)}
                os.replace(dest,root);lib.atomic_json(marker,rec)
        rec=lib.read_json(marker)
        demand(rec and rec["sha256"]==tree_hash(root) and rec["package"]==spec["package"],"Untrusted or corrupt staged package")
        if active==rec:
            check_record(state,provider,active,spec)
            return dict(result,status="approved-current",active=active)
        result.update(status="update-pending-review" if active else "pending-review",candidate=dict(rec,path=str(root)))
    except (OSError,ValueError,TypeError,subprocess.SubprocessError) as e:
        result.update(status="check-failed",error=lib.error_code(e))
    return result


def approve(state,provider,spec,version,fingerprint,rollback=False):
    demand(spec["kind"]=="npm" and VER.fullmatch(version),"Invalid provider version")
    path=state/"providers.lock.json";lock=lib.read_json(path,{})
    history_path=state/"providers.history.json";history=lib.read_json(history_path,{})
    rec=lib.read_json(state/"provider-staged"/provider/(version+".json"),{})
    if rollback:
        demand(history.get(provider,{}).get(version)==rec and rec,"No reviewed previous provider")
    else:
        demand(rec.get("sha256")==fingerprint,"Candidate digest is missing or changed")
    check_record(state,provider,rec,spec)
    history.setdefault(provider,{})[version]=rec;lock[provider]=rec
    lib.atomic_json(history_path,history);lib.atomic_json(path,lock)
    return rec


def activation(state,provider,spec,project,scope="project"):
    demand(spec["kind"]=="npm","Use the documented manual reviewed setup")
    active=lib.read_json(state/"providers.lock.json",{}).get(provider)
    demand(active,"Provider not approved")
    root=check_record(state,provider,active,spec)
    binary=str(installed_bin(root,spec))
    kind=spec["activation"]
    demand(scope in ("project","global") and (scope=="project" or kind=="impeccable"),"Global activation supported only for Impeccable with explicit scope authorization")
    if kind=="mcp":
        argv=["codex","mcp","add","brainwhisk-"+provider,"--",binary,*spec.get("mcp_args",[])]
        return {"argv":argv,"cwd":str(project),"warning":"This configures a local Codex MCP server, possibly user-wide. Review scope and permissions. Verify actual tool availability after reconnect; do not attach to personal browser sessions."}
    if kind=="impeccable":
        return {"argv":[binary,"install","--providers=codex","--scope="+scope],"cwd":str(project),
                "warning":"Impeccable installer may write skills/hooks or obtain a runtime binary. Review changes, approve hooks separately, verify actual version and Live mode. No automatic hook trust."}
    return {"argv":[binary,"--help"],"cwd":str(project),"warning":"Use exact binary only after operator authorization; follow official provider instructions for authentication, charges and data exposure."}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--project",type=Path,default=Path.cwd())
    parser.add_argument("--project-only",action="store_true",help="Use legacy isolated provider cache")
    parser.add_argument("--dependency-scope",choices=("auto","global","project","legacy"),default="auto")
    providers=lib.read_json(ROOT/"providers.json")["providers"]
    sub=parser.add_subparsers(dest="cmd",required=True)
    sub.add_parser("list")
    for name in ("check","prepare","approve","rollback","activation","activate"):
        p=sub.add_parser(name);p.add_argument("provider",choices=providers)
        if name=="prepare":p.add_argument("--version");p.add_argument("--refresh",action="store_true")
        if name in ("approve","rollback"):p.add_argument("version")
        if name=="approve":p.add_argument("--sha256",required=True);p.add_argument("--reviewed",action="store_true",required=True)
        if name in ("activation","activate"):p.add_argument("--scope",choices=("project","global"),default="project")
        if name=="activate":p.add_argument("--confirm",action="store_true",required=True)
    a=parser.parse_args();project=a.project.resolve()
    try:
        state,scope=lib.dependency_state(project,"legacy" if a.project_only else a.dependency_scope,create=a.cmd!="list")
        if a.cmd=="list":out={"providers":providers,"approved":lib.read_json(state/"providers.lock.json",{})}
        else:
            spec=providers[a.provider]
            with lib.locked(state):
                if a.cmd in ("check","prepare"):
                    if spec["kind"]=="manual":
                        out=dict(spec,status="manual-review")
                        if spec.get("repo"):
                            git=lib.GitSource()
                            try:out["upstream_commit"]=git.head(spec["repo"])
                            except (OSError,ValueError,subprocess.SubprocessError) as e:out["check_error"]=str(e)
                            finally:git.close()
                    else:
                        npm=Npm()
                        try:
                            if a.cmd=="prepare":out=prepare(state,a.provider,spec,npm,a.version,fresh=scope!="legacy",refresh=a.refresh)
                            else:
                                active=lib.read_json(state/"providers.lock.json",{}).get(a.provider)
                                try:
                                    available=npm.latest(spec["package"])
                                    out={"available":available,"approved":active,"status":"current" if active and active["version"]==available else "update/missing"}
                                    if active:check_record(state,a.provider,active,spec)
                                except (OSError,ValueError,subprocess.SubprocessError) as e:out={"status":"check-failed","approved":active,"error":str(e)}
                        finally:npm.close()
                elif a.cmd in ("approve","rollback"):out=approve(state,a.provider,spec,a.version,getattr(a,"sha256",None),a.cmd=="rollback")
                else:
                    out=activation(state,a.provider,spec,project,a.scope)
                    if a.cmd=="activate":
                        demand(spec["activation"]!="manual","Manual authentication/provider setup requires separate guided execution")
                        # Explicit operator invocation only, never automatic from prepare/runner.
                        print(out["warning"],file=sys.stderr)
                        subprocess.run(out["argv"],cwd=out["cwd"],check=True)
                        out["status"]="command-completed; verify runtime in host"
        print(json.dumps(out,indent=2))
    except (OSError,ValueError,subprocess.SubprocessError,KeyError) as e:
        print(f"brainwhisk providers: {e}",file=sys.stderr);return 2
    return 0


if __name__=="__main__":sys.exit(main())
