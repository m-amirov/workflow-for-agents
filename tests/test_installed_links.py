"""Check package boundaries in a real disposable installation outside WFA."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate import GAMEDOC_TEMPLATE_PATHS, LINK_RE, prose_for_link_validation


@unittest.skipUnless(shutil.which("pwsh"), "requires PowerShell 7")
class InstalledLinks(unittest.TestCase):
    def run_script(self, tmp, script, *args):
        return subprocess.run(
            ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(ROOT / "scripts" / script),
             "-Scope", "user", "-HomePath", str(tmp), *args],
            cwd=tmp, capture_output=True, check=True,
        )

    def test_selective_and_full_packages(self):
        with tempfile.TemporaryDirectory(prefix="wfa-links-") as tmp:
            # Windows TEMP can use an 8.3 alias. Compare resolved links to the same long path.
            dest = Path(tmp).resolve() / ".agents/skills"
            self.run_script(tmp, "install.ps1", "-Skills", "git-workflow")
            playbook = dest / "git-workflow/references/wfa/playbooks/branch-finalization.md"
            self.assertTrue(playbook.is_file(), "standalone install lost the branch playbook")
            self.assertEqual(playbook.read_bytes(), (ROOT / "playbooks/branch-finalization.md").read_bytes())
            self.assertFalse((dest / "task-planning").exists())
            self.run_script(tmp, "install.ps1", "-All")
            manifest = json.loads((dest / ".workflow-for-agents.manifest.json").read_text("utf-8-sig"))
            linked = set()
            for entry in manifest["installed"]:
                folder = dest / entry["name"]
                hashes = {f["path"]: f["sha256"] for f in entry["files"]}
                for doc in folder.rglob("*.md"):
                    source = Path(entry["sourceRelative"]) / doc.relative_to(folder)
                    if source.as_posix() in GAMEDOC_TEMPLATE_PATHS:
                        continue
                    for m in LINK_RE.finditer(prose_for_link_validation(doc.read_text("utf-8"))):
                        link = m[1].split()[0].strip("<>")
                        if link.startswith("#") or re.match(r"^[A-Za-z][\w+.-]*:", link):
                            continue
                        path = (doc.parent / unquote(re.split(r"[?#]", link)[0])).resolve()
                        self.assertTrue(path.is_relative_to(folder.resolve()), (source, link))
                        self.assertTrue(path.exists(), (source, link))
                        if path.is_file():
                            self.assertEqual(hashes[path.relative_to(folder).as_posix()],
                                             hashlib.sha256(path.read_bytes()).hexdigest())
                        linked.add(path.relative_to(dest).as_posix())
            self.assertIn("git-workflow/references/wfa/playbooks/branch-finalization.md", linked)
            self.assertIn("design-system-governance/references/wfa/rules/design.md", linked)
            self.assertIn("gameplay-design/references/wfa/playbooks/game-production.md", linked)
            for name, tool in (("game-content-qa", "game_content_qa"),
                               ("task-planning", "ludory_compatibility"),
                               ("task-planning", "task_routing"),
                               ("task-planning", "game_production")):
                packaged = dest / name / "references/wfa/scripts" / (tool + ".py")
                self.assertIn(packaged.relative_to(dest).as_posix(), linked)
                self.assertEqual(packaged.read_bytes(), (ROOT / "scripts" / packaged.name).read_bytes())
            self.assertIn(b"up to date", self.run_script(tmp, "sync.ps1", "-DryRun").stdout)
            playbook.write_bytes(b"local edit")
            with self.assertRaises(subprocess.CalledProcessError):
                self.run_script(tmp, "sync.ps1", "-Skills", "git-workflow")
            self.assertEqual(b"local edit", playbook.read_bytes())
