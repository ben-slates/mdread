"""Regression test: README must not reference a zip that is not provided by the repo.

Branch: docs/fix-install-zip-reference
"""
import os
import unittest

README_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md")


class ReadmeTest(unittest.TestCase):
    def test_readme_does_not_reference_missing_zip(self):
        with open(README_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertNotIn("mdread.zip", content)


if __name__ == "__main__":
    unittest.main()
