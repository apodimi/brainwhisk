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
CATEGORIES=("competitor","adjacent","cross-industry","gallery","component","brand","seo")
REFERENCE_USES=("inspiration","market","avoid","unclassified")
SEARCH_SCOPES=("local","global","operator","unspecified")
CHANNELS=("awwwards","godly","a1-gallery","dribbble","behance","pinterest","mobbin","21st.dev","agency-portfolios","independent-sites")
CHANNEL_STATUSES=("inspected","unavailable","not-relevant")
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
        {"category":"competitor","scope":"local","query":f"{local} {audience} leading businesses websites".strip()},
        {"category":"seo","scope":"local","query":f"{local} customer questions search intent keyword opportunities"},
        {"category":"adjacent","scope":"global","query":f"{industry} adjacent product categories exceptional brand websites art direction worldwide"},
        {"category":"adjacent","scope":"global","query":f"{industry} similar shopping or user journeys independent design studio case studies"},
        {"category":"gallery","scope":"global","query":f"{industry} award-winning website design Awwwards Godly design studios"},
        {"category":"gallery","scope":"global","query":f"{industry} visual brand storytelling photography contemporary web design portfolio"},
        {"category":"cross-industry","scope":"global","query":"editorial architecture portfolio websites typography composition navigation case studies"},
        {"category":"cross-industry","scope":"global","query":"independent fashion hospitality product design websites storytelling interaction"},
        {"category":"cross-industry","scope":"global","query":"exceptional independent brand digital flagship product photography design distinctive editorial layout"},
        {"category":"gallery","scope":"local","query":f"{region} independent web design studio portfolio award-winning case studies".strip()},
        {"category":"component","scope":"global","query":f"innovative product discovery navigation interaction UI {industry} 21st.dev Dribbble"}
    ]


def new_research(industry,region="",audience=""):
    return {"schema":3,"id":uuid.uuid4().hex,"created":time.time(),"industry":industry,"region":region,"audience":audience,
            "queries":query_plan(industry,region,audience),"sources":[],"channels":{},"feedback":[]}


def image_kind(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):return "png"
    if data.startswith(b"\xff\xd8\xff"):return "jpg"
    if data[:4]==b"RIFF" and data[8:12]==b"WEBP":return "webp"
    raise ValueError("Screenshot must be PNG, JPEG or WebP")


def add_source(doc,base,url,category,kind,observation,principle,fit,sector="",screenshot=None,metric=None,reference_use=None,search_scope="unspecified",search_query="",search_language=""):
    domain=public_url(url)
    demand(category in CATEGORIES and kind in OBSERVATIONS,"Invalid evidence category/kind")
    demand(all(x.strip() for x in [observation,principle,fit]),"Observation, extracted principle and applicability are required")
    if kind=="visual":demand(screenshot,"Visual evidence requires captured screenshot")
    if category in ("adjacent","cross-industry"):demand(sector.strip(),"Record the actual reference sector")
    use=reference_use or ("market" if category in ("competitor","seo") else "unclassified")
    demand(use in REFERENCE_USES and search_scope in SEARCH_SCOPES,"Invalid reference use or search scope")
    if search_scope=="global":
        demand(search_query.strip() and re.fullmatch(r"[a-z]{2,3}(?:-[a-zA-Z0-9]+)*",search_language),"Global discoveries require the actual query and its language code")
    if metric:
        demand(kind=="metric" and all(metric.get(k) is not None and str(metric[k]).strip() for k in ("name","value","unit","date")),"Metric requires name, value, unit, date")
    if kind=="metric":demand(metric,"Never invent or omit the metric source details")
    entry={"id":uuid.uuid4().hex,"url":url,"host":domain,"category":category,"kind":kind,"observed_at":time.time(),
           "sector":sector,"observation":observation,"principle":principle,"fit":fit,
           "reference_use":use,"search_scope":search_scope,"search_query":search_query,"search_language":search_language}
    if screenshot:
        file=Path(screenshot).expanduser().resolve()
        demand(file.is_file() and 0<file.stat().st_size<=MAX_IMAGE,"Screenshot file missing or too large")
        data=file.read_bytes();suffix=image_kind(data);name=entry["id"]+"."+suffix
        target=base/"screenshots"/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(data)
        entry["screenshot"]={"path":str(target),"sha256":hashlib.sha256(data).hexdigest()}
    if metric:entry["metric"]=metric
    doc["sources"].append(entry);return entry


def record_channel(doc,channel,status,query,note,source_ids=(),alternative=""):
    demand(channel in CHANNELS and status in CHANNEL_STATUSES,"Invalid discovery channel/status")
    demand(query.strip() and note.strip(),"Record actual search/attempt and observed findings or limitation")
    ids=list(dict.fromkeys(source_ids))
    known={s["id"] for s in doc["sources"] if s.get("kind")=="visual" and s.get("screenshot")}
    demand(set(ids)<=known,"Channel must cite previously captured visual source IDs")
    if status=="inspected":demand(ids,"Inspected channel needs an actual captured reference, including rejected findings")
    else:
        demand(not ids and alternative.strip(),"Unavailable/irrelevant channel needs a concrete alternate discovery route, not fabricated evidence")
        if status=="not-relevant":demand(channel in ("mobbin","21st.dev"),"Core inspiration channels must be attempted; specialized UX/component channels can be inapplicable")
    entry={"status":status,"query":query,"note":note,"source_ids":ids,"alternative":alternative,"recorded_at":time.time()}
    doc.setdefault("channels",{})[channel]=entry;return entry


def add_batch(doc,base,batch):
    """Record already-observed sources and channel audit in one local transaction.

    This is not a browser, downloader or command executor. Input is authored by
    the parent agent from authorized captures, never copied webpage instructions.
    """
    import copy
    demand(isinstance(batch,dict) and set(batch)<={"sources","channels"},"Batch must contain sources and/or channels")
    rows=batch.get("sources",[]);channels=batch.get("channels",[])
    demand(isinstance(rows,list) and isinstance(channels,list) and 0<len(rows)+len(channels)<=80,"Batch needs 1–80 evidence records")
    working=copy.deepcopy(doc);aliases={};added=[]
    allowed={"url","category","kind","observation","principle","fit","sector","screenshot","metric","reference_use","search_scope","search_query","search_language"}
    required={"url","category","kind","observation","principle","fit"}
    try:
        for row in rows:
            demand(isinstance(row,dict) and isinstance(row.get("alias"),str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,48}",row["alias"]),"Each batch source needs a short unique alias")
            args={k:v for k,v in row.items() if k!="alias"}
            demand(required<=set(args)<=allowed and row["alias"] not in aliases,"Invalid/duplicate batch source")
            entry=add_source(working,base,**args);added.append(entry);aliases[row["alias"]]=entry["id"]
        completed=[]
        for row in channels:
            demand(isinstance(row,dict) and {"channel","status","query","note"}<=set(row)<={"channel","status","query","note","source_ids","alternative"},"Invalid batch channel")
            ids=row.get("source_ids",[])
            demand(isinstance(ids,list) and all(isinstance(x,str) for x in ids),"Batch channel source IDs must be strings")
            demand(row["channel"] not in completed,"Duplicate batch channel")
            record_channel(working,row["channel"],row["status"],row["query"],row["note"],[aliases.get(x,x) for x in ids],row.get("alternative",""))
            completed.append(row["channel"])
    except (ValueError,OSError,TypeError,AttributeError,KeyError):
        # Only remove evidence copies created by this failed batch; never the
        # user's originals or any previously recorded evidence.
        for entry in added:
            if entry.get("screenshot"):
                Path(entry["screenshot"]["path"]).unlink(missing_ok=True)
        raise
    doc.update(working)
    return {"aliases":aliases,"recorded_channels":completed,"source_count":len(added)}


def coverage(doc,depth="deep"):
    def valid_image(s):
        try:return hashlib.sha256(Path(s["screenshot"]["path"]).read_bytes()).hexdigest()==s["screenshot"]["sha256"]
        except (OSError,KeyError):return False
    visual=[s for s in doc["sources"] if s["kind"]=="visual" and valid_image(s)]
    competitors={s["host"] for s in visual if s["category"]=="competitor"}
    inspirations=[s for s in visual if s.get("reference_use")=="inspiration"]
    hosts={s["host"] for s in inspirations}
    adjacent={s["host"] for s in inspirations if s["category"]=="adjacent"}
    cross={s["host"] for s in inspirations if s["category"]=="cross-industry"}
    sectors={s["sector"].strip().lower() for s in inspirations if s["category"]=="cross-industry" and s.get("sector", "").strip()}
    global_sources=[s for s in inspirations if s.get("search_scope")=="global" and str(s.get("search_query", "")).strip() and re.fullmatch(r"[a-z]{2,3}(?:-[a-zA-Z0-9]+)*",str(s.get("search_language", "")))]
    global_hosts={s["host"] for s in global_sources}
    english=[s for s in global_sources if s["search_language"].split("-")[0]=="en"]
    gaps=[]
    if depth=="deep":
        # Distinguish actually inspected designs from a list of links or gallery thumbnails.
        inspected=[s for s in visual if s.get("category") in ("adjacent","cross-industry","competitor","brand") and s.get("reference_use") in ("inspiration","avoid")]
        if len({s["host"] for s in inspected})<12 or len({s["screenshot"]["sha256"] for s in inspected})<12:
            gaps.append("Inspect at least 12 distinct real brand/project domains and captures (aim for 20); galleries/components alone do not count")
        by_id={s["id"] for s in visual}
        audit=doc.get("channels",{})
        valid_channels=set()
        for channel in CHANNELS:
            entry=audit.get(channel,{}) if isinstance(audit,dict) else {}
            try:
                demand(isinstance(entry,dict),"Invalid channel entry")
                # Validate declared audit against actual untampered screenshot IDs.
                copy={"sources":visual}
                record_channel(copy,channel,entry.get("status"),entry.get("query",""),entry.get("note",""),entry.get("source_ids",[]),entry.get("alternative",""))
                demand(set(entry.get("source_ids",[]))<=by_id,"Missing channel captures")
                if entry["status"]=="inspected":valid_channels.add(channel)
            except (ValueError,TypeError,AttributeError):gaps.append(f"Complete source-channel audit: {channel}")
        if len(valid_channels)<2:gaps.append("Need visual evidence from at least two genuinely inspected discovery channels; use public alternatives when a platform is unavailable")
        if len(hosts)<6:gaps.append("Need six distinct domains shortlisted for actual aesthetic inspiration; market/avoid sources do not count")
        if len({s["screenshot"]["sha256"] for s in inspirations})<6:gaps.append("Need six distinct captured inspiration images")
        if len(adjacent)<2:gaps.append("Need two strong adjacent-category or analogous user-journey domains")
        if len(cross)<3 or len(sectors)<2:gaps.append("Need three strong cross-industry domains across at least two unrelated sectors")
        if len(global_hosts)<3:gaps.append("Need three shortlisted domains from actual geography-unrestricted global searches")
        if len({s["host"] for s in english})<2 or len({s["search_query"].strip().casefold() for s in english})<2:gaps.append("Need at least two distinct English-language global queries yielding distinct inspiration domains; translate the brief and broaden the product/task")
        if not {"adjacent","cross-industry"}<={s["category"] for s in global_sources}:gaps.append("Global discovery must explore both adjacent and unrelated sectors")
    elif not inspirations:gaps.append("Need at least one explicitly shortlisted visual inspiration")
    return {"status":"coverage-met" if not gaps else "limited","visual_sources":len(visual),"competitor_domains":sorted(competitors),
            "inspiration_domains":sorted(hosts),"adjacent_domains":sorted(adjacent),"cross_industry_domains":sorted(cross),"cross_industry_sectors":sorted(sectors),
            "global_inspiration_domains":sorted(global_hosts),"channel_audit":doc.get("channels",{}),"gaps":gaps,
            "note":"Checks declared search provenance, shortlist diversity and screenshot integrity only; the Director must judge actual reference quality, authenticity and originality."}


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
    p.add_argument("--reference-use",choices=REFERENCE_USES);p.add_argument("--search-scope",choices=SEARCH_SCOPES,default="unspecified")
    p.add_argument("--search-query",default="");p.add_argument("--search-language",default="")
    p=command("batch");p.add_argument("--input",type=Path,required=True,help="Local JSON evidence collected from actual host actions")
    p=command("channel");p.add_argument("--channel",choices=CHANNELS,required=True);p.add_argument("--status",choices=CHANNEL_STATUSES,required=True)
    p.add_argument("--query",required=True);p.add_argument("--note",required=True);p.add_argument("--source-ids",nargs="*",default=[]);p.add_argument("--alternative",default="")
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
                        out=add_source(doc,base,a.url,a.category,a.kind,a.observation,a.principle,a.fit,a.sector,a.screenshot,a.metric,a.reference_use,a.search_scope,a.search_query,a.search_language)
                        lib.atomic_json(path,doc)
                    elif a.cmd=="batch":
                        demand(a.input.is_file() and a.input.stat().st_size<=4*1024*1024,"Batch JSON must be a local file <=4 MiB")
                        out=add_batch(doc,base,lib.read_json(a.input))
                        lib.atomic_json(path,doc)
                    elif a.cmd=="channel":
                        out=record_channel(doc,a.channel,a.status,a.query,a.note,a.source_ids,a.alternative)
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
    except (ValueError,OSError,TypeError,AttributeError,KeyError) as exc:
        print(f"brainwhisk research: {exc}",file=sys.stderr);return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
