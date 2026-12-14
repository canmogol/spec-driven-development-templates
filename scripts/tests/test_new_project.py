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
# Each CLI stack: a file only it has, and its Dependabot ecosystem.
CLI_STACKS = {"go": ("main.go", "gomod"), "rust": ("Cargo.lock", "cargo"), "java-graalvm": ("pom.xml", "maven")}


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
        self.assertIn("# To Do — Backend (Java, Spring Boot)", read(os.path.join(self.target, "backend/README.md")))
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
        self.assertIn('branches: ["master"]', read(os.path.join(self.target, ".github/workflows/ci.yml")))
        self.assertIn("\nmerge: agent\n", read(os.path.join(self.target, "AGENTS.md")))
        self.assertIn("merge: agent", read(os.path.join(self.target, "product/decisions.md")))
        self.assertEqual("common", read(os.path.join(self.target, ".github/required-checks")).split("\n")[-2])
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


class StackFilesTest(unittest.TestCase):
    """How a stack's files are placed: its folder, workflows at the root, Dependabot entries and testing rows."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.target = os.path.join(self.tmp, "web")
        code, out = run("--name", "Web", "--default-branch", "master", "--part", "frontend/react-vite", self.target)
        self.assertEqual(0, code, out)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_the_frontend_stack_is_placed_and_filled(self):
        self.assertEqual(0, check(self.target, "frontend/react-vite")[0])
        for rel in ("frontend/package.json", "frontend/package-lock.json", "frontend/.npmrc", "frontend/src/App.tsx",
                    "frontend/e2e/page.spec.ts", ".github/workflows/frontend.yml"):
            self.assertTrue(os.path.isfile(os.path.join(self.target, rel)), rel)
        for rel in ("frontend/.github", "frontend/testing.md", "frontend/node_modules", "frontend/dist"):
            self.assertFalse(os.path.exists(os.path.join(self.target, rel)), rel)
        self.assertIn("# Web — Frontend", read(os.path.join(self.target, "frontend/README.md")))
        self.assertIn("<title>Web</title>", read(os.path.join(self.target, "frontend/index.html")))
        self.assertIn('branches: ["master"]', read(os.path.join(self.target, ".github/workflows/frontend.yml")))

    def test_the_frontend_job_is_a_required_check(self):
        names = [n for n in read(os.path.join(self.target, ".github/required-checks")).splitlines()
                 if n and not n.startswith("#")]
        self.assertEqual(["common", "frontend"], names)
        p = subprocess.run([sys.executable, "-I", "scripts/check_required_checks.py", "."], cwd=self.target,
                           text=True, capture_output=True, check=False)
        self.assertEqual(0, p.returncode, p.stdout)

    def test_dependabot_gets_the_npm_entry_after_the_common_ones(self):
        text = read(os.path.join(self.target, ".github/dependabot.yml"))
        self.assertEqual(1, text.count("updates:"))
        self.assertLess(text.index("package-ecosystem: github-actions"), text.index("package-ecosystem: npm"))
        self.assertIn("directory: /frontend\n", text)

    def test_testing_rows_land_in_their_tables_without_a_second_header(self):
        text = read(os.path.join(self.target, "docs/testing/README.md"))
        self.assertEqual(1, text.count("| Layer | What | Where | Runs |"))
        tests = text[text.index("## Tests"):text.index("## Checks")]
        self.assertIn("| Browser (frontend) | Playwright on Chromium", tests)
        checks = text[text.index("## Checks"):text.index("## Manual checks")]
        self.assertIn("`npm audit --audit-level=high`", checks)
        not_done = text[text.index("## Not done and why"):]
        self.assertIn("| WebKit and Firefox in the CI browser checks |", not_done)

    def test_check_generated_names_a_missing_stack_file(self):
        os.remove(os.path.join(self.target, "frontend/package-lock.json"))
        os.remove(os.path.join(self.target, ".github/workflows/frontend.yml"))
        code, out = check(self.target, "frontend/react-vite")
        self.assertEqual(1, code, out)
        self.assertIn("frontend/package-lock.json: missing for --part frontend/react-vite", out)
        self.assertIn(".github/workflows/frontend.yml: missing for --part frontend/react-vite", out)


class BackendStacksTest(unittest.TestCase):
    """Each backend stack: placed, filled, its required check added, and the project's own checks passing."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_each_backend_stack_is_placed_with_its_check_and_workflows(self):
        for stack, manifest in (("java", "pom.xml"), ("go", "go.sum"), ("typescript", "package-lock.json"),
                                ("rust", "Cargo.lock")):
            target = os.path.join(self.tmp, stack)
            code, out = run("--name", "Srv", "--merge", "person", "--part", f"backend/{stack}", target)
            self.assertEqual(0, code, out)
            self.assertEqual(0, check(target, f"backend/{stack}")[0], stack)
            for rel in (f"backend/{manifest}", "backend/check.sh", ".github/workflows/backend.yml",
                        ".github/workflows/backend-nightly.yml", ".github/workflows/backend-codeql.yml"):
                self.assertTrue(os.path.isfile(os.path.join(target, rel)), f"{stack}: {rel}")
            self.assertTrue(os.access(os.path.join(target, "backend/check.sh"), os.X_OK), stack)
            self.assertFalse(os.path.exists(os.path.join(target, "backend/.github")), stack)
            self.assertIn("# Srv — Backend", read(os.path.join(target, "backend/README.md")))
            names = [s for s in read(os.path.join(target, ".github/required-checks")).splitlines()
                     if s and not s.startswith("#")]
            self.assertEqual(["common", "backend"], names, stack)
            self.assertIn("directory: /backend\n", read(os.path.join(target, ".github/dependabot.yml")))
            self.assertIn("\nmerge: person\n", read(os.path.join(target, "AGENTS.md")))
            for script in ("check_required_checks.py", "check_lockfiles.py", "check_action_pins.py"):
                p = subprocess.run([sys.executable, "-I", f"scripts/{script}", "."], cwd=target, text=True,
                                   capture_output=True, check=False)
                self.assertEqual(0, p.returncode, f"{stack} {script}: {p.stdout}{p.stderr}")

    def test_a_backend_and_the_frontend_together(self):
        target = os.path.join(self.tmp, "both")
        code, out = run("--name", "Both", "--part", "backend/go", "--part", "frontend/react-vite", target)
        self.assertEqual(0, code, out)
        self.assertEqual(0, check(target, "backend/go", "frontend/react-vite")[0])
        p = subprocess.run([sys.executable, "-I", "scripts/check_required_checks.py", "."], cwd=target, text=True,
                           capture_output=True, check=False)
        self.assertEqual(0, p.returncode, p.stdout)


class CliStacksTest(unittest.TestCase):
    """The CLI stacks: cli/_shared/ (release scripts, workflows, docs) first, then the stack with its setup action."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def make(self, stack):
        target = os.path.join(self.tmp, stack)
        code, out = run("--name", "Demo CLI", "--part", f"cli/{stack}", target)
        self.assertEqual(0, code, out)
        return target

    def test_every_cli_stack_gets_the_shared_files_and_its_own(self):
        for stack, (manifest, _) in CLI_STACKS.items():
            with self.subTest(stack=stack):
                target = self.make(stack)
                code, out = check(target, f"cli/{stack}")
                self.assertEqual(0, code, out)
                for rel in ("cli/" + manifest, "cli/scripts/install.sh", "cli/scripts/smoke.sh",
                            "cli/scripts/release-check.sh", "cli/scripts/version.sh", "cli/scripts/build.sh",
                            "cli/scripts/check.sh", "cli/scripts/nightly.sh", "cli/testdata/golden/help.txt",
                            "cli/docs/releasing.md", "cli/docs/releases/README.md", ".github/workflows/cli.yml",
                            ".github/workflows/cli-release.yml", ".github/workflows/cli-nightly.yml",
                            ".github/actions/cli-setup/action.yml"):
                    self.assertTrue(os.path.isfile(os.path.join(target, rel)), f"{stack}: {rel}")
                for gone in ("cli/.github", "cli/testing.md", "cli/_shared"):
                    self.assertFalse(os.path.exists(os.path.join(target, gone)), f"{stack}: {gone}")
                for script in ("install.sh", "smoke.sh", "release-check.sh", "build.sh", "check.sh"):
                    self.assertTrue(os.access(os.path.join(target, "cli/scripts", script), os.X_OK), script)
                self.assertIn("### Exit codes", read(os.path.join(target, "cli/README.md")))
                self.assertIn('name="demo-cli"', read(os.path.join(target, "cli/scripts/install.sh")))
                names = [n for n in read(os.path.join(target, ".github/required-checks")).splitlines()
                         if n and not n.startswith("#")]
                self.assertEqual(["common", "cli"], names, stack)
                for script in ("check_required_checks.py", "check_lockfiles.py", "check_action_pins.py"):
                    p = subprocess.run([sys.executable, "-I", f"scripts/{script}", "."], cwd=target, text=True,
                                       capture_output=True, check=False)
                    self.assertEqual(0, p.returncode, f"{stack} {script}: {p.stdout}{p.stderr}")

    def test_dependabot_and_the_testing_index_get_the_cli_entries(self):
        for stack, (_, ecosystem) in CLI_STACKS.items():
            with self.subTest(stack=stack):
                target = self.make(stack)
                dependabot = read(os.path.join(target, ".github/dependabot.yml"))
                self.assertEqual(1, dependabot.count("updates:"))
                self.assertIn("directory: /.github/actions/cli-setup", dependabot)
                self.assertIn(f"  - package-ecosystem: {ecosystem}\n    directory: /cli\n", dependabot)
                text = read(os.path.join(target, "docs/testing/README.md"))
                self.assertEqual(1, text.count("| Layer | What | Where | Runs |"))
                tests = text[text.index("## Tests"):text.index("## Checks")]
                self.assertIn("| Release pieces | `cli/scripts/release-check.sh`", tests)
                self.assertLess(tests.index("| Release pieces |"), tests.index("CLI) |"), "shared rows first")
                self.assertIn("CI `cli codeql`", text[text.index("## Checks"):text.index("## Manual checks")])
                self.assertIn("| macOS and Windows builds of the CLI |", text[text.index("## Not done and why"):])

    def test_the_shared_folder_is_not_a_stack(self):
        code, out = run("--name", "X", "--part", "cli/_shared", os.path.join(self.tmp, "x"))
        self.assertEqual(1, code, out)
        self.assertIn("unknown stack '_shared'", out)

    def test_check_generated_names_a_missing_shared_file_and_action(self):
        target = self.make("go")
        os.remove(os.path.join(target, "cli/scripts/install.sh"))
        os.remove(os.path.join(target, ".github/actions/cli-setup/action.yml"))
        code, out = check(target, "cli/go")
        self.assertEqual(1, code, out)
        self.assertIn("cli/scripts/install.sh: missing for --part cli/go", out)
        self.assertIn(".github/actions/cli-setup/action.yml: missing for --part cli/go", out)


class TestingRowsTest(unittest.TestCase):
    """merge_testing_rows against small files."""

    def setUp(self):
        sys.path.insert(0, SCRIPTS)
        import new_project
        self.np = new_project
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "docs", "testing"))
        self.index = os.path.join(self.tmp, "docs", "testing", "README.md")
        with open(self.index, "w", encoding="utf-8") as f:
            f.write("# T\n\n## Empty\n\nNone.\n\n## Checks\n\n| Check | Where |\n| --- | --- |\n| a | b |\n\n"
                    "## Other\n\nText.\n")
        self.rows = os.path.join(self.tmp, "testing.md")

    def tearDown(self):
        shutil.rmtree(self.tmp)
        sys.path.remove(SCRIPTS)

    def merge(self, text):
        with open(self.rows, "w", encoding="utf-8") as f:
            f.write(text)
        self.np.merge_testing_rows(self.rows, self.tmp)
        return read(self.index)

    def test_rows_go_after_the_last_row_of_the_table(self):
        out = self.merge("## Checks\n\n| Check | Where |\n| --- | --- |\n| c | d |\n| e | f |\n")
        self.assertIn("| a | b |\n| c | d |\n| e | f |\n\n## Other", out)

    def test_a_different_header_or_a_missing_heading_is_refused(self):
        with self.assertRaisesRegex(self.np.Refused, "has header"):
            self.merge("## Checks\n\n| Check | When |\n| --- | --- |\n| c | d |\n")
        with self.assertRaisesRegex(self.np.Refused, "has no '## Nope'"):
            self.merge("## Nope\n\n| X |\n| --- |\n| y |\n")
        with self.assertRaisesRegex(self.np.Refused, "no table under"):
            self.merge("## Other\n\n| X |\n| --- |\n| y |\n")
        with self.assertRaisesRegex(self.np.Refused, "no table under '## Empty'"):
            self.merge("## Empty\n\n| Check | Where |\n| --- | --- |\n| y | z |\n")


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
