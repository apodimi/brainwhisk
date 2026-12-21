"""Offline behavior tests; no third-party code or network required."""
import copy
import importlib.util
import pathlib
import tempfile
import subprocess
import unittest

P = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("librarian", P/"tools/librarian.py")
lib = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)
M = lib.read_json(P/"skills.json")
A, B = "a"*40, "b"*40


class Fake:
    revision = A
    fail = False
    calls = 0

    def head(self, repo):
        if self.fail:
            raise OSError("network unavailable")
        return self.revision

    def snapshot(self, spec, sha, dest):
        self.calls += 1
        (dest/"SKILL.md").write_text(f"---\nname: {spec['name']}\ndescription: Fixture\n---\nRevision {sha}\n")


class LibrarianTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = pathlib.Path(self.tmp.name)
        self.source = Fake()
        self.plan = {"skills":["frontend-design"]}

    def tearDown(self):
        self.tmp.cleanup()

    def prep(self, offline=False):
        return lib.prepare(M,self.plan,self.state,self.source,offline)["dependencies"]["frontend-design"]

    def approve(self, c):
        return lib.select_revision(M,self.state,"frontend-design",c["commit"],c["sha256"])

    def test_batch_is_atomic(self):
        plan={"skills":["frontend-design","ui-ux-pro-max"]}
        data=lib.prepare(M,plan,self.state,self.source)["dependencies"]
        entries=[{"id":key,"commit":d["candidate"]["commit"],"sha256":d["candidate"]["sha256"]} for key,d in data.items()]
        bad=copy.deepcopy(entries);bad[-1]["sha256"]="wrong"
        with self.assertRaises(ValueError):lib.approve_batch(M,self.state,bad)
        self.assertFalse((self.state/"skills.lock.json").exists())
        self.assertEqual(len(lib.approve_batch(M,self.state,entries)),2)
        self.assertEqual(len(lib.read_json(self.state/"skills.lock.json")["active"]),2)

    def test_validate_and_routing(self):
        lib.validate(M)
        design = lib.make_plan(M,"design","undecided","deep",[])
        self.assertIn("frontend-design",design["skills"])
        self.assertNotIn("payload",design["skills"])
        self.assertIn("impeccable",design["skills"])
        full = lib.make_plan(M,"full","undecided","deep",[])
        self.assertTrue(full["deferred"])
        self.assertEqual(full["stages"][-1]["id"],"macgyver.target")
        wp = lib.make_plan(M,"dev","woocommerce","quick",[])
        self.assertIn("wordpress",wp["skills"])
        self.assertIn("woocommerce",wp["skills"])
        self.assertNotIn("payload",wp["skills"])
        self.assertNotIn("react-best-practices",wp["skills"])
        self.assertNotIn("wp-block-themes",wp["skills"])
        payload = lib.make_plan(M,"dev","payload","deep",[])
        self.assertIn("payload",payload["skills"])
        self.assertIn("react-best-practices",payload["skills"])
        self.assertNotIn("wordpress",payload["skills"])
        self.assertIn("product-marketing",lib.make_plan(M,"discovery","undecided","deep",[])["skills"])
        self.assertLess(lib.resolve(M["skills"],["ai-seo"]).index("product-marketing"),
                        lib.resolve(M["skills"],["ai-seo"]).index("ai-seo"))

    def test_cycle(self):
        m = copy.deepcopy(M)
        m["skills"]["product-marketing"]["depends_on"] = ["ai-seo"]
        with self.assertRaisesRegex(ValueError,"cycle"):
            lib.validate(m)

    def test_first_run_and_update_rollback(self):
        first = self.prep()
        self.assertEqual(first["status"],"pending-review")
        self.assertNotIn("approved",first)
        with self.assertRaises(ValueError):
            self.approve(dict(first["candidate"],sha256="wrong"))
        self.approve(first["candidate"])
        self.assertEqual(self.prep()["status"],"approved-current")
        self.assertEqual(self.source.calls,1)
        self.source.revision = B
        second = self.prep()
        self.assertEqual(second["status"],"update-pending-review")
        self.assertEqual(second["approved"]["commit"],A)
        self.approve(second["candidate"])
        self.assertEqual(self.prep()["approved"]["commit"],B)
        lib.select_revision(M,self.state,"frontend-design",A,rollback=True)
        self.assertEqual(self.prep()["approved"]["commit"],A)

    def test_offline_and_failure(self):
        self.assertEqual(self.prep(True)["status"],"unavailable-offline")
        self.approve(self.prep()["candidate"])
        self.assertEqual(self.prep(True)["status"],"approved-offline")
        self.source.fail = True
        self.assertEqual(self.prep()["status"],"approved-stale")

    def test_cache_integrity(self):
        first=self.prep()
        self.approve(first["candidate"])
        f=pathlib.Path(first["candidate"]["path"])/"SKILL.md"
        f.write_text(f.read_text()+"tampered")
        self.assertEqual(self.prep(True)["status"],"unavailable-offline")
        with self.assertRaises(ValueError):
            self.approve(first["candidate"])

    def test_identical_update_is_automatic(self):
        class Identical(Fake):
            def snapshot(self,spec,sha,dest):
                (dest/"SKILL.md").write_text(f"---\nname: {spec['name']}\ndescription: Fixture\n---\nSame content\n")
        self.source = Identical()
        self.approve(self.prep()["candidate"])
        self.source.revision=B
        self.assertEqual(self.prep()["status"],"approved-identical-update")
        self.assertEqual(self.prep()["approved"]["commit"],B)

    def test_external_not_executed(self):
        result=lib.prepare(M,{"skills":["impeccable"]},self.state,self.source)["dependencies"]["impeccable"]
        self.assertEqual(result["status"],"external-setup")
        self.assertEqual(self.source.calls,0)

    def test_actual_git_archive(self):
        repo=self.state/"fixture"
        repo.mkdir()
        def git(*args):
            return subprocess.check_output(["git","-C",str(repo),*args],stderr=subprocess.DEVNULL).decode().strip()
        git("init")
        skill=repo/"skills"/"frontend-design"
        skill.mkdir(parents=True)
        (skill/"SKILL.md").write_text("---\nname: frontend-design\ndescription: Fixture\n---\n")
        (repo/"LICENSE").write_text("Fixture license")
        git("add",".")
        git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","fixture")
        sha=git("rev-parse","HEAD")
        src=lib.GitSource()
        try:
            item=M["skills"]["frontend-design"]
            src.repos[(item["repo"],sha)] = repo
            dest=self.state/"extracted"
            dest.mkdir()
            src.snapshot(item,sha,dest)
            self.assertTrue(lib.valid_bundle(item,dest))
            self.assertEqual((dest/".upstream-LICENSE").read_text(),"Fixture license")
            (skill/"unsafe").symlink_to("/etc/passwd")
            git("add",".")
            git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","symlink")
            sha=git("rev-parse","HEAD")
            src.repos[(item["repo"],sha)]=repo
            rejected=self.state/"rejected"
            rejected.mkdir()
            with self.assertRaisesRegex(ValueError,"Non-regular"):
                src.snapshot(item,sha,rejected)
        finally:
            src.close()

    def test_bad_path(self):
        m=copy.deepcopy(M)
        m["skills"]["frontend-design"]["path"]="../escape"
        with self.assertRaises(ValueError):
            lib.validate(m)


if __name__=="__main__":
    unittest.main()
