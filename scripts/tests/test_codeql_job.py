"""Cases for scripts/codeql_job.py, on generated projects and on small workflows."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SCRIPTS)
# Each stack with a CodeQL job: (workflow, job) -> the settings the templates' CI must get.
EXPECTED = {
    "backend/java": ("backend-codeql.yml", "analyze", {"languages": "java-kotlin", "build-mode": "none",
                                                       "source-root": "backend", "setup": "none"}),
    "backend/go": ("backend-codeql.yml", "analyze", {"languages": "go", "build-mode": "autobuild", "setup": "go",
                                                     "go-version-file": "backend/go.mod"}),
    "backend/typescript": ("backend-codeql.yml", "analyze", {"languages": "javascript-typescript",
                                                             "build-mode": "none"}),
    "backend/rust": ("backend-codeql.yml", "analyze", {"languages": "rust", "build-mode": "none"}),
    "frontend/react-vite": ("frontend-codeql.yml", "codeql", {"languages": "javascript-typescript",
                                                              "build-mode": "none",
                                                       "source-root": "", "category": "frontend"}),
    "cli/go": ("cli-codeql.yml", "codeql", {"languages": "go", "build-mode": "manual", "setup": "cli",
                                     "build": "cli/scripts/build.sh"}),
    "cli/rust": ("cli-codeql.yml", "codeql", {"languages": "rust", "build-mode": "none", "build": ""}),
    "cli/java-graalvm": ("cli-codeql.yml", "codeql", {"languages": "java-kotlin", "build-mode": "none", "build": ""}),
}


def run(project, workflow, job):
    p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "codeql_job.py"), project, workflow, job],
                       capture_output=True, text=True, check=False)
    return p.returncode, p.stdout, p.stderr


def outputs(text):
    found, lines = {}, iter(text.splitlines())
    for line in lines:
        if "<<" in line and "=" not in line.split("<<")[0]:
            key, delimiter = line.split("<<", 1)
            found[key] = "\n".join(iter(lambda: next(lines), delimiter))
        else:
            key, _, value = line.partition("=")
            found[key] = value
    return found


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class GeneratedJobsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def make(self, part):
        target = os.path.join(self.tmp, part.replace("/", "-"))
        if not os.path.isdir(target):
            p = subprocess.run(["sh", os.path.join(SCRIPTS, "new-project.sh"), "--name", "Demo", "--part", part,
                                target], capture_output=True, text=True, check=False)
            self.assertEqual(0, p.returncode, p.stdout + p.stderr)
        return target

    def test_every_stack_job_gives_its_settings(self):
        for part, (workflow, job, want) in EXPECTED.items():
            with self.subTest(part=part):
                code, out, err = run(self.make(part), workflow, job)
                self.assertEqual(0, code, err)
                got = outputs(out)
                for key, value in want.items():
                    self.assertEqual(value, got.get(key), f"{part} {key}")
                self.assertEqual("security-extended", got["queries"], part)
                self.assertRegex(got["init-ref"], r"^[0-9a-f]{40}$", part)

    def test_the_frontend_config_is_multi_line(self):
        code, out, err = run(self.make("frontend/react-vite"), "frontend-codeql.yml", "codeql")
        self.assertEqual(0, code, err)
        self.assertIn("config<<CODEQL_JOB_EOF\npaths:\n  - frontend\npaths-ignore:\n", out)
        self.assertEqual("paths:\n  - frontend\npaths-ignore:\n  - frontend/node_modules", outputs(out)["config"])

    def test_the_ci_matrix_covers_every_stack_with_codeql(self):
        ci = read(os.path.join(ROOT, ".github", "workflows", "ci.yml"))
        rows = re.findall(r"- \{ part: (\S+), workflow: (\S+), job: (\S+) \}", ci)
        self.assertEqual({p: (w, j) for p, (w, j, _) in EXPECTED.items()}, {p: (w, j) for p, w, j in rows})
        stacks = set()
        for kind in ("backend", "frontend", "cli"):
            for stack in os.listdir(os.path.join(ROOT, kind)):
                if os.path.isdir(os.path.join(ROOT, kind, stack)) and stack != "_shared":
                    stacks.add(f"{kind}/{stack}")
        self.assertEqual(stacks, set(EXPECTED), "a stack without a row here and in the CI matrix")

    def test_the_ci_uses_the_codeql_action_the_stacks_use(self):
        pin = re.compile(r"github/codeql-action/(?:init|analyze)@([0-9a-f]{40})")
        ci = set(pin.findall(read(os.path.join(ROOT, ".github", "workflows", "ci.yml"))))
        stacks = set()
        for folder, _, names in os.walk(ROOT):
            if {".git", "node_modules"} & set(folder.split(os.sep)):
                continue
            for name in names:
                if name.endswith(".yml") and os.path.basename(folder) == "workflows" and folder != os.path.join(
                        ROOT, ".github", "workflows"):
                    stacks.update(pin.findall(read(os.path.join(folder, name))))
        self.assertEqual(1, len(stacks), stacks)
        self.assertEqual(stacks, ci)


WORKFLOW = """name: x
on:
  pull_request:
jobs:
  other:
    steps:
      - run: echo other
  codeql:
    name: x codeql
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
{extra}
      - uses: github/codeql-action/init@819595899d1cfe1cc8699600736abce75d59edb3 # v4.39.6
        with:
          languages: python
          build-mode: none

      - uses: github/codeql-action/analyze@819595899d1cfe1cc8699600736abce75d59edb3 # v4.39.6
        with:
          category: "x"
"""


class SmallWorkflowsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, ".github", "workflows"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def job(self, extra="", job="codeql"):
        with open(os.path.join(self.tmp, ".github", "workflows", "x.yml"), "w", encoding="utf-8") as f:
            f.write(WORKFLOW.format(extra=extra))
        return run(self.tmp, "x.yml", job)

    def test_a_plain_job(self):
        code, out, err = self.job()
        self.assertEqual(0, code, err)
        got = outputs(out)
        self.assertEqual(("python", "none", "x", "none"),
                         (got["languages"], got["build-mode"], got["category"], got["setup"]))
        self.assertEqual("819595899d1cfe1cc8699600736abce75d59edb3", got["analyze-ref"])

    def test_an_unknown_step_is_refused(self):
        code, _, err = self.job("      - uses: some/action@0000000000000000000000000000000000000000 # v1.0.0")
        self.assertEqual(1, code)
        self.assertIn("a step the templates' CI can't run: some/action", err)

    def test_a_run_step_without_the_build_mode_test_is_refused(self):
        code, _, err = self.job("      - name: Generate code\n        run: make gen")
        self.assertEqual(1, code)
        self.assertIn("a run step without the build-mode test: 'Generate code'", err)

    def test_an_unknown_local_action_is_refused(self):
        code, _, err = self.job("      - uses: ./.github/actions/other")
        self.assertEqual(1, code)
        self.assertIn("unknown local action", err)

    def test_a_missing_job_or_workflow_is_refused(self):
        self.assertIn("no job 'nope'", self.job(job="nope")[2])
        code, _, err = run(self.tmp, "missing.yml", "codeql")
        self.assertEqual(1, code)
        self.assertIn("missing.yml", err)

    def test_another_job_is_read_on_its_own(self):
        code, _, err = self.job(job="other")
        self.assertEqual(1, code)
        self.assertIn("a run step without the build-mode test", err)


if __name__ == "__main__":
    unittest.main()
