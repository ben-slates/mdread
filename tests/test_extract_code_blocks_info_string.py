"""Regression tests: extract_code_blocks must accept info strings on the opening fence.

Branch: fix/extract-code-blocks-info-string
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


class ExtractCodeBlocksInfoStringTest(unittest.TestCase):
    def test_info_string_fence_is_extracted(self):
        content = "Text\n```bash title=x\necho hi\n```\n"
        blocks = mdread.extract_code_blocks(content)
        self.assertEqual(blocks, [("bash", "echo hi")])

    def test_plain_fence_still_works(self):
        content = "Text\n```bash\necho hi\n```\n"
        blocks = mdread.extract_code_blocks(content)
        self.assertEqual(blocks, [("bash", "echo hi")])


if __name__ == "__main__":
    unittest.main()
