#!/usr/bin/env python3
"""Small, offline repository safety regression check, not a comprehensive scanner."""
import ast
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
TEXT_EXT={".md",".py",".json",".yaml",".yml",".toml",".txt",".sh",".env",".ini",".cfg",".js",".ts"}
SECRET_PATTERNS={
    "private-key material":re.compile(r"-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----"),
    "GitHub credential":re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,255}\b"),
    "GitHub fine-grained credential":re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,255}\b"),
    "cloud access-key identifier":re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "Slack credential":re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"),
    "model API credential":re.compile(r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}\b"),
}
RUNTIME_INSTALL=re.compile(r"\bnpx\s+skills\s+(?:add|update|remove)\b")


def scan_text(path, source):
    findings=[]
    for rule,pattern in SECRET_PATTERNS.items():
        for m in pattern.finditer(source):
            findings.append((path,source.count("\n",0,m.start())+1,rule))
    if path.startswith("skills/") and path.endswith(".md"):
        for m in RUNTIME_INSTALL.finditer(source):
            findings.append((path,source.count("\n",0,m.start())+1,"catalog installation command in runtime instructions"))
    if path.endswith(".py") and (path.startswith("skills/brainwhisk/tools/") or path.startswith("tools/")) and not path.endswith("security_check.py"):
        try:tree=ast.parse(source)
        except SyntaxError as e:return findings+[(path,e.lineno or 1,"invalid Python syntax")]
        for node in ast.walk(tree):
            if not isinstance(node,ast.Call):continue
            if isinstance(node.func,ast.Name) and node.func.id in ("eval","exec"):
                findings.append((path,node.lineno,"dynamic Python code execution"))
            if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name):
                if node.func.value.id=="os" and node.func.attr in ("system","popen"):
                    findings.append((path,node.lineno,"shell command execution"))
                if node.func.value.id=="subprocess" and any(k.arg=="shell" and isinstance(k.value,ast.Constant) and k.value.value is True for k in node.keywords):
                    findings.append((path,node.lineno,"subprocess shell execution"))
    return findings


def paths(root):
    # The tracked tree is authoritative in CI. The catalog scratch copy has no
    # .git; inspect only this checkout's text source files there.
    if (root/".git").exists():
        data=subprocess.check_output(["git","-C",str(root),"ls-files","-z"],stderr=subprocess.DEVNULL)
        return [root/name for name in data.decode().split("\0") if name]
    return [p for p in root.rglob("*") if not any(x in (".git","__pycache__",".pytest_cache",".venv","node_modules") for x in p.relative_to(root).parts)]


def check(root=ROOT):
    findings=[];count=0
    for p in paths(root):
        if p.is_symlink() or not p.is_file():continue
        rel=p.relative_to(root).as_posix()
        if p.suffix.lower() not in TEXT_EXT and not p.name.startswith(".env"):continue
        if p.stat().st_size>5*1024*1024:
            findings.append((rel,1,"large text source requires separate review"));continue
        try:source=p.read_text(encoding="utf-8")
        except UnicodeError:
            findings.append((rel,1,"unreadable text source requires separate review"));continue
        count+=1;findings.extend(scan_text(rel,source))
    entries=list((root/"skills").glob("*/SKILL.md"))
    if len(entries)!=8:findings.append(("skills",1,"expected eight entrypoints"))
    for entry in entries:
        if "SECURITY_POLICY.md" not in entry.read_text():
            findings.append((entry.relative_to(root).as_posix(),1,"missing mandatory security policy"))
    return count,findings


def main():
    count,findings=check()
    # Do not output matched text: finding logs must never disclose credentials.
    for path,line,rule in findings:
        print(f"{path}:{line}: {rule}",file=sys.stderr)
    print(f"Checked {count} text source files; {len(findings)} bounded security findings.")
    return int(bool(findings))


if __name__=="__main__":sys.exit(main())
