# Testing rows every CLI stack adds

`new-project.sh` adds these rows to the generated project's `docs/testing/README.md`, under the same headings, before
the stack's own `testing.md` rows.

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Release smoke run (CLI) | `cli/scripts/smoke.sh`: the built binary's help against `cli/testdata/golden/`, `--version`, text and JSON output, exit codes 0, 1 and 2 | `cli/scripts/` | CI `cli` jobs, every PR; each release target |
| Release pieces | `cli/scripts/release-check.sh`: archive layout and modes, the license notices with every file they link, reproducible archive, `SHA256SUMS`, `install.sh` from `file://` with no `gh`, a stand-in `gh` (verifies, refuses, logged out), `--require-attestation`, a tampered archive, a missing checksum line, `http://`; the docs in `share/doc/NAME` or `--doc-dir DIR`/NAME (the files in DIR untouched, a folder NAME it didn't write refused, its own replaced), an explicit `--doc-dir` that can't be written refused, the default one only warned about, a relative `--dir` with `CDPATH` set | `cli/scripts/` | CI `cli` jobs, every PR; each release target |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| CodeQL `security-extended` on the CLI | CI `cli codeql` (`cli-codeql.yml`): pushes, PRs, weekly | Alerts in code scanning |
| `cli/scripts/release-version.sh` | `cli-release` workflow, on a tag | A tag that isn't `vX.Y.Z`, differs from the CLI's version, or has no `cli/docs/releases/vX.Y.Z.md` |
| Release build | `cli-release` workflow, on a tag | License notices that differ from the build; `--version` not the tag's version; a failing smoke run or release check on either target |

## Manual checks

| Check | When | How |
| --- | --- | --- |
| Install a release candidate on a clean Linux machine (amd64 and arm64) with `install.sh --require-attestation`, then run `--help`, `--version`, `hello` | Before each release | `cli/docs/releasing.md` |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| macOS and Windows builds of the CLI | Linux only for now | linux-amd64 and linux-arm64 in CI and releases |
| Interactive (pseudo-terminal) checks | The sample CLI has no interactive screen | Add a recorded-input pseudo-terminal check with the first interactive command |
