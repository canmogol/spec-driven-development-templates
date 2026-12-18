"""Cases for scripts/check_no_retries.py: each test-runner retry setting above 0 fails; 0 and other retries pass."""
import os
import tempfile
import unittest

from support import run_script, write_tree


def check(tree):
    with tempfile.TemporaryDirectory() as root:
        write_tree(root, tree)
        return run_script("check_no_retries.py", [root])


class NoRetriesTest(unittest.TestCase):
    def fails(self, tree, *messages):
        code, out = check(tree)
        self.assertEqual(1, code, out)
        for m in messages:
            self.assertIn(m, out)

    def passes(self, tree):
        code, out = check(tree)
        self.assertEqual(0, code, out)

    def test_each_retry_setting_above_zero_fails(self):
        cases = {
            "frontend/playwright.config.ts": "export default defineConfig({\n  retries: 2,\n});\n",
            "web/playwright.config.js": "module.exports = { retries: process.env.CI ? 2 : 0 };\n",
            "frontend/e2e/home.spec.ts": "test.describe.configure({ retries: 1 });\n",
            "frontend/vite.config.ts": "export default defineConfig({ test: { retry: 3 } });\n",
            "frontend/vitest.config.mts": "export default { test: {\n  retry: 1\n} };\n",
            "frontend/src/app.test.tsx": "it('loads', { retry: 2 }, () => {});\n",
            "backend/test/app.test.js": "jest.retryTimes(3);\n",
            "backend/__tests__/a.js": "jest.retryTimes(2, { logErrorsBeforeRetry: true });\n",
            "backend/pom.xml": "<configuration>\n<rerunFailingTestsCount>2</rerunFailingTestsCount>\n</configuration>",
            "backend/.mvn/maven.config": "-Dsurefire.rerunFailingTestsCount=1\n",
            "backend/check.sh": "./mvnw verify -Dfailsafe.rerunFailingTestsCount=3\n",
            "backend/.config/nextest.toml": "[profile.ci]\nretries = 2\n",
            "cli/.config/nextest.toml": "[profile.x]\nretries = { backoff = \"fixed\", count = 3, delay = \"1s\" }",
            "cli/scripts/check.sh": "cargo nextest run --retries 2\n",
            "frontend/package.json": '{"scripts": {"e2e": "playwright test --retries=1", "unit": "vitest --retry 2"}}',
            ".github/workflows/ci.yml": "      - run: npx playwright test --retries=2\n",
            "cli/ci.sh": "NEXTEST_RETRIES=2 cargo nextest run\n",
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.fails({name: text}, name + ":", "retries hide flaky tests")

    def test_zero_and_settings_that_are_not_test_retries_pass(self):
        self.passes({
            "frontend/playwright.config.ts": "export default defineConfig({\n  retries: 0,\n});\n",
            "frontend/vite.config.ts": "export default { test: { retry: 0 } };\n",
            "backend/pom.xml": "<rerunFailingTestsCount>0</rerunFailingTestsCount>\n",
            "backend/.mvn/maven.config": "-Daether.connector.http.retryHandler.count=5\n",
            ".config/nextest.toml": "[profile.default]\nretries = 0\n",
            "cli/scripts/install.sh": "curl -fsSL --retry 3 https://example.invalid/x -o x\n",
            "backend/src/client.ts": "const client = makeClient({ retries: 3 });\n",
            "docs/testing/README.md": "Playwright `retries: 2` is refused.\n",
            "scripts/tests/test_x.py": "TEXT = 'retries: 2'\n",
            "frontend/node_modules/x/playwright.config.js": "module.exports = { retries: 5 };\n",
        })

    def test_more_places_a_retry_is_set(self):
        cases = {
            "backend/pom.xml": "<properties>\n<surefire.rerunFailingTestsCount>2</surefire.rerunFailingTestsCount>\n",
            "cli/pom.xml": "<properties>\n<failsafe.rerunFailingTestsCount>1</failsafe.rerunFailingTestsCount>\n",
            "backend/jest.setup.js": "jest.retryTimes(2);\n",
            "backend/src/setup-tests.ts": "jest.retryTimes(1)\n",
            "frontend/playwright.ci.config.ts": "export default { retries: 1 };\n",
            "frontend/check.sh": "npx playwright test \\\n  --reporter=list \\\n  --retries=2\n",
            "build.gradle": "test {\n  retry {\n    maxRetries = 2\n  }\n}\n",
            "app/build.gradle": "test { retry { maxRetries 3 } }\n",
            "build.gradle.kts": "tasks.test {\n  retry {\n    maxRetries.set(1)\n  }\n}\n",
            "lib/build.gradle.kts": "retry { maxRetries = providers.gradleProperty(\"r\").get().toInt() }\n",
            "a/build.gradle": "test { retry { maxRetries.set 2 } }\n",
            "b/build.gradle.kts": "retry { maxRetries.value(2) }\n",
            "c/build.gradle.kts": "retry { maxRetries.convention(3) }\n",
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.fails({name: text}, name + ":")

    def test_off_values_pass(self):
        self.passes({
            "frontend/src/app.test.ts": "it('x', { retry: false }, () => {});\nit('y', { retry: 0 }, () => {});\n",
            "backend/pom.xml": "<surefire.rerunFailingTestsCount>0</surefire.rerunFailingTestsCount>\n",
            "build.gradle": "test { retry { maxRetries = 0 } }\n",
            "build.gradle.kts": "retry { maxRetries.set(0) }\n",
            "x/build.gradle": "retry { maxRetries.set 0 }\n",
            "y/build.gradle.kts": "retry { maxRetries.convention(0) }\n",
            "src/main/kotlin/Client.kt": "val maxRetries = 3\n",
            "frontend/check.sh": "npx playwright test \\\n  --retries=0\ncurl --retry 3 \\\n  https://example.invalid\n",
        })

    def test_links_and_other_non_regular_files_are_not_read(self):
        with tempfile.TemporaryDirectory() as root:
            write_tree(root, {"real/playwright.config.ts": "export default { retries: 0 };\n"})
            os.mkfifo(os.path.join(root, "pipe.ts"))
            os.symlink("/dev/zero", os.path.join(root, "zero.test.ts"))
            os.symlink(os.path.join(root, "real"), os.path.join(root, "linked"))
            code, out = run_script("check_no_retries.py", [root])
            self.assertEqual(0, code, out)

    def test_every_finding_is_named_with_its_line(self):
        code, out = check({"frontend/playwright.config.ts": "a\nretries: 2,\n",
                           "backend/pom.xml": "<x/>\n<rerunFailingTestsCount>1</rerunFailingTestsCount>\n"})
        self.assertEqual(1, code, out)
        self.assertIn("frontend/playwright.config.ts:2:", out)
        self.assertIn("backend/pom.xml:2:", out)
        self.assertIn("2 retry settings", out)


if __name__ == "__main__":
    unittest.main()
