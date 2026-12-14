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
