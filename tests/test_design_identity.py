"""Contract and unit tests for the Design Base bridge. Synthetic fixture only."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/design/design-identity/scripts/design_base.py"

def module():
    spec = importlib.util.spec_from_file_location("design_base_bridge", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    old = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(m)
    finally:
        sys.dont_write_bytecode = old
    return m

class DesignBaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.m = module()
        self.base = self.root / "base"
        self.base.mkdir()
        (self.base / "library/fingerprints").mkdir(parents=True)
        self.identity = {"id":"fixture", "status":"VERIFIED", "axes":dict(zip(self.m.AXES,"abcdefg"))}
        (self.base / "library/fingerprints/fixture.json").write_text(json.dumps(self.identity))
        for args in (["init","-b","main"],["config","user.email","fixture@example.invalid"],["config","user.name","Fixture"],["add","."],["commit","-m","fixture"]):
            subprocess.run(["git","-C",str(self.base),*args],check=True,capture_output=True)
        self.sha = subprocess.check_output(["git","-C",str(self.base),"rev-parse","HEAD"],text=True).strip()
        self.config = self.root / "connection.json"
        self.config.write_text(json.dumps({"schema":1,"root":str(self.base),"revision":self.sha}))

    def tearDown(self):
        self.temp.cleanup()

    def test_missing_config_is_not_verified(self):
        result = self.m.inspect(self.root / "missing.json")
        self.assertEqual(result["status"], "NOT_CONFIGURED")

    def test_pinned_read_only_and_candidate(self):
        candidate = {**self.identity,"id":"new", "axes":{**self.identity["axes"],"palette":"different"}}
        c = self.root/"candidate.json"
        c.write_text(json.dumps(candidate))
        result = self.m.inspect(self.config,c)
        self.assertEqual(result["status"],"READY")
        self.assertEqual(result["comparison"]["status"],"REVIEW")
        self.assertEqual(result["comparison"]["compared"],1)
        self.assertNotIn(str(self.base),json.dumps(result))
        self.assertNotIn("fixture",json.dumps(result["comparison"])) # private identities stay local

    def test_dirty_source_fails_closed(self):
        (self.base/"library/fingerprints/fixture.json").write_text("{}")
        self.assertEqual(self.m.inspect(self.config)["status"],"BLOCKED")

    def test_untracked_identity_not_admitted(self):
        (self.base/"library/fingerprints/untracked.json").write_text(json.dumps({**self.identity,"id":"untracked"}))
        self.assertEqual(self.m.inspect(self.config)["status"],"BLOCKED")

    def test_revision_mismatch(self):
        self.config.write_text(json.dumps({"schema":1,"root":str(self.base),"revision":"0"*40}))
        self.assertEqual(self.m.inspect(self.config)["status"],"BLOCKED")

    def test_nondesign_work_not_routed(self):
        skill = (ROOT / "skills/design/design-identity/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Do not activate for unrelated backend or technical changes",skill)
        self.assertIn("Never copy private screenshots",skill)

if __name__ == "__main__":
    unittest.main()
