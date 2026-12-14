# Rows the generator adds to the project's docs/testing/README.md

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Backend unit | Settings and their limits, the greeting rule | `backend/internal/*/*_test.go` | CI `backend`, every PR |
| Backend HTTP | `GET /health` and `GET /api/hello` through a real server (`httptest`) | `backend/internal/api/api_test.go` | CI `backend`, every PR |
| Backend fuzz seeds | `FuzzGreeting`'s seeds and `testdata/fuzz/` findings, replayed by `go test` | `backend/internal/api/` | CI `backend`, every PR |
| Backend fuzzing | Every `FuzzXxx` for 3 minutes | `.github/workflows/backend-nightly.yml` | Nightly |
| Backend architecture | `os/exec`, `os.Getenv` and outbound `net/http` or `net.Dial` only in their own packages | `backend/internal/archtest/` | CI `backend`, every PR |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| `gofmt -l` | CI `backend` (`backend/check.sh`) | A file not in gofmt's format |
| `go mod verify` | CI `backend` | A downloaded module that differs from `go.sum` |
| `go vet` | CI `backend` | Its findings |
| staticcheck (pinned as a `tool` in `backend/go.mod`) | CI `backend` | Its findings |
| `go test -race` | CI `backend` | A failing test or a data race |
| Coverage (`go tool cover`) | CI `backend` job summary | Nothing: a report |
| govulncheck (pinned as a `tool` in `backend/go.mod`) | CI `backend vulnerabilities`: nightly and when `go.mod` or `go.sum` change | A known vulnerability in code the backend calls |
| CodeQL `go`, `security-extended` | CI `backend codeql`: PRs touching `backend/`, pushes, weekly | Its alerts (code scanning) |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Backend mutation testing | No maintained Go mutation tool to pin yet | Fuzzing and the HTTP tests |
| Backend OpenAPI contract test | The sample has two endpoints; add the contract with the first real one | HTTP tests on the responses |
