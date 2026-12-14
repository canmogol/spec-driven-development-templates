# Plan 006 — Lessons from the To Do app

Spec: `spec.md` · Status: Done · Created: 2026-12-14

## Approach

- `--into` generates into a temporary folder first, then plans every copy against the repository and refuses before
  writing anything; a clean work tree makes the result one reviewable diff, and git history keeps the old README.
- Same origin over CORS: one change in the frontend template instead of a setting in four backends, and the CSP
  stays at `'self'`. The proof is a browser check through `vite preview`'s proxy to a stand-in backend, and a CI
  job that runs a real backend with the built page.
- Fragments: the testing-row merge becomes a general row merge for three files; a table that gets rows loses its
  placeholder rows, so real rows never sit under generic ones; threat IDs are numbered by the generator.
- Placeholders: two levels. `check_generated.py` (templates CI) fails when a part leaves one where it could have
  filled it; `check_placeholders.py` (each project) lists the rest and turns strict once Phase 0 is ticked.
- One layout: the frontend's and CLI's CodeQL and nightly jobs move to their own workflow files, as the backends
  had; `frontend/check.sh` and `cli/check.sh` join `backend/check.sh`, and the PR jobs call them.
- `HOST` takes an IP address only, parsed with each language's own address type.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory section 13, one row per new item, the left-out `--license` included | Yes |
| II Nothing private | No addresses but `example.invalid`, no home paths, no attribution; the tests use `example/...` repository names | Yes |
| III Neutral process | Plain scripts and docs; the agent settings file is described as one tool's format that a developer copies | Yes |
| IV Tested and linted | New cases in `test_new_project.py`, `test_check_specs.py`, `test_check_toolchains.py`, `test_protect_branch.py`, `test_guard.py`; new `test_check_placeholders.py`; ruff, shellcheck, actionlint | Yes |
| V Generated projects work | `generate`, `cli`, `codeql` and the new `fullstack` job; every stack's checks run locally on its generated project | Yes |
| VI Pinned | No new action or tool; the new workflows reuse pinned SHAs | Yes |
| VII Spec and green PR | This spec; branch `006-todo-lessons` | Yes |

## Design

| Piece | Where |
| --- | --- |
| `--into`, `--repo`, `--cli-name`, display names, fragments, `{{PARTS_CHECKS}}`, Dependabot folders | `scripts/new_project.py`, `common/CONTRIBUTING.md`, `common/product/tech-stack.md`, `common/.github/dependabot.yml` |
| Placeholder checks | `scripts/check_generated.py`, `common/scripts/check_placeholders.py`, `common/.github/workflows/ci.yml` |
| Specs | `common/scripts/check_specs.py`, `common/AGENTS.md` |
| Same origin | `frontend/react-vite/src/config.ts`, `vite.config.ts`, `scripts/csp.ts`, `e2e/stand-in-api.ts`, `playwright.config.ts`, README |
| `HOST` | `backend/*/` settings, entry points, tests, READMEs |
| `apiclient` | `cli/go/internal/apiclient/`, `cli/java-graalvm/src/main/java/cli/apiclient/`, `cli/rust/src/apiclient.rs`, the architecture rules |
| Layout | `frontend/react-vite/.github/workflows/frontend{,-codeql,-nightly}.yml`, `frontend/react-vite/check.sh`, `cli/_shared/.github/workflows/cli{,-codeql}.yml`, `cli/_shared/check.sh`, `backend/go/check.sh` |
| Phase 0 | `common/product/roadmap.md`, `common/scripts/protect_branch.py` (`--verify`), `common/scripts/guard.py` |
| Maven | `common/scripts/check_toolchains.py` |
| CI | `.github/workflows/ci.yml`: `fullstack` job, new CodeQL workflow names, the `check.sh` scripts, placeholders |

## Checks

- [x] Both script test suites, ruff, shellcheck, actionlint, action pins, inventory totals, specs
- [x] Generated projects, locally: `backend/check.sh` for Go, TypeScript, Rust and Java; `cli/check.sh` for Go and
  Rust; `./mvnw verify` for the Java CLI (its native build runs in CI); `frontend/check.sh` with the browser checks
- [x] The Go backend and the built frontend together: `/health`, `/api/hello` and `connect-src 'self'` through
  `vite preview`
- [x] Every generated project's own checks (shellcheck, actionlint, ruff, script tests, pins, lockfiles, specs,
  required checks, placeholders) for the CI matrix's part sets
- [ ] CI green

## Risks

| Risk | Response |
| --- | --- |
| `--into` overwrites something a person wanted | Only README is replaced and `.gitignore` merged; anything else that clashes refuses the run, and the tree must be clean, so `git diff` shows everything |
| A project deploys the page and the API on two origins | D-018 and the README say what to set (`VITE_API_URL`, CORS on the backend) |
| `HOST` is set to a hostname in some environments | The backend refuses to start with a message naming `HOST` and what it accepts |
| Dependabot can no longer read `backend/go/go.mod` in this repository | Listed as hand-kept with the CLI manifests; govulncheck runs on every generated Go project's PR |
