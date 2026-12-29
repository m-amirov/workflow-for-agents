"""Published user-scope examples must follow the actual installer contract."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallationExamples(unittest.TestCase):
    def test_real_user_writes_include_external_backup_and_preview(self):
        for doc in ("README.md", "scripts/README.md", "integrations/codex/README.md"):
            text = (ROOT / doc).read_text(encoding="utf-8")
            commands = re.findall(r"^\.\\scripts\\install\.ps1 -Scope user .+$", text, re.M)
            self.assertTrue(commands, doc)
            for command in commands:
                if "-Recover" in command or "-DryRun" in command:
                    continue
                self.assertIn("-BackupPath ", command, doc)
                preview = command.split(" -BackupPath")[0] + " -DryRun"
                self.assertIn(preview, text[:text.index(command)], doc)

    def test_mixed_rollout_checks_update_status_before_install(self):
        doc = (ROOT / "scripts/README.md").read_text(encoding="utf-8")
        first = doc.index("UpdatesBeforeInstall")
        second = doc.index("ReadyForInstall", first)
        self.assertIn("sync.ps1 -Scope user -Skills", doc[first:second])
        self.assertIn("install.ps1 -Scope user -All -DryRun", doc[second:])
