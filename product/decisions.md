# Spec-driven development templates — Decisions

Decision log. Each entry records what was decided, why, and what was rejected.
Status values: **Accepted**, **Proposed**, **Open**.

Last updated: 2026-12-14

---

## Decision index

| ID | Decision | Status |
| --- | --- | --- |
| D-001 | Stacks: backend in Java, Go, TypeScript on Node and Rust; frontend TypeScript + React + Vite; CLI in Java on GraalVM Native Image, Go and Rust | Accepted |
| D-002 | A generated project keeps its parts in `backend/`, `frontend/` and `cli/` of one repository, one stack per type | Accepted |
| D-003 | Agent instructions live in a neutral `AGENTS.md` with the spec flow written out; `CLAUDE.md` is one line pointing to it | Accepted |
| D-004 | Templates carry generic guards: no commits or pushes to the default branch, no attribution lines, lockfile and pin checks | Accepted |
| D-005 | CI is GitHub Actions only, Linux only for now | Accepted |
| D-006 | This repository works through branches and pull requests; the lead merges them | Accepted |
| D-007 | The frontend template's Playwright browser checks run in CI on every PR, on Chromium | Accepted |
| D-008 | Backend frameworks: Spring Boot (Java), `net/http` (Go), Hono on Node kept portable (TypeScript), axum (Rust) | Accepted |
| D-009 | Generated projects' default branch is `master` | Accepted |
| D-010 | In a generated project the agent merges green PRs, unless `AGENTS.md` says `merge: person` | Accepted |
| D-011 | Branch protection is a script a developer runs, never an agent | Accepted |
| D-012 | CLI templates: picocli, cobra and clap; shared release pieces; linux-amd64 and linux-arm64; `install.sh` verifies attestations | Accepted |
| D-013 | No generated project needs a secret: the Java vulnerability scans are osv-scanner on a CycloneDX list, not OWASP dependency-check | Accepted |
| D-014 | Toolchain pins and the CLI manifests are updated by hand; a nightly check against the official release feeds is the signal | Accepted |
| D-015 | The templates' CI runs each stack's CodeQL job on its generated project, with nothing uploaded | Accepted |
| D-016 | `new-project.sh --into` applies the templates to an existing repository: LICENSE kept, README replaced, `.gitignore` merged, any other clash refused | Accepted |
| D-017 | `--repo` and `--cli-name` fill `{{REPO}}` and `{{CLI_NAME}}`: install URLs, `github.com/OWNER/NAME/TYPE` Go module paths, the CLI's command | Accepted |
| D-018 | The frontend calls the backend on its own origin; Vite's dev and preview servers proxy `/health` and `/api`; no CORS in the backends | Accepted |
| D-019 | Every backend listens on `127.0.0.1` by default, with a range-checked `HOST` setting | Accepted |
| D-020 | A `Draft` spec needs only `spec.md`; past Draft, a constitution Pass is `Yes`, `—` or `Exception (...)` | Accepted |
| D-021 | One layout for every stack: `TYPE.yml`, `TYPE-codeql.yml`, `TYPE-nightly.yml`, `TYPE/check.sh`, and table fragments for the testing index, threat model and tech stack | Accepted |
| D-022 | The toolchain check compares Maven within its pinned major line (amends D-014) | Accepted |
| D-023 | Phase 0 items are checkable: `protect_branch.py --verify` is read-only and open to agents (amends D-011); the agent hook is a developer's step | Accepted |

---

## D-001 — Stacks

**Decision.** Backend templates for Java, Go, TypeScript on Node and Rust; one frontend template, TypeScript + React +
Vite; CLI templates for Java on GraalVM Native Image, Go (one static binary) and Rust.

**Why.** They cover the languages the first projects will use, and each ships a CLI as one binary.

**Source.** User, 2026-12-14.

## D-002 — One repository, one folder per type

**Decision.** `scripts/new-project.sh` copies `common/` and, per chosen type, one stack's files into `backend/`,
`frontend/` or `cli/`. Two stacks of one type are refused.

**Why.** The first project, a To Do app, has a web frontend, a server and a CLI in one repository.

**Source.** User, 2026-12-14.

## D-003 — Neutral agent instructions

**Decision.** `AGENTS.md` holds the instructions and the spec flow, written out step by step, with no dependency on a
plugin. `CLAUDE.md` holds exactly one line, `Read and follow AGENTS.md.`

**Why.** Any agent or person can follow the flow from the repository alone.

**Rejected.** Shipping the flow as a plugin; duplicating instructions in several files.

**Source.** User, 2026-12-14.

## D-004 — Generic guards

**Decision.** `common/scripts/guard.py` refuses commits on the default branch (but a new repository's first), pushes
to it, force pushes, `--no-verify`, turning the hooks off, `--admin` merges and attribution lines. It runs from git
hooks (`.githooks/`), from an agent's pre-tool hook (`scripts/agent-settings.json`) and in CI. `check_lockfiles.py`
and `check_action_pins.py` run in CI and the pre-commit hook.

**Why.** Rules that a tool checks don't depend on a reviewer noticing.

**Source.** User, 2026-12-14.

## D-005 — GitHub Actions on Linux

**Decision.** Templates ship GitHub Actions workflows on `ubuntu-24.04` only. macOS and Windows come later.

**Source.** User, 2026-12-14.

## D-006 — Branches and PRs; the lead merges

**Decision.** Every change is a branch (`NNN-<slug>`) and a pull request to `master`; the lead merges it once every
check passes. Nobody commits or pushes to `master`.

**Source.** User, 2026-12-14.

## D-007 — Frontend browser checks in CI

**Decision.** `frontend/react-vite` runs its Playwright checks in CI on every pull request, against `vite preview` of
the production build, on Chromium. WebKit and Firefox are a manual check before releases.

**Why.** Browser problems are found by a tool on every change, not by a person remembering to look. One browser keeps
the job short for a page with no engine-specific code.

**Rejected.** Manual-only browser checks (the source project's rule); all three engines on every PR.

**Source.** User, 2026-12-14 (browser checks in CI); spec 003 (Chromium only).

## D-008 — Backend frameworks

**Decision.** `backend/java` uses Spring Boot (Spring MVC) with the Maven wrapper; `backend/go` uses the standard
library's `net/http`; `backend/typescript` uses Hono on Node through `@hono/node-server`, with web-standard APIs only
in the app so it can move to Cloudflare Workers or AWS Lambda@Edge (an adapter entry file per runtime); `backend/rust`
uses axum on tokio.

**Why.** The most used choice per language, or none where the standard library is enough (Go).

**Rejected.** Quarkus or Micronaut, Express or Fastify (Node-only), Actix.

**Source.** User, 2026-12-14.

## D-009 — Generated projects default to `master`

**Decision.** `new-project.sh --default-branch` defaults to `master`.

**Why.** The source project and this repository use `master`; one name in every repository the templates make.

**Source.** User, 2026-12-14.

## D-010 — Who merges in a generated project

**Decision.** A generated `AGENTS.md` has a `merge:` setting: `agent` (the default; the agent that wrote the spec
merges a green, `MERGEABLE` PR) or `person` (the agent stops at a ready PR; the agent hook refuses `gh pr merge`).
`new-project.sh --merge person` starts a project with the second.

**Why.** Green PRs don't wait for a person, but a project that needs a person's look before each merge can say so in
one line that a tool enforces.

**Source.** User, 2026-12-14.

## D-011 — Branch protection by a developer

**Decision.** `scripts/protect_branch.py` turns on branch protection through `gh api`: a pull request, every check in
`.github/required-checks`, no force pushes, no deletion, admins included. A developer runs it once after the first
push; its header and `AGENTS.md` say an agent never does, and the agent hook refuses it (but `--dry-run`) and any
`gh api` write to branch protection or rulesets. Only spec 002 writes it.

**Why.** The rules an agent works under shouldn't be set, or loosened, by the agent; the server then enforces what
the hooks enforce locally.

**Rejected.** Rulesets (same effect, more API surface); an agent running it with the developer's token.

**Source.** User, 2026-12-14.

## D-012 — CLI templates

**Decision.** `cli/java-graalvm` uses picocli (with picocli-codegen for the native configuration), `cli/go` cobra and
`cli/rust` clap (derive). What every CLI shares (`install.sh`, `package.sh`, `release-check.sh`, `smoke.sh`,
`release-version.sh`, the `cli`, `cli-release` and `cli-nightly` workflows, `cli/docs/releasing.md`) lives once in
`cli/_shared/`; each stack supplies `.github/actions/cli-setup` and `scripts/{version,build,check,nightly}.sh`.
Releases are tag-triggered (`vX.Y.Z`) and build linux-amd64 and linux-arm64 on their own runners. `install.sh`
checks the SHA-256, then the build provenance attestation with `gh attestation verify` when `gh` is logged in, and
refuses without one under `--require-attestation`.

**Why.** One copy of the release pieces keeps three stacks from drifting; native arm64 runners avoid cross-compiling
GraalVM. Attestation checks bind a download to the repository's release workflow, beyond a checksum from the same
place.

**Rejected.** A copy of the release scripts per stack; cross-compiled arm64 builds; refusing to install without `gh`
by default.

**Source.** User, 2026-12-14 (picocli, cobra, clap; attestations); spec 004 (layout, targets).

## D-013 — No secrets in generated projects

**Decision.** Every check a generated project runs works without a repository secret. Both Java stacks scan for known
vulnerabilities with osv-scanner (a pinned release checked by SHA-256) on the CycloneDX list of every dependency
(`./mvnw cyclonedx:makeBom`), nightly; `cli/java-graalvm` drops OWASP dependency-check and its `NVD_API_KEY`.

**Why.** A check that is skipped without a secret is a check most new projects never run; osv-scanner needs no key and
no hours-long first download.

**Rejected.** OWASP dependency-check with an `NVD_API_KEY` secret; skipping the scan when the key is missing.

**Source.** User, 2026-12-14; spec 005.

## D-014 — Hand-kept versions and the nightly toolchain check

**Decision.** `rust-toolchain.toml`, `.nvmrc`, the `go` line of `go.mod`, the Maven wrapper's Maven and the CLI stacks'
manifests (which hold placeholders) are updated by hand. `common/scripts/check_toolchains.py` compares each pin that
exists with the newest stable release from the official feed (Go's download list, Node's index (LTS), the Rust stable
channel manifest, Maven Central's metadata) and fails the nightly `toolchains` workflow, never a pull request, when
one is behind, printing what to bump. A feed it can't read is "unknown", not a failure. Generated projects get the
same workflow; this repository runs it on every stack.

**Why.** Dependabot moves neither toolchain pins nor manifests it can't parse; a nightly failure is a signal without
blocking anyone's pull request on an upstream release.

**Rejected.** A pull-request check (an upstream release would turn every PR red); Renovate (another service).

**Source.** User, 2026-12-14; spec 005.

## D-015 — CodeQL jobs proven in the templates' CI

**Decision.** The templates' CI has one `codeql` job with a matrix row per stack. Each row generates the project,
reads the settings of the stack's own CodeQL job with `scripts/codeql_job.py` (which refuses a step it doesn't
know), runs the same setup, init, build and analyze steps with `upload: never`, grants no `security-events` permission,
and fails on any finding: a finding in the sample code would make every new project's first pull request red.

**Why.** actionlint shows a CodeQL job is well formed, not that CodeQL can analyze the code; reading the settings from
the generated workflow keeps the proof in step with what projects get.

**Rejected.** Uploading results to this repository's code scanning (alerts about sample code); a copy of each job's
settings in the matrix.

**Source.** User, 2026-12-14; spec 005.

## D-016 — Applying the templates to an existing repository

**Decision.** `scripts/new-project.sh --into EXISTING` generates into a temporary folder, then copies into the top
folder of a git repository whose work tree is clean. A path the templates don't write (LICENSE, anything else) is
kept; `README.md` is replaced, the old one staying in git history; `.gitignore` keeps its lines and gets the
template's missing patterns appended; any other path both have, or a file where the templates need a folder, refuses
the run before anything is written. The default branch is the clone's current branch and `{{REPO}}` its GitHub
`origin`, unless `--default-branch` or `--repo` say otherwise. `--git` then only sets `core.hooksPath`. The "Next:"
output prints each decision and says "add a LICENSE" when there is none.

**Why.** The usual start is `gh repo create` with a README, LICENSE and `.gitignore`, then a clone; copying a
generated tree over it by hand meant deciding file by file. A clean tree makes the result one reviewable diff.

**Rejected.** Merging other files (`.github/` contents, docs) automatically: a wrong merge is worse than a refusal;
a `--license` option: choosing a license is the owner's call, and GitHub offers one when the repository is made.

**Source.** The To Do app's template feedback (items 3, 21); lead's brief, 2026-12-14; spec 006.

## D-017 — The repository path and the CLI's name

**Decision.** `--repo OWNER/NAME` fills `{{REPO}}`: the CLI's install URLs and attestation commands, and the Go module
paths `github.com/OWNER/NAME/backend` and `github.com/OWNER/NAME/cli`. Without it, `--into` reads the GitHub `origin`
remote, else `OWNER/<slug>` is used and the output says to replace it. `--cli-name` fills `{{CLI_NAME}}`, the command
and binary name of every CLI stack (default: the slug without dashes, `todo` for "To Do"); the slug stays the
package or artifact name. Because `backend/go/go.mod` now holds a placeholder, it is updated by hand like the CLI
manifests, with govulncheck on every generated project's PR as the safety net.

**Why.** A README with `OWNER/REPO` and module paths that differ by part (`backend` against `to-do/cli`) needed a hand
fix in every project; a repository name is often a poor command name.

**Rejected.** Asking for the repository interactively; a valid stand-in module path that the generator rewrites (a
second substitution rule next to the placeholders).

**Source.** The To Do app's template feedback (items 6, 7); lead's brief, 2026-12-14; spec 006.

## D-018 — The frontend reaches the backend on its own origin

**Decision.** The page's default API base URL is empty: it calls `/health` and `/api/...` on its own origin. Vite's
dev server and `vite preview` proxy those paths to `VITE_API_PROXY` (default `http://127.0.0.1:8080`, where every
backend listens), and the CSP's `connect-src` is `'self'`. In production the page and the API share one origin
behind a reverse proxy. An API on another origin is still possible (`VITE_API_URL` at build time, `connect-src` that
origin), but then CORS is the project's own spec. A browser check goes through the preview proxy to a stand-in
backend; the templates' `fullstack` CI job runs the Go backend and the built frontend together.

**Why.** One change in one template instead of an `ALLOWED_ORIGINS` setting kept in step across four backend
stacks; no cross-origin policy to get wrong; same-origin keeps the CSP at `'self'` and leaves cookies simple when a
project adds sign-in.

**Rejected.** CORS with an allowed-origins setting in every backend (four implementations and their tests for a
setting most projects deploy without); calling the backend's absolute URL by default (the parts didn't work
together, the To Do app's item 5).

**Source.** The To Do app's template feedback (items 5, 22); chosen in spec 006 as the lead's brief asked,
2026-12-14.

## D-019 — Backends listen on 127.0.0.1 by default

**Decision.** Every backend stack listens on `127.0.0.1` unless `HOST` says otherwise; `HOST` takes an IP address
only (`0.0.0.0` or `::` in a container), checked by a test in Go, TypeScript and Rust; the Java stack sets
`server.address=${HOST:127.0.0.1}`, which a test reads. `PORT` stays 8080.

**Why.** The sample has no authentication; listening on every interface by default exposes it on any network the
developer's machine joins.

**Rejected.** A hostname as `HOST` (resolution at start-up, and `localhost` may resolve to `::1` only).

**Source.** The To Do app's template feedback (item 18); lead's brief, 2026-12-14; spec 006.

## D-020 — Draft specs and Pass values

**Decision.** `scripts/check_specs.py` accepts a spec folder with only `spec.md` while its status is `Draft` (the
`Status:` line and acceptance criteria are still checked); from `In progress` on, `plan.md` and `tasks.md` must exist.
Past Draft, every constitution Pass is `Yes`, `—` or `Exception (<reason>)`; `Pending`, `TBD`, `?` or an empty cell
fails. In a Draft an open Pass is allowed; `No` never is. A Draft merged ahead of its branch is resumed by creating
`NNN-<slug>` from the default branch.

**Why.** The flow has three rounds; requiring all three files forced stub plans with `Pending` rows, which the old
check (anything not starting with "no") let through.

**Source.** The To Do app's template feedback (items 4, 19); lead's brief, 2026-12-14; spec 006.

## D-021 — One layout for every stack

**Decision.** Every stack follows the conventions in `AGENTS.md` (Stack folders): workflows `TYPE.yml` (pull
requests), `TYPE-codeql.yml` and `TYPE-nightly.yml`; one `TYPE/check.sh` that runs everything the PR job runs and
that the job calls; a display name in the README's first line; Dependabot groups prefixed with the part; testing rows
named `Layer (part)`, with one API-contract row owned by the backend. A stack may ship `testing.md`,
`threat-model.md` and `tech-stack.md`, whose table rows the generator merges into the project's files; a table that
gets rows loses its `<placeholder>` rows, and threat IDs `T-NN` are numbered after the common ones. Tech stack rows
name the file that pins a version, not the number. `CONTRIBUTING.md` lists each part's `check.sh`.
`scripts/check_generated.py` fails on a placeholder a part leaves in its Markdown or in a table it fills; the
project's `scripts/check_placeholders.py` lists the rest, as warnings until Phase 0 is ticked and errors after.
Both Go stacks run `go mod tidy -diff` and govulncheck on every PR. The composite action's folder joins the root
github-actions Dependabot entry.

**Why.** Three layouts for the same concerns were hard to learn and to write rules about; generic rows above real
ones, and docs that a part could fill but didn't, left work in every project.

**Rejected.** Version numbers in the tech stack (they drift from the lockfiles Dependabot moves); budgeting only the
app's own JavaScript chunk (the user downloads React too; the budget is 100 kB, about 30 kB above the template).

**Source.** The To Do app's template feedback (items 8, 9, 11 to 17); lead's brief, 2026-12-14; spec 006.

## D-022 — Maven compared within its major line

**Decision.** `check_toolchains.py` compares the Maven wrapper's version with the newest release of the same major
line (3.x with the newest 3.x). A newer major is named in the report and never fails the check. Amends D-014, which
compared with the newest release of any line.

**Why.** A major Maven upgrade changes plugins and behaviour; it stays a deliberate choice, not a nightly failure the
day it ships.

**Source.** User, 2026-12-14 (spec 005's open question); spec 006.

## D-023 — Checkable Phase 0

**Decision.** A generated project's Phase 0 has items a tool can prove: `core.hooksPath` is `.githooks`; branch
protection passes `scripts/protect_branch.py --verify`, which only reads the protection and names what is missing;
the docs have no placeholders left. The agent hook is a developer's step: the developer copies
`scripts/agent-settings.json` into the agent's own settings, which are not committed, and ticks the item. The agent
hook allows `protect_branch.py --verify` (amends D-011, which allowed only `--dry-run`). The Phase 0 gate points at
`scripts/tests/test_guard.py`, which proves the hooks refuse a commit on the default branch and an attribution line.
The project's first spec carries its own changelog entry.

**Why.** An item no tool can check, and that an agent may not tick, kept Phase 0 open for ever.

**Rejected.** Letting an agent change its own settings; committing a tool-named settings folder to a vendor-neutral
project.

**Source.** The To Do app's template feedback (items 10, 20, 23); lead's brief, 2026-12-14; spec 006.

---

## Questions and answers

| # | Question | Answer | Why it mattered | Decision |
| --- | --- | --- | --- | --- |
| Q1 | Which stacks? | Backend Java, Go, TypeScript, Rust; frontend React + Vite; CLI Java GraalVM, Go, Rust | Sets the template folders | D-001 |
| Q2 | One repository or several for a project with three parts? | One, with `backend/`, `frontend/`, `cli/` | Sets the generator's layout | D-002 |
| Q3 | Where do agent instructions live? | `AGENTS.md`; `CLAUDE.md` points to it | Keeps the process tool-neutral | D-003 |
| Q4 | Which guards come with every project? | Default branch, attribution, lockfiles, pins | Sets `common/` | D-004 |
| Q5 | Which CI? | GitHub Actions, Linux only for now | Sets the workflows | D-005 |
| Q6 | Who merges here? | The lead, after green CI | Sets this repo's process | D-006 |
| Q7 | Do the frontend's browser checks run in CI? | Yes, on every PR; Chromium in CI | Sets the frontend job | D-007 |
| Q8 | Which backend frameworks? | Spring Boot, `net/http`, Hono (portable), axum | Sets the backend templates | D-008 |
| Q9 | Generated projects' default branch? | `master` | Sets the generator default | D-009 |
| Q10 | Who merges in a generated project? | The agent, with a documented switch to a person | Sets `AGENTS.md` and the guard | D-010 |
| Q11 | Who turns on branch protection? | A developer, with a script; never an agent | Sets `protect_branch.py` and the guard | D-011 |
| Q12 | Which argument parsers, and what does a CLI release check? | picocli, cobra, clap; SHA-256 and, with `gh`, the attestation | Sets the CLI templates | D-012 |
| Q13 | May a generated check need a secret? | No; osv-scanner replaces OWASP dependency-check | Sets the Java scans | D-013 |
| Q14 | How do hand-kept toolchains and manifests stay current? | A nightly check against the official release feeds | Sets `check_toolchains.py` | D-014 |
| Q15 | Does the templates' CI run the stacks' CodeQL jobs? | Yes, one matrix job, nothing uploaded | Sets the `codeql` job | D-015 |
| Q16 | How are the templates applied to a repository made on GitHub? | `--into`: keep LICENSE, replace README, merge `.gitignore`, refuse other clashes | Sets the generator | D-016 |
| Q17 | Where do the repository path and the CLI's name come from? | `--repo` (or the clone's origin) and `--cli-name` | Sets placeholders and Go module paths | D-017 |
| Q18 | CORS in every backend, or a dev proxy? | Same origin with Vite's proxy | Sets how the parts talk | D-018 |
| Q19 | Which address does a backend listen on? | 127.0.0.1, `HOST` to change it | Sets every backend's settings | D-019 |
| Q20 | Can a spec be reviewed before its plan? | Yes, as `Draft` with only `spec.md` | Sets `check_specs.py` | D-020 |
| Q21 | One file layout for every stack? | Yes: three workflows, one `check.sh`, table fragments | Sets the stacks and the generator | D-021 |
| Q22 | Maven 4 the night it ships: fail or not? | Not: compare within the pinned major line | Sets `check_toolchains.py` | D-022 |
| Q23 | How does Phase 0 close? | Items a tool checks; `--verify` for branch protection | Sets the roadmap template and the guard | D-023 |
