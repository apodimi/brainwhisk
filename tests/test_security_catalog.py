"""Repository security guardrail tests (synthetic only)."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import security_check

class SecurityCatalogTests(unittest.TestCase):
    def test_all_entrypoints_have_boundaries_not_install_commands(self):
        entries=list((ROOT/"skills").glob("*/SKILL.md"))
        self.assertEqual(len(entries),8)
        for p in entries:
            text=p.read_text()
            self.assertIn("SECURITY_POLICY.md",text)
            self.assertIn("untrusted evidence",text)
            self.assertIsNone(security_check.RUNTIME_INSTALL.search(text))

    def test_audit_fixture_detected_without_revealing_content(self):
        value="ghp_"+"T"*36
        findings=security_check.scan_text("sample.md","fixture "+value)
        self.assertEqual(len(findings),1)
        self.assertNotIn(value,str(findings))
        command="npx "+"skills add "+"example/repo"
        self.assertTrue(security_check.scan_text("skills/example/SKILL.md",command))
        self.assertFalse(security_check.scan_text("README.md",command))

    def test_read_only_ci_and_pinned_action(self):
        workflow=(ROOT/".github/workflows/security.yml").read_text()
        self.assertIn("contents: read",workflow)
        self.assertIn("persist-credentials: false",workflow)
        self.assertNotIn("pull_request_target",workflow)
        self.assertRegex(workflow,r"actions/checkout@[a-f0-9]{40}")
        self.assertIn("python3 tools/security_check.py",workflow)

if __name__=="__main__":unittest.main()
