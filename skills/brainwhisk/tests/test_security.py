"""Offline regression coverage for supply chain and research trust boundaries."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import librarian as lib
import providers
import research

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()

    def test_digest_retains_approved_hash_for_regular_files(self):
        root=self.base/"bundle";root.mkdir()
        (root/"SKILL.md").write_bytes(b"fixture")
        rel=b"SKILL.md";data=b"fixture"
        expected=hashlib.sha256(len(rel).to_bytes(8,"big")+rel+len(data).to_bytes(8,"big")+data).hexdigest()
        self.assertEqual(lib.digest(root),expected)
        alias=self.base/"alias";alias.symlink_to(root,target_is_directory=True)
        with self.assertRaises(ValueError):lib.digest(alias)
        (root/"bad").symlink_to(self.base/"outside")
        with self.assertRaises(ValueError):lib.digest(root)

    @unittest.skipUnless(hasattr(os,"mkfifo"),"POSIX special file")
    def test_digest_rejects_special_file_without_reading(self):
        root=self.base/"bundle";root.mkdir()
        os.mkfifo(root/"pipe")
        with self.assertRaises(ValueError):lib.digest(root)

    def test_directed_git_requests_use_isolated_cwd_and_https(self):
        g=lib.GitSource()
        try:
            with patch.object(lib.subprocess,"run",return_value=subprocess.CompletedProcess([],0,b"0"*40+b"\tHEAD\n",b"")) as call:
                self.assertEqual(g.head("owner/repo"),"0"*40)
                self.assertEqual(call.call_args.kwargs["cwd"],g.base)
                self.assertIn("protocol.https.allow=always",call.call_args.args[0])
                self.assertIn("protocol.allow=never",call.call_args.args[0])
                self.assertNotIn("GIT_CONFIG_COUNT",call.call_args.kwargs["env"])
            with self.assertRaises(ValueError):g.head("owner/../bad")
        finally:g.close()

    def test_state_lock_blocks_symlink_and_other_writers(self):
        state=self.base/"state";state.mkdir()
        target=self.base/"outside";target.write_text("unchanged")
        lock=state/".lock";lock.symlink_to(target)
        with self.assertRaises((ValueError,OSError)):
            with lib.locked(state):pass
        self.assertEqual(target.read_text(),"unchanged")
        lock.unlink()
        state.chmod(0o777)
        with self.assertRaises(ValueError):
            with lib.locked(state):pass
        state.chmod(0o700)
        with lib.locked(state):pass

    def test_cache_paths_cannot_escape_through_links(self):
        state=self.base/"state";state.mkdir()
        outside=self.base/"outside";outside.mkdir()
        (state/"cache").symlink_to(outside,target_is_directory=True)
        with self.assertRaises(ValueError):lib.bundle_path(state,"frontend-design","a"*40)
        (state/"provider-cache").symlink_to(outside,target_is_directory=True)
        with self.assertRaises(ValueError):providers.provider_root(state,"impeccable","1.2.3")
        with self.assertRaises(ValueError):providers.provider_root(state,"impeccable","../../bad")

    def test_npm_integrity_checks_actual_hash_length(self):
        import base64
        self.assertTrue(providers.valid_integrity("sha512-"+base64.b64encode(bytes(64)).decode()))
        for v in ("sha512-fixture","sha512-"+base64.b64encode(bytes(20)).decode(),"sha1-"+base64.b64encode(bytes(20)).decode()):
            self.assertFalse(providers.valid_integrity(v))

    def test_npm_resolution_ignores_project_config(self):
        npm=providers.Npm()
        try:
            with patch.object(providers.subprocess,"run",return_value=subprocess.CompletedProcess([],0,b'"1.2.3"',b"")) as call:
                self.assertEqual(npm.latest("impeccable"),"1.2.3")
                self.assertEqual(call.call_args.kwargs["cwd"],npm.home)
                self.assertEqual(call.call_args.kwargs["env"]["NPM_CONFIG_IGNORE_SCRIPTS"],"true")
        finally:npm.close()

    def test_native_cache_rejects_mutation_and_wrong_revision(self):
        import bootstrap
        root=self.base/"native";root.mkdir()
        entry=root/"SKILL.md";entry.write_text("---\nname: impeccable\n---\nfixture")
        record={"repo":"pbakaus/impeccable","upstream_commit":"a"*40,"name":"impeccable"}
        saved=dict(record,reviewed=True,distribution_path=str(root),entrypoint=str(entry),sha256=lib.digest(root))
        self.assertTrue(bootstrap.reusable(record,saved))
        self.assertFalse(bootstrap.reusable(dict(record,upstream_commit="b"*40),saved))
        entry.write_text("changed")
        self.assertFalse(bootstrap.reusable(record,saved))

    def test_project_ledgers_are_not_shared_dependency_state(self):
        self.assertNotEqual(lib.project_state(self.base/"a"),lib.project_state(self.base/"b"))
        self.assertNotEqual(lib.project_state(self.base/"a"),lib.shared_state())

    def test_public_research_rejects_ambiguous_destinations(self):
        invalid=["http://127.1/","http://2130706433/","http://0x7f000001/","http://0177.0.0.1/",
                 "http://192.168.1.1/","http://169.254.169.254/","https://[::1]/","https://foo.localhost/",
                 "https://example.com:bad/","https://example.com/?access_token=fixture",
                 "https://example.com\\\\@evil.example/","\nhttps://example.com/"]
        for url in invalid:
            with self.subTest(url=url),self.assertRaises(ValueError):research.public_url(url)
        self.assertEqual(research.public_url("https://www.example.com/shop?category=sweets"),"example.com")
        self.assertTrue(research.public_url("https://8.8.8.8/"))

if __name__=="__main__":unittest.main()
