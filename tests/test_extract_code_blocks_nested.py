"""Regression tests: extract_code_blocks must not truncate on ``` inside code content.

Branch: fix/extract-code-blocks-nested-fence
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


class ExtractCodeBlocksNestedTest(unittest.TestCase):
    def test_code_block_with_inline_backticks_is_preserved(self):
        content = "Text\n```bash\necho ```nested```\n```\n"
        blocks = mdread.extract_code_blocks(content)
        self.assertEqual(blocks, [("bash", "echo ```nested```")])

    def test_plain_code_block_still_works(self):
        content = "Text\n```bash\necho hi\n```\n"
        blocks = mdread.extract_code_blocks(content)
        self.assertEqual(blocks, [("bash", "echo hi")])

    def test_indented_fence_in_list_is_extracted(self):
        content = "- item\n  ```bash\n  echo hi\n  ```\n"
        blocks = mdread.extract_code_blocks(content)
        self.assertEqual(blocks, [("bash", "echo hi")])


if __name__ == "__main__":
    unittest.main()
