"""Standard Skills CLI fixtures; no network or third-party code execution."""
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
import installed
import bootstrap
import runner
import cli

M=lib.read_json(ROOT/"skills.json")


class InstalledTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        base=Path(self.tmp.name)
        self.home=base/"home";self.home.mkdir()
        self.project=base/"project";self.project.mkdir()
        self.env=patch.dict(os.environ,{"HOME":str(self.home),"XDG_STATE_HOME":""})
        self.env.start()
        self.state=lib.open_project_state(self.project)

    def tearDown(self):
        self.env.stop();self.tmp.cleanup()

    def install(self,key,scope="global",repo=None):
        spec=M["skills"][key];name=spec["name"]
        root=installed.skill_roots(self.project,scope)[0]/name
        root.mkdir(parents=True,exist_ok=True)
        (root/"SKILL.md").write_text(f"---\nname: {name}\n---\nFixture: {key}\n")
        for rel in spec.get("required_files",[]):
            dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text("resource fixture")
        path=installed.lock_path(self.project,scope)
        data=lib.read_json(path,{"version":3 if scope=="global" else 2,"skills":{}})
        entry={"source":repo or spec["repo"],"sourceType":"github","skillPath":spec["path"]+"/SKILL.md","commit":"a"*40}
        if scope=="project":entry["computedHash"]=installed.project_lock_hash(root,entry)
        else:entry["skillFolderHash"]="b"*40
        data["skills"][name]=entry
        lib.atomic_json(path,data)
        return root

    def native(self):
        root=self.home/".agents/skills/impeccable";root.mkdir(parents=True)
        entry=root/"SKILL.md";entry.write_text("---\nname: impeccable\n---\nFixture")
        doc={"repo":"pbakaus/impeccable","version":"4.0.0-fixture","reviewed":True,"authorization":"fixture authorization",
             "verification":"fixture runtime probe (not a real Impeccable installation)","distribution_path":str(root),"entrypoint":str(entry)}
        path=self.project/"native-fixture.json";lib.atomic_json(path,doc)
        return path,root

    def test_default_studio_uses_installed_skills_without_global_store_or_network(self):
        plan=lib.make_plan(M,"studio","undecided","deep",[])
        for key in plan["skills"]:
            if M["skills"][key]["kind"]=="git-skill":self.install(key)
        proof,_=self.native()
        # Explicit native evidence is verified using the installed distribution,
        # not a Git HEAD check or a staged package.
        rec=installed.inspect(M,plan,self.project)["dependencies"]["impeccable"]
        bootstrap.remember_native(self.project,"impeccable",runner.external_evidence(rec,proof,self.project),state=self.state)
        before={str(p):p.read_bytes() for p in self.home.rglob("*") if p.is_file()}
        with patch.object(lib,"GitSource",side_effect=AssertionError("network")),patch.object(bootstrap.providers,"Npm",side_effect=AssertionError("npm")):
            with patch.object(sys,"argv",["runner.py","--project",str(self.project),"start","--mode","studio"]),contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(runner.main(),0)
            result=json.loads(out.getvalue())
            self.assertEqual(result["dependency_source"],"installed")
            self.assertEqual(len(result["setup"]["dependencies"]),15)
            self.assertTrue(all(v["status"] in installed.READY for v in result["setup"]["dependencies"].values()))
            with patch.object(sys,"argv",["runner.py","--project",str(self.project),"prepare",result["id"],"sherlock"]),contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(runner.main(),0)
            with patch.object(sys,"argv",["runner.py","--project",str(self.project),"claim",result["id"],"sherlock.brief"]),contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(runner.main(),0)
            stage=json.loads(out.getvalue());self.assertEqual(stage["selected"]["interview-me"]["source"],"skills-cli")
        self.assertEqual(before,{str(p):p.read_bytes() for p in self.home.rglob("*") if p.is_file()})
        self.assertFalse(lib.shared_state().exists())

    def test_picasso_uses_exact_installed_path_and_blocks_changed_bytes(self):
        plan=lib.make_plan(M,"picasso","undecided","deep",[])
        for key in plan["skills"]:
            if M["skills"][key]["kind"]=="git-skill":self.install(key)
        path,native=self.native()
        report=bootstrap.runtime_preflight(M,plan,self.project,self.state,"global")
        rec=report["dependencies"]["impeccable"]
        self.assertEqual(rec["status"],"external-setup")
        rec.update(status="external-verified",approved=runner.external_evidence(rec,path,self.project))
        r=runner.new_run(M,"design","undecided","deep",[])
        runner.set_preflight(r,"picasso",report)
        runner.require_picasso_dependencies(r)
        (native/"SKILL.md").write_text("changed")
        with self.assertRaises(ValueError):runner.require_picasso_dependencies(r)
        self.assertFalse(lib.shared_state().exists())

    def test_missing_and_source_mismatch_return_only_selected_install_commands(self):
        self.install("frontend-design",repo="lookalike/skills")
        self.install("ui-ux-pro-max")
        p={"skills":["frontend-design","ui-ux-pro-max","taste"]}
        report=bootstrap.installed_report(M,p,self.project)
        self.assertEqual(report["dependencies"]["frontend-design"]["status"],"source-mismatch")
        self.assertEqual(report["dependencies"]["ui-ux-pro-max"]["status"],"installed-verified")
        self.assertEqual(len(report["install_commands"]),2)
        self.assertIn("anthropics/skills",report["install_commands"][0])
        self.assertNotIn("ui-ux-pro-max",str(report["install_commands"]))

    def test_project_only_explicit_and_locked_bytes(self):
        root=self.install("frontend-design",scope="project")
        p={"skills":["frontend-design"]}
        self.assertNotEqual(installed.inspect(M,p,self.project)["dependencies"]["frontend-design"]["status"],"installed-verified")
        self.assertEqual(installed.inspect(M,p,self.project,"project")["dependencies"]["frontend-design"]["status"],"installed-verified")
        (root/"SKILL.md").write_text("---\nname: frontend-design\n---\nchanged")
        self.assertEqual(installed.inspect(M,p,self.project,"project")["dependencies"]["frontend-design"]["status"],"invalid-installation")

    def test_standard_agent_link_and_reject_escape_and_conflicting_copy(self):
        root=self.install("frontend-design");p={"skills":["frontend-design"]}
        alias=self.home/".codex/skills/frontend-design";alias.parent.mkdir(parents=True);alias.symlink_to(root,target_is_directory=True)
        self.assertEqual(installed.inspect(M,p,self.project)["dependencies"]["frontend-design"]["status"],"installed-verified")
        alias.unlink();alias.mkdir();(alias/"SKILL.md").write_text("---\nname: frontend-design\n---\nother")
        self.assertEqual(installed.inspect(M,p,self.project)["dependencies"]["frontend-design"]["status"],"invalid-installation")
        (alias/"SKILL.md").unlink();alias.rmdir();alias.symlink_to(self.project,target_is_directory=True)
        self.assertEqual(installed.inspect(M,p,self.project)["dependencies"]["frontend-design"]["status"],"invalid-installation")

    def test_taste_required_resources_and_migrated_run_hash(self):
        root=self.install("taste");(root/"scripts/look.mjs").unlink()
        p={"skills":["taste"]}
        self.assertEqual(installed.inspect(M,p,self.project)["dependencies"]["taste"]["status"],"invalid-installation")
        new=runner.new_run(M,"studio","undecided","deep",[])["manifest_sha256"]
        old="f794e5a058cb29ff87816958fafa52bbe339078815c6049b9b1ce0393381bffc"
        previous="fb594bd783ae74ba809b6705241671dd1d7ddaad973d9a47bc8d98e4e8196fb1"
        self.assertTrue(runner.compatible_manifest(old,previous))
        # The new design evidence contract is incompatible with prior completed reference gates.
        self.assertFalse(runner.compatible_manifest(previous,new));self.assertFalse(runner.compatible_manifest(old,new));self.assertFalse(runner.compatible_manifest("bad",new))
        self.assertTrue(runner.compatible_manifest(new,new))

    def test_missing_native_has_exact_install_command_existing_has_no_reinstall(self):
        plan={"skills":["impeccable"]}
        report=bootstrap.installed_report(M,plan,self.project)
        self.assertEqual(report["recovery"]["native_install_commands"]["impeccable"],installed.impeccable_command("global"))
        _,root=self.native()
        report=bootstrap.installed_report(M,plan,self.project)
        self.assertEqual(report["recovery"]["native_install_commands"],{})
        self.assertIn(str(root/"SKILL.md"),report["dependencies"]["impeccable"]["installed_candidates"])

    def test_xdg_lock_location(self):
        with patch.dict(os.environ,{"XDG_STATE_HOME":str(self.home/"state")}):
            self.install("frontend-design")
            self.assertEqual(installed.inspect(M,{"skills":["frontend-design"]},self.project)["dependencies"]["frontend-design"]["status"],"installed-verified")


if __name__=="__main__":unittest.main()
