"""Cases for scripts/new-project.sh and scripts/check_generated.py."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SCRIPTS)
PARTS = ["backend/java", "frontend/react-vite", "cli/go"]


def run(*args, cwd=None):
    p = subprocess.run(["sh", os.path.join(SCRIPTS, "new-project.sh"), *args], capture_output=True, text=True,
                       check=False, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


def check(target, *parts):
    args = [a for part in parts for a in ("--part", part)]
    p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "check_generated.py"), target, *args],
                       capture_output=True, text=True, check=False)
    return p.returncode, p.stdout + p.stderr


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)


class NewProjectTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.target = os.path.join(self.tmp, "todo")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def make(self, *extra, parts=PARTS):
        args = ["--name", "To Do", "--description", "A to-do list with a web app, a server and a CLI.",
                "--default-branch", "master", "--date", "2026-12-14"]
        for part in parts:
            args += ["--part", part]
        return run(*args, *extra, self.target)

    def test_a_project_with_three_parts_is_complete_and_filled(self):
        code, out = self.make()
        self.assertEqual(0, code, out)
        code, out = check(self.target, *PARTS)
        self.assertEqual(0, code, out)
        readme = read(os.path.join(self.target, "README.md"))
        self.assertIn("# To Do\n\nA to-do list with a web app, a server and a CLI.", readme)
        self.assertIn("| `backend/` | Backend: java |", readme)
        self.assertIn("| `cli/` | CLI: go |", readme)
        stack = read(os.path.join(self.target, "product/tech-stack.md"))
        self.assertIn("| Frontend | react-vite | `frontend/` |", stack)
        roadmap = read(os.path.join(self.target, "product/roadmap.md"))
        self.assertIn("backend/java, frontend/react-vite, cli/go", roadmap)
        self.assertIn('branches: ["master"]', read(os.path.join(self.target, ".github/workflows/ci.yml")))
        self.assertIn("Ratified 2026-12-14", read(os.path.join(self.target, "product/constitution.md")))
        self.assertIn("# To Do — Backend (java)", read(os.path.join(self.target, "backend/README.md")))
        self.assertEqual("Read and follow AGENTS.md.\n", read(os.path.join(self.target, "CLAUDE.md")))
        self.assertFalse(os.path.exists(os.path.join(self.target, "scripts", "__pycache__")))

    def test_the_generated_project_passes_its_own_checks(self):
        self.assertEqual(0, self.make()[0])
        for script in ("check_specs.py", "check_action_pins.py", "check_lockfiles.py"):
            p = subprocess.run([sys.executable, "-I", f"scripts/{script}", "."], cwd=self.target, text=True,
                               capture_output=True, check=False)
            self.assertEqual(0, p.returncode, script + p.stdout + p.stderr)
        p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests", "-t", "scripts/tests"],
                           cwd=self.target, text=True, capture_output=True, check=False)
        self.assertEqual(0, p.returncode, p.stderr[-2000:])

    def test_no_parts_and_default_values(self):
        code, out = run("--name", "My Tool", self.target)
        self.assertEqual(0, code, out)
        self.assertEqual(0, check(self.target)[0])
        self.assertIn("no parts yet", read(os.path.join(self.target, "product/decisions.md")))
        self.assertIn('branches: ["main"]', read(os.path.join(self.target, ".github/workflows/ci.yml")))
        self.assertNotIn("{{", read(os.path.join(self.target, "README.md")))

    def test_a_non_empty_target_is_refused_and_left_alone(self):
        os.makedirs(self.target)
        with open(os.path.join(self.target, "keep.txt"), "w", encoding="utf-8") as f:
            f.write("mine")
        code, out = self.make()
        self.assertEqual(1, code, out)
        self.assertIn("not an empty folder", out)
        self.assertEqual(["keep.txt"], os.listdir(self.target))
        self.assertEqual("mine", read(os.path.join(self.target, "keep.txt")))

    def test_a_file_target_is_refused_and_an_empty_folder_is_used(self):
        with open(self.target, "w", encoding="utf-8") as f:
            f.write("x")
        self.assertEqual(1, self.make()[0])
        os.remove(self.target)
        os.makedirs(self.target)
        self.assertEqual(0, self.make()[0])

    def test_bad_parts_are_refused_before_anything_is_written(self):
        for parts, message in ((["database/postgres"], "unknown type"), (["backend/cobol"], "unknown stack"),
                               (["backend/java", "backend/go"], "two stacks for backend")):
            code, out = self.make(parts=parts)
            self.assertEqual(1, code, out)
            self.assertIn(message, out)
            self.assertFalse(os.path.exists(self.target))

    def test_a_target_inside_the_templates_repository_is_refused(self):
        code, out = run("--name", "X", os.path.join(ROOT, "tmp-new-project"))
        self.assertEqual(1, code, out)
        self.assertIn("inside the templates repository", out)
        self.assertFalse(os.path.exists(os.path.join(ROOT, "tmp-new-project")))

    def test_a_bad_slug_is_refused(self):
        code, out = run("--name", "X", "--slug", "Not A Slug", self.target)
        self.assertEqual(1, code, out)
        self.assertFalse(os.path.exists(self.target))

    def test_git_turns_the_guards_on(self):
        code, out = self.make("--git")
        self.assertEqual(0, code, out)
        self.assertEqual(".githooks", git(self.target, "config", "core.hooksPath").stdout.strip())
        self.assertEqual("master", git(self.target, "symbolic-ref", "--short", "HEAD").stdout.strip())
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid"), ("commit.gpgsign", "false")):
            git(self.target, "config", key, value)
        git(self.target, "add", "-A")
        first = git(self.target, "commit", "-q", "-m", "Start from the templates")
        self.assertEqual(0, first.returncode, first.stderr)
        second = git(self.target, "commit", "-q", "--allow-empty", "-m", "Change on master")
        self.assertNotEqual(0, second.returncode)
        self.assertIn("no commits on master", second.stderr)


class CheckGeneratedTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.target = os.path.join(self.tmp, "p")
        code, out = run("--name", "P", "--part", "cli/rust", self.target)
        self.assertEqual(0, code, out)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_it_finds_leftovers_missing_files_and_a_wrong_pointer(self):
        with open(os.path.join(self.target, "docs/threat-model.md"), "a", encoding="utf-8") as f:
            f.write("{{OWNER}}\n")
        os.remove(os.path.join(self.target, "SECURITY.md"))
        os.chmod(os.path.join(self.target, ".githooks/pre-push"), 0o644)
        with open(os.path.join(self.target, "CLAUDE.md"), "a", encoding="utf-8") as f:
            f.write("More rules.\n")
        code, out = check(self.target, "cli/rust", "backend/go")
        self.assertEqual(1, code, out)
        for text in ("docs/threat-model.md: unfilled {{OWNER}}", "SECURITY.md: missing", ".githooks/pre-push: not",
                     "CLAUDE.md: must be exactly", "backend/README.md: missing"):
            self.assertIn(text, out)


if __name__ == "__main__":
    unittest.main()
