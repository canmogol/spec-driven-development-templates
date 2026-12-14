# {{PROJECT_NAME}} — Tech Stack

Technologies and default limits. A plan must use these; changing one needs a decision in `decisions.md`.

Last updated: {{DATE}}

## Parts

| Part | Stack | Folder |
| --- | --- | --- |
{{PARTS_TABLE}}

## Common tools

| Tool | Use | Version |
| --- | --- | --- |
| GitHub Actions on `ubuntu-24.04` | CI | — |
| Python 3 (standard library only) | `scripts/`: checks and guards | 3.12+ |
| shellcheck | Shell scripts and git hooks | v0.12.0 |
| actionlint | Workflows | 1.7.12 |
| ruff | Python scripts | 0.17.6 |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| <Request size, timeout, page size, ...> | <value> | <file or setting> |
