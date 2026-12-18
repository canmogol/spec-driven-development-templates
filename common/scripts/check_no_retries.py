#!/usr/bin/env python3
"""Fails when a test runner is set to retry failing tests: a retry hides a flaky test instead of fixing it.

| Runner | Setting read | Where |
| --- | --- | --- |
| Playwright | `retries:` | `playwright.config.*` and test files |
| Vitest | `retry:` | `vitest.config.*`, `vite.config.*`, `vitest.workspace.*` and test files |
| Jest | `jest.retryTimes(N)` | Test files, `jest.config.*` |
| Maven Surefire and Failsafe | `rerunFailingTestsCount` (`<...>N</...>` or `...=N`) | Every file read |
| cargo nextest | `retries =` (`N` or `{ count = N }`); `NEXTEST_RETRIES` | `nextest.toml`; every file read |
| Any of them, on a command line | `--retries N`, `--retries=N`, `--retry N` on a line naming it | Every file read |

A setting passes only when its value is a literal `0`: `process.env.CI ? 2 : 0` fails. Test files are JavaScript or
TypeScript files named `*.test.*` or `*.spec.*`, or under a folder named `test`, `tests`, `e2e` or `__tests__`.
Every file read means every text file but Markdown and Python (docs and these scripts' tests name the settings), in
every folder but `.git` and built or downloaded ones. `go test` has no retry setting; `curl --retry` and Maven's
resolver retries are not test retries. A retry loop written in a script is out of this check's reach.

Usage: python3 -I scripts/check_no_retries.py [ROOT]
"""
import os
import re
import sys

SKIP = {".git", "node_modules", "target", "dist", "build", "vendor", ".venv", "__pycache__", "coverage",
        "playwright-report", "test-results", ".ruff_cache"}
JS = (".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".jsx", ".tsx")
CONFIGS = ("playwright.config.", "vitest.config.", "vite.config.", "vitest.workspace.", "jest.config.")
TEST_FOLDERS = {"test", "tests", "e2e", "__tests__"}
VALUE = r"([^,}\n)]*)"
JS_SETTINGS = [("retries", re.compile(r"\bretries\s*:\s*" + VALUE)),
               ("retry", re.compile(r"\bretry\s*:\s*" + VALUE)),
               ("jest.retryTimes", re.compile(r"\bretryTimes\s*\(\s*([^,)\n]*)"))]
EVERYWHERE = [("rerunFailingTestsCount", re.compile(r"<rerunFailingTestsCount>\s*([^<]*)<")),
              ("rerunFailingTestsCount", re.compile(r"rerunFailingTestsCount\s*=\s*([^\s\"']*)")),
              ("NEXTEST_RETRIES", re.compile(r"\bNEXTEST_RETRIES\s*[=:]\s*([^\s;]*)"))]
RUNNER = re.compile(r"\b(playwright|vitest|jest|nextest)\b")
FLAG = re.compile(r"--retr(?:y|ies)(?:=|\s+)([^\s\"',;]*)")
NEXTEST = re.compile(r"^\s*retries\s*=\s*(.+?)\s*$")


def is_test_file(rel, name):
    parts = rel.split(os.sep)[:-1]
    return ".test." in name or ".spec." in name or any(p in TEST_FOLDERS for p in parts)


def nextest_value(value):
    if value.startswith("{"):
        m = re.search(r"\bcount\s*=\s*([^,}\s]*)", value)
        return m.group(1) if m else value
    return value


def findings_in(rel, text):
    name = os.path.basename(rel)
    js = name.endswith(JS) and (name.startswith(CONFIGS) or is_test_file(rel, name))
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        hits = []
        if js:
            hits += [(setting, m.group(1)) for setting, p in JS_SETTINGS for m in p.finditer(line)]
        hits += [(setting, m.group(1)) for setting, p in EVERYWHERE for m in p.finditer(line)]
        runner = RUNNER.search(line)
        if runner:
            hits += [(f"{runner.group(1)} --retries", m.group(1)) for m in FLAG.finditer(line)]
        if name == "nextest.toml":
            m = NEXTEST.match(line)
            if m:
                hits.append(("nextest retries", nextest_value(m.group(1))))
        for setting, value in hits:
            value = value.strip().strip("\"'")
            if value != "0":
                found.append(f"{rel}:{n}: {setting} set to {value or '(nothing)'}; retries hide flaky tests, "
                             "set it to 0")
    return found


def findings(root):
    found = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(names):
            if name.endswith((".md", ".py")):
                continue
            path = os.path.join(folder, name)
            try:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            found += findings_in(os.path.relpath(path, root), text)
    return found


def main(argv):
    root = argv[1] if len(argv) > 1 else "."
    found = findings(root)
    for f in found:
        print(f)
    if found:
        n = len(found)
        print(f"check_no_retries: {n} retry setting{'s' if n != 1 else ''}; fix the flaky test at its cause or "
              "record it (docs/testing/README.md, Flaky tests)", file=sys.stderr)
        return 1
    print("check_no_retries: no test runner is set to retry")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
