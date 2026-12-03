import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_JSON = ROOT / ".codex-plugin" / "plugin.json"
SKILL_MD = ROOT / "skills" / "lean-work" / "SKILL.md"
SCRIPT = ROOT / "skills" / "lean-work" / "scripts" / "log_digest.py"


class ManifestAndCliTests(unittest.TestCase):
    def test_plugin_manifest_is_valid_json(self):
        data = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict)
        self.assertTrue(data.get("name"))

    def test_skill_markdown_exists_and_non_empty(self):
        content = SKILL_MD.read_text(encoding="utf-8")
        self.assertGreater(len(content.strip()), 0)

    def test_cli_succeeds_with_custom_budget_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "sample.log"
            lines = [f"line {i}" for i in range(40)]
            lines[20] = "ERROR: sample failure"
            log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(log_path), "--max-lines", "10", "--width", "120"],
                capture_output=True,
                text=True,
            )

        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("ERROR: sample failure", proc.stdout)
        self.assertIn("SHOWN: 10 lines", proc.stdout)


if __name__ == "__main__":
    unittest.main()
