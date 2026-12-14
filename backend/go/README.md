# Backend: Go

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `backend/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| A Go module with `go.sum` committed; `net/http` from the standard library unless a decision says otherwise | stack: go |
| `gofmt -l`, `go vet`, staticcheck (pinned) | stack: go (build checks) |
| `go test -race` on every PR; native fuzz tests (`FuzzXxx`) with their corpus replayed in every run, fuzzing nightly | stack: go |
| An architecture test: `net/http` clients, `os/exec` and `os.Getenv` only in their own packages | stack: go (code conventions) |
| govulncheck on `go.mod` changes and nightly | stack: go |
| Mutation testing nightly (tool to pick) | stack: go |
| CodeQL `go` | stack: go |
| Coverage (`go test -cover`) as a report | stack: go |
| Dependabot `gomod` | stack: go |

## TODO (phase 2)

1. A sample endpoint with its OpenAPI contract, contract test and integration test.
2. The `backend` CI job with a pinned Go toolchain and module cache.
