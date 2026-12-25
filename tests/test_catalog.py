"""Regression tests for the standard eight-skill distribution."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
CORE = REPO / "skills" / "brainwhisk"
sys.path.insert(0, str(CORE / "tools"))
import install

class CatalogTests(unittest.TestCase):
    def test_exactly_eight_entries_and_shared_core(self):
        names = {p.parent.name for p in (REPO / "skills").rglob("SKILL.md")}
        self.assertEqual(names, {"brainwhisk", *["brainwhisk-" + r for r in install.ROLES]})
        self.assertFalse((REPO / "SKILL.md").exists(), "Root skill shadows nested catalog discovery")
        for role, (mode, _) in install.ROLES.items():
            entry = REPO / "skills" / ("brainwhisk-" + role)
            text = (entry / "SKILL.md").read_text()
            self.assertIn(f"name: brainwhisk-{role}\n", text)
            self.assertIn("../brainwhisk/SKILL.md", text)
            self.assertIn(f"**{mode}**", text)
            self.assertIn(f"directors/{role}.md", text)
            self.assertEqual([p.name for p in entry.iterdir()], ["SKILL.md"])
            self.assertTrue((CORE / "directors" / (role + ".md")).is_file())
        for rel in ("SKILL.md", "RUNBOOK.md", "ART_DIRECTION.md", "skills.json", "providers.json",
                    "tools/runner.py", "tools/librarian.py", "tools/providers.py", "tools/research.py"):
            self.assertTrue((CORE / rel).is_file(), rel)

    def test_generated_entrypoints_match_canonical_sources(self):
        proc=subprocess.run([sys.executable,str(REPO/"tools/render_entrypoints.py"),"--check"],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        for role in install.ROLES:
            data=(REPO/"skills"/("brainwhisk-"+role)/"SKILL.md").read_text()
            canonical=(CORE/"directors"/(role+".md")).read_text().replace("](../","](../brainwhisk/").rstrip()
            self.assertIn(canonical,data)
            self.assertLess(len(data.split()),1250,role)
            self.assertIn("Normal execution is lightweight",data)
            self.assertIn("Only use the full tracked runner",data)

    def test_lightweight_picasso_keeps_creative_and_business_outcomes(self):
        picasso=(REPO/"skills"/"brainwhisk-picasso"/"SKILL.md").read_text()
        for requirement in ("Never impose a preset palette","short brief is sufficient","international visual inspection",
                            "Idea Refine and Taste","Emil Animation","actual rendered alternatives","editable cart",
                            "real browser interactions","native installed Live skill","foreground poll",
                            "commercial/usability","explicit human selection","no extra BrainWhisk"):
            self.assertIn(requirement.lower(),picasso.lower())
        self.assertIn("ART_DIRECTION.md",picasso)
        self.assertNotIn("runner.py claim",picasso)
        self.assertNotIn("## Registry-derived ordered skill pipeline",picasso)
        core=(CORE/"SKILL.md").read_text()
        self.assertIn("No mandatory runner, leases, JSON proof",core)
        self.assertIn("Optional tracked/audit mode",core)
        self.assertIn("resumes an existing tracked run",core)
        for ref in ("RUNBOOK.md","DESIGN_GATES.md","EXPERIENCE_CONTRACT.md","LIVE_SESSION.md"):
            self.assertTrue((CORE/ref).exists())
        self.assertIn("Optional tracked/audit mode",(CORE/"RUNBOOK.md").read_text())
        self.assertIn("tracked/audited runs only",(CORE/"DESIGN_GATES.md").read_text())

    def test_design_vocabulary_is_an_optional_shared_reference(self):
        ref = CORE / "DESIGN_VOCABULARY.md"
        self.assertTrue(ref.is_file())
        guide = ref.read_text()
        self.assertLess(len(guide.split()), 1250)
        self.assertIn("not an official taxonomy", guide)
        self.assertIn("No separate vocabulary deliverable or recurring research round", guide)
        self.assertIn("not required downloads, subscriptions, copied content, tools or runtime dependencies", guide)
        self.assertIn("No automatic sweep", guide)
        for label in ("Cinematic", "Modern heritage", "Premium commerce", "Quiet luxury",
                      "Product-led storytelling", "Art Direction for the Web",
                      "Refactoring UI", "Baymard Institute"):
            self.assertIn(label, guide)
        for skill, target in ((CORE / "directors/picasso.md", "../DESIGN_VOCABULARY.md"),
                              (REPO / "skills/brainwhisk-picasso/SKILL.md",
                               "../brainwhisk/DESIGN_VOCABULARY.md")):
            content = skill.read_text()
            self.assertIn(f"]({target})", content)
            self.assertEqual((skill.parent / target).resolve(), ref.resolve())
            self.assertIn("selectively", content)
            self.assertIn("not mandatory research", content)
        self.assertIn("skills/brainwhisk/DESIGN_VOCABULARY.md", (REPO / "README.md").read_text())

    def test_impeccable_is_live_only_and_feedback_is_not_an_interview(self):
        import librarian as lib
        manifest = lib.read_json(CORE / "skills.json")
        stages = manifest["workflows"]["picasso"]
        self.assertEqual({stage["id"] for stage in stages if "impeccable" in stage["skills"]},
                         {"live-ready", "live"})
        critique = next(stage for stage in stages if stage["id"] == "critique")
        self.assertEqual(set(critique["skills"]), {"taste", "frontend-design", "playwright"})
        deep = lib.make_plan(manifest, "studio", "undecided", "deep", [])
        self.assertEqual(len(deep["skills"]), 19)
        self.assertIn("impeccable", deep["skills"])
        quick = lib.make_plan(manifest, "design", "undecided", "quick", [])
        self.assertNotIn("impeccable", quick["skills"])
        for path in (CORE / "directors/picasso.md", REPO / "skills/brainwhisk-picasso/SKILL.md"):
            body = path.read_text()
            self.assertIn("no specialist questionnaires or intermediate user selection", body)
            self.assertIn("Use Impeccable only for native Live", body)
            self.assertIn("not standalone init/teach, shape, critique", body)
            self.assertIn("without demanding an upfront concept choice", body)
            self.assertIn("native acceptance of a local edit alone is not production approval", body)
        self.assertIn("do not forward questionnaires", (CORE / "SKILL.md").read_text())
        self.assertIn("no interview when evidence suffices", (CORE / "directors/sherlock.md").read_text())

    def test_live_dynamic_source_fallback_completes_native_events(self):
        live = (CORE / "LIVE_SESSION.md").read_text()
        for phrase in ("element_not_found", "element_not_in_source", "file_is_generated",
                       "agent-driven", "temporary native previews with the original intact",
                       "persist the chosen change to true source", "documented error reply",
                       "resume the same foreground poll", "Never revive an already resolved ID"):
            self.assertIn(phrase, live)
        for path in (CORE / "directors/picasso.md", REPO / "skills/brainwhisk-picasso/SKILL.md"):
            self.assertIn("native agent-driven fallback in LIVE_SESSION.md", path.read_text())

    def test_creative_brief_and_prototype_fidelity_are_shared_lightweight_guides(self):
        for role, resource, terms in (
                ("picasso", "CREATIVE_BRIEF.md", ("creative-brief profile", "no prototype or native Live", "Prompt delivery is not design approval")),
                ("macgyver", "PROTOTYPE_FIDELITY.md", ("immutable approved baseline", "native WooCommerce", "actual admin editing", "Missing visual evidence")),
                ("inspector", "PROTOTYPE_FIDELITY.md", ("Independently compare equivalent browser captures", "duplicate/replay", "admin edits", "block unconditional readiness"))):
            ref=CORE/resource
            self.assertTrue(ref.is_file())
            self.assertLess(len(ref.read_text().split()),1250)
            for path,target in ((CORE/("directors/"+role+".md"),"../"+resource),
                                (REPO/"skills"/("brainwhisk-"+role)/"SKILL.md","../brainwhisk/"+resource)):
                content=path.read_text()
                self.assertIn(f"]({target})",content)
                self.assertEqual((path.parent/target).resolve(),ref.resolve())
                for term in terms:
                    self.assertIn(term,content)
        readme=(REPO/"README.md").read_text()
        self.assertIn("Picasso · creative brief",readme)
        self.assertIn("MacGyver: prototype-first development",readme)
        self.assertIn("not an unconditional pass",readme)

    def test_checkout_links_full_entrypoints_and_preserves_old_migration(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"skills"
            target.mkdir()
            (target/"brainwhisk").symlink_to(CORE,target_is_directory=True)
            role=target/"brainwhisk-picasso"
            role.mkdir()
            (role/"SKILL.md").write_text(install.wrapper(CORE,"picasso"))
            install.install(target,roles=["picasso"])
            self.assertTrue(role.is_symlink())
            self.assertEqual((role/"SKILL.md").read_text(),(REPO/"skills/brainwhisk-picasso/SKILL.md").read_text())
            install.install(target,roles=["picasso"],remove=True)
            self.assertEqual(list(target.iterdir()),[])

    def test_readme_links_resolve(self):
        for target in re.findall(r"\]\(([^)]+)\)", (REPO / "README.md").read_text()):
            if target.startswith(("https://", "http://", "#")):
                continue
            self.assertTrue((REPO / target.split("#")[0]).exists(), target)

    def test_skill_first_quickstart_and_complete_prerequisites(self):
        import json
        readme=(REPO/"README.md").read_text()
        start=readme.split("## Getting started",1)[1].split("## Principles",1)[0]
        self.assertIn("### 1. Prerequisites",start)
        self.assertIn("npx skills add apodimi/brainwhisk --global",start)
        self.assertNotIn('prepare --mode studio',start)
        self.assertLess(start.index("### 2. Install the 40 specialist skills globally"),start.index("### 3. Install BrainWhisk globally"))
        command=start.split("<!-- BEGIN GENERATED INSTALL COMMAND -->",1)[1].split("<!-- END GENERATED INSTALL COMMAND -->",1)[0]
        self.assertEqual(len(re.findall(r"^npx skills add ",command,re.M)),12)
        self.assertIn("npx impeccable@4.13.16 install --providers=codex --scope=global --no-hooks",command)
        import shlex
        actual=set()
        for line in command.splitlines():
            if not line.startswith("npx skills add "):continue
            args=shlex.split(line.removesuffix(" && "+chr(92)))
            actual.update((args[3],name) for name in args[args.index("--skill")+1:] if name!="--yes")
        self.assertEqual(actual,{(v["repo"],v["name"]) for v in json.loads((CORE/"skills.json").read_text())["skills"].values() if v["kind"]=="git-skill"})
        self.assertIn("$brainwhisk-picasso Design",start)
        self.assertNotIn("install-cli",start)
        self.assertNotIn("studio --launch",start)
        prereqs=readme.split("<!-- BEGIN GENERATED PREREQUISITES -->",1)[1].split("<!-- END GENERATED PREREQUISITES -->",1)[0]
        registry=json.loads((CORE/"skills.json").read_text())["skills"]
        for key,entry in registry.items():
            label=re.escape(key)
            self.assertRegex(prereqs,r"\["+label+r"(?: \(|\])",key)
            self.assertIn("https://github.com/"+entry["repo"],prereqs)
        docs=(CORE/"DEPENDENCIES.md").read_text()
        self.assertIn("## Native Impeccable prerequisite",docs)
        self.assertIn("## Optional maintenance and installation methods",docs)

    def test_standard_dependency_installer_calls_exact_catalog(self):
        import json
        registry=json.loads((CORE/"skills.json").read_text())["skills"]
        expected={(v["repo"],v["name"]) for v in registry.values() if v["kind"]=="git-skill"}
        script=CORE/"install-dependencies.sh"
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            log=base/"calls"
            mock=base/"npx"
            mock.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$MOCK_LOG"\nif [ "${FAIL_REPO:-}" = "$3" ]; then exit 7; fi\n')
            mock.chmod(0o755)
            env=dict(os.environ,PATH=str(base)+os.pathsep+os.environ.get("PATH",""),MOCK_LOG=str(log))
            for opts,scope,yes in [([],"--global",False),(["--project","--yes"],"--project",True)]:
                log.write_text("")
                result=subprocess.run(["bash",str(script),*opts],env=env,capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                calls=[line.split() for line in log.read_text().splitlines()]
                self.assertEqual(len(calls),len({r for r,n in expected})+1)
                self.assertEqual(calls[-1],["impeccable@4.13.16","install","--providers=codex","--scope="+scope[2:],"--no-hooks"])
                actual=set()
                for argv in calls[:-1]:
                    self.assertEqual(argv[:2],["skills","add"])
                    self.assertIn(scope,argv)
                    self.assertIn("--audit",argv)
                    self.assertNotIn("--bypass-audit",argv)
                    self.assertEqual("--yes" in argv,yes)
                    names=argv[argv.index("--skill")+1:]
                    actual.update((argv[2],name) for name in names if name!="--yes")
                self.assertEqual(actual,expected)
            log.write_text("")
            result=subprocess.run(["bash",str(script)],env=dict(env,FAIL_REPO="anthropics/skills"),capture_output=True,text=True)
            self.assertEqual(result.returncode,7)
            self.assertEqual(len(log.read_text().splitlines()),1)

    def test_legacy_checkout_removal_preserves_other_skills(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            target = base / ".agents" / "skills"
            target.mkdir(parents=True)
            (target / "brainwhisk").symlink_to(REPO, target_is_directory=True)
            for role in install.ROLES:
                path = target / ("brainwhisk-" + role)
                path.mkdir()
                (path / "SKILL.md").write_text(install.wrapper(REPO, role))
            other = target / "personal-skill"
            other.mkdir()
            (other / "SKILL.md").write_text("unmanaged")
            env = dict(os.environ, HOME=str(base))
            proc = subprocess.run([sys.executable, str(REPO/"tools/install.py"), "--scope", "user", "--remove"], env=env, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual([p.name for p in target.iterdir()], ["personal-skill"])
            self.assertEqual((other / "SKILL.md").read_text(), "unmanaged")

if __name__ == "__main__":
    unittest.main()
