# Spec-driven development templates — Decisions

Decision log. Each entry records what was decided, why, and what was rejected.
Status values: **Accepted**, **Proposed**, **Open**.

Last updated: 2026-12-19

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
| D-024 | The Go backend answers every request in JSON: a `route` type (405 with `Allow`), a JSON 404 catch-all and a clean-path check | Accepted |
| D-025 | Go architecture tests walk the whole module, with per-folder rules and bans, and a test that proves each rule kind fires | Accepted |
| D-026 | Spec statuses are `Draft`, `Ready`, `In progress` and `Done`; `check_specs.py` refuses any other | Accepted |
| D-027 | Go settings are read through a lookup that tells unset from empty; the Go CLI's `Run` takes it from the start | Accepted |
| D-028 | Parts that work together get `combined/` files: contract examples replayed against the real backend, the page and the CLI run against it, through `backend/serve.sh` and `backend-setup` | Accepted |
| D-029 | A CLI exits 1 when any output can't be written, prints the usage on a usage error, and keeps its name in one place per stack | Accepted |
| D-030 | The frontend's CI build calls its own origin; `connect-src` is `'self'` or one origin; dev and preview run on `127.0.0.1` with pinned ports | Accepted |
| D-031 | The source project is named once, as a link, in the inventory; its name never appears in the templates, and a CI check enforces it | Accepted |
| D-032 | This repository's branch protection requires one check, `ci`, a job that needs every other CI job; a lint keeps its `needs:` complete | Accepted |
| D-033 | The templates' `codeql` job runs full analysis on pull requests and uploads no database; the Maven wrapper's download is cached | Accepted |
| D-034 | Every backend answers only requests whose `Host` is in `ALLOWED_HOSTS` (default the loopback names plus `HOST`); others get 421 in the stack's error shape, first | Accepted |
| D-035 | Each backend bounds slow requests, slow answers and idle connections with range-checked timeouts, as far as its server offers them | Accepted |
| D-036 | A generated project uses the templates only when it is generated; nothing tracks or reports later template changes | Accepted |
| D-037 | A code pull request can't merge until its description records an independent review with every finding answered; a CI check enforces it | Accepted |
| D-038 | Dependabot's pull requests skip the `review` check, here and in every generated project, on runs Dependabot itself triggered; anyone else's push or edit runs it; their tests, pins and lockfile checks still run | Accepted |
| D-039 | This repository's deep-review areas are the guards (`common/scripts/guard.py`, `.githooks/`, `agent-settings.json`), `protect_branch.py`, the workflows' permissions and anything that downloads or runs a tool; everything else is reviewed normal | Accepted |
| D-040 | License notices (spec 012): every part's notices written from its build; every license a package lists must be allowed; copyleft jars as per-stack exceptions; GFTC only for the Native Image runtime; no proc-macros; Linux release targets; copied third-party texts kept unchanged, emails included (an Article II exception for those files only); exceptions in each part's settings; a dependency bump needs its notices refreshed | Accepted |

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

## D-024 — JSON for every answer of the Go backend

**Decision.** The Go backend registers paths with `mux.Handle(path, route{...})`: a method the path doesn't take is
405 with `Allow` in the error shape, an unknown path is the JSON 404 of a `/` catch-all, and a path that isn't in
clean form (`/api//hello`) is 404 before `ServeMux` can redirect. The other backends keep their frameworks' answers.

**Why.** `"GET /path"` patterns answer 405, 404 and redirects in plain text, so every API with an error shape had to
rewrite the routing the sample taught.

**Rejected.** A router dependency (the stack is plain `net/http`, D-008).

**Source.** The To Do app's template feedback (item 24); spec 007.

---

## D-025 — Architecture tests that cover the module and prove they fire

**Decision.** The Go backend's architecture test has two rule kinds, "only in package X" and bans ("package X imports
none of Y"), each with a test on a file that breaks it. The Go CLI's test walks every Go file of the module, `main.go`
and new packages included, with per-folder rules (network only in `internal/apiclient`, `os.Exit` and the environment
only in `main.go`) and a table of violations it must catch.

**Why.** A test that reads only its own folder misses new packages, and one with no failing case may never fire.

**Rejected.** An external linter for layering (another tool to pin for a rule a page of Go can check).

**Source.** The To Do app's template feedback (items 25, 32); spec 007.

---

## D-026 — Four spec statuses

**Decision.** A spec's status is `Draft` (spec round under way), `Ready` (spec round done, questions answered, no plan
yet), `In progress` or `Done`. `Ready` is checked like `Draft` (only `spec.md` needed); any other value fails.

**Why.** A lead who asks for specs ahead needs a status between the spec round and the plan, and a typo (`Dnoe`)
passed every check.

**Source.** The To Do app's template feedback (item 26); spec 007. Amends D-020.

---

## D-027 — Settings that tell unset from empty

**Decision.** The Go backend's `config.Load` takes a lookup (`os.LookupEnv`): an unset setting takes its default, one
set but empty is refused. The Go CLI's `Run` takes the same lookup from the start; only `main.go` reads the process
environment. TypeScript, Rust and Java already tell the two apart (an optional value; clap's and picocli's own
environment defaults).

**Why.** With `getenv`, an empty value can't mean "empty list", and the first setting a CLI reads changed `Run`'s
signature and every test.

**Source.** The To Do app's template feedback (items 28, 33); spec 007.

---

## D-028 — Files for parts that work together

**Decision.** `combined/NAME/` folders are added when a project has the parts they join: `contract` (a backend and a
frontend or a CLI: `contract/examples/`, `scripts/backend.py` and the `contract` job, which replays every example
against a new real backend), `backend-frontend` (the browser checks against the real backend behind the preview
proxy, `e2e-frontend`) and `backend-cli` (the built CLI against the real backend, `e2e-cli`). Every backend stack
starts the same way (`backend/serve.sh build` and `run`, on `HOST` and `PORT`) and installs its toolchain with
`.github/actions/backend-setup`, so these files work with any backend. The frontend's own job keeps its stand-in.

**Why.** The page and the API, or the CLI and the API, never ran together before Phase 4, and the To Do app's
replay test and smoke script worked only because both parts were Go.

**Rejected.** One replay test per backend language (four harnesses for one format; the replay is HTTP, so one
standard-library script covers every stack); OpenAPI in the template (it comes with the first real endpoint).

**Source.** The To Do app's template feedback (items 30, 36, 37); spec 007.

---

## D-029 — CLI output, usage and name

**Decision.** Every CLI stack exits 1 when its output can't be written, `--help` and `--version` included (the Go
stack records stdout's first error; Rust checks clap's print), and prints the failing command's usage after a usage
error; `smoke.sh` checks both on the binary. The program's name has one place per stack (`main.go`'s `const name`,
Cargo's package name, pom.xml's `cli.name`) that `scripts/name.sh` reads for the scripts; the release job writes it
into the published `install.sh`.

**Why.** cobra answered 0 and 2 for failed writes of `--help` and `--version`; renaming the binary touched nine places.

**Source.** The To Do app's template feedback (items 31, 34, 35); spec 007.

---

## D-030 — The frontend's build, policy and servers in CI

**Decision.** The frontend job builds with `VITE_API_URL` empty (its own origin), never from a repository variable;
a deploy workflow sets its own. `check-dist` requires `connect-src` to be `'self'` or exactly one http(s) origin.
The dev and preview servers run on `127.0.0.1` with pinned ports and `strictPort`; a test checks them and that the
docs name no other host.

**Why.** A repository variable would point the browser checks at a deployment; a wide `connect-src` passed the
dist check; a busy port moved the page to another origin quietly.

**Source.** The To Do app's template feedback (items 38, 39, 40); spec 007.

---

## D-031 — The source project's name stays out of the templates

**Decision.** `docs/inventory.md` names the source project once, at the top, as a link; elsewhere it is "the source
project", and the bucket of items that don't transfer is `Source-only`. `scripts/check_source_name.py`, in the lint job, fails when the name
appears in any file or path under `common/`, `backend/`, `frontend/`, `cli/` or `combined/`.

**Why.** Nothing of the source project belongs in a generated project; a check keeps it that way.

**Source.** User decision, 2026-12-14 (through the lead); spec 007.

---

## D-032 — One required check, `ci`, for this repository

**Decision.** `.github/required-checks` names `ci` alone. The `ci` job in `.github/workflows/ci.yml` runs
`if: always()`, needs every other job, and passes only when each result is `success`; `skipped` passes only for the
jobs in its `MAY_SKIP` list, today `attribution` and `review` (skipped by design on pushes and Dependabot's pull requests).
`failure`, `cancelled` and any other skip fail it. `scripts/check_ci_gate.py lint`, in the `lint` job, fails when a
job is missing from `ci`'s `needs:`, when `ci` lacks `if: always()`, or when `MAY_SKIP` names a job with no `if:`
of its own. `common/scripts/protect_branch.py`, run unfilled from this repository, protects `master` with the
root's file; a developer runs it (D-011).

**Why.** Matrix jobs report expanded names (`generate (java)`), so requiring each by name breaks on every new
entry; a job a gate doesn't need escapes it quietly. Without `if: always()` a failed job skips the gate, and branch
protection counts a skipped check as passing.

**Rejected.** Listing every job and matrix entry in `.github/required-checks` (drifts with the matrices); treating
every `skipped` as a pass (a job skipped by a broken `if:` would pass unseen).

**Source.** User request, 2026-12-14 (through the lead); spec 008.

---

## D-033 — Full CodeQL analysis on pull requests; the wrapper's Maven cached

**Decision.** The templates' `codeql` job sets `CODEQL_ACTION_DIFF_INFORMED_QUERIES: "false"` and
`upload-database: false`. Sample code fixes a finding at its source (the Rust test's assert messages) rather than
excluding tests from analysis. Java's setup actions, and the templates' `generate (backend-java)` job, cache
`~/.m2/wrapper/dists` keyed on `maven-wrapper.properties`; the check scripts try the wrapper four times, 15, 30 and
60 seconds apart.

**Why.** Master's push runs failed on two `rust/log-injection` findings that PRs never reported: diff-informed
analysis keeps only findings in a PR's changed lines, and a generated project is never in the diff. The database
upload, tried on default-branch pushes only, is refused without `security-events: write` and only costs time.
Maven Central refused a runner the wrapper's three tries in a row.

**Rejected.** `security-events: write` on the job (it would upload generated projects' databases into this
repository's code scanning); `paths-ignore` for tests (a generated project's own CodeQL would still raise the alert).

**Source.** The lead, 2026-12-14; spec 009.

---

## D-034 — The `Host` allow-list in every backend

**Decision.** Every backend stack checks each request's `Host` header, port dropped, in lower case, an IPv6 address
in brackets, against `ALLOWED_HOSTS` (Java: `backend.allowed-hosts`, `BACKEND_ALLOWED_HOSTS`, as its other
settings). Unset, the list is `localhost`, `127.0.0.1`, `::1`, plus `HOST` unless `HOST` is every interface
(`0.0.0.0`, `::`). A set value replaces it: 1 to 16 host names or IP addresses, comma-separated, without ports;
`*`, `0.0.0.0`, `::`, ports, bad names and a set but empty value stop the server at start. Any other `Host`, or none,
gets 421 Misdirected Request in the stack's JSON error shape (`{"error": "..."}`), on every path and method, before
routing and before CORS if one is added: Go's outermost handler, Hono's first middleware, an axum `Router::layer`,
Java's first servlet filter. `contract/examples/host-not-allowed.json` is replayed against every backend stack.
TypeScript and Rust now refuse every setting that is set but empty, as Go does (D-027 counted them as telling the
two apart; they took an empty value as unset).

**Why.** A hostile page whose own name resolves to `127.0.0.1` (DNS rebinding) is same-origin to the browser, so
neither the loopback default (D-019) nor CORS stops it; its requests carry its name, which isn't on the list. 421 says
the server doesn't answer for that name.

**Rejected.** 400 or 403 (they blame the request or the client, not the name); an `any` value (it would turn the check
off); loopback names only (a server on a LAN address would refuse its own address); the framework's own host
parsing (the four would differ on brackets, ports and case).

**Source.** The To Do app's template feedback (item 45) and its D-014; spec 010. Amends D-027.

---

## D-035 — Server timeouts per backend

**Decision.** Every limit is a setting with a default and a range, and each stack bounds what its server can:

| Stack | Settings | What they bound |
| --- | --- | --- |
| Go | `READ_TIMEOUT_SECONDS` 10 (1–300), `WRITE_TIMEOUT_SECONDS` 10 (1–300), `IDLE_TIMEOUT_SECONDS` 60 (1–3600) | `http.Server`'s read, write (handling and answering) and idle timeouts, in `newServer` |
| TypeScript | The same three | Node's `headersTimeout` and `requestTimeout`; the server `timeout` (no byte either way while a request is handled); `keepAliveTimeout` |
| Rust | `READ_TIMEOUT_SECONDS` 10 (1–300), `WRITE_TIMEOUT_SECONDS` 10 (1–300) | hyper's header read timeout, which also times the wait for the next request; a deadline on handling (the connection closes with no answer); a write the client takes nothing of |
| Java | `backend.connection-timeout-seconds` 10 (1–300), `backend.idle-timeout-seconds` 60 (1–3600) | Tomcat's connection timeout (each wait on the client, reading or writing) and keep-alive timeout |

Each is tested through a real server: a request that never ends, an answer slower than the limit (not Java) and an
idle connection are cut off. Each README says what its framework can't bound: no whole-request deadline in Tomcat,
no body read timeout in the Rust sample.

**Why.** Without them a client that sends slowly, reads slowly or keeps a connection idle holds it for ever (Rust
had no timeouts at all; Node had no write bound). Settings with ranges can't be turned off.

**Rejected.** One set of names with the same meaning in every stack (the servers differ: a Rust idle setting would
never fire after its header timeout, and Tomcat has no separate write timeout); fixed values in code.

**Source.** The To Do app's template feedback (item 44) and its D-015; spec 010.

---

## D-036 — Templates are used only at generation

**Decision.** A project uses the templates once, when `new-project.sh` generates it. After that the project owns
every file it was given. The generator records nothing about the templates in the project, and no check compares a
project with later templates.

**Why.** A drift check needs a manifest in every project, a way to fetch and regenerate the templates and a report
to keep quiet; that is more machinery than the rare template fix is worth. A project that wants a later fix copies
it by hand.

**Rejected.** A manifest with a check that regenerates the project from the templates' current commit and lists
the files that are behind; a version stamp in each common script; a job that opens pull requests with the
templates' changes.

**Source.** The To Do app's template feedback (item 43); the user, 2026-12-15.

---

## D-037 — An independent review gates every code pull request

**Decision.** Every pull request that changes more than docs gets a review by an agent or person that didn't write it,
at a depth set by the risk of what it touches (`docs/review.md`). The pull request's description records the commit
and depth reviewed and each finding with its status. `scripts/guard.py check-review` runs in CI and fails a code pull
request until that record is there with every finding fixed or answered; editing the description reruns it. This holds
for `merge: agent` and `merge: person` alike. Findings stay in the description, never as review comments.

**Why.** In the source project an independent review found real bugs that the author's tests passed, and a gate a tool
checks holds where a written rule gets skipped.

**Rejected.** A written rule with no check; a check that only warns; review comments on the pull request.

**Source.** Spec 011; the source project's adversarial review; the user, 2026-12-17.

---

## D-038 — Dependabot's pull requests skip the review check

**Decision.** Amends D-037 for one author: a pull request opened by `dependabot[bot]` skips the `review` check, in
this repository's CI (the `ci` gate already lets `review` be skipped) and in a generated project's, on runs Dependabot
itself triggered. A push to its branch or an edit of its description by anyone else runs the check, so code someone
adds to a bump is reviewed. `attribution` keeps skipping on the author alone, since it would check the description's
quoted release notes. Its tests, pins and lockfile checks always run.

**Why.** A dependency bump is code by the check's rule, so each one would wait for a recorded review that finds the
release notes, not the project's code. `attribution` already skips them for the same reason: the project didn't write
them.

**Rejected.** Reviewing every bump; skipping only bumps of some ecosystems; skipping on the pull request's author alone (a
person's fix pushed to a Dependabot branch would merge unreviewed).

**Source.** User, 2026-12-18: "let Dependabot's PRs skip it".

---

## D-039 — The deep-review areas of this repository

**Decision.** In this repository a change is reviewed deep (`common/docs/review.md`, Depth) when it touches the guards
(`common/scripts/guard.py`, `.githooks/`, `agent-settings.json`), `protect_branch.py`, the workflows' permissions or
anything that downloads or runs a tool. Everything else is reviewed normal. `AGENTS.md` lists them.

**Why.** These are where a mistake lets a rule be skipped, widens what CI can do, or runs code nobody checked.

**Rejected.** Deep reviews for every change (the cost goes where the risk isn't).

**Source.** User, 2026-12-18: "Yes, these are the right areas".

## D-040 — License notices from the build

**Decision.** Spec 012's choices, kept as built:

| Part | Choice |
| --- | --- |
| Frontend | The bundle serves its notices at `/third-party-notices.md`, with `third-party-licenses/` beside it |
| Images | A future container image template ships the notices; until then a backend keeps them in its folder |
| Several licenses | When a package lists several licenses, every one must be allowed |
| Copyleft jars | EPL-2.0, LGPL-2.1 and GPL-2.0 with the Classpath exception are per-package exceptions in `backend/java`; the default allowlist stays permissive |
| GFTC | Allowed only for the Java CLI's Native Image runtime row; its README says the GFTC forbids distributing for a fee |
| Rust proc-macros | Not listed: they run in the compiler and aren't linked |
| Targets | Notices are written for the Linux release targets; `check` fails when a release builds a target the part doesn't list |
| Copied texts | Third-party copyright lines and license files are copied unchanged, authors' emails included. This is an exception to Article II for `THIRD-PARTY-NOTICES.md` and `third-party-licenses/` only, since the licenses require the notices as written |
| Exceptions | Each part's `third-party-notices.json` holds its own exceptions, each naming the license reviewed and why; one for a package with no license found records the sha256 of the files reviewed |
| Bumps | A dependency bump, Dependabot's included, fails CI until that part's notices are refreshed (`CONTRIBUTING.md` says how) |

**Why.** Open-source licenses ask that their texts go with every copy; writing them from the build and checking them in CI keeps them true as dependencies change.

**Rejected.** Notices kept by hand; one shared exceptions list for every stack; dropping emails from copied texts (the licenses require them unchanged).

**Source.** User, 2026-12-19: kept all ten choices of spec 012.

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
| Q24 | How does the Go backend answer a wrong method or path? | JSON, through a `route` type and a catch-all | Sets the Go backend's routing | D-024 |
| Q25 | What must an architecture test cover? | The whole module, both rule kinds, with failing cases | Sets the Go tests | D-025 |
| Q26 | A status between the spec round and the plan? | `Ready`; unknown statuses fail | Sets `check_specs.py` | D-026 |
| Q27 | Can a setting be set to empty on purpose? | Yes: a lookup tells unset from empty | Sets the Go settings and `Run` | D-027 |
| Q28 | How do the parts get tested together before Phase 4? | `combined/` files: contract replay, browser checks and CLI against the real backend | Sets the generator and three jobs | D-028 |
| Q29 | When does a CLI exit 1, and where is its name? | Any failed write; one place per stack | Sets the CLI stacks | D-029 |
| Q30 | Which API does the frontend's CI build call? | Its own origin, never a repository variable | Sets the frontend job | D-030 |
| Q31 | May the source project's name appear in the templates? | No; the inventory links it once | Sets the inventory and a lint check | D-031 |
| Q32 | Which checks does this repository's branch protection require? | `ci` alone, a gate that needs every job; only listed jobs may be skipped | Sets `ci.yml`, `.github/required-checks` and a lint check | D-032 |
| Q33 | Why did master's `codeql (backend/rust)` fail while PRs passed? | Diff-informed analysis hid two findings on PRs; full analysis in the templates' job, the finding fixed, no database upload | Sets the `codeql` job and the Rust test | D-033 |
| Q34 | Which `Host` names does a backend answer, and how does it refuse others? | `ALLOWED_HOSTS`, default loopback plus `HOST`; 421 in the error shape, before routing, in every stack | DNS rebinding reaches a loopback backend | D-034 |
| Q35 | Which server timeouts does each backend get? | Read, write and idle where the server has them; per-stack settings with ranges | Slow and idle clients | D-035 |
| Q36 | Should a generated project learn when the templates change files it copied? | No; the templates are used only at generation | Item 43 asked for a drift check | D-036 |
| Q37 | Should a code pull request fail CI until its review is recorded? | Yes; `check-review` fails it until the description records a finished review | Spec 011, the source project's review gate | D-037 |
| Q38 | Should Dependabot's pull requests need a recorded review? | No; they skip `review` as they skip `attribution`, here and in generated projects | Every bump would wait on a review of release notes | D-038 |
| Q39 | Which areas of this repository get a deep review? | The guards, `protect_branch.py`, workflow permissions and anything that downloads or runs a tool | Sets where review depth goes | D-039 |
| Q40 | Keep spec 012's ten license-notice choices? | Yes, all ten | Sets how generated projects carry third-party notices | D-040 |
