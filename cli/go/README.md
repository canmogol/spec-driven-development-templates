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
| 1 | The command ran and failed, for example writing its output (`--help` and `--version` included) |
| 2 | Bad usage: no command, an unknown command or flag, a missing or empty `--name`, extra arguments |

Errors go to stderr, results to stdout; a usage error prints the message and the command's usage. `scripts/smoke.sh`
and the tests check every code.

## Layout

| Path | What |
| --- | --- |
| `main.go` | Connects the commands to the process: arguments, the environment (`os.LookupEnv`), streams, exit code; `const name` is the program's name, which `scripts/name.sh` reads |
| `internal/cli/` | The commands: `Run` gets the arguments, a lookup for the environment and the streams |
| `internal/apiclient/` | Where the client for the project's API goes: the one package that may reach the network |
| `VERSION` | The one place the version lives; `main.go` embeds it and a release tag must match it |
| `testdata/golden/` | The help texts the binary must print; `go test . -update` rewrites them |
| `scripts/` | `check.sh` (every CI check), `build.sh`, `smoke.sh`, `nightly.sh` and the release scripts |

## Rules the architecture test enforces

`internal/cli/architecture_test.go` walks every Go file of the module, `main.go` and new packages included:

| Rule | Allowed only in |
| --- | --- |
| `net`, `net/*` imports | `internal/apiclient/` |
| `os.Exit` | `main.go` |
| `os.Getenv`, `os.LookupEnv`, `os.Environ` | `main.go` (the commands get `Run`'s lookup) |
| `os/exec`, `syscall`, `unsafe`, `log` | Nowhere but `main.go` |
| `os` in `internal/apiclient/` | Nowhere: the client is given what it needs |

`TestTheRulesCatchViolations` proves each rule fires on a file that breaks it, and stays quiet where it's allowed.

## Build and test

Go as `go.mod` names it. `staticcheck` and `govulncheck` are tools of this module (`go tool …`), pinned in `go.sum`.

```sh
./check.sh                 # everything the CI job runs: scripts/check.sh, then scripts/release-check.sh
scripts/check.sh           # tidy, verify, gofmt, vet, staticcheck, govulncheck, tests with -race, build, smoke run
scripts/build.sh           # dist/{{CLI_NAME}} (the name from scripts/name.sh)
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

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party module linked into the binary, with Go's standard library, with its
version, license and copyright, and carries each NOTICE file whole; `third-party-licenses/` holds the packages' other
license files and the text of each license used. Both are written from `go list -deps` for the release targets by
`scripts/third_party_notices.py` (settings: `third-party-notices.json`); `check.sh` fails when they differ from it or a
license isn't allowed.

1. After a dependency change, from the project's top folder: `python3 -I scripts/third_party_notices.py update cli`, and
   commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. Every release archive carries them, and `install.sh` puts them in `share/doc/{{CLI_NAME}}` beside the binary's folder
   (`cli/docs/releasing.md`).

## Remove the sample

The sample is the `hello` command. Once the first real command exists, remove it from these places (a test in
the templates checks that each path exists):

| Where | What |
| --- | --- |
| `cli/internal/cli/cli.go` | `newHello`, `Greeting`, `Render` |
| `cli/internal/cli/cli_test.go` | The `hello` cases and `FuzzHelloJSON` |
| `cli/main_test.go` | `hello` in the golden-file, exit-code and `/dev/full` cases |
| `cli/testdata/golden/hello-help.txt` | The whole file; `go test . -update` writes the new command's |
| `cli/scripts/smoke.sh` | The `hello` lines |
| `cli/scripts/nightly.sh` | `FuzzHelloJSON` |
| `cli/README.md` | The `hello` lines under Use |
| `docs/testing/README.md` | `hello` in the `(CLI)` rows |
