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
| Each part's build tool, read by `scripts/third_party_notices.py` | License notices of what each part ships; licenses allowed in `config/license-allowlist.json` | — |

## Tools of the parts

Each part's language, framework and checks; the versions live in the files named, which Dependabot and the nightly
`toolchains` workflow keep current.

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| <Part> | <Language, framework or check> | <What it does here> | <File that pins it> |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| <Request size, timeout, page size, ...> | <value> | <file or setting> |
