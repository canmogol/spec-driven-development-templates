# Rows the generator adds to the project's docs/testing/README.md

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (backend) | Settings and their limits (unset is the default, set and empty is refused), `ALLOWED_HOSTS` and its default from `HOST`, the greeting rule | `backend/internal/*/*_test.go` | CI `backend`, every PR |
| HTTP (backend) | `GET /health` and `GET /api/hello` through a real server (`httptest`); every answer JSON: 405 with `Allow` for another method, 404 for an unknown or unclean path (`/api//hello`), 421 for a `Host` not allowed, on every path and method | `backend/internal/api/api_test.go` | CI `backend`, every PR |
| Server limits (backend) | Through a real server: a slow request, a slow answer and an idle connection are cut off; headers over 16 KB are 431 | `backend/cmd/server/main_test.go` | CI `backend`, every PR |
| Fuzz seeds (backend) | `FuzzGreeting`'s seeds and `testdata/fuzz/` findings, replayed by `go test` | `backend/internal/api/` | CI `backend`, every PR |
| Fuzzing (backend) | Every `FuzzXxx` for 3 minutes | `.github/workflows/backend-nightly.yml` | Nightly |
| Architecture (backend) | `os/exec`, `os.Getenv` and outbound `net/http` or `net.Dial` only in their own packages; layering bans (`internal/config` imports no `net/http`); a test per rule kind that proves it fires | `backend/internal/archtest/` | CI `backend`, every PR |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| `gofmt -l` | CI `backend` (`backend/check.sh`) | A file not in gofmt's format |
| `go mod verify` | CI `backend` | A downloaded module that differs from `go.sum` |
| `go vet` | CI `backend` | Its findings |
| staticcheck (pinned as a `tool` in `backend/go.mod`) | CI `backend` | Its findings |
| `go test -race` | CI `backend` | A failing test or a data race |
| Coverage (`go tool cover`) | CI `backend` job summary | Nothing: a report |
| `go mod tidy -diff` | CI `backend` | `go.mod` or `go.sum` not tidy |
| govulncheck (pinned as a `tool` in `backend/go.mod`) | CI `backend`, every PR; `backend vulnerabilities`, nightly | A known vulnerability in code the backend calls |
| CodeQL `go`, `security-extended` | CI `backend codeql`: PRs touching `backend/`, pushes, weekly | Its alerts (code scanning) |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Mutation testing (backend) | No maintained Go mutation tool to pin yet | Fuzzing and the HTTP tests |
| OpenAPI file and generated clients (backend) | The sample has two endpoints; add `contract/openapi.yaml` with the first real one and generate the frontend's and CLI's clients from it | HTTP tests on the responses; with a frontend or CLI part, `contract/examples/` replayed against the running backend in CI `contract` |
