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
        for rel in ("SKILL.md", "RUNBOOK.md", "skills.json", "providers.json",
                    "tools/runner.py", "tools/librarian.py", "tools/providers.py", "tools/research.py"):
            self.assertTrue((CORE / rel).is_file(), rel)

    def test_readme_links_resolve(self):
        for target in re.findall(r"\]\(([^)]+)\)", (REPO / "README.md").read_text()):
            if target.startswith(("https://", "http://", "#")):
                continue
            self.assertTrue((REPO / target.split("#")[0]).exists(), target)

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
