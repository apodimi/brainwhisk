#!/usr/bin/env python3
"""Project-local research evidence, diversified query plans and explicit taste feedback.

A host with web search/browser access performs research. This tool validates
evidence shape and coverage; it cannot certify that an observation is true.
"""
import argparse
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import sys
sys.dont_write_bytecode=True  # Runtime must not write into the installed catalog.
import time
from urllib.parse import urlparse, parse_qsl
import uuid
import librarian as lib

ROOT=Path(__file__).resolve().parents[1]
CATEGORIES=("competitor","cross-industry","gallery","component","brand","seo")
OBSERVATIONS=("visual","browser-text","text","metric")
MAX_IMAGE=25*1024*1024


def demand(ok,msg):lib.demand(ok,msg)


def public_url(url):
    # Evidence validation only. The host browser must enforce destination/redirect
    # restrictions at navigation time; this function deliberately never resolves DNS.
    demand(isinstance(url,str) and url and not any(ord(c)<33 or ord(c)==127 or c=="\\" for c in url),"Invalid public URL")
    p=urlparse(url)
    demand(p.scheme in ("https","http") and p.hostname and not p.username and not p.password,"Use a public source URL")
    try:
        p.port
    except ValueError:
        raise ValueError("Invalid public URL port")
    hostname=p.hostname.lower().rstrip(".")
    try:
        addr=ipaddress.ip_address(hostname)
    except ValueError:
        # Browsers may accept shortened/octal/hexadecimal numeric IPv4 forms.
        demand(not re.fullmatch(r"(?:0x[0-9a-f]+|[0-9]+)(?:\.(?:0x[0-9a-f]+|[0-9]+))*",hostname),"Ambiguous numeric host is not an allowed public reference")
        demand("." in hostname and not hostname.endswith((".local",".internal",".localhost",".test",".invalid",".onion",".home.arpa")),"Not a public source")
        try:ascii_host=hostname.encode("idna").decode("ascii")
        except UnicodeError:raise ValueError("Invalid public hostname")
        demand(all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",label) for label in ascii_host.split(".")),"Invalid public hostname")
    else:
        demand(addr.is_global,"Private/local address is not a public reference")
    credential_fields={"token","access_token","auth_token","api_key","apikey","key","password","secret","client_secret","signature","sig","x-amz-signature","x-amz-credential"}
    for key,value in parse_qsl(p.query,keep_blank_values=True):
        demand(not value or key.lower() not in credential_fields,"Remove credential-bearing query fields from research reference")
    return hostname.removeprefix("www.")


def query_plan(industry,region,audience):
    industry=industry.strip();region=region.strip();audience=audience.strip()
    demand(industry,"Industry required")
    # Queries are leads, not results. The actual host must search and open them.
    local=" ".join(x for x in (industry,region) if x)
    return [
        {"category":"competitor","query":f"{local} {audience} leading businesses websites".strip()},
        {"category":"competitor","query":f"{local} independent local competitors customer reviews"},
        {"category":"competitor","query":f"{local} premium innovative websites user journey"},
        {"category":"cross-industry","query":"editorial architecture portfolio websites typography composition navigation case studies"},
        {"category":"cross-industry","query":"independent fashion hospitality product design websites immersive storytelling interaction"},
        {"category":"gallery","query":f"{industry} web design inspiration Awwwards Godly design studios"},
        {"category":"gallery","query":f"{industry} website art direction independent agency portfolio case study"},
        {"category":"gallery","query":f"{region} independent web design studio portfolio award-winning editorial commerce case studies"},
        {"category":"cross-industry","query":f"premium independent brand storytelling digital flagship product photography design distinct editorial layout {audience}".strip()},
        {"category":"gallery","query":f"{industry} innovative product discovery editorial commerce navigation interaction design real websites"},
        {"category":"gallery","query":"site:awwwards.com visual art direction ecommerce experimental product storytelling"},
        {"category":"component","query":f"unique product discovery navigation interaction UI {industry} 21st.dev Dribbble"},
        {"category":"seo","query":f"{local} customer questions search intent keyword opportunities"}
    ]


def new_research(industry,region="",audience=""):
    return {"schema":1,"id":uuid.uuid4().hex,"created":time.time(),"industry":industry,"region":region,"audience":audience,
            "queries":query_plan(industry,region,audience),"sources":[],"feedback":[]}


def image_kind(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):return "png"
    if data.startswith(b"\xff\xd8\xff"):return "jpg"
    if data[:4]==b"RIFF" and data[8:12]==b"WEBP":return "webp"
    raise ValueError("Screenshot must be PNG, JPEG or WebP")


def add_source(doc,base,url,category,kind,observation,principle,fit,sector="",screenshot=None,metric=None):
    domain=public_url(url)
    demand(category in CATEGORIES and kind in OBSERVATIONS,"Invalid evidence category/kind")
    demand(all(x.strip() for x in [observation,principle,fit]),"Observation, extracted principle and applicability are required")
    if kind=="visual":demand(screenshot,"Visual evidence requires captured screenshot")
    if category=="cross-industry":demand(sector.strip(),"Record the distinct reference sector")
    if metric:
        demand(kind=="metric" and all(metric.get(k) is not None and str(metric[k]).strip() for k in ("name","value","unit","date")),"Metric requires name, value, unit, date")
    if kind=="metric":demand(metric,"Never invent or omit the metric source details")
    entry={"id":uuid.uuid4().hex,"url":url,"host":domain,"category":category,"kind":kind,"observed_at":time.time(),
           "sector":sector,"observation":observation,"principle":principle,"fit":fit}
    if screenshot:
        file=Path(screenshot).expanduser().resolve()
        demand(file.is_file() and 0<file.stat().st_size<=MAX_IMAGE,"Screenshot file missing or too large")
        data=file.read_bytes();suffix=image_kind(data);name=entry["id"]+"."+suffix
        target=base/"screenshots"/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(data)
        entry["screenshot"]={"path":str(target),"sha256":hashlib.sha256(data).hexdigest()}
    if metric:entry["metric"]=metric
    doc["sources"].append(entry);return entry


def coverage(doc,depth="deep"):
    def valid_image(s):
        try:return hashlib.sha256(Path(s["screenshot"]["path"]).read_bytes()).hexdigest()==s["screenshot"]["sha256"]
        except (OSError,KeyError):return False
    visual=[s for s in doc["sources"] if s["kind"]=="visual" and valid_image(s)]
    competitors={s["host"] for s in visual if s["category"]=="competitor"}
    cross={s["host"] for s in visual if s["category"]=="cross-industry"}
    sectors={s["sector"].strip().lower() for s in visual if s["category"]=="cross-industry"}
    threshold=3 if depth=="deep" else 1
    gaps=[]
    if len(competitors)<threshold:gaps.append(f"Need {threshold} visually observed direct competitor domains; have {len(competitors)}")
    if len(cross)<threshold:gaps.append(f"Need {threshold} visually observed cross-industry domains; have {len(cross)}")
    if len(sectors)<min(2,threshold):gaps.append("Need evidence from distinct unrelated industries")
    return {"status":"coverage-met" if not gaps else "limited","visual_sources":len(visual),"competitor_domains":sorted(competitors),
            "cross_industry_domains":sorted(cross),"cross_industry_sectors":sorted(sectors),"gaps":gaps,
            "note":"Counts and screenshot integrity only; the Director must judge actual reference quality, authenticity and originality."}


def preference(doc,kind,principle,reason,url=None):
    demand(kind in ("keep","avoid") and principle.strip() and reason.strip(),"Record a specific taste signal and why")
    if url:public_url(url)
    e={"at":time.time(),"kind":kind,"principle":principle,"reason":reason}
    if url:e["public_reference"]=url
    doc.append(e)
    return e


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--project",type=Path,default=Path.cwd());parser.add_argument("--legacy-state",action="store_true")
    sub=parser.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("init");p.add_argument("--industry",required=True);p.add_argument("--region",default="");p.add_argument("--audience",default="")
    sub.add_parser("list");sub.add_parser("shared-preferences")
    def command(name):
        p=sub.add_parser(name);p.add_argument("id");return p
    command("show")
    p=command("add")
    p.add_argument("--url",required=True);p.add_argument("--category",choices=CATEGORIES,required=True)
    p.add_argument("--kind",choices=OBSERVATIONS,required=True);p.add_argument("--observation",required=True)
    p.add_argument("--principle",required=True);p.add_argument("--fit",required=True);p.add_argument("--sector",default="")
    p.add_argument("--screenshot",type=Path);p.add_argument("--metric",type=json.loads)
    p=command("coverage");p.add_argument("--depth",choices=["quick","deep"],default="deep")
    p=command("feedback");p.add_argument("--kind",choices=["keep","avoid"],required=True);p.add_argument("--principle",required=True);p.add_argument("--reason",required=True)
    p.add_argument("--url");p.add_argument("--share",action="store_true");p.add_argument("--confirm-share",action="store_true",help="Confirm this is a generalized public preference, not client information")
    a=parser.parse_args();shared=Path.home()/".config"/"brainwhisk"
    try:
        state=lib.open_project_state(a.project,legacy=a.legacy_state);root=state/"research"
        if a.cmd=="shared-preferences":
            out=lib.read_json(shared/"preferences.json",[])
        else:
            with lib.locked(state):
                if a.cmd=="init":
                    doc=new_research(a.industry,a.region,a.audience)
                    lib.atomic_json(root/doc["id"]/"research.json",doc);out=doc
                elif a.cmd=="list":out=[lib.read_json(f) for f in root.glob("*/research.json")]
                else:
                    demand(re.fullmatch(r"[a-f0-9]{32}",a.id),"Invalid research ID");base=root/a.id;path=base/"research.json"
                    doc=lib.read_json(path);demand(doc,"Research record not found in this project")
                    if a.cmd=="show":out=doc
                    elif a.cmd=="coverage":out=coverage(doc,a.depth)
                    elif a.cmd=="add":
                        out=add_source(doc,base,a.url,a.category,a.kind,a.observation,a.principle,a.fit,a.sector,a.screenshot,a.metric)
                        lib.atomic_json(path,doc)
                    elif a.cmd=="feedback":
                        demand(not a.share or a.confirm_share,"Explicit permission to share a generalized preference required")
                        out=preference(doc["feedback"],a.kind,a.principle,a.reason,a.url)
                        lib.atomic_json(path,doc)
                        if a.share:
                            with lib.locked(shared):
                                shared_p=shared/"preferences.json";prefs=lib.read_json(shared_p,[])
                                # Only operator-supplied generalized principle/reason and optional public URL.
                                preference(prefs,a.kind,a.principle,a.reason,a.url);lib.atomic_json(shared_p,prefs)
        print(json.dumps(out,indent=2))
    except (ValueError,OSError) as exc:
        print(f"brainwhisk research: {exc}",file=sys.stderr);return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
