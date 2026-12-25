"""Offline regression fixtures; no model calls or third-party downloads."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import librarian as lib
import runner
import install
import providers
import research
import benchmark

M=lib.read_json(ROOT/"skills.json")
P=lib.read_json(ROOT/"providers.json")["providers"]

class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.base=Path(self.tmp.name)
        self.evidence=self.base/"actual-fixture.md"
        self.evidence.write_text("Test fixture evidence; not live research.")
    def tearDown(self):
        self.tmp.cleanup()
    def image(self,name):
        p=self.base/(name+".png");p.write_bytes(b"\x89PNG\r\n\x1a\n"+name.encode());return str(p)

    def record_fixture_channels(self,doc):
        # Synthetic fixtures only; not real web activity.
        for i,channel in enumerate(research.CHANNELS):
            if channel=="pinterest":
                research.record_channel(doc,channel,"unavailable","fixture attempted query","fixture unavailable",alternative="fixture alternative agency search")
            elif channel=="21st.dev":
                research.record_channel(doc,channel,"not-relevant","fixture UX task","fixture no component need",alternative="fixture native UI research")
            else:
                research.record_channel(doc,channel,"inspected",f"fixture query {i}","fixture finding",[doc["sources"][i%len(doc["sources"])]["id"]])

class RunnerTests(Fixture):
    def preflight(self,r,d):
        plan=lib.make_plan(M,d,r["stack"],r["depth"],r["features"])
        # Picasso uses synthetic locally created approved bundles; no third-party execution.
        deps={}
        for k in plan["skills"]:
            if d=="picasso":
                bundle=self.base/"bundles"/k;bundle.mkdir(parents=True,exist_ok=True)
                entry=bundle/"SKILL.md";entry.write_text("---\nname: "+M["skills"][k]["name"]+"\n---\nFixture only")
                deps[k]={"status":"external-verified" if M["skills"][k]["kind"]=="external" else "approved-current",
                         "approved":{"entrypoint":str(entry),"sha256":lib.digest(bundle)}}
            else:deps[k]={"status":"offline-missing"}
        runner.set_preflight(r,d,{"plan":plan,"dependencies":deps,"offline":d!="picasso"})
    def take(self,r,sid):
        spec=runner.item(r,sid)["spec"]
        return runner.claim(r,sid,"main",{} if spec["director"]=="picasso" else {k:"Test-only verified fixture equivalent" for k in spec["skills"]})
    def usage(self,r,sid):
        dest=self.base/(sid+".usage.json")
        dest.write_text(json.dumps({k:{"entrypoint":v["entrypoint"],"sha256":v["sha256"],
           "instructions_applied":"Fixture instructions","contribution":"Fixture contribution","evidence":str(self.evidence)}
           for k,v in runner.item(r,sid)["selected"].items()}))
        return dest
    def image(self,name):
        p=self.base/(name+".png");p.write_bytes(b"\x89PNG\r\n\x1a\n"+name.encode());return str(p)
    def experience_plan(self,commerce=False):
        views=[("home","home"),("detail","product" if commerce else "detail")]
        if commerce:views += [("catalog","catalog"),("cart","cart"),("checkout","checkout-entry")]
        return {"project_kind":"commerce" if commerce else "lead-generation","scope_kind":"full","scope_description":"fixture full","audience":"fixture audience","primary_goal":"fixture goal","locale":"el-GR","voice":"fixture voice","navigation_strategy":"fixture nav","primary_task_access":"fixture access","content_strategy":"fixture content","conversion_strategy":"fixture conversions","prototype_boundary":"fixture local only","transactions_simulated":True,"verified_facts":[{"id":"f1","fact":"fixture fact","source":"fixture source"}],"unknown_facts":["fixture unknown"],"views":[{"id":v,"role":role,"route_or_state":"/"+v,"purpose":"fixture","entry_point":"fixture","primary_action":"fixture","heading":"fixture heading","copy_intent":"fixture intent","claim_ids":["f1"] if v=="home" else []} for v,role in views],"journeys":[{"id":kind,"kind":kind,"goal":"fixture goal","steps":[{"view_id":"home","action":"fixture action","expected":"fixture expected"},{"view_id":view,"action":"fixture action","expected":"fixture expected"}]} for kind,view in ([("discover","catalog"),("product-selection","detail"),("cart-update","cart"),("checkout-entry","checkout")] if commerce else [("lead","detail")])]}
    def experience_review(self,plan=None):
        plan=plan or self.experience_plan()
        return {"primary_task_discovery":"fixture observed prominent entry point","copy_review":{"method":"fixture","locale_check":"fixture","voice_check":"fixture","hierarchy_check":"fixture","changes":"fixture","ready":True,"unresolved_claims":[],"internal_placeholder_visible":False,"checked_fact_ids":["f1"],"samples":[{"view_id":v["id"],"visible_text":"fixture text","purpose":"fixture","observation":"fixture"} for v in plan["views"]]},"journey_checks":[{"journey_id":j["id"],"viewport":vp,"evidence":str(self.evidence),"test_observation":"fixture","steps":[{"view_id":step["view_id"],"observed":"fixture","passed":True} for step in j["steps"]]} for j in plan["journeys"] for vp in ("desktop","mobile")],"unresolved_material_functional_defects":[]}
    def live_connection(self):
        return {"host":"Codex","poll_mode":"codex-foreground","project_root":str(self.base),"target_path":str(self.evidence),"app_opened_url":"http://127.0.0.1:8000","browser_open_evidence":"fixture","session_owner":"fixture parent","cleanup_observation":"fixture","source_persistence_check":"fixture","source_persistence_verified":True,"helper_port":8001,"boot_evidence":str(self.evidence),"status_evidence":str(self.evidence),"poll_service_evidence":str(self.evidence),"cleanup_evidence":str(self.evidence),"pending_events_resolved":True,"handled_events":[{"event_id":"fixture-gen","type":"generate","agent_result":"fixture reply","browser_observation":"fixture mount","evidence":str(self.evidence),"poll_rearmed":True,"roundtrip_verified":True},{"event_id":"fixture-accept","type":"accept","agent_result":"fixture ack","browser_observation":"fixture source","evidence":str(self.evidence),"poll_rearmed":True,"roundtrip_verified":True},{"event_id":"fixture-exit","type":"exit","agent_result":"fixture cleanup","browser_observation":"fixture exit","evidence":str(self.evidence)}]}
    def design_evidence(self,r,sid):
        # Synthetic evidence fixtures ONLY; these do not run any browser or provider.
        rule=runner.design_contract.required(r["stages"][sid]["spec"],r["depth"])
        if not rule:return self.evidence
        if rule=="references":
            doc=research.new_research("fixture")
            for i in range(12):
                research.add_source(doc,self.base,"https://"+str(i)+".example"+str(i)+".com","adjacent" if i<3 else "cross-industry","visual","fixture observation","fixture principle","fixture fit",sector="architecture" if i%2 else "fashion",screenshot=self.image("source-"+str(i)),reference_use="inspiration" if i<6 else "avoid",search_scope="global",search_query=f"fixture distinct query {i}",search_language="en")
            self.record_fixture_channels(doc)
        elif rule=="experience-plan":
            doc=self.experience_plan()
        elif rule=="concepts":
            ref=runner.design_contract.previous(r,"picasso.references")
            ids=[x["id"] for x in ref["sources"]]
            doc={"brief":{"objective":"fixture objective","audience":"fixture audience","primary_task":"fixture task","brand_context":"fixture context","style_intent":"fixture visual intent","visual_ambition":"fixture specific visual impact","style_origin":"research","scope":"fixture scope","critical_views":[{"id":"home","purpose":"fixture main"},{"id":"detail","purpose":"fixture detail"}]},"two_concepts_reason":"fixture reason","recommendation":"a","recommendation_reason":"fixture reason","rejected_generic_patterns":"fixture critique","concepts":[]}
            for c in ("a","b"):
                doc["concepts"].append({"id":c,"name":c,"brand_specific_idea":c+" idea","business_fit":"fixture","tradeoffs":"fixture","emotional_intent":c+" emotion","signature_moment":c+" signature","ambition_test":c+" observable test",**{k:c+" "+k for k in runner.design_contract.FIELDS},"reference_to_decisions":[{"source_id":rid,"principle":"fixture","decision":"fixture"} for rid in (ids[0],ids[3],ids[4])]})
        elif rule=="motion-direction":
            doc={"moments":[{"concept_id":c,"approach":"motion" if c=="a" else "stillness","experience_moment":c+" moment","behavior":"fixture behavior","task_value":"fixture task","reduced_motion_plan":"fixture alternative","rationale":"fixture rationale"} for c in ("a","b")]}
        elif rule=="artboards":
            doc={"generation_method":"local-artboards","capability_note":"fixture, no generator","review_method":"fixture","unresolved_material_visual_defects":[],"studies":[{"concept_id":c,"image":self.image(c+"-study-"+str(i)),"composition":c+" composition "+str(i),"decision":"selected" if i==0 else "rejected","reason":"fixture reason"} for c in ("a","b") for i in range(2)],"artboards":[{"concept_id":c,"image":self.image(c+"-artboard"),"visual_hypothesis":"fixture","imagery_plan":"fixture","reference_comparison":"fixture","review_findings":"fixture","creative_ambition_check":"fixture","signature_moment_visible":"fixture","ambition_met":True,"changes":"fixture","decision":"ready"} for c in ("a","b")]}
        elif rule=="focused-variants":
            doc={"concept_id":"a","target":"fixture target","hypothesis":"fixture hypothesis","review_method":"fixture","decision_reason":"fixture reason","selected":"v1","variants":[{"id":v,"image":self.image(v+"-variant"),"meaningful_difference":v+" difference","observed_tradeoff":"fixture"} for v in ("v1","v2")]}
        elif rule=="motion-review":
            doc={"unresolved_material_visual_defects":[],"moments":[{"concept_id":c,"approach":"motion" if c=="a" else "stillness","observed_behavior":"fixture","task_check":"fixture","reduced_motion_observation":"fixture","review_findings":"fixture","changes":"fixture","reduced_motion_verified":True,"captures":[self.image(c+"-motion-"+str(i)) for i in range(2 if c=="a" else 1)]} for c in ("a","b")]}
        elif rule=="pre-live-review":
            doc={"review_method":"fixture","unresolved_material_visual_defects":[],"renders":[{"concept_id":c,"desktop_screenshot":self.image(c+"-review-desktop"),"mobile_screenshot":self.image(c+"-review-mobile"),"artboard_comparison":"fixture","reference_comparison":"fixture","brand_specific_strength":"fixture","genericity_check":"fixture","creative_ambition_check":"fixture","signature_moment_observed":"fixture","ambition_met":True,"changes":"fixture","decision":"ready",**self.experience_review()} for c in ("a","b")]}
        elif rule=="live-ready":
            sk=self.base/"SKILL.md";sk.write_text("fixture, never executed")
            doc={"provider_version":"fixture","skill_path":str(sk),"runtime_path":str(self.evidence),"live_reference_path":str(self.evidence),"probe_command":"fixture","probe_result":"synthetic","host":"Codex","browser_capability":"fixture","poll_capability":"fixture","network_readiness":"fixture","runtime_verified":True}
        elif rule=="live":
            doc={"page_url":"http://127.0.0.1:8000","provider_version":"fixture","boot_command":"fixture","boot_result":"fixture","poll_event":"synthetic","operator_action":"accepted","selection":"fixture","operator_preview_access":"fixture","overlay_observed":True,"poll_observed":True,"overlay_screenshot":self.image("overlay"),**self.live_connection()}
        elif rule=="renders":
            doc={"critique_method":"fixture","brand_specific_strength":"fixture","generic_patterns_rejected":"fixture","critical_flow_check":"fixture","preview_url":"http://127.0.0.1:8000","preview_access_evidence":"fixture","preview_reachable":True,"unresolved_material_visual_defects":[],"renders":[{"concept_id":c,"desktop_screenshot":self.image(c+"desktop"),"mobile_screenshot":self.image(c+"mobile"),"visual_observation":"fixture","critical_views":[{"view_id":v,"desktop_screenshot":self.image(c+v+"desktop"),"mobile_screenshot":self.image(c+v+"mobile"),"visual_observation":"fixture"} for v in ("home","detail")],**self.experience_review()} for c in ("a","b")]}
        dest=self.base/(sid+".json");dest.write_text(json.dumps(doc));return dest
    def finish(self,r,sid,outcome="verified"):
        st=runner.item(r,sid)
        artifact=self.design_evidence(r,sid) if outcome=="verified" else self.evidence
        runner.finish(r,sid,st["lease"],outcome,artifact,"Fixture outcome",self.base,usage=self.usage(r,sid) if st["spec"]["director"]=="picasso" else None)
    def advance(self,r,d):
        while True:
            stages=[sid for sid in runner.report(r)["ready"] if runner.item(r,sid)["spec"]["director"]==d and not runner.item(r,sid)["spec"].get("gate")]
            if not stages:break
            for sid in stages:
                self.take(r,sid);self.finish(r,sid)
    def test_full_gates_and_stack(self):
        r=runner.new_run(M,"full","undecided","deep",[])
        with self.assertRaises(ValueError):runner.approve_design(r,"premature")
        with self.assertRaises(ValueError):runner.confirm_stack(r,M,"payload","premature")
        self.preflight(r,"sherlock");self.advance(r,"sherlock")
        self.preflight(r,"picasso");self.advance(r,"picasso")
        self.assertEqual(runner.report(r)["ready"],["picasso.approval"])
        with self.assertRaises(ValueError):self.take(r,"picasso.approval")
        runner.approve_design(r,"Fixture operator approved B")
        runner.confirm_stack(r,M,"payload","Fixture operator chose payload")
        self.assertIn("macgyver.payload",r["stages"])
        self.assertNotIn("macgyver.wp",r["stages"])
        self.preflight(r,"macgyver");self.advance(r,"macgyver")
        self.preflight(r,"inspector");self.advance(r,"inspector")
        self.assertEqual(runner.report(r)["status"],"complete")
        runner.retry(r,"picasso.prototype","Fixture changed design")
        self.assertEqual(r["stages"]["picasso.approval"]["status"],"pending")
        self.assertEqual(r["stages"]["sherlock.brief"]["status"],"verified")
        self.assertNotIn("macgyver.target",runner.report(r)["ready"])
    def test_parallel_audits_and_limits(self):
        r=runner.new_run(M,"review","custom","deep",[],parallel=2)
        self.preflight(r,"inspector")
        self.take(r,"inspector.baseline");self.finish(r,"inspector.baseline")
        self.take(r,"inspector.functional");self.take(r,"inspector.accessibility")
        with self.assertRaises(ValueError):self.take(r,"inspector.security")
        self.finish(r,"inspector.functional");self.finish(r,"inspector.accessibility","limited")
        self.advance(r,"inspector")
        self.assertEqual(runner.report(r)["status"],"complete-with-limitations")
    def test_discovery_parallel_join_and_timing(self):
        r=runner.new_run(M,"studio","undecided","deep",[],parallel=3)
        self.preflight(r,"sherlock")
        for sid in ("sherlock.brief","sherlock.context"):
            self.take(r,sid);self.finish(r,sid)
        self.assertEqual(set(runner.report(r)["ready"]),{"sherlock.market","sherlock.search"})
        self.take(r,"sherlock.market");self.take(r,"sherlock.search")
        self.finish(r,"sherlock.search")
        self.take(r,"sherlock.ai-visibility");self.finish(r,"sherlock.ai-visibility")
        self.assertFalse(runner.ready(r,"sherlock.content"))
        self.finish(r,"sherlock.market");self.take(r,"sherlock.content");self.finish(r,"sherlock.content")
        self.preflight(r,"picasso")
        self.assertEqual(set(runner.report(r)["ready"]),{"picasso.references","picasso.live-ready"})
        self.take(r,"picasso.references");self.take(r,"picasso.live-ready")
        self.finish(r,"picasso.live-ready")
        self.assertFalse(runner.ready(r,"picasso.ux"))
        self.finish(r,"picasso.references")
        self.assertTrue(runner.ready(r,"picasso.ux"))
        status=runner.report(r)
        self.assertGreaterEqual(status["wall_seconds"],0)
        self.assertEqual(set(status["stage_seconds"]),set(r["stages"]))
        self.assertGreaterEqual(status["stage_seconds"]["picasso.references"],0)
        runner.retry(r,"sherlock.market","fixture re-evaluate market")
        self.assertEqual(r["stages"]["sherlock.search"]["status"],"verified")
        self.assertEqual(r["stages"]["sherlock.content"]["status"],"pending")

    def test_strict_claim_hashes_all_required_skills_once_and_rechecks_next_claim(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        self.preflight(r,"picasso")
        with patch.object(lib,"digest",wraps=lib.digest) as digest:
            self.take(r,"picasso.references")
            self.assertEqual(digest.call_count,len(r["preflight"]["picasso"]["dependencies"]))
        self.finish(r,"picasso.references")
        # Even a skill used only later must be rehashed on the very next claim.
        changed=r["preflight"]["picasso"]["dependencies"]["taste"]["approved"]["entrypoint"]
        Path(changed).write_text("changed fixture")
        with self.assertRaises(ValueError):self.take(r,"picasso.live-ready")

    def test_delegation_recovery_and_retry(self):
        r=runner.new_run(M,"design","undecided","deep",[],parallel=2)
        self.preflight(r,"picasso")
        sid="picasso.references";self.take(r,sid)
        runner.delegate(r,sid,"fixture-task","fixture-native-agent","Read-only evidence")
        with self.assertRaises(ValueError):runner.delegate(r,sid,"another","fixture-agent","Read-only")
        with self.assertRaises(ValueError):self.finish(r,sid)
        with self.assertRaises(ValueError):runner.recover(r,sid,"interrupted")
        runner.collect(r,"fixture-task","cancelled","Fixture stopped",None,self.base)
        runner.recover(r,sid,"Fixture confirmed stopped")
        runner.retry(r,sid,"Retry after interruption")
        self.take(r,sid)
        with self.assertRaises(ValueError):runner.finish(r,sid,"bad-lease","verified",self.evidence,"wrong owner",self.base)
        self.finish(r,sid)
        self.assertEqual(runner.report(r)["ready"],["picasso.live-ready"])
    def test_fallback_required_and_corrupt_evidence(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        with self.assertRaises(ValueError):self.take(r,"picasso.references")
        self.preflight(r,"picasso")
        with self.assertRaises(ValueError):runner.claim(r,"picasso.references","main",{"emil-ui-research":"manual substitute"})
        self.take(r,"picasso.references");self.finish(r,"picasso.references")
        self.take(r,"picasso.live-ready");self.finish(r,"picasso.live-ready")
        self.take(r,"picasso.ux");self.finish(r,"picasso.ux")
        Path(r["stages"]["picasso.references"]["artifact"]["path"]).write_text("tampered")
        self.assertFalse(runner.ready(r,"picasso.creative"))

    def test_strict_design_rejects_plain_html_and_unapproved_fallback(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        self.preflight(r,"picasso");s=self.take(r,"picasso.references")
        with self.assertRaises(ValueError):runner.finish(r,"picasso.references",s["lease"],"verified",self.evidence,"plain report",self.base)
        with self.assertRaises(ValueError):runner.finish(r,"picasso.references",s["lease"],"limited",self.evidence,"fallback",self.base)
        with self.assertRaises(ValueError):
            runner.finish(r,"picasso.references",s["lease"],"limited",self.evidence,"Missing browser",self.base,"Fixture operator approved reduced coverage")
        with self.assertRaises(ValueError):
            runner.finish(r,"picasso.references",s["lease"],"verified",self.design_evidence(r,"picasso.references"),"Missing usage",self.base)
        self.finish(r,"picasso.references")
        self.assertIn("picasso.live-ready",runner.report(r)["ready"])

    def test_picasso_blocks_if_any_later_skill_missing_or_stale(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        self.preflight(r,"picasso")
        deps=r["preflight"]["picasso"]["dependencies"]
        old=deps["taste"]
        for status in ("unavailable","pending-review","approved-stale","update-pending-review","external-setup"):
            deps["taste"]={"status":status}
            with self.assertRaises(ValueError):self.take(r,"picasso.references")
        deps["taste"]=old
        r["preflight"]["picasso"]["offline"]=True
        with self.assertRaises(ValueError):self.take(r,"picasso.references")
        r["preflight"]["picasso"]["offline"]=False
        self.take(r,"picasso.references")

    def test_native_external_evidence(self):
        b=self.base/"native";b.mkdir()
        entry=b/"SKILL.md";entry.write_text("---\nname: impeccable\n---\nfixture")
        rec={"status":"external-setup","upstream_commit":"fixture-commit","repo":"pbakaus/impeccable","name":"impeccable"}
        path=self.base/"external.json"
        doc={"repo":rec["repo"],"upstream_commit":rec["upstream_commit"],"reviewed":True,
             "version":"fixture","verification":"synthetic fixture","authorization":"fixture",
             "entrypoint":str(entry),"distribution_path":str(b)}
        path.write_text(json.dumps(doc))
        self.assertEqual(runner.external_evidence(rec,path)["sha256"],lib.digest(b))
        doc["reviewed"]=False;path.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):runner.external_evidence(rec,path)


    def test_live_requires_actual_overlay_and_operator_action(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        example={"page_url":"https://example.com","provider_version":"fixture","boot_command":"fixture","boot_result":"fixture","poll_event":"fixture","operator_preview_access":"fixture","operator_action":"accepted","selection":"fixture","overlay_observed":True,"poll_observed":True,"overlay_screenshot":self.image("fixture")}
        p=self.base/"live.json";p.write_text(json.dumps(example))
        with self.assertRaises(ValueError):runner.design_contract.validate("live",p,r)
        example["page_url"]="http://127.0.0.1:8000";example["overlay_observed"]=False;p.write_text(json.dumps(example))
        with self.assertRaises(ValueError):runner.design_contract.validate("live",p,r)
        example["overlay_observed"]=True;example["operator_action"]="waiting";p.write_text(json.dumps(example))
        with self.assertRaises(ValueError):runner.design_contract.validate("live",p,r)

    def test_generic_concepts_and_duplicated_screenshots_rejected(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        self.preflight(r,"picasso")
        p=self.design_evidence(r,"picasso.references")
        doc=json.loads(p.read_text())
        for s in doc["sources"]:s["screenshot"]=doc["sources"][0]["screenshot"]
        p.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):runner.design_contract.validate("references",p,r)
        for sid in ("picasso.references","picasso.live-ready","picasso.ux"):
            self.take(r,sid);self.finish(r,sid)
        p=self.design_evidence(r,"picasso.creative");doc=json.loads(p.read_text())
        for k in runner.design_contract.FIELDS:doc["concepts"][1][k]=doc["concepts"][0][k]
        p.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):runner.design_contract.validate("concepts",p,r)

    def test_unreachable_preview_rejected(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        p=self.design_evidence(r,"picasso.visual-qa");doc=json.loads(p.read_text())
        doc["preview_reachable"]=False;p.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):runner.design_contract.validate("renders",p,r)

    def test_studio_stops_at_design_approval_and_never_implements(self):
        r=runner.new_run(M,"studio","undecided","deep",[])
        self.assertEqual(list(r["stages"])[0],"sherlock.brief")
        self.assertEqual(list(r["stages"])[-1],"picasso.approval")
        self.assertFalse(any(k.startswith(("macgyver.","inspector.")) for k in r["stages"]))
        self.preflight(r,"sherlock");self.advance(r,"sherlock")
        self.preflight(r,"picasso");self.advance(r,"picasso")
        runner.approve_design(r,"Fixture operator approved")
        self.assertEqual(runner.report(r)["status"],"complete")

    def test_project_specific_brief_and_all_view_evidence(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        self.preflight(r,"picasso")
        for sid in ("picasso.references","picasso.live-ready","picasso.ux"):
            self.take(r,sid);self.finish(r,sid)
        p=self.design_evidence(r,"picasso.creative");doc=json.loads(p.read_text())
        doc["brief"]["style_origin"]="global preset";p.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):runner.design_contract.validate("concepts",p,r)
        p=self.design_evidence(r,"picasso.creative");doc=json.loads(p.read_text())
        doc["brief"]["critical_views"].pop();p.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):runner.design_contract.validate("concepts",p,r)
        self.take(r,"picasso.creative");self.finish(r,"picasso.creative")
        p=self.design_evidence(r,"picasso.visual-qa");doc=json.loads(p.read_text())
        doc["renders"][0]["critical_views"].pop();p.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):runner.design_contract.validate("renders",p,r)

    def test_artboards_and_pre_live_review_reject_unready_duplicate_or_missing(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        self.preflight(r,"picasso")
        for sid in ("picasso.references","picasso.live-ready","picasso.ux","picasso.creative","picasso.motion-direction"):
            self.take(r,sid);self.finish(r,sid)
        self.assertFalse(runner.ready(r,"picasso.prototype"))
        p=self.design_evidence(r,"picasso.visual-exploration");d=json.loads(p.read_text())
        d["artboards"][1]["image"]=d["artboards"][0]["image"];p.write_text(json.dumps(d))
        with self.assertRaises(ValueError):runner.design_contract.validate("artboards",p,r)
        p=self.design_evidence(r,"picasso.visual-exploration");d=json.loads(p.read_text())
        d["studies"].pop();p.write_text(json.dumps(d))
        with self.assertRaises(ValueError):runner.design_contract.validate("artboards",p,r)
        p=self.design_evidence(r,"picasso.visual-exploration");d=json.loads(p.read_text())
        d["artboards"][0]["ambition_met"]=False;p.write_text(json.dumps(d))
        with self.assertRaises(ValueError):runner.design_contract.validate("artboards",p,r)
        self.take(r,"picasso.visual-exploration");self.finish(r,"picasso.visual-exploration")
        self.take(r,"picasso.prototype");self.finish(r,"picasso.prototype")
        self.assertFalse(runner.ready(r,"picasso.live"))
        for sid in ("picasso.alternative-prototypes","picasso.motion"):
            self.take(r,sid)
            if sid=="picasso.alternative-prototypes":
                p=self.design_evidence(r,sid);d=json.loads(p.read_text())
                d["variants"][1]["image"]=d["variants"][0]["image"];p.write_text(json.dumps(d))
                with self.assertRaises(ValueError):runner.design_contract.validate("focused-variants",p,r)
            if sid=="picasso.motion":
                p=self.design_evidence(r,sid);d=json.loads(p.read_text())
                d["moments"][0]["captures"][1]=d["moments"][0]["captures"][0];p.write_text(json.dumps(d))
                with self.assertRaises(ValueError):runner.design_contract.validate("motion-review",p,r)
                p=self.design_evidence(r,sid);d=json.loads(p.read_text())
                d["moments"][0]["approach"]="stillness";p.write_text(json.dumps(d))
                with self.assertRaises(ValueError):runner.design_contract.validate("motion-review",p,r)
            self.finish(r,sid)
        p=self.design_evidence(r,"picasso.critique");d=json.loads(p.read_text())
        d["renders"][0]["decision"]="reject";p.write_text(json.dumps(d))
        with self.assertRaises(ValueError):runner.design_contract.validate("pre-live-review",p,r)
        p=self.design_evidence(r,"picasso.critique");d=json.loads(p.read_text())
        d["renders"][0]["ambition_met"]=False;p.write_text(json.dumps(d))
        with self.assertRaises(ValueError):runner.design_contract.validate("pre-live-review",p,r)
        self.take(r,"picasso.critique");self.finish(r,"picasso.critique")
        self.assertTrue(runner.ready(r,"picasso.live"))

    def test_commerce_architecture_requires_real_market_tasks_not_just_home(self):
        plan=self.experience_plan(commerce=True)
        runner.design_contract.validate_experience_plan(plan)
        d=json.loads(json.dumps(plan));d["views"]=[v for v in d["views"] if v["role"]!="checkout-entry"]
        with self.assertRaises(ValueError):runner.design_contract.validate_experience_plan(d)
        d=json.loads(json.dumps(plan));d["journeys"]=[j for j in d["journeys"] if j["kind"]!="cart-update"]
        with self.assertRaises(ValueError):runner.design_contract.validate_experience_plan(d)
        d=json.loads(json.dumps(plan));d["views"][0]["claim_ids"]=["made-up-date"]
        with self.assertRaises(ValueError):runner.design_contract.validate_experience_plan(d)
        d=json.loads(json.dumps(plan));d["transactions_simulated"]=False
        with self.assertRaises(ValueError):runner.design_contract.validate_experience_plan(d)
        partial=self.experience_plan();partial["project_kind"]="commerce";partial["scope_kind"]="partial";partial["scope_exclusions"]="Only landing page and product view"
        runner.design_contract.validate_experience_plan(partial)
        runner.design_contract.validate_experience_plan(self.experience_plan()) # no e-commerce template for other products

    def test_copy_and_journey_regressions_block_both_reviews(self):
        plan=self.experience_plan(commerce=True)
        valid=self.experience_review(plan)
        runner.design_contract.validate_experience_review(valid,plan)
        for modify in (
            lambda d:d["copy_review"].update(unresolved_claims=["unverified shipping"]),
            lambda d:d["copy_review"].update(internal_placeholder_visible=True),
            lambda d:d["copy_review"].update(ready=False),
            lambda d:d["copy_review"].update(checked_fact_ids=[]),
            lambda d:d["copy_review"]["samples"].pop(),
            lambda d:d["journey_checks"].pop(),
            lambda d:d["journey_checks"][0]["steps"][1].update(passed=False),
            lambda d:d["journey_checks"][0].update(evidence="/not/an/actual/file"),
            lambda d:d.update(unresolved_material_functional_defects=["cart loses items"]),
        ):
            changed=json.loads(json.dumps(valid));modify(changed)
            with self.assertRaises(ValueError):runner.design_contract.validate_experience_review(changed,plan)
        r=runner.new_run(M,"design","undecided","deep",[])
        self.preflight(r,"picasso")
        # Full fixture execution already covers success through pre-Live and final QA.
        self.advance(r,"picasso")
        for sid,rule in (("picasso.critique","pre-live-review"),("picasso.visual-qa","renders")):
            p=self.design_evidence(r,sid);d=json.loads(p.read_text());d["renders"][0]["journey_checks"].pop();p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):runner.design_contract.validate(rule,p,r)

    def test_live_requires_serviced_roundtrip_and_terminal_cleanup(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        p=self.design_evidence(r,"picasso.live");valid=json.loads(p.read_text())
        runner.design_contract.validate("live",p,r)
        # Native generation and accept can use the same session identifier.
        d=json.loads(json.dumps(valid));d["handled_events"][1]["event_id"]=d["handled_events"][0]["event_id"];p.write_text(json.dumps(d))
        runner.design_contract.validate("live",p,r)
        for modify in (
            lambda d:d.update(poll_mode="background"),
            lambda d:d.update(app_opened_url="http://127.0.0.1:8001"),
            lambda d:d.update(pending_events_resolved=False),
            lambda d:d.update(source_persistence_verified=False),
            lambda d:d["handled_events"][0].update(poll_rearmed=False),
            lambda d:d.update(handled_events=[d["handled_events"][-1]]),
            lambda d:d["handled_events"].pop(),
            lambda d:d.update(poll_service_evidence="/not/an/actual/file"),
        ):
            d=json.loads(json.dumps(valid));modify(d);p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):runner.design_contract.validate("live",p,r)
        # User may decline editing; don't claim edits worked, but actual native exit proves a real event.
        d=json.loads(json.dumps(valid));d.update(operator_action="finished",handled_events=[d["handled_events"][-1]],edit_test_declined=True,edit_test_decline_reason="fixture explicit operator choice")
        p.write_text(json.dumps(d));runner.design_contract.validate("live",p,r)

    def test_content_specialists_deep_only_and_reuse_studio_registry(self):
        def selected(depth):
            plan=lib.make_plan(M,"design","undecided",depth,[])
            return next(s["skills"] for s in plan["stages"] if s["id"]=="picasso.ux")
        self.assertIn("content-strategy",selected("deep"))
        self.assertIn("product-marketing",selected("deep"))
        self.assertNotIn("content-strategy",selected("quick"))
        self.assertEqual(len(lib.make_plan(M,"studio","undecided","deep",[])["skills"]),19)

    def test_design_routes_default_creative_features_only_for_substantial_or_requested(self):
        deep=lib.make_plan(M,"design","undecided","deep",[])
        quick=lib.make_plan(M,"design","undecided","quick",[])
        explicit=lib.make_plan(M,"design","undecided","quick",["live"])
        def stage(plan):return {s["id"] for s in plan["stages"]}
        self.assertIn("picasso.live",stage(deep));self.assertNotIn("picasso.live",stage(quick));self.assertIn("picasso.live",stage(explicit))
        self.assertEqual(set(deep["effective_features"]),{"live","motion","variants"})
        self.assertEqual(quick["effective_features"],[])
        for sid in ("picasso.motion-direction","picasso.motion","picasso.alternative-prototypes"):
            self.assertIn(sid,stage(deep));self.assertNotIn(sid,stage(quick))
        self.assertNotIn("components",deep["skills"])
        self.assertIn("components",lib.make_plan(M,"design","undecided","deep",["components"])["effective_features"])

    def test_creative_brief_selects_only_research_and_concept_skills(self):
        plan=lib.make_plan(M,"creative-brief","undecided","deep",[])
        self.assertEqual([s["id"] for s in plan["stages"]],
                         ["picasso.references","picasso.ux","picasso.creative"])
        self.assertEqual(set(plan["skills"]),{"emil-ui-research","ui-ux-pro-max","product-marketing",
                                             "content-strategy","idea-refine","taste"})
        self.assertEqual(plan["effective_features"],[])
        self.assertTrue(all("design_evidence" not in s and "gate" not in s for s in plan["stages"]))
        self.assertTrue(all(s["output"] == "One creative brief / portable prompt handoff" for s in plan["stages"]))
        quick=lib.make_plan(M,"creative-brief","undecided","quick",[])
        self.assertNotIn("content-strategy",quick["skills"])
        motion=lib.make_plan(M,"creative-brief","undecided","deep",["motion"])
        self.assertEqual(motion["stages"][-1]["id"],"picasso.motion-direction")
        self.assertIn("emil-design-eng",motion["skills"])
        self.assertNotIn("emil-review-animations",motion["skills"])
        self.assertNotIn("impeccable",motion["skills"])
        for feature in set(lib.FEATURES)-{"motion"}:
            with self.assertRaisesRegex(ValueError,"Creative brief supports only"):
                lib.make_plan(M,"creative-brief","undecided","deep",[feature])

    def test_creative_brief_does_not_start_tracked_production_or_design(self):
        with self.assertRaisesRegex(ValueError,"Creative brief is lightweight"):
            runner.new_run(M,"creative-brief","undecided","deep",[])
        cases=lib.read_json(ROOT/"evals/cases.json")
        for case in cases:
            result=benchmark.plan(case,self.base)
            if case["mode"]=="creative-brief":
                self.assertIn("$brainwhisk-picasso",result["brainwhisk"][-1])
        self.assertIn("prototype-fidelity",{c["id"] for c in cases})

class InstallerTests(Fixture):
    def test_install_remove_and_isolation(self):
        target=self.base/"skills"
        self.assertEqual(len(install.install(target,dry=True)),8)
        self.assertFalse(target.exists())
        install.install(target,roles=["picasso"])
        self.assertEqual((target/"brainwhisk").resolve(),ROOT)
        self.assertIn("**design**",(target/"brainwhisk-picasso"/"SKILL.md").read_text())
        install.install(target)
        self.assertEqual(len(list(target.iterdir())),8)
        install.install(target,roles=["picasso"],remove=True)
        self.assertTrue((target/"brainwhisk").is_symlink())
        install.install(target,remove=True)
        self.assertEqual(list(target.iterdir()),[])
    def test_modified_wrapper_preserved(self):
        target=self.base/"skills";install.install(target,roles=["picasso"])
        entry=target/"brainwhisk-picasso";entry.unlink();entry.mkdir()
        path=entry/"SKILL.md";path.write_text("user customization")
        with self.assertRaises(ValueError):install.install(target)
        with self.assertRaises(ValueError):install.install(target,roles=["picasso"],remove=True)
        self.assertEqual(path.read_text(),"user customization")

class ProviderTests(Fixture):
    class Fake:
        version="1.0.0"
        def latest(self,pkg):return self.version
        def stage(self,spec,version,dest):
            binary=dest/"node_modules"/".bin"/spec["bin"]
            binary.parent.mkdir(parents=True)
            binary.write_text("fixture, never executed "+version)
    def test_approval_update_rollback_and_tamper(self):
        fake=self.Fake();key="playwright-mcp";spec=P[key]
        a=providers.prepare(self.base,key,spec,fake)
        self.assertEqual(a["status"],"pending-review")
        with self.assertRaises(ValueError):providers.activation(self.base,key,spec,self.base)
        with self.assertRaises(ValueError):providers.approve(self.base,key,spec,"1.0.0","wrong hash")
        providers.approve(self.base,key,spec,"1.0.0",a["candidate"]["sha256"])
        self.assertEqual(providers.prepare(self.base,key,spec,fake)["status"],"approved-current")
        fake.version="2.0.0"
        b=providers.prepare(self.base,key,spec,fake)
        self.assertEqual(b["status"],"update-pending-review")
        self.assertIn("1.0.0",providers.activation(self.base,key,spec,self.base)["argv"][-2])
        providers.approve(self.base,key,spec,"2.0.0",b["candidate"]["sha256"])
        providers.approve(self.base,key,spec,"1.0.0",None,rollback=True)
        fn=Path(a["candidate"]["path"])/"node_modules"/".bin"/spec["bin"]
        fn.write_text("tampered")
        with self.assertRaises(ValueError):providers.activation(self.base,key,spec,self.base)
    def test_unsafe_registry_and_symlink(self):
        lock={"lockfileVersion":3,"packages":{"node_modules/a":{"resolved":"https://registry.npmjs.org/a/-/a.tgz","integrity":"sha512-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=="}}}
        providers.validate_lock(lock)
        lock["packages"]["node_modules/a"]["resolved"]="https://example.com/a.tgz"
        with self.assertRaises(ValueError):providers.validate_lock(lock)
        p=self.base/"root";p.mkdir();(p/"escape").symlink_to(self.evidence)
        with self.assertRaises(ValueError):providers.tree_hash(p)

class ResearchTests(Fixture):
    def test_batch_evidence_is_atomic_and_uses_same_validation(self):
        d=research.new_research("fixture")
        def row(alias,url):
            return {"alias":alias,"url":url,"category":"adjacent","kind":"visual","sector":"fixture","observation":"fixture","principle":"fixture","fit":"fixture","screenshot":self.image(alias),"reference_use":"inspiration","search_scope":"global","search_query":"fixture query","search_language":"en"}
        batch={"sources":[row("a","https://first.example.com"),row("b","https://second.example.com")],"channels":[{"channel":"awwwards","status":"inspected","query":"fixture query","note":"fixture observation","source_ids":["a","b"]}]}
        out=research.add_batch(d,self.base,batch)
        self.assertEqual(len(d["sources"]),2)
        self.assertEqual(d["channels"]["awwwards"]["source_ids"],[out["aliases"]["a"],out["aliases"]["b"]])
        old=json.dumps(d,sort_keys=True);copies=set((self.base/"screenshots").iterdir())
        with self.assertRaises(ValueError):research.add_batch(d,self.base,{"sources":[row("c","https://third.example.com"),row("d","http://127.0.0.1/private")]})
        self.assertEqual(json.dumps(d,sort_keys=True),old)
        self.assertEqual(set((self.base/"screenshots").iterdir()),copies)
        self.assertTrue((self.base/"c.png").is_file())
        with self.assertRaises(ValueError):research.add_batch(d,self.base,{"channels":[{"channel":"godly","status":"inspected","query":"fixture","note":"fixture","source_ids":["nonexistent"]}]})
        self.assertEqual(json.dumps(d,sort_keys=True),old)

    def test_evidence_and_diversity(self):
        d=research.new_research("hotel","Greece","couples")
        self.assertTrue(any("Greece" in x["query"] for x in d["queries"]))
        self.assertEqual(research.coverage(d)["status"],"limited")
        shot=self.image("market-only")
        for i in range(3):
            research.add_source(d,self.base,f"https://hotel{i}.example.com","competitor","visual","fixture observation","principle","fit",screenshot=shot)
        self.assertEqual(research.coverage(d)["status"],"limited")
        # Six good local references still cannot substitute for global exploration.
        for i in range(6):
            research.add_source(d,self.base,f"https://other{i}.example.org","adjacent" if i<3 else "cross-industry","visual","fixture observation","principle","fit",sector=["architecture","fashion"][i%2],screenshot=self.image(f"local-{i}"),reference_use="inspiration",search_scope="local")
        verdict=research.coverage(d)
        self.assertEqual(verdict["status"],"limited")
        self.assertTrue(any("global" in g.lower() for g in verdict["gaps"]))
        # Positive international inspirations need no direct competitor references.
        d["sources"]=[]
        for i in range(12):
            research.add_source(d,self.base,f"https://international{i}.example.org","adjacent" if i<3 else "cross-industry","visual","fixture observation","principle","fit",sector=["architecture","fashion"][i%2],screenshot=self.image(f"global-{i}"),reference_use="inspiration" if i<6 else "avoid",search_scope="global",search_query=f"distinct actual query fixture {i}",search_language="en")
        self.assertEqual(research.coverage(d)["status"],"limited")  # missing channel audit
        self.record_fixture_channels(d)
        self.assertEqual(research.coverage(d)["status"],"coverage-met")
        self.assertEqual(research.coverage(d)["competitor_domains"],[])
        self.assertEqual(d["channels"]["pinterest"]["status"],"unavailable")
        with self.assertRaises(ValueError):research.record_channel(d,"awwwards","inspected","fixture","no capture")
        with self.assertRaises(ValueError):research.record_channel(d,"awwwards","not-relevant","fixture","skip core",alternative="fixture alternative")
        d["sources"][0]["reference_use"]="avoid"
        self.assertEqual(research.coverage(d)["status"],"limited")
        d["sources"][0]["reference_use"]="inspiration"
        Path(d["sources"][0]["screenshot"]["path"]).write_text("tampered")
        self.assertEqual(research.coverage(d)["status"],"limited")
        for url in ["http://127.0.0.1","http://192.168.1.1","http://test.local","file:///tmp/x","https://u:p@example.com"]:
            with self.assertRaises(ValueError):research.public_url(url)
        with self.assertRaises(ValueError):research.add_source(d,self.base,"https://example.com","seo","metric","foo","bar","baz")
        research.preference(d["feedback"],"avoid","generic tiles","weak hierarchy")
        self.assertEqual(len(d["feedback"]),1)

class BenchmarkTests(Fixture):
    def test_plan_no_execution(self):
        cases=lib.read_json(ROOT/"evals/cases.json")
        # Case format is deliberately stable for the CLI.
        case=cases[0]
        p=benchmark.plan(case,self.base)
        self.assertIn("codex",p["baseline"])
        self.assertIn("$brainwhisk",p["brainwhisk"][-1])

if __name__=="__main__":
    unittest.main()
