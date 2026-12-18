# {{PROJECT_NAME}} — Backend (Go, net/http)

An HTTP server on Go's standard library (`net/http`), no framework.

## Layout

| Path | What it is |
| --- | --- |
| `cmd/server/` | `main`: reads the settings, serves with every limit (`newServer`), stops cleanly on SIGINT or SIGTERM |
| `internal/api/` | The handlers: `GET /health`, `GET /api/hello?name=X`; the `Host` check (421), `route` (405 with `Allow`), the JSON 404 catch-all and the clean-path check |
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
| `READ_TIMEOUT_SECONDS` | 10 | 1–300: reading a request's headers and body |
| `WRITE_TIMEOUT_SECONDS` | 10 | 1–300: handling a request and writing its answer, from the end of its headers |
| `IDLE_TIMEOUT_SECONDS` | 60 | 1–3600: a kept-alive connection's wait for its next request |
| `ALLOWED_HOSTS` | `localhost`, `127.0.0.1`, `::1`, plus `HOST` unless it is `0.0.0.0` or `::` | 1–16 host names or IP addresses, comma-separated, no ports; `*`, `0.0.0.0` and `::` refused |

Headers are limited to 16 KB (431 past it). An unset variable takes its default; one that is set but empty is refused, so `HOST=$TYPO` can't quietly mean the
default. `config.Load` takes a lookup (`os.LookupEnv`), so a list setting can be set to empty on purpose.

## The `Host` check

Every request whose `Host` (without its port, in any case) isn't in `ALLOWED_HOSTS` gets 421 with the JSON error
shape, on every path and method, before routing. It stops DNS rebinding: a hostile page whose own name resolves to
this machine is same-origin to the browser, but its requests carry its name. Behind a proxy or on a public name, set
`ALLOWED_HOSTS` to the names clients use.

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

## Persisting

Keep the store's package free of files and encoding (add a ban: the store imports no `encoding/json`, `os`), and give
it a save hook it calls after each change, such as `NewSaved(max, now, state, save func(State) error)`. The file
format, the atomic write and the file lock go in a package of their own (`internal/filestore`), and `main` joins
them. The store's tests then pass a hook that records or fails, with no files.

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party module linked into the server, with Go's standard library, with its
version, license and copyright, and carries each NOTICE file whole; `third-party-licenses/` holds the packages' other
license files and the text of each license used. Both are written from `go list -deps` for the Linux targets by
`scripts/third_party_notices.py` (settings: `third-party-notices.json`); `check.sh` fails when they differ from it or a
license isn't allowed.

1. After a dependency change, from the project's top folder: `python3 -I scripts/third_party_notices.py update backend`,
   and commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. The notices stay in `backend/`; ship them with the server's build.

## Remove the sample

The sample is `GET /api/hello` and its name limit; `GET /health` stays. Once the first real endpoint exists,
remove the sample from these places (a test in the templates checks that each path exists):

| Where | What |
| --- | --- |
| `backend/internal/api/api.go` | `Greeting`, `ErrBadName`, the `/api/hello` route, `Options.MaxNameLength` |
| `backend/internal/api/api_test.go` | `TestHello`, `TestHelloRefusesBadNames`, `TestGreetingAtTheLimit`, `FuzzGreeting`, `/api/hello` in the routing tests |
| `backend/internal/config/config.go` | `MaxNameLength` and `MAX_NAME_LENGTH` |
| `backend/internal/config/config_test.go` | `MAX_NAME_LENGTH` cases |
| `backend/cmd/server/main.go` | `MaxNameLength: cfg.MaxNameLength` |
| `backend/README.md` | The `MAX_NAME_LENGTH` row, the `curl` and `-fuzz` lines |
| `docs/testing/README.md` | The greeting in `Unit (backend)`, `/api/hello` in `HTTP (backend)`, the `FuzzGreeting` seeds row |
| `contract/examples/hello.json` (with a client part) | The whole file |
