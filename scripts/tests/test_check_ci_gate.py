"""Cases for scripts/check_ci_gate.py: the lint of the ci job's needs, and its pass or fail on the jobs' results."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "check_ci_gate.py")
ROOT = os.path.dirname(os.path.dirname(SCRIPT))

GOOD = """name: ci
on:
  pull_request:
jobs:
  lint:
    name: lint
    runs-on: ubuntu-24.04
    steps:
      - run: echo lint
  test:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@0123 # v1.0.0
  attribution:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-24.04
    steps:
      - run: echo ok
  ci:
    name: ci
    if: always()
    needs: [lint, test, attribution]
    env:
      MAY_SKIP: attribution
    runs-on: ubuntu-24.04
    steps:
      - run: python3 -I scripts/check_ci_gate.py results
"""


def run(*args, env=None):
    p = subprocess.run([sys.executable, "-I", SCRIPT, *args], capture_output=True, text=True, check=False,
                       env={**os.environ, **(env or {})})
    return p.returncode, p.stdout + p.stderr


class LintTest(unittest.TestCase):
    def lint(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ci.yml")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            return run("lint", path)

    def test_this_repositorys_ci_passes(self):
        code, out = run("lint", os.path.join(ROOT, ".github", "workflows", "ci.yml"))
        self.assertEqual(0, code, out)

    def test_a_gate_that_needs_every_job_passes(self):
        code, out = self.lint(GOOD)
        self.assertEqual(0, code, out)
        block = GOOD.replace("    needs: [lint, test, attribution]\n",
                             "    needs:\n      - lint\n      - 'test'\n      - attribution\n")
        code, out = self.lint(block)
        self.assertEqual(0, code, out)

    def test_a_new_job_missing_from_needs_fails(self):
        text = GOOD.replace("  ci:\n", "  deploy-check:\n    runs-on: ubuntu-24.04\n    steps:\n"
                                       "      - run: echo new\n  ci:\n")
        code, out = self.lint(text)
        self.assertEqual(1, code, out)
        self.assertIn("job 'deploy-check' is missing from 'ci''s needs", out)

    def test_no_gate_no_always_and_unknown_needs_fail(self):
        code, out = self.lint(GOOD.replace("  ci:\n", "  other:\n"))
        self.assertEqual(1, code, out)
        self.assertIn("no 'ci' job", out)
        code, out = self.lint(GOOD.replace("    if: always()\n", "    if: success()\n"))
        self.assertEqual(1, code, out)
        self.assertIn("must run with 'if: always()'", out)
        code, out = self.lint(GOOD.replace("    if: always()\n", ""))
        self.assertEqual(1, code, out)
        self.assertEqual(0, self.lint(GOOD.replace("if: always()", "if: ${{ always() }}"))[0])
        code, out = self.lint(GOOD.replace("[lint, test, attribution]", "[lint, test, attribution, gone]"))
        self.assertEqual(1, code, out)
        self.assertIn("'ci' needs 'gone', which is no job", out)

    def test_may_skip_only_for_a_needed_job_with_its_own_if(self):
        code, out = self.lint(GOOD.replace("MAY_SKIP: attribution", "MAY_SKIP: attribution, test"))
        self.assertEqual(1, code, out)
        self.assertIn("MAY_SKIP names 'test', which has no 'if:' of its own", out)
        code, out = self.lint(GOOD.replace("MAY_SKIP: attribution", "MAY_SKIP: nightly"))
        self.assertEqual(1, code, out)
        self.assertIn("MAY_SKIP names 'nightly', which 'ci' doesn't need", out)

    def test_a_missing_file_and_bad_arguments_are_usage_errors(self):
        self.assertEqual(2, run("lint", os.path.join(ROOT, "no-such.yml"))[0])
        self.assertEqual(2, run()[0])
        self.assertEqual(2, run("other")[0])


class ResultsTest(unittest.TestCase):
    def results(self, needs, may_skip="attribution"):
        if isinstance(needs, str):
            raw = needs
        else:
            raw = json.dumps({k: {"result": v, "outputs": {}} for k, v in needs.items()})
        return run("results", env={"NEEDS": raw, "MAY_SKIP": may_skip})

    def test_every_success_passes(self):
        code, out = self.results({"lint": "success", "test": "success", "attribution": "success"})
        self.assertEqual(0, code, out)
        self.assertIn("every job passed", out)

    def test_a_skip_by_design_passes(self):
        code, out = self.results({"lint": "success", "attribution": "skipped"})
        self.assertEqual(0, code, out)
        self.assertIn("attribution: skipped  (skipped by design)", out)

    def test_failure_cancelled_and_other_skips_fail(self):
        for result in ("failure", "cancelled", "skipped"):
            code, out = self.results({"lint": "success", "test": result})
            self.assertEqual(1, code, (result, out))
            self.assertIn(f"test: {result}  <- fails the gate", out)
        code, out = self.results({"lint": "failure", "attribution": "skipped"}, may_skip="")
        self.assertEqual(1, code, out)
        self.assertIn("attribution: skipped  <- fails the gate", out)

    def test_no_jobs_or_bad_json_fails(self):
        for raw in ("", "{}", "not json", "[]"):
            self.assertEqual(1, self.results(raw)[0], raw)


if __name__ == "__main__":
    unittest.main()
