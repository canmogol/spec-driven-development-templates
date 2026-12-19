# Backend templates

A server that the frontend and the CLI talk to. `scripts/new-project.sh --part backend/STACK` copies one stack's files
to the new project's `backend/`; its workflows go to `.github/workflows/backend*.yml`.

## What every backend stack gets

From the inventory's **type: backend** rows (`../docs/inventory.md`).

| Item | Check that enforces it |
| --- | --- |
| An HTTP API contract file (OpenAPI) and a generated API reference | A test that fails when the code, the contract and the reference differ |
| Unit, integration and contract tests; integration tests start their real dependencies | CI build job, every PR |
| Outbound network, processes and the environment reached through one module each | An architecture test per stack |
| Processes started with argument lists only, never a shell command string | The architecture test |
| Limits (request size, timeouts, page size) read from configuration, never removed | Tests at each limit |
| Structured JSON logs or audit events with a server-stamped envelope for every action | Tests on the events |
| Property tests on parsers and validators; fuzzing nightly; mutation testing nightly on security code | CI build job; nightly workflow |
| CodeQL for the stack's language; a known-vulnerability scan on every PR where it is fast, and nightly | `backend-codeql.yml`; `check.sh`, `backend-nightly.yml` |
| Coverage as a report in the job summary, not a gate | CI build job |
| Threat model rows for the API: authentication, authorization, input validation | Security tests named in `docs/threat-model.md` |
| License notices of every runtime dependency, written from the build (`THIRD-PARTY-NOTICES.md`, `third-party-licenses/`), kept in the part's folder | `scripts/third_party_notices.py check backend` in `check.sh` |

## What every backend stack has now (spec 002)

| Item | Where |
| --- | --- |
| `GET /health` and `GET /api/hello?name=X` (JSON), a name-length limit from configuration | Each stack's source |
| Unit tests, HTTP tests against a real server or the router, a property or fuzz test | Each stack's tests |
| An architecture rule: environment, processes and outbound network each in one module | ArchUnit, a Go AST test, ESLint, clippy |
| `check.sh`: format, lint, types or `-Werror`, tests, build, as CI runs them | `backend/STACK/check.sh` |
| Listens on `127.0.0.1:8080` unless `HOST` (an IP address, range-checked) and `PORT` say otherwise | Each stack's settings and their tests |
| A `Host` allow-list (`ALLOWED_HOSTS`, loopback names plus `HOST` by default): 421 in the JSON error shape before routing (spec 010) | Each stack's source, its tests, `contract/examples/host-not-allowed.json` |
| Read, write and idle timeouts from configuration with ranges, as far as the framework offers them (spec 010) | Each stack's README, Settings |
| Threat model and tech stack rows (`threat-model.md`, `tech-stack.md`) | Merged into the project's docs |
| `backend` CI job (a required check), `backend nightly` (vulnerabilities, fuzz or mutation), `backend codeql` | `backend/STACK/.github/workflows/` |
| Dependabot entry, testing rows | `backend/STACK/.github/dependabot.yml`, `backend/STACK/testing.md` |

Not yet: the OpenAPI contract and reference, structured events, canary leak tests, coverage reports (see each
stack's `testing.md`, Not done and why).

## Stacks

| Stack | Framework | Folder |
| --- | --- | --- |
| Java 25 (Maven wrapper) | Spring Boot | `java/` |
| Go | `net/http` | `go/` |
| TypeScript on Node | Hono, portable to Workers and Lambda@Edge | `typescript/` |
| Rust | axum on tokio | `rust/` |
