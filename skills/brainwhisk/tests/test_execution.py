"""Offline regression fixtures; no model calls or third-party downloads."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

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

class RunnerTests(Fixture):
    def preflight(self,r,d):
        plan=lib.make_plan(M,d,r["stack"],r["depth"],r["features"])
        # All are unavailable in this offline fixture. Explicit fallbacks are tested.
        deps={k:{"status":"offline-missing"} for k in plan["skills"]}
        runner.set_preflight(r,d,{"plan":plan,"dependencies":deps})
    def take(self,r,sid):
        return runner.claim(r,sid,"main",{k:"Test-only verified fixture equivalent" for k in runner.item(r,sid)["spec"]["skills"]})
    def finish(self,r,sid,outcome="verified"):
        st=runner.item(r,sid)
        runner.finish(r,sid,st["lease"],outcome,self.evidence,"Fixture outcome",self.base)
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
        self.assertEqual(runner.report(r)["ready"],["picasso.ux"])
    def test_fallback_required_and_corrupt_evidence(self):
        r=runner.new_run(M,"design","undecided","deep",[])
        with self.assertRaises(ValueError):self.take(r,"picasso.references")
        self.preflight(r,"picasso")
        with self.assertRaises(ValueError):runner.claim(r,"picasso.references","main",{})
        self.take(r,"picasso.references");self.finish(r,"picasso.references")
        self.take(r,"picasso.ux");self.finish(r,"picasso.ux")
        Path(r["stages"]["picasso.references"]["artifact"]["path"]).write_text("tampered")
        self.assertFalse(runner.ready(r,"picasso.creative"))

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
        lock={"lockfileVersion":3,"packages":{"node_modules/a":{"resolved":"https://registry.npmjs.org/a/-/a.tgz","integrity":"sha512-fixture"}}}
        providers.validate_lock(lock)
        lock["packages"]["node_modules/a"]["resolved"]="https://example.com/a.tgz"
        with self.assertRaises(ValueError):providers.validate_lock(lock)
        p=self.base/"root";p.mkdir();(p/"escape").symlink_to(self.evidence)
        with self.assertRaises(ValueError):providers.tree_hash(p)

class ResearchTests(Fixture):
    def test_evidence_and_diversity(self):
        d=research.new_research("hotel","Greece","couples")
        self.assertTrue(any("Greece" in x["query"] for x in d["queries"]))
        self.assertEqual(research.coverage(d)["status"],"limited")
        shot=self.base/"fixture.png";shot.write_bytes(b"\x89PNG\r\n\x1a\nTEST-ONLY-HEADER")
        for i in range(3):
            research.add_source(d,self.base,f"https://hotel{i}.example.com","competitor","visual","fixture observation","principle","fit",screenshot=shot)
            research.add_source(d,self.base,f"https://other{i}.example.org","cross-industry","visual","fixture observation","principle","fit",sector=["architecture","fashion","fashion"][i],screenshot=shot)
        self.assertEqual(research.coverage(d)["status"],"coverage-met")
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
