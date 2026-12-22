"""Minimum design evidence checks, not automated judgments of aesthetic quality.

The live/browser observations and critique statements must come from actual host actions.
This module checks shape, artifact integrity and mandatory evidence, not their truth.
"""
import hashlib
import itertools
import json
from pathlib import Path
from urllib.parse import urlparse
import research
import librarian as lib

FIELDS=("hero_structure","page_sequence","product_discovery","imagery_direction","typography_rhythm","signature_interaction")

def demand(ok,msg):lib.demand(ok,msg)

def read_evidence(path):
    demand(path and Path(path).is_file(),"Design stage requires a JSON evidence artifact")
    p=Path(path)
    demand(p.stat().st_size<=32*1024*1024,"Evidence too large")
    doc=json.loads(p.read_text())
    demand(isinstance(doc,dict),"Design evidence must be a JSON object")
    return doc

def nonempty(d,keys):
    demand(isinstance(d,dict),"Expected evidence object")
    demand(all(isinstance(d.get(k),str) and d[k].strip() for k in keys),"Missing evidence fields: "+", ".join(keys))

def actual_file(path):
    demand(isinstance(path,str) and Path(path).expanduser().is_file(),"Missing actual evidence file: "+str(path))
    p=Path(path).expanduser()
    demand(0<p.stat().st_size<=32*1024*1024,"Evidence file empty/too large")
    return p

def image_hash(path):
    p=actual_file(path);data=p.read_bytes();research.image_kind(data)
    return hashlib.sha256(data).hexdigest()

def local_page(url):
    p=urlparse(url)
    return (p.scheme in ("http","https") and p.hostname in ("localhost","127.0.0.1","::1")
            and not p.username and not p.password) or (p.scheme=="file" and p.netloc in ("","localhost") and bool(p.path))

def required(stage,depth):
    rule=stage.get("design_evidence")
    return rule if rule in ("live-ready","live") or (depth=="deep" and rule) else None

def previous(run,sid):
    s=run["stages"].get(sid,{})
    # Prior limited work is usable only under an actual explicit waiver; it
    # cannot manufacture source IDs or concepts absent from the record.
    if s.get("status")=="verified" and s.get("artifact"):
        return read_evidence(s["artifact"]["path"])
    return None

COMMERCE_VIEWS={"home","catalog","product","cart","checkout-entry"}
COMMERCE_TASKS={"discover","product-selection","cart-update","checkout-entry"}

def object_list(doc,key,min_count=1):
    rows=doc.get(key)
    demand(isinstance(rows,list) and len(rows)>=min_count and all(isinstance(x,dict) for x in rows),"Missing or invalid "+key)
    return rows

def ids(rows,key="id"):
    for row in rows: nonempty(row,(key,))
    result={row[key] for row in rows}
    demand(len(result)==len(rows),"Duplicate "+key)
    return result

def validate_experience_plan(doc):
    nonempty(doc,("project_kind","scope_kind","scope_description","audience","primary_goal","locale","voice","navigation_strategy","primary_task_access","content_strategy","conversion_strategy","prototype_boundary"))
    demand(doc["project_kind"] in ("commerce","lead-generation","booking","content","application","other"),"Choose the actual product/task type")
    demand(doc["scope_kind"] in ("full","partial"),"Declare full or deliberately scoped design")
    views=object_list(doc,"views")
    view_ids=ids(views)
    for view in views:
        nonempty(view,("id","role","route_or_state","purpose","entry_point","primary_action","heading","copy_intent"))
    facts=object_list(doc,"verified_facts",0)
    fact_ids=ids(facts)
    for fact in facts:nonempty(fact,("id","fact","source"))
    unknown=doc.get("unknown_facts")
    demand(isinstance(unknown,list) and all(isinstance(x,str) and x.strip() for x in unknown),"Declare unknown or conflicting facts; never invent")
    for view in views:
        claims=view.get("claim_ids")
        demand(isinstance(claims,list) and all(isinstance(c,str) and c in fact_ids for c in claims),"Visible factual copy must reference verified facts")
    journeys=object_list(doc,"journeys")
    ids(journeys)
    for j in journeys:
        nonempty(j,("id","kind","goal"))
        steps=object_list(j,"steps")
        for step in steps:
            nonempty(step,("view_id","action","expected"))
            demand(step["view_id"] in view_ids,"Journey references an undeclared screen/state")
    if doc["project_kind"]=="commerce" and doc["scope_kind"]=="full":
        demand(COMMERCE_VIEWS.issubset({v["role"] for v in views}),"Full commerce must cover home, catalog, product, cart and checkout entry")
        demand(COMMERCE_TASKS.issubset({j["kind"] for j in journeys}),"Full commerce requires discover, product selection, cart update and checkout entry journeys")
        # Every required task actually touches its destination, not just the homepage.
        destinations={"discover":"catalog","product-selection":"product","cart-update":"cart","checkout-entry":"checkout-entry"}
        roles={v["id"]:v["role"] for v in views}
        for kind,role in destinations.items():
            demand(any(j["kind"]==kind and any(roles[step["view_id"]]==role for step in j["steps"]) for j in journeys),"Commerce journey must exercise its destination: "+kind)
        demand(doc.get("transactions_simulated") is True,"Design prototypes never execute real purchases")
    elif doc["scope_kind"]=="partial":
        nonempty(doc,("scope_exclusions",))
    return doc

def validate_experience_review(render,plan):
    # These are observed review records, not proof of truth or a language model score.
    nonempty(render,("primary_task_discovery",))
    copy=render.get("copy_review")
    nonempty(copy,("method","locale_check","voice_check","hierarchy_check","changes"))
    demand(copy.get("ready") is True and copy.get("unresolved_claims")==[] and copy.get("internal_placeholder_visible") is False,"Fix generic/unclear copy, unsupported claims and visible prototype instructions")
    view_ids={v["id"] for v in plan["views"]}
    facts={f["id"] for f in plan["verified_facts"]}
    expected_facts={c for v in plan["views"] for c in v["claim_ids"]}
    checked=copy.get("checked_fact_ids")
    demand(isinstance(checked,list) and all(isinstance(x,str) and x in facts for x in checked) and expected_facts.issubset(checked),"Check all planned factual claims against sources")
    samples=object_list(copy,"samples")
    demand({x.get("view_id") for x in samples}==view_ids,"Review visible copy on every critical view")
    for sample in samples:
        nonempty(sample,("view_id","visible_text","purpose","observation"))
    journeys={j["id"]:j for j in plan["journeys"]}
    tests=object_list(render,"journey_checks")
    observed=set()
    for test in tests:
        nonempty(test,("journey_id","viewport","evidence","test_observation"))
        key=(test["journey_id"],test["viewport"])
        demand(key[0] in journeys and key[1] in ("desktop","mobile") and key not in observed,"Use a distinct desktop/mobile result for each declared journey")
        observed.add(key);actual_file(test["evidence"])
        steps=object_list(test,"steps")
        expected=journeys[key[0]]["steps"]
        demand(len(steps)==len(expected),"Exercise all planned journey steps")
        for step,target in zip(steps,expected):
            nonempty(step,("view_id","observed"))
            demand(step["view_id"]==target["view_id"] and step.get("passed") is True,"A failed or skipped critical task cannot pass")
    demand(observed=={(j,v) for j in journeys for v in ("desktop","mobile")},"Run every critical journey on desktop and mobile")
    demand(render.get("unresolved_material_functional_defects")==[],"Fix material functional defects before proceeding")

def validate_live_connection(doc):
    nonempty(doc,("host","poll_mode","project_root","target_path","app_opened_url","browser_open_evidence","session_owner","cleanup_observation","source_persistence_check"))
    root=Path(doc["project_root"]).expanduser().resolve()
    target=Path(doc["target_path"]).expanduser().resolve()
    demand(root.is_dir() and target.exists() and (target==root or root in target.parents),"Use the native boot project root and exact target")
    demand(local_page(doc["app_opened_url"]),"Open the actual local app route, not a production or helper URL")
    port=doc.get("helper_port")
    demand(type(port) is int and 1<=port<=65535,"Record actual native helper port")
    demand(all(urlparse(doc[k]).port!=port for k in ("page_url","app_opened_url")),"Never open the Impeccable helper port as the app")
    demand(doc["poll_mode"]==("codex-foreground" if doc["host"].lower().startswith("codex") else "host-documented"),"Codex requires a serviced foreground poll, other hosts their native protocol")
    for k in ("boot_evidence","status_evidence","poll_service_evidence","cleanup_evidence"):actual_file(doc.get(k))
    events=object_list(doc,"handled_events")
    # Native accept/discard and replay can reuse the generation/session ID.
    for e in events:
        nonempty(e,("event_id","type","agent_result","browser_observation","evidence"))
        actual_file(e["evidence"])
        demand(e["type"] in ("generate","steer","accept","discard","manual_edit_apply","prefetch","variant_mount_failed","exit"),"Record actual native event type")
        if e["type"]!="exit":
            demand(e.get("poll_rearmed") is True,"Re-arm the documented poll after handling every nonterminal event")
    demand(events[-1]["type"]=="exit" or doc.get("explicit_finish_evidence"),"Keep Live active until actual operator exit/finish")
    if events[-1]["type"]!="exit":actual_file(doc["explicit_finish_evidence"])
    demand(not any(e["type"]=="exit" for e in events[:-1]),"No events after a terminal exit")
    edit_types={"generate","steer","manual_edit_apply","accept","discard"}
    roundtrip=any(e["type"] in edit_types and e.get("roundtrip_verified") is True for e in events)
    if not roundtrip:
        demand(doc.get("operator_action")=="finished" and doc.get("edit_test_declined") is True and events[-1]["type"]=="exit","Toolbar alone is not Live: observe an actual edit/steer round trip, or an explicit operator-declined test with native exit")
        nonempty(doc,("edit_test_decline_reason",))
    if doc.get("operator_action") in ("accepted","discarded"):
        expected="accept" if doc["operator_action"]=="accepted" else "discard"
        demand(any(e["type"]==expected and e.get("roundtrip_verified") is True for e in events),"Record actual accept/discard acknowledgment")
    demand(doc.get("pending_events_resolved") is True,"Resolve pending events and native cleanup, do not abandon the session")
    demand(doc.get("source_persistence_verified") is True,"Verify accepted source, restoration or unchanged source after closing Live")

def validate(rule,artifact,run):
    doc=read_evidence(artifact)
    if rule=="references":
        demand(isinstance(doc.get("sources"),list),"Use research.py show RESEARCH_ID as evidence")
        verdict=research.coverage(doc,"deep")
        demand(verdict["status"]=="coverage-met","Visual evidence insufficient: "+"; ".join(verdict["gaps"]))
        observed=[s for s in doc["sources"] if s.get("kind")=="visual" and s.get("reference_use")=="inspiration" and s.get("screenshot")]
        for s in observed:nonempty(s,("id","url","observation","principle","fit"))
        valid=[s for s in observed if image_hash(s["screenshot"]["path"])==s["screenshot"]["sha256"]]
        demand(len({s["screenshot"]["sha256"] for s in valid})>=6,"Need six different screenshot captures, not repeated images")
        demand(len({s["host"] for s in valid})>=6,"Need six distinct shortlisted inspiration domains")
    elif rule=="experience-plan":
        validate_experience_plan(doc)
    elif rule=="concepts":
        concepts=doc.get("concepts")
        demand(isinstance(concepts,list) and 2<=len(concepts)<=3,"Require two or three substantially different original art directions")
        nonempty(doc,("recommendation","recommendation_reason","rejected_generic_patterns"))
        if len(concepts)==2:
            nonempty(doc,("two_concepts_reason",))
        brief=doc.get("brief")
        nonempty(brief,("objective","audience","primary_task","brand_context","style_intent","style_origin","scope","visual_ambition"))
        demand(brief["style_origin"] in ("operator","brand","research","mixed"),"Style intent must derive from project inputs or research, never a global preset")
        views=brief.get("critical_views")
        demand(isinstance(views,list) and bool(views),"Resolve critical screens from actual project brief")
        for view in views: nonempty(view,("id","purpose"))
        demand(len({v["id"] for v in views})==len(views),"Duplicate critical view identifiers")
        plan=previous(run,"picasso.ux")
        demand(plan,"Complete experience architecture before creative concepts")
        demand({v["id"] for v in views}=={v["id"] for v in plan["views"]},"Creative directions must preserve the declared critical screens and states")
        verified=previous(run,"picasso.references")
        sources={s["id"]:s for s in verified["sources"] if s.get("kind")=="visual"} if verified else {}
        for c in concepts:
            demand(isinstance(c,dict),"Invalid concept")
            nonempty(c,("id","name","brand_specific_idea","business_fit","tradeoffs","emotional_intent","signature_moment","ambition_test",*FIELDS))
            mapping=c.get("reference_to_decisions")
            demand(isinstance(mapping,list) and len(mapping)>=3,"Map at least three observed principles per concept")
            for x in mapping:
                nonempty(x,("source_id","principle","decision"))
                if verified:
                    demand(x["source_id"] in sources,"Concept cites unrecorded visual reference")
                    demand(sources[x["source_id"]].get("reference_use")=="inspiration","Market-only, rejected or unclassified references cannot dictate art direction")
            demand(len({x["source_id"] for x in mapping})>=3,"Concept must draw from independent references, not one template")
            if verified:
                demand(len({sources[x["source_id"]]["host"] for x in mapping})>=3,"Each concept must draw from three distinct shortlisted inspiration domains")
        demand(len({c["id"] for c in concepts})==len(concepts),"Duplicate concept IDs")
        demand(doc["recommendation"] in {c["id"] for c in concepts},"Recommendation must identify a real direction")
        for a,b in itertools.combinations(concepts,2):
            different=sum(" ".join(a[k].lower().split())!=" ".join(b[k].lower().split()) for k in FIELDS)
            demand(different>=3,"Concepts must differ on >=3 structural axes, not just colors")
            demand(a["hero_structure"].strip().lower()!=b["hero_structure"].strip().lower() or a["page_sequence"].strip().lower()!=b["page_sequence"].strip().lower(),"Too similar: different hero structure or section narrative required")
    elif rule=="motion-direction":
        concepts=previous(run,"picasso.creative")
        demand(concepts,"Complete creative concepts before experience direction")
        moments=doc.get("moments")
        expected={c["id"] for c in concepts["concepts"]}
        demand(isinstance(moments,list) and all(isinstance(m,dict) for m in moments) and len(moments)==len(expected) and {m.get("concept_id") for m in moments}==expected,"Plan the signature experience for every concept")
        for m in moments:
            nonempty(m,("concept_id","approach","experience_moment","behavior","task_value","reduced_motion_plan","rationale"))
            demand(m["approach"] in ("motion","stillness"),"Choose purposeful motion or explicitly justified stillness")
    elif rule=="artboards":
        concepts=previous(run,"picasso.creative")
        demand(concepts,"Complete creative direction before generating visual artboards")
        nonempty(doc,("review_method","generation_method","capability_note"))
        demand(doc["generation_method"] in ("image-generation","local-artboards","mixed"),"Record actual artboard generation method; do not require a separate installation")
        boards=doc.get("artboards")
        expected={c["id"] for c in concepts["concepts"]}
        demand(isinstance(boards,list) and all(isinstance(b,dict) for b in boards) and len(boards)==len(expected) and {b.get("concept_id") for b in boards}==expected,"Create a visual artboard for every distinct concept")
        studies=doc.get("studies")
        demand(isinstance(studies,list) and all(isinstance(x,dict) for x in studies) and 2*len(expected)<=len(studies)<=3*len(expected),"Explore two to three lightweight visual composition studies per concept")
        study_hashes=[]
        for x in studies:
            nonempty(x,("concept_id","image","composition","decision","reason"))
            demand(x["concept_id"] in expected and x["decision"] in ("selected","rejected"),"Study must cite an existing concept and actual decision")
            study_hashes.append(image_hash(x["image"]))
        demand(len(set(study_hashes))==len(study_hashes),"Visual studies must be distinct actual captures")
        for cid in expected:
            subset=[x for x in studies if x["concept_id"]==cid]
            demand(2<=len(subset)<=3 and sum(x["decision"]=="selected" for x in subset)==1,"Choose one composition per concept after comparing at least two genuinely different studies")
        hashes=[]
        for b in boards:
            nonempty(b,("concept_id","image","visual_hypothesis","imagery_plan","reference_comparison","review_findings","creative_ambition_check","signature_moment_visible","changes","decision"))
            demand(b["decision"]=="ready" and b.get("ambition_met") is True,"Reject or revise weak artboards, even if technically correct, before prototyping")
            hashes.append(image_hash(b["image"]))
        demand(len(set(hashes))==len(hashes),"Each concept needs a distinct visual artboard")
        demand(doc.get("unresolved_material_visual_defects")==[],"Resolve material artboard defects before prototyping")
    elif rule=="focused-variants":
        concepts=previous(run,"picasso.creative")
        demand(concepts,"Complete creative concepts before focused variant comparison")
        nonempty(doc,("concept_id","target","hypothesis","review_method","decision_reason"))
        demand(doc["concept_id"] in {c["id"] for c in concepts["concepts"]},"Focused comparison needs a real concept")
        variants=doc.get("variants")
        demand(isinstance(variants,list) and 2<=len(variants)<=3,"Compare two or three focused variations, not extra full sites")
        for v in variants:
            nonempty(v,("id","image","meaningful_difference","observed_tradeoff"))
        demand(len({v["id"] for v in variants})==len(variants),"Duplicate variant IDs")
        demand(len({image_hash(v["image"]) for v in variants})==len(variants),"Need distinct real comparison captures")
        demand(doc.get("selected") in {v["id"] for v in variants},"Record the selected variant")
    elif rule=="motion-review":
        plan=previous(run,"picasso.motion-direction")
        demand(plan,"Complete motion/experience direction before reviewing real browser behavior")
        planned={m["concept_id"]:m for m in plan["moments"]}
        checks=doc.get("moments")
        demand(isinstance(checks,list) and all(isinstance(m,dict) for m in checks) and len(checks)==len(planned) and {m.get("concept_id") for m in checks}==set(planned),"Review actual experience in every concept")
        all_hashes=[]
        for m in checks:
            nonempty(m,("concept_id","approach","observed_behavior","task_check","reduced_motion_observation","review_findings","changes"))
            demand(m["approach"]==planned[m["concept_id"]]["approach"],"Revise the approved experience direction rather than silently dropping planned motion")
            demand(m.get("reduced_motion_verified") is True,"Test actual reduced-motion behavior, including the static experience")
            captures=m.get("captures")
            minimum=2 if m["approach"]=="motion" else 1
            demand(isinstance(captures,list) and len(captures)>=minimum,"Capture actual distinct browser states for the experience; motion requires at least two")
            hashes=[image_hash(p) for p in captures]
            demand(len(set(hashes))==len(hashes),"Do not repeat a static screenshot as proof of motion")
            all_hashes.extend(hashes)
        demand(len(set(all_hashes))==len(all_hashes),"Capture each concept independently")
        demand(doc.get("unresolved_material_visual_defects")==[],"Resolve material experience/motion defects before Live")
    elif rule=="pre-live-review":
        boards=previous(run,"picasso.visual-exploration")
        demand(boards,"Complete artboards before pre-Live review")
        nonempty(doc,("review_method",))
        expected={b["concept_id"] for b in boards["artboards"]}
        renders=doc.get("renders")
        demand(isinstance(renders,list) and all(isinstance(r,dict) for r in renders) and len(renders)==len(expected) and {r.get("concept_id") for r in renders}==expected,"Critique every rendered direction before Live")
        plan=previous(run,"picasso.ux")
        demand(plan,"Complete experience architecture before creative review")
        board_hashes={image_hash(b["image"]) for b in boards["artboards"]}
        hashes=[]
        for r in renders:
            nonempty(r,("concept_id","desktop_screenshot","mobile_screenshot","artboard_comparison","reference_comparison","brand_specific_strength","genericity_check","creative_ambition_check","signature_moment_observed","changes","decision"))
            demand(r["decision"]=="ready" and r.get("ambition_met") is True,"Rework rejected, technically correct but bland renders before Live")
            hashes.extend((image_hash(r["desktop_screenshot"]),image_hash(r["mobile_screenshot"])))
            validate_experience_review(r,plan)
        demand(len(set(hashes))==len(hashes) and not board_hashes.intersection(hashes),"Need independent actual browser captures, not repeated artboards or screenshots")
        demand(doc.get("unresolved_material_visual_defects")==[],"Resolve material visual defects before inviting user into Live")
    elif rule=="live-ready":
        nonempty(doc,("provider_version","skill_path","runtime_path","live_reference_path","probe_command","probe_result","host","browser_capability","poll_capability","network_readiness"))
        for k in ("skill_path","runtime_path","live_reference_path"):actual_file(doc[k])
        demand(Path(doc["skill_path"]).name=="SKILL.md","Identify the actual installed Impeccable skill")
        demand(doc.get("runtime_verified") is True,"Verify runtime, not just package staging")
    elif rule=="live":
        nonempty(doc,("page_url","provider_version","boot_command","boot_result","poll_event","operator_action","selection","operator_preview_access"))
        demand(local_page(doc["page_url"]),"Live must be on a local project page, not production")
        demand(doc.get("overlay_observed") is True and doc.get("poll_observed") is True,"Actual browser controls and active poll event required")
        image_hash(doc.get("overlay_screenshot"))
        demand(doc.get("operator_action") in ("accepted","discarded","finished"),"Record actual operator decision; leave stage running while waiting")
        validate_live_connection(doc)
    elif rule=="renders":
        nonempty(doc,("critique_method","brand_specific_strength","generic_patterns_rejected","critical_flow_check","preview_url","preview_access_evidence"))
        demand(doc.get("preview_reachable") is True,"Verify that the operator can open the interactive preview; process-local HTTP alone is insufficient")
        demand(doc.get("unresolved_material_visual_defects")==[],"Resolve or explicitly disclose/waive material visual defects")
        concepts=previous(run,"picasso.creative")
        renders=doc.get("renders")
        demand(isinstance(renders,list) and len(renders)>=2,"Require real desktop/mobile preview of distinct directions")
        if concepts:
            demand({r["concept_id"] for r in renders}=={c["id"] for c in concepts["concepts"]},"Render each concept, not only the favorite")
        plan=previous(run,"picasso.ux")
        demand(plan,"Complete experience architecture before final visual and functional QA")
        hashes=[]
        for r in renders:
            nonempty(r,("concept_id","desktop_screenshot","mobile_screenshot","visual_observation"))
            validate_experience_review(r,plan)
            hashes.extend((image_hash(r["desktop_screenshot"]),image_hash(r["mobile_screenshot"])))
            if concepts:
                expected={v["id"] for v in concepts["brief"]["critical_views"]}
                views=r.get("critical_views")
                demand(isinstance(views,list) and all(isinstance(v,dict) for v in views),"Capture each critical screen, not just a homepage")
                demand({v.get("view_id") for v in views}==expected and len(views)==len(expected),"Render each declared critical view for each concept")
                pairs=set()
                for view in views:
                    nonempty(view,("view_id","desktop_screenshot","mobile_screenshot","visual_observation"))
                    pair=(image_hash(view["desktop_screenshot"]),image_hash(view["mobile_screenshot"]))
                    demand(pair[0]!=pair[1],"Desktop and mobile proof must be distinct")
                    # The main preview may be one critical view; no duplicate views within a concept.
                    demand(pair not in pairs,"Duplicate critical-view screenshot pairs")
                    pairs.add(pair)
        demand(len(hashes)==len(set(hashes)),"Repeated screenshots cannot establish distinct responsive concepts")
    else:raise ValueError("Unknown design evidence rule")
    return doc
