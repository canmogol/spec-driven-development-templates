# {{PROJECT_NAME}} — CLI (Go, cobra)

`{{CLI_NAME}}`, the command-line program: Go with [cobra](https://github.com/spf13/cobra), built as one static
binary for linux-amd64 and linux-arm64.

## Use

```sh
{{CLI_NAME}} hello --name Ada          # Hello, Ada!
{{CLI_NAME}} hello --name Ada --json   # {"greeting":"Hello, Ada!"}
{{CLI_NAME}} --version                 # {{CLI_NAME}} 0.1.0
{{CLI_NAME}} --help
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 1 | The command ran and failed, for example writing its output |
| 2 | Bad usage: no command, an unknown command or flag, a missing or empty `--name`, extra arguments |

Errors go to stderr, results to stdout. `scripts/smoke.sh` and the tests check every code.

## Layout

| Path | What |
| --- | --- |
| `main.go` | Connects the commands to the process: arguments, streams, exit code |
| `internal/cli/` | The commands; `architecture_test.go` keeps process exits, child processes and network out of it |
| `VERSION` | The one place the version lives; `main.go` embeds it and a release tag must match it |
| `testdata/golden/` | The help texts the binary must print; `go test . -update` rewrites them |
| `scripts/` | `check.sh` (every CI check), `build.sh`, `smoke.sh`, `nightly.sh` and the release scripts |

## Build and test

Go as `go.mod` names it. `staticcheck` and `govulncheck` are tools of this module (`go tool …`), pinned in `go.sum`.

```sh
./check.sh                 # everything the CI job runs: scripts/check.sh, then scripts/release-check.sh
scripts/check.sh           # tidy, verify, gofmt, vet, staticcheck, govulncheck, tests with -race, build, smoke run
scripts/build.sh           # dist/{{CLI_NAME}}
scripts/release-check.sh   # the archive, SHA256SUMS and install.sh against the local build
scripts/nightly.sh 1m      # fuzzing, as the nightly job runs it
```

## Install a release

```sh
curl -fsSLO https://github.com/{{REPO}}/releases/latest/download/install.sh
sh install.sh --require-attestation
```

`install.sh` checks the archive's SHA-256 and, with `gh` logged in, its build provenance attestation; see
`cli/docs/releasing.md`.
