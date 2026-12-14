# {{PROJECT_NAME}} — Backend (Go, net/http)

An HTTP server on Go's standard library (`net/http`), no framework.

## Layout

| Path | What it is |
| --- | --- |
| `cmd/server/` | `main`: reads the settings, serves, stops cleanly on SIGINT or SIGTERM |
| `internal/api/` | The handlers: `GET /health`, `GET /api/hello?name=X`; `route` (405 with `Allow`), the JSON 404 catch-all and the clean-path check |
| `internal/config/` | The one package that reads the environment; every limit has a default and a range |
| `internal/archtest/` | The architecture test |
| `check.sh` | Every check CI runs on a pull request |

## Run and check

Needs the Go version named in `go.mod`.

```sh
backend/check.sh                       # gofmt, tidy, go mod verify, go vet, staticcheck, govulncheck, build, go test -race
go -C backend run ./cmd/server         # serves on 127.0.0.1:8080
curl -s '127.0.0.1:8080/api/hello?name=Ada'
go -C backend tool govulncheck ./...   # known vulnerabilities, also in check.sh and nightly
go -C backend test -run '^$' -fuzz '^FuzzGreeting$' -fuzztime 30s ./internal/api
```

## Settings

| Variable | Default | Range |
| --- | --- | --- |
| `HOST` | 127.0.0.1 (this machine only) | An IP address; `0.0.0.0` or `::` in a container |
| `PORT` | 8080 | 1–65535 |
| `MAX_NAME_LENGTH` | 64 | 1–1024 characters |
| `READ_TIMEOUT_SECONDS` | 10 | 1–300 |

An unset variable takes its default; one that is set but empty is refused, so `HOST=$TYPO` can't quietly mean the
default. `config.Load` takes a lookup (`os.LookupEnv`), so a list setting can be set to empty on purpose.

## Adding an endpoint

Register a path with its methods: `mux.Handle("/api/items", route{{http.MethodGet, h.list}, {http.MethodPost,
h.create}})`. A method the path doesn't take gets 405 with `Allow`, an unknown path the JSON 404, a path that isn't
in clean form (`/api//items`) 404, all in the same `{"error": "..."}` shape. Don't use `"GET /path"` patterns: their
405 and redirects are plain text.

## Rules the architecture test enforces

| Only in | What |
| --- | --- |
| `internal/process/` | `os/exec`: processes start with argument lists, never a shell string |
| `internal/config/` | `os.Getenv`, `os.LookupEnv`, `os.Environ` |
| `internal/outbound/` | Outbound HTTP (`http.Client`, `http.Get`, ...) and `net.Dial` |

| Package | Imports none of |
| --- | --- |
| `internal/config/` | `net/http`, `internal/api`: the settings know nothing of HTTP |

Add a ban per layer (`bans` in `internal/archtest/arch_test.go`): a store that imports no `net/http`, handlers that
import no database driver. `TestTheRulesCatchAViolation` and `TestTheBansCatchAViolation` prove both kinds fire.

The tools (`staticcheck`, `govulncheck`) are `tool` lines in `go.mod`, so `go.sum` pins them and Dependabot moves
them.

## Remove the sample

The sample is `GET /api/hello` and its name limit; `GET /health` stays. Once the first real endpoint exists,
remove the sample from these places (a test in the templates checks that each path exists):

| Where | What |
| --- | --- |
| `backend/internal/api/api.go` | `Greeting`, `ErrBadName`, the `/api/hello` route, `New`'s `maxNameLength` |
| `backend/internal/api/api_test.go` | `TestHello`, `TestHelloRefusesBadNames`, `TestGreetingAtTheLimit`, `FuzzGreeting`, `/api/hello` in the routing tests |
| `backend/internal/config/config.go` | `MaxNameLength` and `MAX_NAME_LENGTH` |
| `backend/internal/config/config_test.go` | `MAX_NAME_LENGTH` cases |
| `backend/cmd/server/main.go` | `cfg.MaxNameLength` |
| `backend/README.md` | The `MAX_NAME_LENGTH` row, the `curl` and `-fuzz` lines |
| `docs/testing/README.md` | The greeting in `Unit (backend)`, `/api/hello` in `HTTP (backend)`, the `FuzzGreeting` seeds row |
| `contract/examples/hello.json` (with a client part) | The whole file |
