# Spec-driven development templates — Constitution

The rules every change to this repository must follow. A spec's `plan.md` must pass the constitution check below.
Changing an article needs a decision in `decisions.md` that says why.

Version 1.0 · Ratified 2026-12-14

---

## Articles

### I. Every template item has a source
What goes into `common/` or a stack template traces to a row of `docs/inventory.md`: a rule, file, job or check that
worked in a real project. A new item adds its row first.

### II. Nothing private, nothing about who wrote it
This repository is public. No email addresses, personal machine names, home folder paths, tokens or account details.
No tool or vendor attribution in files, commits or pull requests; the one exception is `CLAUDE.md`, which is a single
line pointing to `AGENTS.md`.

### III. Neutral process
A generated project's process is written out in its own `AGENTS.md`. It depends on no plugin and no particular agent
tool; guards are plain scripts run by git hooks, CI and any agent that runs pre-tool hooks.

### IV. Every script is tested and linted
Every script has tests that run in CI, and passes shellcheck (`-S warning`) or ruff; workflows pass actionlint. Scripts
use POSIX sh or the Python 3 standard library only.

### V. Generated projects work on day one
CI runs `scripts/new-project.sh` and checks the result: every common file present, every placeholder filled, and the
new project's own checks and tests passing.

### VI. Pinned supply chain
Every action is pinned to a full commit SHA with a `# vX.Y.Z` comment; every downloaded tool is checked against its
SHA-256. The same holds for everything the templates generate.

### VII. Spec before change, green pull requests only
Each change has a spec in `specs/NNN-<slug>/`, following `common/AGENTS.md`'s flow. Work happens on branches; the lead
merges a pull request when every check passes and it is conflict-free.

---

## Constitution check

Copy this into each spec's `plan.md` and answer every line. Pass is `Yes`, `—` or `Exception (<reason>)`.

| Article | Question | Pass? |
| --- | --- | --- |
| I | Does every new template item trace to an inventory row? | |
| II | Is everything added free of private details and attribution? | |
| III | Does the generated process stay free of plugins and tool-specific dependencies? | |
| IV | Does every new or changed script have tests in CI and pass its linter? | |
| V | Does CI still generate a project that passes its own checks? | |
| VI | Is every new action, tool and dependency pinned? | |
| VII | Does every task trace to an acceptance criterion, and does the change land through a green PR? | |
