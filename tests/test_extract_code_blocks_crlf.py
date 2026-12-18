"""Regression tests: extract_code_blocks must handle CRLF line endings.

Branch: fix/extract-code-blocks-crlf
"""
import importlib.util
import os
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


class ExtractCodeBlocksCRLFTest(unittest.TestCase):
    def test_crlf_code_block_is_extracted(self):
        content = "Text\r\n```bash\r\necho hi\r\n```\r\n"
        blocks = mdread.extract_code_blocks(content)
        self.assertEqual(blocks, [("bash", "echo hi")])

    def test_crlf_unannotated_block_is_extracted(self):
        content = "Text\r\n```\r\necho hi\r\n```\r\n"
        blocks = mdread.extract_code_blocks(content)
        self.assertEqual(blocks, [("shell", "echo hi")])


if __name__ == "__main__":
    unittest.main()
