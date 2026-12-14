"""Cases for scripts/check_source_name.py."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "check_source_name.py")
ROOT = os.path.dirname(os.path.dirname(SCRIPT))


def run(root):
    p = subprocess.run([sys.executable, "-I", SCRIPT, root], capture_output=True, text=True, check=False)
    return p.returncode, p.stdout + p.stderr


def write(root, rel, data):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class CheckSourceNameTest(unittest.TestCase):
    def test_the_templates_are_clean(self):
        code, out = run(ROOT)
        self.assertEqual(0, code, out)

    def test_the_name_in_any_case_file_or_folder_name_fails(self):
        with tempfile.TemporaryDirectory() as root:
            write(root, "common/AGENTS.md", b"ok\nFrom JHarness.\n")
            write(root, "backend/go/x.bin", b"\x00\xffjharness\x00")
            write(root, "cli/go/JHARNESS-notes/a.txt", b"fine\n")
            write(root, "frontend/react-vite/ok.ts", b"fine\n")
            write(root, "docs/inventory.md", b"[jharness.dev](https://example.invalid)\n")
            write(root, "common/node_modules/x/y.js", b"jharness\n")
            code, out = run(root)
            self.assertEqual(1, code, out)
            self.assertIn("common/AGENTS.md:2: names the source project", out)
            self.assertIn("backend/go/x.bin:1:", out)
            self.assertIn("cli/go/JHARNESS-notes", out)
            self.assertNotIn("docs/inventory.md", out)
            self.assertNotIn("node_modules", out)
            self.assertIn("3 places", out)


if __name__ == "__main__":
    unittest.main()
