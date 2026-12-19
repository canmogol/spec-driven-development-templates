"""Cases for scripts/check_placeholders.py."""
import tempfile
import unittest

from support import run_script, write_tree

ROADMAP = "# R\n\n## Phase 0 — Foundation\n\n- [{a}] One\n- [{b}] Two\n\n## Phase 1 — <Title>\n\n- [ ] <Item>\n"


def run(tree):
    with tempfile.TemporaryDirectory() as root:
        write_tree(root, tree)
        return run_script("check_placeholders.py", [root])


class CheckPlaceholdersTest(unittest.TestCase):
    def test_placeholders_are_warnings_while_phase_0_is_open(self):
        code, out = run({"product/roadmap.md": ROADMAP.format(a="x", b=" "), "SECURITY.md": "Within <N> days.\n"})
        self.assertEqual(0, code, out)
        self.assertIn("SECURITY.md:1: warning: placeholder <N> is not filled in", out)
        self.assertIn("product/roadmap.md:8: warning: placeholder <Title>", out)
        self.assertIn("3 placeholders left; they become errors once Phase 0 is ticked", out)

    def test_placeholders_are_errors_once_phase_0_is_ticked(self):
        code, out = run({"product/roadmap.md": ROADMAP.format(a="x", b="X"), "docs/threat-model.md": "| <Asset> |\n"})
        self.assertEqual(1, code, out)
        self.assertIn("docs/threat-model.md:1: error: placeholder <Asset>", out)
        self.assertIn("Phase 0 is ticked", out)

    def test_code_comments_tags_links_and_skipped_folders_do_not_count(self):
        text = ("Copy `specs/NNN-<Slug>/`.\n<!-- <Not this> -->\n<details>\n<https://example.invalid>\n"
                "```text\n<In a fence>\n```\nA <b>tag</b>.\n")
        code, out = run({"product/roadmap.md": ROADMAP.format(a="x", b="x").replace("<Title>", "One")
                         .replace("<Item>", "Item"), "README.md": text, "specs/000-template/spec.md": "<Title>\n",
                         ".github/pull_request_template.md": "<What changed>\n", "node_modules/x/README.md": "<X>\n",
                         "cli/THIRD-PARTY-NOTICES.md": "| Copyright Ada <Ada at example> |\n",
                         "cli/third-party-licenses/x@1/LICENSE.md": "Copyright <Year> <Owner>\n",
                         "notes.txt": "<Not markdown>\n"})
        self.assertEqual(0, code, out)
        self.assertIn("no placeholders left", out)

    def test_no_roadmap_means_warnings(self):
        code, out = run({"product/mission.md": "<Who it is for>\n"})
        self.assertEqual(0, code, out)
        self.assertIn("product/mission.md:1: warning", out)


if __name__ == "__main__":
    unittest.main()
