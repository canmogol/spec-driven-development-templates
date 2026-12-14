# Testing rows of the Go CLI

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (CLI) | Greeting, JSON output, version, every usage error, a failed write (`internal/cli/cli_test.go`) | `cli/internal/cli/` | CI `cli` jobs, every PR (`go test -race`) |
| Architecture (CLI) | No package under `internal/` imports `os/exec`, `syscall`, `unsafe` or `log` or calls `os.Exit`; only `internal/apiclient` imports `net` or `net/http` | `cli/internal/cli/architecture_test.go` | Every PR |
| Binary (CLI) | `go test` builds the binary and checks help against the golden files, `--version` against `VERSION`, exit codes | `cli/main_test.go` | Every PR |
| Fuzz seeds (CLI) | `FuzzHelloJSON` seeds and saved findings replayed | `cli/internal/cli/` | Every PR |
| Fuzzing (CLI) | `FuzzHelloJSON`: any accepted name gives one line of valid JSON with the greeting | `cli/scripts/nightly.sh` | Nightly (`cli-nightly`) |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| `go mod tidy -diff`, `go mod verify` | CI `cli` jobs | `go.mod`/`go.sum` not tidy; a module that doesn't match `go.sum` |
| `gofmt -l` | CI `cli` jobs | An unformatted file |
| `go vet` | CI `cli` jobs | Any finding |
| staticcheck (`go tool staticcheck`) | CI `cli` jobs | Any finding |
| govulncheck (`go tool govulncheck`) | CI `cli` jobs | A known vulnerability in code the CLI reaches |
| Reproducible build | CI `cli` jobs | Two builds of one tree with different SHA-256 |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Mutation testing (CLI) | No maintained Go mutation tool fits a nightly job yet | Fuzzing nightly; unit tests on every exit path |
