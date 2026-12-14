"""Cases for scripts/count_inventory.py, and the real inventory's Totals table."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SAMPLE = """# Inventory

| Bucket | Items |
| --- | --- |
| common | {common} |
| type | 1 |
| stack | 1 |
| JHarness-only | 1 |
| **All** | **{all}** |

## 1. Area

| Item | Bucket | Where |
| --- | --- | --- |
| A | common | x |
| B | type: cli | x |
| C | stack: go | x |
| D | JHarness-only | x |
| E | common | x |
"""


def run(text=None):
    with tempfile.TemporaryDirectory() as root:
        args = []
        if text is not None:
            path = os.path.join(root, "inventory.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            args = [path]
        p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "count_inventory.py"), *args],
                           capture_output=True, text=True, check=False)
        return p.returncode, p.stdout


class CountInventoryTest(unittest.TestCase):
    def test_matching_totals_pass(self):
        code, out = run(SAMPLE.format(common=2, all=5))
        self.assertEqual(0, code, out)
        self.assertIn("common 2, type 1, stack 1, JHarness-only 1, All 5", out)

    def test_stale_totals_fail(self):
        code, out = run(SAMPLE.format(common=3, all=6))
        self.assertEqual(1, code, out)
        self.assertIn("common says 3, the tables have 2", out)

    def test_an_unknown_bucket_fails(self):
        code, out = run(SAMPLE.format(common=2, all=5) + "| F | maybe | x |\n")
        self.assertEqual(1, code, out)
        self.assertIn("unknown bucket 'maybe'", out)

    def test_the_real_inventory_is_up_to_date(self):
        code, out = run()
        self.assertEqual(0, code, out)


if __name__ == "__main__":
    unittest.main()
