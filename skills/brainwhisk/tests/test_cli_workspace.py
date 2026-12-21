"""Regression tests for the host setup / sandboxed runtime split."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import librarian as lib
import bootstrap
import cli
import runner

M=lib.read_json(ROOT/"skills.json")
A="a"*40
B="b"*40


class Fake:
    revision=A
    def head(self,repo):return self.revision
    def snapshot(self,spec,sha,dest):
        (dest/"SKILL.md").write_text("---\nname: "+spec["name"]+"\n---\n"+sha)
        for rel in spec.get("required_files",[]):
            path=dest/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_text("synthetic resource")
    def close(self):pass


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.home=self.base/"home";self.home.mkdir()
        self.project=self.base/"project";self.project.mkdir()
        self.env=patch.dict(os.environ,{"HOME":str(self.home)})
        self.env.start()
        self.plan={"skills":["frontend-design"]}
        self.source=Fake()

    def tearDown(self):
        self.env.stop();self.temp.cleanup()

    def stage(self,scope="global",approve=True):
        state,_=lib.dependency_state(self.project,scope,create=True)
        with lib.locked(state):
            rec=lib.prepare(M,self.plan,state,self.source,fresh=True)["dependencies"]["frontend-design"]
            if approve:
                c=rec["candidate"];lib.approve_batch(M,state,[{"id":"frontend-design","commit":c["commit"],"sha256":c["sha256"]}])
        return state

    def snapshot(self,path):
        return {p.relative_to(path).as_posix():p.read_bytes() for p in path.rglob("*") if p.is_file()}

    def test_runtime_reads_global_without_global_write_or_network(self):
        shared=self.stage()
        before=self.snapshot(shared)
        state=lib.open_project_state(self.project)
        normal_lock=lib.locked
        def project_locks(path):
            self.assertTrue(path.is_relative_to(self.project))
            return normal_lock(path)
        with patch.object(lib,"locked",side_effect=project_locks),patch.object(lib,"GitSource",side_effect=AssertionError("runtime attempted network")):
            r=bootstrap.runtime_preflight(M,self.plan,self.project,state,"global",source="cache")
            self.assertEqual(r["dependencies"]["frontend-design"]["status"],"approved-recent")
            with patch.object(sys,"argv",["runner.py","--project",str(self.project),"--dependency-source","cache","start","--mode","design","--depth","quick"]),contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(runner.main(),0)
                data=json.loads(out.getvalue());self.assertEqual(data["dependency_scope"],"global")
        self.assertEqual(before,self.snapshot(shared))
        self.assertTrue(Path(r["run_lock"]).is_relative_to(self.project))
        self.assertTrue((state/"executions"/data["id"]/"ledger.json").is_file())
        self.assertEqual((lib.workspace_root(self.project)/".gitignore").read_text(),"*\n")

    def test_global_store_can_be_filesystem_read_only(self):
        store=self.stage()
        dirs=[store,*[p for p in store.rglob("*") if p.is_dir()]]
        modes={p:p.stat().st_mode & 0o777 for p in dirs}
        try:
            for p in dirs:p.chmod(0o500)
            state=lib.open_project_state(self.project)
            report=bootstrap.runtime_preflight(M,self.plan,self.project,state,"global",source="cache")
            self.assertEqual(report["dependencies"]["frontend-design"]["status"],"approved-recent")
            self.assertTrue(Path(report["run_lock"]).is_file())
        finally:
            for path,mode in modes.items():path.chmod(mode)

    def test_runtime_missing_global_does_not_create_it(self):
        state=lib.open_project_state(self.project)
        report=bootstrap.runtime_preflight(M,self.plan,self.project,state,"global",source="cache")
        self.assertEqual(report["dependencies"]["frontend-design"]["status"],"setup-required")
        self.assertIn("recovery",report)
        self.assertFalse(lib.shared_state().exists())

    def test_missing_prerequisites_report_uses_direct_librarian_not_launcher(self):
        import shlex
        plan=lib.make_plan(M,"design","undecided","deep",["motion"])
        state=lib.open_project_state(self.project)
        report=bootstrap.runtime_preflight(M,plan,self.project,state,"global",source="cache")
        argv=shlex.split(report["recovery"]["prerequisite_command"])
        self.assertEqual(argv[0],"python3")
        self.assertTrue(argv[1].endswith("/tools/librarian.py"))
        self.assertEqual(argv[argv.index("--project")+1],str(self.project))
        self.assertEqual(argv[argv.index("--scope")+1],"global")
        self.assertEqual(argv[argv.index("--mode")+1],"design")
        self.assertIn("motion",argv)
        self.assertNotIn("--all",argv)
        self.assertFalse(lib.shared_state().exists())

    def test_expired_and_known_changed_and_tampered_never_current(self):
        shared=self.stage()
        heads=lib.read_json(shared/"heads.json")
        for value in heads.values():value["checked_at"]=0
        lib.atomic_json(shared/"heads.json",heads)
        self.assertEqual(lib.cached_prepare(M,self.plan,shared)["dependencies"]["frontend-design"]["status"],"approved-stale")
        self.source.revision=B
        lib.prepare(M,self.plan,shared,self.source,fresh=True,refresh=True)
        self.assertEqual(lib.cached_prepare(M,self.plan,shared)["dependencies"]["frontend-design"]["status"],"update-pending-review")
        lib.bundle_path(shared,"frontend-design",B).joinpath("SKILL.md").write_text("tampered")
        self.assertNotEqual(lib.cached_prepare(M,self.plan,shared)["dependencies"]["frontend-design"]["status"],"approved-recent")

    def test_explicit_project_setup_is_isolated_and_sticky(self):
        shared=self.stage("project")
        store,scope=lib.dependency_state(self.project,"auto")
        self.assertEqual(scope,"project");self.assertEqual(store,shared)
        self.assertEqual(lib.cached_prepare(M,self.plan,store)["dependencies"]["frontend-design"]["status"],"approved-recent")
        self.assertFalse(lib.shared_state().exists())
        other=self.base/"other";other.mkdir()
        self.assertEqual(lib.dependency_state(other,"auto")[1],"global")

    def test_workspace_refuses_symlink_or_insecure_checkout_state(self):
        root=lib.workspace_root(self.project)
        root.symlink_to(self.home,target_is_directory=True)
        with self.assertRaises((ValueError,OSError)):lib.open_project_state(self.project)
        root.unlink();root.mkdir(mode=0o755)
        with self.assertRaises(ValueError):lib.open_project_state(self.project)

    def test_repair_quarantines_only_corrupt_exact_managed_bundle(self):
        state=self.stage()
        path=lib.bundle_path(state,"frontend-design",A)
        path.joinpath("SKILL.md").write_text("corrupt")
        self.assertEqual(cli.quarantine_corrupt(state,self.plan,False),[])
        moved=cli.quarantine_corrupt(state,self.plan,True)
        self.assertEqual(len(moved),1);self.assertFalse(path.exists())
        self.assertEqual((Path(moved[0]["quarantine"])/"SKILL.md").read_text(),"corrupt")
        self.assertEqual(lib.prepare(M,self.plan,state,self.source,fresh=True)["dependencies"]["frontend-design"]["status"],"pending-review")

    def test_cli_launcher_is_scoped_and_never_overwrites(self):
        out=cli.install_cli(self.project,"global")
        path=Path(out["launcher"])
        self.assertTrue(path.is_file() and os.access(path,os.X_OK))
        self.assertEqual(cli.install_cli(self.project,"global")["launcher"],str(path))
        cli.install_cli(self.project,"global",remove=True);self.assertFalse(path.exists())
        path.write_text("unmanaged")
        with self.assertRaises(ValueError):cli.install_cli(self.project,"global")
        self.assertEqual(path.read_text(),"unmanaged")

    def test_runtime_native_registration_never_writes_shared_store(self):
        state=lib.open_project_state(self.project)
        saved={"scope":"user","distribution_path":"fixture"}
        bootstrap.remember_native(self.project,"impeccable",saved,state=state)
        self.assertEqual(bootstrap.native_records(self.project)["impeccable"],saved)
        self.assertFalse(lib.shared_state().exists())

    def test_full_studio_host_setup_to_runtime_with_synthetic_native(self):
        plan=lib.make_plan(M,"studio","undecided","deep",[])
        # Host preparation (fake upstream) and explicit fixture reviews.
        with patch.object(lib,"GitSource",return_value=self.source),patch.object(bootstrap,"stage_native"):
            report=cli.host_prepare(self.project,"global",plan)
        store=lib.shared_state()
        entries=[{"id":key,"commit":d["candidate"]["commit"],"sha256":d["candidate"]["sha256"]}
                 for key,d in report["dependencies"].items() if "candidate" in d]
        self.assertGreater(len(entries),10)
        with lib.locked(store):lib.approve_batch(M,store,entries)
        native=self.home/".agents/skills/impeccable";native.mkdir(parents=True)
        entry=native/"SKILL.md";entry.write_text("---\nname: impeccable\n---\nfixture")
        doc={"repo":"pbakaus/impeccable","upstream_commit":A,"version":"fixture",
             "reviewed":True,"verification":"synthetic fixture only",
             "authorization":"fixture","distribution_path":str(native),"entrypoint":str(entry)}
        evidence=self.base/"native.json";lib.atomic_json(evidence,doc)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["--project",str(self.project),"register-native","impeccable","--file",str(evidence),"--user-wide"]),0)
        with patch.object(lib,"GitSource",return_value=self.source):
            with patch.object(bootstrap.providers,"Npm",side_effect=AssertionError("reinstalling native")),contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(["--project",str(self.project),"studio","--legacy-cache"]),0)
                data=json.loads(out.getvalue())
        self.assertIn(data["run"]["id"],data["prompt"])
        self.assertEqual(data["run"]["dependency_scope"],"global")
        self.assertTrue(all(v["status"] in cli.READY for v in data["run"]["setup"]["dependencies"].values()))

    def test_legacy_state_address_unchanged(self):
        path=lib.open_project_state(self.project,legacy=True)
        self.assertEqual(path,lib.legacy_project_state(self.project))
        self.assertTrue(path.is_relative_to(self.home))
        self.assertFalse(lib.workspace_root(self.project).exists())


if __name__=="__main__":unittest.main()
