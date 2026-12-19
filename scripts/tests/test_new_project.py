"""Cases for scripts/new-project.sh and scripts/check_generated.py."""
import os
import re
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


def name_of(target):
    """What the generated CLI's scripts/name.sh prints."""
    return subprocess.run([os.path.join(target, "cli/scripts/name.sh")], capture_output=True, text=True,
                          check=True).stdout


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
        self.assertIn("| `backend/` | Backend: Java, Spring Boot |", readme)
        self.assertIn("| `cli/` | CLI: Go, cobra |", readme)
        stack = read(os.path.join(self.target, "product/tech-stack.md"))
        self.assertIn("| Frontend | TypeScript, React, Vite (`frontend/react-vite`) | `frontend/` |", stack)
        self.assertIn("| Backend | Java, Spring Boot | Server | `backend/pom.xml` |", stack)
        self.assertNotIn("| <Part> |", stack)
        self.assertNotIn("<Request size", stack)
        contributing = read(os.path.join(self.target, "CONTRIBUTING.md"))
        self.assertIn("| `backend/` | `backend/check.sh` |\n| `frontend/` | `frontend/check.sh` |\n"
                      "| `cli/` | `cli/check.sh` |", contributing)
        roadmap = read(os.path.join(self.target, "product/roadmap.md"))
        self.assertIn("backend/java, frontend/react-vite, cli/go", roadmap)
        self.assertIn('branches: ["master"]', read(os.path.join(self.target, ".github/workflows/ci.yml")))
        self.assertIn("Ratified 2026-12-14", read(os.path.join(self.target, "product/constitution.md")))
        self.assertIn("# To Do — Backend (Java, Spring Boot)", read(os.path.join(self.target, "backend/README.md")))
        self.assertEqual("Read and follow AGENTS.md.\n", read(os.path.join(self.target, "CLAUDE.md")))
        self.assertFalse(os.path.exists(os.path.join(self.target, "scripts", "__pycache__")))

    def test_the_generated_project_passes_its_own_checks(self):
        self.assertEqual(0, self.make()[0])
        for script in ("check_specs.py", "check_action_pins.py", "check_lockfiles.py", "check_no_retries.py"):
            p = subprocess.run([sys.executable, "-I", f"scripts/{script}", "."], cwd=self.target, text=True,
                               capture_output=True, check=False)
            self.assertEqual(0, p.returncode, script + p.stdout + p.stderr)
        p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests", "-t", "scripts/tests"],
                           cwd=self.target, text=True, capture_output=True, check=False)
        self.assertEqual(0, p.returncode, p.stderr[-2000:])

    def test_the_review_procedure_and_its_ci_steps_come_with_every_project(self):
        self.assertEqual(0, self.make()[0])
        review = read(os.path.join(self.target, "docs/review.md"))
        for heading in ("## Who reviews", "## Depth", "## What to look for, in order", "## Every finding is verified",
                        "## The report", "## After the review", "## Redesign"):
            self.assertIn(heading, review)
        self.assertIn("| deep | <Areas from docs/threat-model.md> |", review)
        p = subprocess.run([sys.executable, "-I", "scripts/check_placeholders.py", "."], cwd=self.target, text=True,
                           capture_output=True, check=False)
        self.assertRegex(p.stdout + p.stderr, r"docs/review\.md:\d+.*<Areas from docs/threat-model\.md>")
        ci = read(os.path.join(self.target, ".github/workflows/ci.yml"))
        self.assertIn("types: [opened, synchronize, reopened, edited]", ci)
        self.assertIn('scripts/guard.py check-review "$BASE" "$HEAD" -', ci)
        self.assertIn("python3 -I scripts/check_no_retries.py .", ci)
        # Both are steps of the common job, the one required check every project has.
        self.assertIn("\ncommon\n", read(os.path.join(self.target, ".github/required-checks")))
        self.assertNotIn("\n  review:", ci)
        agents = read(os.path.join(self.target, "AGENTS.md"))
        self.assertIn("never as review comments", agents)
        self.assertIn("the agent still gets the review (step 6)", agents)
        self.assertIn("## Review", read(os.path.join(self.target, ".github/pull_request_template.md")))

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
                for script in ("install.sh", "smoke.sh", "release-check.sh", "build.sh", "check.sh", "name.sh"):
                    self.assertTrue(os.access(os.path.join(target, "cli/scripts", script), os.X_OK), script)
                self.assertIn("### Exit codes", read(os.path.join(target, "cli/README.md")))
                # The name has one place per stack, which scripts/name.sh reads; install.sh gets it at release.
                self.assertEqual("democli\n", name_of(target), stack)
                self.assertIn('\nname=""\n', read(os.path.join(target, "cli/scripts/install.sh")))
                self.assertTrue(os.access(os.path.join(target, "cli/check.sh"), os.X_OK), stack)
                self.assertTrue(os.path.isfile(os.path.join(target, ".github/workflows/cli-codeql.yml")), stack)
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
                self.assertIn("    directories:\n      - /\n      - /.github/actions/cli-setup\n", dependabot)
                self.assertEqual(1, dependabot.count("package-ecosystem: github-actions"))
                self.assertIn(f"  - package-ecosystem: {ecosystem}\n    directory: /cli\n", dependabot)
                text = read(os.path.join(target, "docs/testing/README.md"))
                self.assertEqual(1, text.count("| Layer | What | Where | Runs |"))
                tests = text[text.index("## Tests"):text.index("## Checks")]
                self.assertIn("| Release pieces | `cli/scripts/release-check.sh`", tests)
                self.assertLess(tests.index("| Release pieces |"), tests.index("| Unit (CLI) |"), "shared rows first")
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


class IntoTest(unittest.TestCase):
    """--into: the templates applied to an existing repository, as GitHub makes one."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "todo-app")
        os.makedirs(self.repo)
        git(self.tmp, "init", "-q", "-b", "main", self.repo)
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid"), ("commit.gpgsign", "false")):
            git(self.repo, "config", key, value)
        files = {"README.md": "# todo-app\n\nMade on GitHub.\n", "LICENSE": "MIT License\n",
                 ".gitignore": "build/\n.env\n# mine\n"}
        for name, text in files.items():
            with open(os.path.join(self.repo, name), "w", encoding="utf-8") as f:
                f.write(text)
        git(self.repo, "add", *files)
        git(self.repo, "commit", "-q", "-m", "Initial commit")
        git(self.repo, "remote", "add", "origin", "git@github.com:example/todo-app.git")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def into(self, *extra):
        return run("--name", "To Do", "--part", "backend/go", "--part", "cli/go", *extra, "--into", self.repo)

    def test_it_keeps_the_license_replaces_the_readme_and_merges_gitignore(self):
        code, out = self.into("--git")
        self.assertEqual(0, code, out)
        self.assertEqual(0, check(self.repo, "backend/go", "cli/go")[0])
        self.assertEqual("MIT License\n", read(os.path.join(self.repo, "LICENSE")))
        self.assertIn("# To Do\n", read(os.path.join(self.repo, "README.md")))
        ignore = read(os.path.join(self.repo, ".gitignore"))
        self.assertTrue(ignore.startswith("build/\n.env\n# mine\n\n# From the project templates\n"), repr(ignore))
        self.assertEqual(1, ignore.count(".env\n"))
        self.assertIn("__pycache__/", ignore)
        for line in ("README.md: replaced by the template's (the old one is in git history)",
                     ".gitignore: merged", "LICENSE: kept", "default branch main, repository example/todo-app"):
            self.assertIn(line, out)
        self.assertNotIn("add a LICENSE", out)
        self.assertIn('branches: ["main"]', read(os.path.join(self.repo, ".github/workflows/ci.yml")))
        self.assertIn("module github.com/example/todo-app/backend\n", read(os.path.join(self.repo, "backend/go.mod")))
        self.assertIn("module github.com/example/todo-app/cli\n", read(os.path.join(self.repo, "cli/go.mod")))
        self.assertIn("https://github.com/example/todo-app/releases/latest/download/install.sh",
                      read(os.path.join(self.repo, "cli/README.md")))
        self.assertEqual(".githooks", git(self.repo, "config", "core.hooksPath").stdout.strip())
        self.assertEqual("", git(self.repo, "log", "--oneline", "-1", "--", "AGENTS.md").stdout)

    def test_a_path_both_have_refuses_the_run_and_writes_nothing(self):
        os.makedirs(os.path.join(self.repo, ".github"))
        with open(os.path.join(self.repo, ".github", "dependabot.yml"), "w", encoding="utf-8") as f:
            f.write("version: 2\n")
        with open(os.path.join(self.repo, "scripts"), "w", encoding="utf-8") as f:
            f.write("a file where the templates put a folder\n")
        git(self.repo, "add", ".github/dependabot.yml", "scripts")
        git(self.repo, "commit", "-q", "-m", "More")
        code, out = self.into()
        self.assertEqual(1, code, out)
        self.assertIn("nothing was written", out)
        self.assertIn("  .github/dependabot.yml", out)
        self.assertIn("  scripts\n", out)
        self.assertEqual("", git(self.repo, "status", "--porcelain").stdout)
        self.assertEqual("# todo-app\n\nMade on GitHub.\n", read(os.path.join(self.repo, "README.md")))

    def test_a_dirty_tree_a_plain_folder_and_two_targets_are_refused(self):
        with open(os.path.join(self.repo, "notes.txt"), "w", encoding="utf-8") as f:
            f.write("not committed\n")
        code, out = self.into()
        self.assertEqual(1, code, out)
        self.assertIn("uncommitted changes", out)
        plain = os.path.join(self.tmp, "plain")
        os.makedirs(plain)
        code, out = run("--name", "X", "--into", plain)
        self.assertEqual(1, code, out)
        self.assertIn("not the top folder of a git repository", out)
        self.assertEqual([], os.listdir(plain))
        code, out = run("--name", "X", "--into", plain, os.path.join(self.tmp, "other"))
        self.assertEqual(2, code, out)
        self.assertIn("either a TARGET folder or --into EXISTING", out)

    def test_options_win_over_what_the_repository_says(self):
        code, out = self.into("--repo", "someone/else", "--default-branch", "master")
        self.assertEqual(0, code, out)
        self.assertIn('branches: ["master"]', read(os.path.join(self.repo, ".github/workflows/ci.yml")))
        self.assertIn("module github.com/someone/else/cli\n", read(os.path.join(self.repo, "cli/go.mod")))


class OptionsTest(unittest.TestCase):
    """--repo, --cli-name and the stacks' display names."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.target = os.path.join(self.tmp, "p")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_repo_and_cli_name_fill_urls_module_paths_and_the_command(self):
        code, out = run("--name", "To Do", "--repo", "example/todo-app", "--cli-name", "todo-cli",
                        "--part", "cli/rust", "--part", "backend/go", self.target)
        self.assertEqual(0, code, out)
        self.assertEqual(0, check(self.target, "cli/rust", "backend/go")[0])
        self.assertIn('name = "todo-cli"', read(os.path.join(self.target, "cli/Cargo.toml")))
        self.assertIn("Usage: todo-cli <COMMAND>", read(os.path.join(self.target, "cli/testdata/golden/help.txt")))
        self.assertEqual("todo-cli\n", name_of(self.target))
        self.assertIn("github.com/example/todo-app/releases", read(os.path.join(self.target, "cli/docs/releasing.md")))
        self.assertIn('"github.com/example/todo-app/backend/internal/api"',
                      read(os.path.join(self.target, "backend/cmd/server/main.go")))
        self.assertNotIn("no --repo given", out)

    def test_the_defaults_and_bad_values(self):
        code, out = run("--name", "To Do", "--part", "cli/java-graalvm", self.target)
        self.assertEqual(0, code, out)
        self.assertIn('NAME = "todo"', read(os.path.join(self.target, "cli/src/main/java/cli/Main.java")))
        self.assertIn("<cli.name>todo</cli.name>", read(os.path.join(self.target, "cli/pom.xml")))
        self.assertEqual("todo\n", name_of(self.target))
        self.assertIn("<artifactId>to-do</artifactId>", read(os.path.join(self.target, "cli/pom.xml")))
        self.assertIn("github.com/OWNER/to-do/releases", read(os.path.join(self.target, "cli/README.md")))
        self.assertIn("no --repo given: replace OWNER", out)
        self.assertIn("add a LICENSE", out)
        for args, message in ((["--repo", "not-a-repo"], "is not OWNER/NAME"), (["--repo", "a/b/c"], "OWNER/NAME"),
                              (["--cli-name", "1st"], "must start with a letter"),
                              (["--cli-name", "Todo"], "must start with a letter")):
            code, out = run("--name", "X", *args, os.path.join(self.tmp, "bad"))
            self.assertEqual(1, code, out)
            self.assertIn(message, out)
            self.assertFalse(os.path.exists(os.path.join(self.tmp, "bad")))

    def test_every_stack_readme_names_its_display_name(self):
        for kind in ("backend", "frontend", "cli"):
            for stack in sorted(os.listdir(os.path.join(ROOT, kind))):
                path = os.path.join(ROOT, kind, stack, "README.md")
                if os.path.isfile(path):
                    with open(path, encoding="utf-8") as f:
                        first = f.readline()
                    self.assertRegex(first, r"^# \{\{PROJECT_NAME\}\} — \w+ \([^()]+\)$", path)

    def test_no_parts_keeps_the_placeholder_rows(self):
        code, out = run("--name", "Bare", self.target)
        self.assertEqual(0, code, out)
        self.assertIn("| — | No parts yet |", read(os.path.join(self.target, "CONTRIBUTING.md")))
        self.assertIn("| <Part> |", read(os.path.join(self.target, "product/tech-stack.md")))
        self.assertIn("| T-03 | <Threat> |", read(os.path.join(self.target, "docs/threat-model.md")))


class FragmentRowsTest(unittest.TestCase):
    """merge_rows: placeholder rows go when a part adds rows; threat numbers continue."""

    def setUp(self):
        sys.path.insert(0, SCRIPTS)
        import new_project
        self.np = new_project
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "docs"))
        self.model = os.path.join(self.tmp, "docs", "threat-model.md")
        with open(self.model, "w", encoding="utf-8") as f:
            f.write("# M\n\n## Threats\n\n| ID | Threat | Test |\n| --- | --- | --- |\n| T-01 | Real | t |\n"
                    "| T-02 | <Threat> | <Test> |\n\n## Assets\n\n| Asset | Why |\n| --- | --- |\n"
                    "| <Data> | <Cost> |\n")
        self.rows = os.path.join(self.tmp, "threat-model.md")

    def tearDown(self):
        shutil.rmtree(self.tmp)
        sys.path.remove(SCRIPTS)

    def test_placeholder_rows_go_and_threat_ids_continue(self):
        with open(self.rows, "w", encoding="utf-8") as f:
            f.write("## Threats\n\n| ID | Threat | Test |\n| --- | --- | --- |\n| T-NN | One | a |\n"
                    "| T-NN | Two | b |\n")
        self.np.merge_rows(self.rows, self.tmp, os.path.join("docs", "threat-model.md"))
        out = read(self.model)
        self.assertIn("| T-01 | Real | t |\n| T-02 | One | a |\n| T-03 | Two | b |\n\n## Assets", out)
        self.assertNotIn("<Threat>", out)
        self.assertIn("| <Data> | <Cost> |", out)


class CheckGeneratedPlaceholdersTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.target = os.path.join(self.tmp, "p")
        code, out = run("--name", "P", "--part", "backend/go", self.target)
        self.assertEqual(0, code, out)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_it_finds_fill_ins_a_part_left_behind(self):
        self.assertEqual(0, check(self.target, "backend/go")[0])
        with open(os.path.join(self.target, "backend/README.md"), "a", encoding="utf-8") as f:
            f.write("\nAnswers within <N> days; `<Code>` is fine.\n")
        path = os.path.join(self.target, "product/tech-stack.md")
        row = "| Backend | Go, `net"
        text = read(path).replace(row, "| <Part> | <Tool> | <Use> | <File> |\n" + row, 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        code, out = check(self.target, "backend/go")
        self.assertEqual(1, code, out)
        self.assertIn("backend/README.md: placeholder <N> left by --part backend/go", out)
        self.assertNotIn("<Code>", out)
        self.assertIn("product/tech-stack.md: placeholder row under '## Tools of the parts', which --part backend/go"
                      " fills: | <Part> |", out)

    def test_the_license_notices_third_party_texts_are_not_fill_ins(self):
        for rel in ("backend/THIRD-PARTY-NOTICES.md", "backend/third-party-licenses/x@1/LICENSE.md"):
            os.makedirs(os.path.dirname(os.path.join(self.target, rel)), exist_ok=True)
            with open(os.path.join(self.target, rel), "a", encoding="utf-8") as f:
                f.write("\nCopyright <Year> <Owner>\n")
        code, out = check(self.target, "backend/go")
        self.assertEqual(0, code, out)


if __name__ == "__main__":
    unittest.main()


# What each combined/ folder puts in a project.
COMBINED_FILES = {"contract": ["contract/README.md", "contract/examples/health.json", "scripts/backend.py",
                               "scripts/tests/test_backend.py", ".github/workflows/contract.yml"],
                  "backend-frontend": ["frontend/e2e-backend.sh", ".github/workflows/e2e-frontend.yml"],
                  "backend-cli": ["cli/scripts/smoke-backend.sh", ".github/workflows/e2e-cli.yml"]}


class CombinedTest(unittest.TestCase):
    """combined/NAME/ folders: added when the parts work together, placed like a stack's, checked by check_generated."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def make(self, *parts):
        target = os.path.join(self.tmp, "-".join(p.replace("/", "_") for p in parts) or "none")
        code, out = run("--name", "Demo", "--description", "A demo.", *[a for p in parts for a in ("--part", p)],
                        target)
        self.assertEqual(0, code, out)
        self.assertEqual(0, check(target, *parts)[0], check(target, *parts)[1])
        return target

    def present(self, target):
        return {name for name, files in COMBINED_FILES.items()
                if all(os.path.isfile(os.path.join(target, f)) for f in files)}

    def test_each_folder_comes_with_the_parts_that_need_it(self):
        for parts, want in [
            (("backend/go", "frontend/react-vite", "cli/go"), {"contract", "backend-frontend", "backend-cli"}),
            (("backend/rust", "cli/rust"), {"contract", "backend-cli"}),
            (("backend/typescript", "frontend/react-vite"), {"contract", "backend-frontend"}),
            (("backend/java",), set()),
            (("frontend/react-vite", "cli/go"), set()),
            ((), set()),
        ]:
            with self.subTest(parts=parts):
                target = self.make(*parts)
                self.assertEqual(want, self.present(target))
                for name, files in COMBINED_FILES.items():
                    if name not in want:
                        self.assertFalse(any(os.path.exists(os.path.join(target, f)) for f in files), name)

    def test_the_jobs_are_required_and_the_rows_replace_the_placeholder(self):
        target = self.make("backend/go", "frontend/react-vite", "cli/go")
        names = [n for n in read(os.path.join(target, ".github/required-checks")).splitlines()
                 if n and not n.startswith("#")]
        self.assertEqual(["common", "backend", "frontend", "cli", "contract", "e2e-frontend", "e2e-cli"], names)
        testing = read(os.path.join(target, "docs/testing/README.md"))
        for row in ("| Contract (backend) |", "| End to end (frontend and backend) |",
                    "| End to end (CLI and backend) |"):
            self.assertIn(row, testing)
        self.assertNotIn("| <End to end> |", testing)
        self.assertIn("      - /.github/actions/backend-setup\n", read(os.path.join(target, ".github/dependabot.yml")))
        for script in ("frontend/e2e-backend.sh", "cli/scripts/smoke-backend.sh", "backend/serve.sh"):
            self.assertTrue(os.access(os.path.join(target, script), os.X_OK), script)
        p = subprocess.run([sys.executable, "-I", "scripts/check_required_checks.py", "."], cwd=target, text=True,
                           capture_output=True, check=False)
        self.assertEqual(0, p.returncode, p.stdout + p.stderr)

    def test_check_generated_names_a_missing_combined_file(self):
        target = self.make("backend/go", "cli/go")
        os.remove(os.path.join(target, "cli/scripts/smoke-backend.sh"))
        code, out = check(target, "backend/go", "cli/go")
        self.assertEqual(1, code, out)
        self.assertIn("cli/scripts/smoke-backend.sh: missing for --part combined/backend-cli", out)

    def test_every_backend_stack_serves_and_sets_up_the_same_way(self):
        for stack in sorted(os.listdir(os.path.join(ROOT, "backend"))):
            if not os.path.isdir(os.path.join(ROOT, "backend", stack)):
                continue
            with self.subTest(stack=stack):
                serve = os.path.join(ROOT, "backend", stack, "serve.sh")
                self.assertTrue(os.access(serve, os.X_OK), serve)
                self.assertIn("build) build ;;", read(serve))
                self.assertIn("run) run ;;", read(serve))
                action = os.path.join(ROOT, "backend", stack, ".github/actions/backend-setup/action.yml")
                self.assertIn("name: backend-setup", read(action))
                self.assertIn("uses: ./.github/actions/backend-setup",
                              read(os.path.join(ROOT, "backend", stack, ".github/workflows/backend.yml")))


class PullRequestWorkflowsTest(unittest.TestCase):
    def test_no_pull_request_workflow_reads_a_repository_variable(self):
        # A PR check built from a repository variable would test a deployment, not the change (spec 007).
        found = []
        for folder, _, names in os.walk(ROOT):
            if "/.git" in folder or "node_modules" in folder:
                continue
            for name in names:
                path = os.path.join(folder, name)
                if folder.endswith(os.path.join(".github", "workflows")) and name.endswith(".yml") \
                        and "vars." in read(path):
                    found.append(os.path.relpath(path, ROOT))
        self.assertEqual([], found)


class RemoveTheSampleTest(unittest.TestCase):
    """Every stack's README lists where its sample lives; each listed path must exist in a generated project."""
    PROJECTS = (("backend/go", "frontend/react-vite", "cli/go"),
                ("backend/java", "frontend/react-vite", "cli/rust"),
                ("backend/typescript", "frontend/react-vite", "cli/java-graalvm"),
                ("backend/rust", "cli/go"))

    @staticmethod
    def listed_paths(readme):
        text = read(readme)
        if "\n## Remove the sample\n" not in text:
            return None
        section = text.split("\n## Remove the sample\n", 1)[1].split("\n## ", 1)[0]
        rows = [line for line in section.splitlines() if line.startswith("| `")]
        return [p for row in rows for p in re.findall(r"`([^`]+)`", row.split("|")[1])]

    def test_every_listed_place_exists(self):
        covered = set()
        with tempfile.TemporaryDirectory() as tmp:
            for i, parts in enumerate(self.PROJECTS):
                target = os.path.join(tmp, str(i))
                code, out = run("--name", "Demo", *[a for p in parts for a in ("--part", p)], target)
                self.assertEqual(0, code, out)
                for part in parts:
                    paths = self.listed_paths(os.path.join(target, part.split("/")[0], "README.md"))
                    self.assertTrue(paths, f"{part}: README.md has no 'Remove the sample' table")
                    for path in paths:
                        self.assertTrue(os.path.exists(os.path.join(target, path)), f"{part}: {path}")
                    covered.add(part)
        every = {f"{k}/{s}" for k in ("backend", "frontend", "cli") for s in os.listdir(os.path.join(ROOT, k))
                 if os.path.isfile(os.path.join(ROOT, k, s, "README.md"))}
        self.assertEqual(every, covered)
