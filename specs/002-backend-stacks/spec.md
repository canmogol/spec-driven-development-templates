# Spec 002 — Backend stack templates

Status: Done · Phase: P2 · Created: 2026-12-14

## Summary

Four working backend templates, `backend/java` (Spring Boot), `backend/go` (`net/http`), `backend/typescript` (Hono
on Node, portable) and `backend/rust` (axum), each with `GET /health` and one JSON endpoint, tests, strict checks, an
architecture rule, a CI job, nightly checks, CodeQL, Dependabot entries and testing rows. Also, for every generated
project: the default branch `master`, the `merge: agent | person` setting, and a branch-protection script that a
developer runs, never an agent.

## Roadmap items

- `backend/java`, `backend/go`, `backend/typescript`, `backend/rust`: build, tests, checks and CI job each

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A generated backend builds, is checked at strict settings and is tested in CI from its first commit | User, 2026-12-14 |
| — | The agent merges green PRs, and a project can switch that to a person | User, 2026-12-14 |
| — | Branch protection is set on GitHub by a developer, never by an agent | User, 2026-12-14 |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | `backend/java`: Spring Boot 4.2 on Java 25 with the Maven wrapper (Maven's SHA-256 pinned), enforcer requiring pinned plugins, Spotless, `-Xlint:all -Werror` with Error Prone, JUnit 5 tests (unit, seeded property, HTTP on a real port) and an ArchUnit test; `check.sh` passes in a generated project. |
| AC-02 | `backend/go`: `net/http` server, `go.sum`, staticcheck and govulncheck as `tool` lines, `gofmt -l`, `go vet`, `go mod verify`, `go test -race`, a fuzz test whose seeds run every time, an AST architecture test; `check.sh` passes in a generated project. |
| AC-03 | `backend/typescript`: Hono app with no Node API outside `src/node.ts` (ESLint rules), `tsc` strict, typescript-eslint strict type-checked, Prettier, Vitest with fast-check, exact versions and `package-lock.json`; `check.sh` passes in a generated project. |
| AC-04 | `backend/rust`: axum on tokio, `rust-toolchain.toml`, `Cargo.lock` with `--locked`, rustfmt, clippy pedantic `-D warnings` with `disallowed-methods` as the architecture rule, unit, proptest and HTTP tests, `deny.toml`; `check.sh` passes in a generated project. |
| AC-05 | Each stack ships `backend.yml` (job `backend`, every PR), `backend-nightly.yml` (vulnerability scan nightly and on manifest changes; fuzz or mutation nightly only) and `backend-codeql.yml`, every `uses:` pinned by SHA with `# vX.Y.Z`, plus a Dependabot entry, a `required-checks` name and `testing.md` rows; the generated project passes actionlint, the pin check and the lockfile check. |
| AC-06 | `common/scripts/protect_branch.py` calls `gh api` to require a PR and every check in `.github/required-checks`, refuse force pushes and deletion on the default branch; its header and `AGENTS.md` say a developer runs it, never an agent; `--dry-run` prints the calls; tests run it against a stand-in `gh`. `check_required_checks.py` fails on a required name no pull-request job has. |
| AC-07 | The agent hook refuses `protect_branch.py` (but `--dry-run`) and `gh api` writes to branch protection or rulesets, and refuses `gh pr merge` when `AGENTS.md` says `merge: person`; tests cover both. |
| AC-08 | `new-project.sh` defaults to `master` and takes `--merge agent` or `--merge person` (filling `AGENTS.md` and D-002); stack `.github/required-checks` names are appended; tests generate every backend. |
| AC-09 | The templates' CI lints and pin-checks the stack workflows and has a `generate (backend-STACK)` entry per stack that runs `backend/check.sh` and, but for Java, the vulnerability scan; decisions D-008 to D-011, inventory section 10 and the done marks are recorded. |

## Out of scope

- OpenAPI contracts, structured events, canary leak tests, coverage reports (each stack's `testing.md`, Not done).
- Dockerfiles: not cheap enough to pin and test here.
- Jazzer and cargo-fuzz; Go mutation testing.

## Dependencies and assumptions

- Spec 003's stack-file placement rule in `scripts/new_project.py`; this spec adds `.github/required-checks`.
- GitHub's `ubuntu-24.04` runners have rustup and a C compiler (for `go test -race`).

## Open questions

- Java's vulnerability scan uses osv-scanner, not OWASP dependency-check (needs an NVD API key). Keep it?
- TypeScript stays on 6.0 until typescript-eslint supports 7 (a Dependabot ignore says so).
