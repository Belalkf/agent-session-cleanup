"""Check that a standalone skill keeps both license notices."""

from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "session-cleanup"


class LicenseScopeTests(unittest.TestCase):
    def test_installed_copy_keeps_project_and_upstream_terms(self):
        with TemporaryDirectory() as folder:
            installed = Path(folder) / "session-cleanup"
            shutil.copytree(SKILL, installed)
            for name in ("LICENSE", "LICENSE-UPSTREAM", "LICENSE-TEMPLATE"):
                self.assertEqual((installed / name).read_bytes(), (ROOT / name).read_bytes())
            scope = (installed / "LICENSE").read_text().split("\n\n", 1)[0]
            self.assertIn("SKILL.md, all references", scope)
            for script in ("python_usage.py", "repo_map.py", "runtime_inventory.py",
                           "scan_checkout.py", "storage_inventory.py"):
                self.assertIn(script, scope)
                self.assertTrue((installed / "scripts" / script).is_file())
            self.assertIn("upstream scanner agent_cleanup.py", scope)
            self.assertTrue((installed / "scripts" / "agent_cleanup.py").is_file())
            self.assertIn("Copyright (c) 2026 LuchasArie",
                          (installed / "LICENSE-UPSTREAM").read_text())


if __name__ == "__main__":
    unittest.main()
