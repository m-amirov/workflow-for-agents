"""Offline boundaries for the pinned gamedev library importer (not runtime eval)."""
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("import_gamedev_library", ROOT / "scripts/import_gamedev_library.py")
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)


class GamedevImportTests(unittest.TestCase):
    def test_pinned_upstream_revision(self):
        self.assertEqual(len(module.SOURCE_SHA), 40)
        self.assertEqual(module.EXPECTED, 79)
        self.assertEqual(module.FOLD, {"create-game-assets": "production-art"})

    def test_inventory_order_matches_pinned_manifest_on_every_os(self):
        manifest = ROOT / "docs/migrations/gamedev-library-import-manifest.json"
        rows = json.loads(manifest.read_text(encoding="utf-8"))["source_files"]
        paths = [Path(row["source"]) for row in rows]
        self.assertEqual(paths, sorted(reversed(paths), key=module.source_order))

    def test_relocated_skill_keeps_name_and_references(self):
        root = Path("/wfa")
        self.assertEqual(
            module.resolved_target(root, Path("skills/godot/godot-export/SKILL.md")),
            root / "skills/gamedev/godot/godot-export/SKILL.md",
        )
        self.assertEqual(
            module.resolved_target(root, Path("skills/godot/godot-export/references/presets-and-cli.md")),
            root / "skills/gamedev/godot/godot-export/references/presets-and-cli.md",
        )

    def test_duplicate_game_art_skill_is_folded_not_installed(self):
        root = Path("/wfa")
        self.assertEqual(
            module.resolved_target(root, Path("skills/disciplines/create-game-assets/SKILL.md")),
            root / "skills/domain/production-art/references/gamedev-create-game-assets/UPSTREAM.md",
        )
        self.assertEqual(
            module.resolved_target(root, Path("skills/disciplines/create-game-assets/scripts/asset_report.py")),
            root / "skills/domain/production-art/references/gamedev-create-game-assets/scripts/asset_report.py",
        )

    def test_router_is_reference_not_second_global_skill(self):
        root = Path("/wfa")
        self.assertEqual(
            module.resolved_target(root, Path("router/SKILL.md")),
            root / "skills/core/task-planning/references/gamedev-router/UPSTREAM.md",
        )

    def test_upstream_ci_and_gitignore_are_not_imported(self):
        root = Path("/wfa")
        self.assertIsNone(module.resolved_target(root, Path(".github/workflows/ci.yml")))
        self.assertIsNone(module.resolved_target(root, Path(".gitignore")))

    def test_md_links_follow_relocated_target_and_deduped_skill(self):
        root = Path("/wfa")
        old = Path("skills/disciplines/game-ui-ux/SKILL.md")
        target = module.resolved_target(root, old)
        content = (b"See [art](../create-game-assets/SKILL.md) "
                   b"and [local](references/layout-and-flow.md#testing).")
        fixed = module.relocated_markdown(content, old, target, root).decode()
        self.assertIn("gamedev-create-game-assets/UPSTREAM.md", fixed)
        self.assertIn("references/layout-and-flow.md#testing", fixed)
        self.assertNotIn("../create-game-assets/SKILL.md", fixed)

    def test_no_silent_overwrite_of_changed_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "SKILL.md"
            destination.write_bytes(b"user owned")
            with self.assertRaisesRegex(ValueError, "Collision or local modification"):
                module.ensure_exact(destination, b"upstream content", apply=True)
            self.assertEqual(destination.read_bytes(), b"user owned")

    def test_check_mode_is_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "nested" / "SKILL.md"
            with self.assertRaisesRegex(ValueError, "Missing imported file"):
                module.ensure_exact(destination, b"content", apply=False)
            self.assertFalse(destination.exists())
            self.assertFalse(destination.parent.exists())

    def test_import_preserves_local_routing_and_art_instructions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = [Path("skills/core/task-planning/SKILL.md"), Path("skills/domain/production-art/SKILL.md")]
            for path in paths:
                (root / path).parent.mkdir(parents=True)
                shutil.copyfile(ROOT / path, root / path)
            for _ in range(2):
                module.verify_local_integrations(root)
                for path in paths:
                    self.assertEqual((ROOT / path).read_bytes(), (root / path).read_bytes())
            router = root / paths[0]
            original = router.read_text(encoding="utf-8")
            for invalid in [original.replace("WFA-ROUTING.md", "UPSTREAM.md"),
                            original + "\n## Game development library integration\n"]:
                router.write_text(invalid, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "task-planning"):
                    module.verify_local_integrations(root)
                self.assertEqual(invalid, router.read_text(encoding="utf-8"))

    def test_repeat_import_and_check_leave_tree_unchanged(self):
        # Small offline source with one folded Skill. Keep the actual WFA
        # integrations, catalog, manifest generation and file checks in play.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "wfa"
            source = Path(directory) / "upstream"
            for path in ("scripts/validate.py", "docs/SKILL_CATALOG.md", "evals/cases/foundation.json",
                         "skills/core/task-planning/SKILL.md", "skills/domain/production-art/SKILL.md"):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, root / path)
            art = source / "skills/disciplines/create-game-assets/SKILL.md"
            art.parent.mkdir(parents=True)
            art.write_bytes(b"---\nname: create-game-assets\ndescription: Asset fixture\n---\n")
            (source / "evals").mkdir()
            (source / "evals/triggers.json").write_bytes(b"[]\n")

            def snapshot():
                return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

            with patch.object(module, "verify_source"), patch.object(module, "EXPECTED", 1):
                module.perform(root, source, apply=True)
                initial = snapshot()
                for apply in (False, True, False):
                    module.perform(root, source, apply=apply)
                    self.assertEqual(initial, snapshot())
                target = module.resolved_target(root, art.relative_to(source))
                target.unlink()
                with self.assertRaisesRegex(ValueError, "Missing imported file"):
                    module.perform(root, source, apply=False)
                self.assertFalse(target.exists())
                module.perform(root, source, apply=True)
                self.assertEqual(initial, snapshot())

    def test_code_fences_do_not_create_false_file_links(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from validate import prose_for_link_validation, LINK_RE
        markdown = (
            "Docs: [real](guidance.md)\n"
            "```python\n"
            "data = MIGRATIONS[v](data)\n"
            "fake = FLAGS[k](missing.md)\n"
            "```\n"
            "Inline `[not-link](missing-file.md)` and [real 2](ok.md).\n"
        )
        visible = prose_for_link_validation(markdown)
        links = [m.group(1) for m in LINK_RE.finditer(visible)]
        self.assertEqual(links, ["guidance.md", "ok.md"])

    def test_template_exclusions_are_narrow(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from validate import GAMEDOC_TEMPLATE_PATHS
        self.assertEqual(len(GAMEDOC_TEMPLATE_PATHS), 3)
        self.assertTrue(all("/game-docs/references/" in path for path in GAMEDOC_TEMPLATE_PATHS))



if __name__ == "__main__":
    unittest.main()
