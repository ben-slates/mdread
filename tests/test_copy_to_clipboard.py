"""Regression tests: copy_to_clipboard must not emit OSC 52 when a clipboard tool
already handled the copy, and must report failure when no tool is available and
stdout is not a tty.

Branch: fix/copy-to-clipboard-osc52-guard
"""
import contextlib
import importlib.util
import io
import os
import subprocess
import unittest
from importlib.machinery import SourceFileLoader
from unittest import mock

MDREAD_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mdread")


def _load():
    loader = SourceFileLoader("mdread_under_test", MDREAD_PATH)
    spec = importlib.util.spec_from_loader("mdread_under_test", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


mdread = _load()


def _stdout_without_osc52(text):
    return "\x1b]52;" not in text


class CopyToClipboardTest(unittest.TestCase):
    def test_no_osc52_when_wl_copy_succeeds(self):
        out = io.StringIO()
        with mock.patch("shutil.which", return_value="/usr/bin/wl-copy"), \
             mock.patch("subprocess.run", return_value=subprocess.CompletedProcess(args=[], returncode=0)), \
             contextlib.redirect_stdout(out):
            ok = mdread.copy_to_clipboard("hello")
        self.assertTrue(ok)
        self.assertTrue(_stdout_without_osc52(out.getvalue()))

    def test_returns_false_when_no_tool_and_stdout_not_tty(self):
        out = io.StringIO()
        with mock.patch("shutil.which", return_value=None), \
             contextlib.redirect_stdout(out):
            ok = mdread.copy_to_clipboard("hello")
        self.assertFalse(ok)
        self.assertTrue(_stdout_without_osc52(out.getvalue()))


if __name__ == "__main__":
    unittest.main()
