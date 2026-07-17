import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ProjectStructureTests(unittest.TestCase):
    def test_plugin_manifest_points_to_real_skill_root(self):
        manifest = json.loads(
            (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["name"], "latex-pdf-codex")
        self.assertEqual(manifest["skills"], "./skills/")
        self.assertTrue((ROOT / "skills" / "latex-pdf" / "SKILL.md").is_file())

    def test_marketplace_exposes_the_repository_plugin(self):
        marketplace = json.loads(
            (ROOT / ".agents" / "plugins" / "marketplace.json").read_text(
                encoding="utf-8"
            )
        )
        entry = marketplace["plugins"][0]
        self.assertEqual(entry["name"], "latex-pdf-codex")
        self.assertEqual(entry["source"]["source"], "local")
        self.assertEqual(entry["source"]["path"], "./")

    def test_public_files_contain_no_scaffold_todos(self):
        checked = [
            ROOT / ".codex-plugin" / "plugin.json",
            ROOT / "skills" / "latex-pdf" / "SKILL.md",
            ROOT / "skills" / "latex-pdf" / "agents" / "openai.yaml",
        ]
        for path in checked:
            self.assertNotIn("[TODO:", path.read_text(encoding="utf-8"), path)


if __name__ == "__main__":
    unittest.main()
