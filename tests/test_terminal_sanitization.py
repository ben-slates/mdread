"""Regression tests: untrusted Markdown must not inject terminal escape sequences."""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader

MDREAD_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mdread")


def _load():
    loader = SourceFileLoader("mdread_under_test", MDREAD_PATH)
    spec = importlib.util.spec_from_loader("mdread_under_test", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


mdread = _load()

OSC52 = "\x1b]52;c;ZWNobyBQV05FRAo=\x1b\\"
OSC0 = "\x1b]0;PWNED-ST\x1b\\"
CSI = "\x1b[2J\x1b[H\x1b[31mRED\x1b[0m"
C1 = "\x9b2J\x9d0;title\x9c"


class SanitizeTerminalTextTest(unittest.TestCase):
    def test_strips_escape_sequences_and_control_characters(self):
        payload = f"before\n{OSC52}\n{OSC0}\n{CSI}\n{C1}\x07\x00\x7fafter\r\n"
        sanitized = mdread.sanitize_terminal_text(payload)
        self.assertNotIn("\x1b", sanitized)
        self.assertNotIn("\x07", sanitized)
        self.assertNotIn("\x00", sanitized)
        self.assertNotIn("\x7f", sanitized)
        self.assertNotIn("\x9b", sanitized)
        self.assertNotIn("\x9d", sanitized)
        self.assertNotIn("\x9c", sanitized)
        self.assertTrue(sanitized.startswith("before\n"))
        self.assertTrue(sanitized.endswith("after\n"))

    def test_preserves_newlines_and_tabs_only(self):
        self.assertEqual(mdread.sanitize_terminal_text("a\r\nb\rc\td\n"), "a\nb\nc\td\n")


class RenderPathSanitizationTest(unittest.TestCase):
    def _run(self, args, stdin_data=None):
        env = os.environ.copy()
        env["TERM"] = "dumb"
        env["NO_COLOR"] = "1"
        return subprocess.run(
            [sys.executable, MDREAD_PATH, *args],
            input=stdin_data,
            capture_output=True,
            env=env,
            timeout=30,
        )

    def test_no_pager_output_contains_no_injected_escapes(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "evil.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"# Malicious\n\nVisible\n{OSC52}\n{OSC0}\n{CSI}\n")
            result = self._run(["--no-pager", path])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"\x1b]52", result.stdout)
        self.assertNotIn(b"\x1b]0", result.stdout)
        self.assertNotIn(b"\x1b[2J", result.stdout)
        self.assertNotIn(b"\x07", result.stdout)

    def test_picker_preview_contains_no_injected_escapes(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "evil.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(
                    "# Malicious\n\n```bash\n"
                    f"echo visible {OSC52} {OSC0} {CSI}\n"
                    "```\n"
                )
            result = self._run(["-c", path], stdin_data=b"q\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"\x1b]52", result.stdout)
        self.assertNotIn(b"\x1b]0", result.stdout)
        self.assertNotIn(b"\x1b[2J", result.stdout)
        self.assertNotIn(b"\x07", result.stdout)

    def test_missing_file_error_sanitizes_filename(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "missing\x1b]52;c;ZWNobyBQV05FRAo=\x1b\\.md")
            result = self._run([path])
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(b"\x1b]52", result.stderr)
        self.assertNotIn(b"\x07", result.stderr)


if __name__ == "__main__":
    unittest.main()
