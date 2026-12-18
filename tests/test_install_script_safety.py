"""Regression tests for safe dependency handling in the source installer."""
import os
import subprocess
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL_SCRIPT = os.path.join(REPO_ROOT, "install.sh")
UNINSTALL_SCRIPT = os.path.join(REPO_ROOT, "uninstall.sh")
REQUIREMENTS = os.path.join(REPO_ROOT, "requirements.txt")


class InstallScriptSafetyTest(unittest.TestCase):
    def test_shell_scripts_parse(self):
        for script in (INSTALL_SCRIPT, UNINSTALL_SCRIPT):
            result = subprocess.run(["bash", "-n", script], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_requirements_are_exactly_pinned_and_hashed(self):
        with open(REQUIREMENTS, "r", encoding="utf-8") as f:
            content = f.read().replace("\\\n", " ")
        entries = [line.strip() for line in content.splitlines() if line.strip() and not line.strip().startswith("#")]
        self.assertTrue(entries)
        for entry in entries:
            self.assertIn("==", entry, f"unpinned requirement: {entry}")
            self.assertIn("--hash=sha256:", entry, f"unhashed requirement: {entry}")
        self.assertTrue(any(entry.startswith("rich==") for entry in entries))
        self.assertTrue(any(entry.startswith("textual==") for entry in entries))

    def test_installer_does_not_bypass_pep668_or_import_dependencies_at_top_level(self):
        with open(INSTALL_SCRIPT, "r", encoding="utf-8") as f:
            script = f.read()
        self.assertNotIn("--break-system-packages", script)
        self.assertNotIn("import rich, textual", script)
        self.assertIn("--require-hashes", script)
        self.assertIn("python3 -m venv", script)

    def test_advisory_mentioning_removed_self_check_absent(self):
        with open(INSTALL_SCRIPT, "r", encoding="utf-8") as f:
            script = f.read()
        self.assertNotIn('python3 -c "import rich', script)


if __name__ == "__main__":
    unittest.main()
