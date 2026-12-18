# Inventory

Source project: [jharness.dev](https://github.com/canmogol/jharness.dev), a terminal coding agent.

Every rule, file, job and check of the source project (shipped as one native binary, built with spec-driven
development over 157 specs), sorted by where it belongs in these templates.

| Bucket | Meaning | Goes to |
| --- | --- | --- |
| common | Every project | `common/` |
| type | Every project with that part | `backend/`, `frontend/`, `cli/` READMEs, then each stack of the type |
| stack | One language or toolchain | `TYPE/STACK/` |
| Source-only | Doesn't transfer; the reason is given | — |

Last updated: 2026-12-18

## Totals

| Bucket | Items |
| --- | --- |
| common | 130 |
| type | 53 |
| stack | 75 |
| Source-only | 27 |
| **All** | **285** |

`scripts/count_inventory.py` recounts the tables below; the test of it fails when this table is out of date.

## 1. Product docs (`product/`, root `plan.md`, `user-stories.md`)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| `constitution.md`: numbered articles, each with its source decisions | common | `common/product/constitution.md` |
| Constitution version line with ratified and amended dates | common | Same |
| Constitution check table copied into every plan | common | Same; read by `check_specs.py` |
| Quality gates for every pull request | common | Same |
| Article XI: spec before code; spikes thrown away or rewritten | common | Article I |
| Article X: security rules tested; a security bug gets a regression test first | common | Article VI |
| Article VII (part): secrets never reach logs or prompts | common | Article VI |
| Article VIII: every action is an event with a host-stamped envelope | type: backend | Structured events with a server-stamped envelope |
| Article IV: processes only through one runner with argv lists, never `sh -c` | type: backend | Done (spec 002): each backend's architecture rule (ArchUnit, Go test, ESLint, clippy); also cli |
| Article V: all network traffic through one owner | type: backend | Done (spec 002): outbound clients only in an `outbound` module, per stack's architecture rule |
| Article III: limit values configurable, never removable | type: backend | Done (spec 002): settings with defaults and ranges, tests at each limit, per stack |
| Article IX: every dependency builds under Native Image first | stack: java-graalvm | Done: a rule in `cli/java-graalvm/README.md` (the project's `cli/README.md`) |
| Article I: one process, one binary | Source-only | The product's architecture |
| Article II: the host owns every side effect | Source-only | Agent isolate design |
| Article III: agent code untrusted, sandbox policy | Source-only | GraalJS isolates |
| Article VI: only strings and JSON cross the isolate boundary | Source-only | Isolate boundary |
| Article VII (part): approvals and project trust | Source-only | Agent permission model |
| `decisions.md`: index table with status values | common | `common/product/decisions.md` |
| Decision sections: Decision, Why, Rejected, Source | common | Same |
| "Amended by D-NNN" notes; never change a decision silently | common | Same; `common/AGENTS.md` step 4 |
| Questions and answers table linking each answer to its decision | common | Same |
| `Last updated:` line on every product doc | common | Every skeleton |
| `roadmap.md`: phases with `- [ ]` items, a `Spec:` line and a **Gate:** | common | `common/product/roadmap.md` |
| "Gate passed" notes with the evidence doc | common | Roadmap format; gate runs recorded in `docs/` |
| `mission.md`: pitch, problem, who it's for, solution | common | `common/product/mission.md` |
| `user-stories.md`: personas, epics, `US-n.n` rows with priority and phase | common | `common/product/user-stories.md` |
| `tech-stack.md`: technologies, default limits, timeouts, platforms | common | Skeleton in common; contents per stack |
| Root `plan.md`: architecture, modules, phases, testing approach, risks | common | `common/product/plan.md` |
| Testing approach table (unit, property, replay, security, native, evals) | common | `common/docs/testing/README.md` |
| `CHANGELOG.md` with a `last-commit` marker, one entry per spec | common | `common/CHANGELOG.md` |
| `SECURITY.md`: private reporting, what happens next, scope | common | `common/SECURITY.md` |
| Model providers, sandbox limits, egress rules, OS sandbox sections of the tech stack | Source-only | Agent product contents |

## 2. Spec format (`specs/NNN-<slug>/`)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| One folder per feature, `NNN-<slug>`, branch of the same name | common | `common/AGENTS.md` step 1; `check_specs.py` |
| `spec.md`: Status line, summary, roadmap items, stories, AC table, out of scope, dependencies, open questions | common | `common/specs/000-template/spec.md` |
| Acceptance criteria `AC-NN`, each testable; "Tested first" for bug fixes | common | Template; constitution Article III |
| "For the user to do by hand" section for steps outside the repo | common | `common/AGENTS.md` (spec contents) |
| `plan.md`: approach, constitution check with Answer and Pass, design, checks, risks | common | `common/specs/000-template/plan.md` |
| A failing constitution row is raised with the user, never written | common | `common/AGENTS.md` step 3; `check_specs.py` fails on `No` |
| Checks list in the plan ending with "CI green" | common | Template |
| `tasks.md`: `- [ ] T### [P] description (AC-xx)` in groups, each group leaves the build working | common | `common/specs/000-template/tasks.md` |
| Traceability table: every AC has a task | common | Template; `check_specs.py` |
| Spec questions asked in three rounds (spec, plan, tasks) before writing | common | `common/AGENTS.md` step 2 (written out, no plugin) |
| One spec may cover a whole phase (`Spec:` line under the phase) | common | Roadmap format |
| Spike folder and spike workflow for phase 0 measurements | Source-only | Its numbers (binary size, start-up) were product-specific; a spike is a spec like any other |

## 3. Agent instructions and process (`CLAUDE.md`, `CONTRIBUTING.md`, merge rule)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| "The docs in this repo are the source of truth" | common | `common/AGENTS.md`, constitution Article II |
| Read-first table of product docs | common | `common/AGENTS.md` |
| Spec flow through a plugin (next feature, finish feature, changelog) | common | Written out in `common/AGENTS.md`, no plugin (D-003) |
| Record a decision only after the user confirms | common | `common/AGENTS.md` step 4 |
| Branches `NNN-<slug>`, PRs to the default branch, never commit or push to it | common | `common/AGENTS.md`; `guard.py` |
| The agent may commit and push feature branches without asking each time | common | `common/AGENTS.md` (work on branches) |
| Merge rule (D-186): merge with `--merge` when every check passes, tasks ticked, dependent PRs merged | common | `common/AGENTS.md` step 7; `common/product/decisions.md` D-002 |
| D-192 amendment: every CI check counts, no report-only exception | common | Same |
| D-215 amendment: `MERGEABLE` against current master is enough; merge master in only on a conflict | common | Same |
| Merge exception for macOS jobs that got no runner (D-149) | Source-only | Scarce macOS runners; CI here is Linux only (D-005) |
| Changelog in its own PR after each merge | common | `common/AGENTS.md` step 8 |
| No `Co-Authored-By` or tool attribution in commits, PR titles and bodies | common | `guard.py`, hooks, CI step |
| Short imperative subjects; `Finish NNN: <Title>` | common | `common/AGENTS.md` |
| Check CI and conflicts before calling a PR ready | common | `common/AGENTS.md` (commits and pull requests) |
| Post nothing outside the repo's own PRs; draft text for a person | common | `common/AGENTS.md` |
| Writing style: tables, numbered steps, one idea per bullet | common | Every `AGENTS.md` |
| CONTRIBUTING: before you start, how a change is made, small fixes need no spec | common | `common/CONTRIBUTING.md` |
| CONTRIBUTING: what the build checks, as a table | common | `common/CONTRIBUTING.md`, `common/docs/testing/README.md` |
| CONTRIBUTING: how to pin an action by hand | common | `common/CONTRIBUTING.md` |
| "Each convention is a check" (conventions table with the check that enforces each) | common | Constitution Article IV |
| A suppression is local, with a comment that says why | common | Constitution Article VIII |
| Code rules: `api` facade, isolates, `ProcessRunner`, egress proxy | Source-only | Agent architecture |
| Develop on the JVM; native builds in CI and before releases | stack: java-graalvm | Done: `cli/java-graalvm/README.md`, `scripts/check.sh` |
| Targets linux-amd64, linux-aarch64, macos-aarch64 | type: cli | Done for Linux: linux-amd64 and linux-arm64 (D-012); macOS later (D-005) |
| Cloud-session notes (blocked hosts, ask the user for logs) | Source-only | About one working environment |
| Main session supervises one subagent per spec | Source-only | How one maintainer organizes sessions |
| Test terminal and browser work on Linux and macOS machines | Source-only | Linux only for now; revisit with macOS CI |
| The interactive prompt never blocks | Source-only | A TUI product rule |
| Test tmux sessions get unique names and exact targets | type: cli | For interactive CLI checks |
| Browser checks run on request and before releases, never in CI | type: frontend | Changed: they run in CI on every PR (user, 2026-12-14); `frontend/react-vite/e2e/` (spec 003) |

## 4. GitHub (`.github/`)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| Lint job: shellcheck, actionlint (with shellcheck on `run:`), ruff | common | `common/.github/workflows/ci.yml` |
| Linters downloaded as pinned releases and checked by SHA-256 | common | Same |
| Every `uses:` pinned to a commit SHA with `# vX.Y.Z` | common | Same; `check_action_pins.py` |
| `permissions: contents: read` at the top; more only per job | common | Same |
| `concurrency` with `cancel-in-progress` per ref and event | common | Same |
| `timeout-minutes` on every job | common | Same |
| `paths-ignore` for Markdown-only changes | common | Changed: CI runs on docs too, because `check_specs.py` reads them |
| `push` on the default branch only; feature branches run through their PR | common | Same |
| Maven retry settings for 429s (`MAVEN_ARGS`) and a retrying resolve step | stack: java | Done (spec 002): retry settings in `backend/java/.mvn/maven.config`; no separate resolve step |
| Reusable `build.yml` per target (`workflow_call` with target and runner) | type: cli | Changed: a target matrix in `cli.yml` and `cli-release.yml`, the toolchain in `.github/actions/cli-setup` |
| One job per native image plus an aggregate job named after the target | stack: java-graalvm | Not needed: one native image, one job per target |
| JVM test job with a coverage summary in the job summary | stack: java | `backend/java/` |
| Smoke run of the built binary on every PR | type: cli | Done: `cli/_shared/scripts/smoke.sh`, golden help texts |
| Release scripts and a candidate archive checked on every PR | type: cli | Done: `cli/_shared/scripts/release-check.sh` in the `cli` jobs |
| `-Ob` native builds on PRs, fully optimized on master and releases | stack: java-graalvm | Done: `-Ob` in CI, `-O2` in releases (`scripts/build.sh`) |
| `ci-macos.yml`, macOS watchdog and rerun workflows | Source-only | Scarce macOS runners; Linux only (D-005) |
| CodeQL `security-extended` on push, PR and weekly | stack: java | Done (spec 002): `backend/*/.github/workflows/backend-codeql.yml`, one language per stack |
| Known-vulnerability scan on manifest changes and nightly, fails at CVSS 7 | stack: java | Done (spec 002): osv-scanner (Java), govulncheck, npm audit, cargo-deny in `backend-nightly.yml`; any finding fails. Spec 005: osv-scanner in `cli/java-graalvm` too |
| Nightly fuzzing per fuzz test | stack: java | Done for Go (spec 002, native fuzzing); Java and Rust use property tests instead (their `testing.md`) |
| Nightly mutation testing with a per-module threshold | stack: java | Done (spec 002): PIT, Stryker, cargo-mutants; none for Go yet |
| Nightly SpotBugs with FindSecBugs as a report | stack: java | `backend/java/` |
| Nightly native build with `--future-defaults=all` as a report | stack: java-graalvm | Done: `cli/java-graalvm/scripts/nightly.sh` |
| Release on tag: the tag matches the version, release notes file exists | type: cli | Done: `cli-release.yml`, `release-version.sh` |
| Release: checksums, install script, build provenance attestation, `gh release create --verify-tag` | type: cli | Done: `cli/_shared/.github/workflows/cli-release.yml` |
| Release job permissions: `contents`, `id-token`, `attestations: write` only there | type: cli | Done: same file |
| Homebrew tap update | type: cli | Later, with macOS |
| Composite `host-setup` action (ripgrep, bubblewrap, pnpm, Yarn, uv, Rust, tool cache modes) | Source-only | Tools the agent drives inside its sandbox |
| Model helper, reviewer weights and case-set jobs | Source-only | The agent's local reviewer model |
| Dependabot weekly for actions, minor and patch grouped | common | `common/.github/dependabot.yml` |
| Dependabot covers composite actions' folders too | common | Add `/.github/actions/*` when a project has one |
| Dependabot per ecosystem, majors in their own PR, coupled libraries grouped | stack: java | Done (spec 002): maven, gomod, npm, cargo in `backend/*/.github/dependabot.yml` |
| Dependabot ignores GraalVM Innovation releases (stay on the LTS line) | stack: java-graalvm | Changed: GraalVM is the setup action's `java-version: "25"`, which Dependabot doesn't move |
| PR template | common | New: `common/.github/pull_request_template.md` (the source project had none) |

## 5. Scripts (`scripts/`)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| `action-pins.py` and its test cases | common | `common/scripts/check_action_pins.py` and test |
| Maven pin check | common | Not in the source project; `check_lockfiles.py` checks Maven version ranges and lockfiles of other stacks |
| `ruff.toml` | common | `common/ruff.toml` |
| `api-reference.sh` and `sync-guide.py`: generated docs kept equal to their source by a test | common | Pattern: a test fails when generated docs drift; the API reference in `backend/` |
| `coverage-summary.py` (JaCoCo to Markdown) | stack: java | `backend/java/` |
| `dependency-check-summary.py` | stack: java | `backend/java/` |
| `mutation-summary.py` (PIT) | stack: java | `backend/java/` |
| `spotbugs-summary.py` | stack: java | `backend/java/` |
| `set-version.sh`: the version lives only in the pom | stack: java | One version source per stack |
| `maven-resolve.sh`: read the build once, retrying 429s | stack: java | `backend/java/` |
| `install.sh`: install a release after checking its SHA-256 | type: cli | Done: `cli/_shared/scripts/install.sh`, plus `gh attestation verify` and `--require-attestation` |
| `package.sh`: release archive with LICENSE and README | type: cli | Done: `cli/_shared/scripts/package.sh`, reproducible |
| `release-candidate.sh`: a release laid out locally from a CI run | type: cli | Not yet: `release-check.sh` lays one out from a local build |
| `release-check.sh`: install from `file://` with a good and a tampered checksum | type: cli | Done: also archive layout, a stand-in `gh`, `--require-attestation`, `http://` |
| `release-version.sh`: tag matches the version, not a snapshot, notes exist | type: cli | Done: `cli/_shared/scripts/release-version.sh` with each stack's `version.sh` |
| `homebrew-formula.sh` | type: cli | Later, with macOS |
| `tui-pty-check.py`: drive the binary through a pseudo-terminal with recorded input | type: cli | Interactive CLIs |
| `tui-tmux-check.py`: manual check at several terminal sizes | type: cli | Manual check |
| `viewer-check.mjs`: manual browser check of the web view | type: frontend | Done: Playwright checks in CI, `frontend/react-vite/e2e/` (spec 003) |
| `p3-gate.sh`: a phase gate as a script that prints one line per check | common | Pattern: gates are scripts or recorded runs |
| `eval.py`: agent evals on real repo tasks | Source-only | Scores a coding agent |
| `helper-cases.py`, `helper-case-sets.sh` | Source-only | The local reviewer model |
| `macos-watchdog.sh`, `macos-rerun.sh`, `macos-watchdog-check.sh` | Source-only | macOS runner shortage |
| `runner-memory.sh` | Source-only | Native builds on macOS runners |

## 6. Docs (`docs/`)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| A testing index: every test and check, where it runs, what it fails on | common | `common/docs/testing/README.md` (the source project planned one, spec 162) |
| "Not done and why" for tests and checks not written | common | Same |
| `manual-checks.md`: checks that need a person, when to run them, a results table | common | Section of `common/docs/testing/README.md` |
| Manual browser checks at several widths, by browser | type: frontend | Done: three widths in the CI checks; Firefox and Safari by hand (`frontend/react-vite/testing.md`, spec 003) |
| Manual terminal checks at several sizes | type: cli | `cli/` |
| `security-suites.md`: a catalogue of attack cases, each asserting containment | common | Pattern: `common/docs/threat-model.md` threats with their tests |
| Canary secrets (fake home, `.env`) checked absent from every output after each case | type: backend | Also cli: leak tests with canaries |
| "Not covered" section of the security suites | common | Threat model, Out of scope |
| A threat model document | common | New: `common/docs/threat-model.md` (the source project spread it over SECURITY.md and the suites) |
| Prompt injection, malicious repository, sandbox escape and runaway-code suites | Source-only | Attacks on a coding agent |
| `release-test.md`: a separate tester on clean machines before each release | type: cli | `cli/` |
| `releasing.md`: once, each release, files, checking a download | type: cli | Done: `cli/_shared/docs/releasing.md` (the project's `cli/docs/`) |
| `docs/releases/vX.Y.Z.md` release notes, required by the release workflow | type: cli | Done: `cli/docs/releases/` |
| `p0-results.md`, `p1-gate.md`, `p2-gate.md`, `p3-gate.md`: gate runs recorded | common | Roadmap gates point to a recorded run |
| `api.md` generated from the API definition | type: backend | OpenAPI reference |
| `user-guide.md` | common | Each project writes its own; not a skeleton yet |
| `evals.md`, `extensions.md`, `local-reviewer.md`, `model-helper-spike.md` | Source-only | Agent features |

## 7. Build and test checks (CONTRIBUTING "What the build checks", D-135, D-136)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| `javac -Xlint:all`, warnings are errors | stack: java | Done (spec 002): `backend/java/pom.xml` |
| Error Prone | stack: java | Done (spec 002): `backend/java/pom.xml`, every finding fails |
| Checkstyle in `validate` | stack: java | `backend/java/` |
| `ArchitectureTest`: clients, sockets, processes only in their owning files | type: backend | Done (spec 002): ArchUnit, a Go AST test, ESLint rules, clippy `disallowed-methods` |
| Environment read through one class, never `System.getenv` | stack: java | Done (spec 002): in each backend's architecture rule |
| Every thread named | stack: java | `backend/java/` |
| `Locale.ROOT` for identifier case changes | stack: java | `backend/java/` |
| Tests wait with `Await.until`; a real sleep says why on its line | common | Constitution Article III; the helper per stack |
| Property tests on seeded generated inputs; seed printed on failure | common | Constitution Article III; a library per stack |
| Fuzz seeds replayed in every test run; a finding becomes a seed file | type: backend | Also cli; Jazzer, Go fuzz, cargo-fuzz |
| Mutation testing fails below a module threshold | type: backend | Done (spec 002): nightly, Java, TypeScript and Rust |
| Coverage as a report, never a gate | common | Constitution Article IV (reports aren't gates) |
| A trial for a report-only tool, then a gate-or-drop decision (SonarCloud, D-139, D-192) | common | Constitution Article IV; record the decision |
| Keep test libraries that print instructions into build output out (D-193) | stack: java | `backend/java/` |
| Dependency-check suppressions with notes and an end date at most 90 days ahead | stack: java | Constitution Article VIII; the file per stack |
| JVM and native runs of the same security suites | stack: java-graalvm | `cli/java-graalvm/` |
| Replay tests of the full loop against recorded model replies | Source-only | Model replies |
| `p-spec` plugin enabled in project settings | Source-only | Replaced by the written-out flow (D-003) |

## 8. Guards (project settings and the maintainer's hooks outside the repo)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| Project settings deny `git push` to master or main and force pushes | common | `common/scripts/agent-settings.json` |
| Project settings allow `git add`, `commit`, `push`, `switch`, `gh pr create` | common | `common/AGENTS.md` lets agents push branches; allow lists stay per user |
| Pre-tool hook refusing commits and pushes to the default branch | common | `guard.py agent-hook`, `.githooks/pre-commit`, `.githooks/pre-push` |
| Pre-tool hook refusing attribution lines | common | `guard.py`, `.githooks/commit-msg`, CI `attribution` step |
| Empty attribution in the agent settings | common | `common/scripts/agent-settings.json` |
| Hook refusing writes into a local output folder of one machine | Source-only | One machine's layout |
| Hook refusing actions online in the user's name | common | A rule in `common/AGENTS.md`; no hook yet (Not done: needs per-tool knowledge) |

## 9. Frontend stack: react-vite (spec 003)

New items, not in the source project's frontend (a single hand-written viewer page), chosen for a Vite app.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| Vite + React + TypeScript, `tsc -b` with `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes` | stack: react-vite | Done: `frontend/react-vite/tsconfig*.json` |
| ESLint strict type-checked with react-hooks and jsx-a11y, `--max-warnings=0`, no `dangerouslySetInnerHTML` | stack: react-vite | Done: `frontend/react-vite/eslint.config.ts` |
| Prettier `--check` | stack: react-vite | Done: `frontend/react-vite/.prettierrc.json` |
| Vitest + Testing Library unit tests; fast-check for the response parser | stack: react-vite | Done: `frontend/react-vite/src/*.test.ts(x)` |
| Node pinned in `.nvmrc`; exact versions; `npm ci` with install scripts off | stack: react-vite | Done: `frontend/react-vite/.nvmrc`, `.npmrc` |
| API base URL from `VITE_API_URL` at build time, validated, with an error state on the page | stack: react-vite | Done: `frontend/react-vite/src/config.ts`, `App.tsx` |
| Content-Security-Policy meta tag with no unsafe sources, and the header to serve | stack: react-vite | Done: `frontend/react-vite/scripts/csp.ts`, README |
| A check that the build has no inline script, handler or `javascript:` URL, and a strict CSP | stack: react-vite | Done: `frontend/react-vite/scripts/check-dist.ts` |
| Bundle size budget (gzip) with the sizes in the job summary | stack: react-vite | Done: same script |
| Playwright on Chromium against `vite preview`, axe scan, screenshots and traces of failures as an artifact, browsers cached by Playwright version | stack: react-vite | Done: `frontend/react-vite/e2e/`, `.github/workflows/frontend.yml` |
| `npm audit --audit-level=high` on every PR and nightly; CodeQL `javascript-typescript` | stack: react-vite | Done: `frontend/react-vite/.github/workflows/frontend.yml` |
| Dependabot `npm`, minor and patch grouped, React and Vite each grouped | stack: react-vite | Done: `frontend/react-vite/.github/dependabot.yml` |

## 10. Backend stacks and branch protection (spec 002)

New items, chosen for the four backends and for the generated project's GitHub settings.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| Spring Boot (Spring MVC), Maven wrapper with Maven's SHA-256, `--strict-checksums`, enforcer requiring pinned plugins | stack: java | Done: `backend/java/` |
| Spotless with google-java-format in `validate` | stack: java | Done: `backend/java/pom.xml` |
| `net/http` only; staticcheck and govulncheck pinned as `tool` lines in `go.mod` | stack: go | Done: `backend/go/go.mod` |
| `gofmt -l`, `go vet`, `go mod verify`, `go test -race`; native fuzzing nightly | stack: go | Done: `backend/go/check.sh`, `backend-nightly.yml` |
| Hono app with web-standard APIs only and a Node adapter entry file, kept portable by lint rules | stack: typescript | Done: `backend/typescript/src/`, `eslint.config.js` |
| `tsc` strict, typescript-eslint `strictTypeChecked`, Prettier, Vitest with fast-check, Stryker nightly | stack: typescript | Done: `backend/typescript/` |
| axum on tokio, `rust-toolchain.toml`, `--locked`, clippy pedantic `-D warnings`, `unsafe_code = "forbid"` | stack: rust | Done: `backend/rust/` |
| cargo-deny (advisories, licenses, sources) and cargo-mutants nightly; proptest on every PR | stack: rust | Done: `backend/rust/deny.toml`, `backend-nightly.yml` |
| One `check.sh` per backend that the project's workflow and the templates' CI both run | type: backend | Done: `backend/*/check.sh` |
| `.github/required-checks` and a check that each name is a pull-request job | common | Done: `common/.github/required-checks`, `common/scripts/check_required_checks.py` |
| Branch protection through `gh api`, run by a developer, never an agent, with `--dry-run` | common | Done: `common/scripts/protect_branch.py`; the agent hook refuses it |
| `merge:` setting (`agent` or `person`) in `AGENTS.md`; the agent hook refuses `gh pr merge` under `person` | common | Done: `common/AGENTS.md`, `common/scripts/guard.py` |

## 11. CLI stacks: java-graalvm, go, rust (spec 004)

New items for the three CLI templates, beyond the source project's single Java CLI.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| `hello --name X [--json]`, `--help`, `--version` from the build, exit codes 0, 1 and 2, golden help texts | type: cli | Done: each stack, `cli/_shared/scripts/smoke.sh` |
| A stack-supplied composite action `.github/actions/cli-setup` with the CodeQL language as outputs, so the workflows are shared | type: cli | Done: `cli/*/.github/actions/cli-setup/` |
| `install.sh` verifies the build provenance attestation with `gh` when it is logged in; `--require-attestation` refuses otherwise | type: cli | Done: `cli/_shared/scripts/install.sh` |
| picocli with picocli-codegen writing the native configuration at compile time | stack: java-graalvm | Done: `cli/java-graalvm/pom.xml` |
| Maven wrapper with the distribution's SHA-256, enforcer `requirePluginVersions`, `--strict-checksums` | stack: java-graalvm | Done: `cli/java-graalvm/.mvn/` |
| cobra, `VERSION` embedded with `go:embed`, staticcheck and govulncheck as module tools | stack: go | Done: `cli/go/` |
| Reproducible Go build (no cgo, `-trimpath`, no VCS or build ID) checked by two builds | stack: go | Done: `cli/go/scripts/check.sh` |
| clap derive, static musl binaries, the architecture rule as clippy disallowed methods | stack: rust | Done: `cli/rust/` |
| cargo-deny from a release checked by SHA-256; cargo-mutants nightly | stack: rust | Done: `cli/rust/scripts/tools.sh`, `nightly.sh` |

## 12. Follow-up fixes (spec 005)

New items from the first review of the stacks.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| Checks that need no repository secret: osv-scanner on a CycloneDX list instead of OWASP dependency-check | stack: java-graalvm | Done: `cli/java-graalvm/scripts/nightly.sh`, `pom.xml` (D-013) |
| The frontend CI job listed in `.github/required-checks`, so branch protection requires it | type: frontend | Done: `frontend/react-vite/.github/required-checks` |
| A nightly check that pinned toolchains (`rust-toolchain.toml`, `.nvmrc`, `go.mod`, Maven wrapper) aren't behind the newest stable release | common | Done: `common/scripts/check_toolchains.py`, `common/.github/workflows/toolchains.yml` (D-014) |
| Each stack's CodeQL job run on its generated project in the templates' CI, nothing uploaded | common | Done: `codeql` job in `.github/workflows/ci.yml`, `scripts/codeql_job.py` (D-015) |
| Hand-kept manifests and toolchains documented, with the nightly check as the signal | common | Done: `README.md`, `CONTRIBUTING.md` (D-014) |

## 13. Lessons from the To Do app (spec 006)

New items from the To Do app's template feedback (items 3 to 23), each triaged in `../specs/006-todo-lessons/spec.md`.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| `--into EXISTING`: apply the templates to a repository made on GitHub (LICENSE kept, README replaced, `.gitignore` merged, other clashes refused, branch and repository read from the clone) | common | Done: `scripts/new_project.py`, the `fullstack` CI job (D-016) |
| "Next:" output that prints the `--into` decisions and asks for a LICENSE when there is none | common | Done: `scripts/new_project.py` (D-016) |
| A `--license` option | common | Left out: choosing a license is the owner's call; GitHub offers one when the repository is made, and `--into` keeps it (D-016) |
| `--repo OWNER/NAME` and `--cli-name` placeholders: install URLs, `github.com/OWNER/NAME/TYPE` Go module paths, the CLI's command | common | Done: `{{REPO}}`, `{{CLI_NAME}}` in the stacks (D-017) |
| The frontend calls its own origin; the dev and preview servers proxy `/health` and `/api` to the backend; the CSP is `connect-src 'self'` | type: frontend | Done: `frontend/react-vite/vite.config.ts`, `src/config.ts`, a browser check through the proxy, the `fullstack` CI job (D-018) |
| Backends listen on `127.0.0.1` by default, with a range-checked `HOST` setting | type: backend | Done: each backend's settings and tests (D-019) |
| A `Draft` spec with only `spec.md`; Pass only `Yes`, `—` or `Exception (...)` past Draft; a Draft on the default branch resumed by creating its branch | common | Done: `common/scripts/check_specs.py`, `common/AGENTS.md` (D-020) |
| One workflow layout (`TYPE.yml`, `TYPE-codeql.yml`, `TYPE-nightly.yml`) and one `TYPE/check.sh` per part, listed in `CONTRIBUTING.md` | common | Done: `frontend/react-vite/check.sh`, `cli/_shared/check.sh`, the split workflows, `{{PARTS_CHECKS}}` (D-021) |
| Stack fragments for the threat model and the tech stack, merged like the testing rows; placeholder rows dropped from a table a part fills; threat IDs numbered | common | Done: `scripts/new_project.py`, each stack's `threat-model.md` and `tech-stack.md` (D-021) |
| A stack's display name in the README layout and the tech stack ("Go, net/http") | common | Done: the stack README's first line (D-021) |
| Leftover-placeholder detection: none in a part's Markdown or in a table a part fills | common | Done: `scripts/check_generated.py` (D-021) |
| `scripts/check_placeholders.py`: `<Placeholders>` left in the docs, warnings until Phase 0 is ticked, errors after | common | Done: `common/scripts/`, the common CI job (D-021) |
| Testing rows named `Layer (part)`, one API-contract row owned by the backend | common | Done: every stack's `testing.md` (D-021) |
| Dependabot groups named after the part; composite actions listed in the root github-actions entry | common | Done: the stacks' `dependabot.yml`, `scripts/new_project.py` (D-021) |
| An `apiclient` package or module that the CLI architecture rule lets open connections | type: cli | Done: `cli/go/internal/apiclient/`, `cli/java-graalvm/.../cli/apiclient/`, `cli/rust/src/apiclient.rs` |
| govulncheck and `go mod tidy -diff` on every PR in both Go stacks | stack: go | Done: `backend/go/check.sh` (the CLI had them) (D-021) |
| A JavaScript budget set from the template's measured size plus a stated margin (100 kB, about 30 kB headroom) | stack: react-vite | Done: `frontend/react-vite/scripts/check-dist.ts`, README (D-021) |
| Maven compared within its pinned major line | common | Done: `common/scripts/check_toolchains.py` (D-022) |
| Checkable Phase 0 items: `core.hooksPath`, `protect_branch.py --verify` (read-only, open to agents), no placeholders; the agent hook a developer's step; the gate pointed at the hook tests | common | Done: `common/product/roadmap.md`, `common/scripts/protect_branch.py`, `guard.py` (D-023) |
| The project's first spec carries its own changelog entry | common | Done: `common/AGENTS.md`, step 8 (D-023) |

## 14. More lessons from the To Do app (spec 007)

New items from the To Do app's template feedback (items 24 to 42), each triaged in `../specs/007-more-todo-lessons/spec.md`.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| JSON for every Go backend answer: a `route` type (405 with `Allow`), a JSON 404 catch-all, unclean paths 404 | stack: go | Done: `backend/go/internal/api/` (D-024) |
| Layering bans in the Go backend's architecture test, with a test per rule kind that proves it fires | stack: go | Done: `backend/go/internal/archtest/` (D-025) |
| The Go CLI's architecture test over the whole module, with per-folder rules and a violation table | stack: go | Done: `cli/go/internal/cli/architecture_test.go` (D-025) |
| A `Ready` spec status; unknown statuses refused | common | Done: `common/scripts/check_specs.py`, `common/AGENTS.md` (D-026) |
| Go settings through a lookup: unset is the default, set and empty is refused; the Go CLI's `Run` takes the lookup | stack: go | Done: `backend/go/internal/config/`, `cli/go/internal/cli/` (D-027) |
| A "Remove the sample" table in every stack README, checked against a generated project | common | Done: the stack READMEs, `scripts/tests/test_new_project.py` |
| `combined/` folders, added when a project has the parts they join | common | Done: `combined/`, `scripts/new_project.py` (D-028) |
| `backend/serve.sh build` and `run`, and a `backend-setup` action, in every backend stack | type: backend | Done: each backend stack (D-028) |
| Contract examples replayed against the real backend in CI, any backend stack | common | Done: `combined/contract/` (D-028) |
| Browser checks against the real backend behind the preview proxy | type: frontend | Done: `combined/backend-frontend/` (D-028) |
| The built CLI against the real backend | type: cli | Done: `combined/backend-cli/` (D-028) |
| An OpenAPI file and generated clients | type: backend | Left out: it comes with the first real endpoint; the testing row says so |
| Exit 1 when any output fails to be written, `--help` and `--version` included; the usage after a usage error | type: cli | Done: each CLI stack, `cli/_shared/scripts/smoke.sh` (D-029) |
| The CLI's name in one place per stack, read by `scripts/name.sh`; the release job writes it into `install.sh` | type: cli | Done: each CLI stack, `cli/_shared/` (D-029) |
| The frontend's CI build calls its own origin, never a repository variable | stack: react-vite | Done: `frontend/react-vite/.github/workflows/frontend.yml` (D-030) |
| `connect-src` required: `'self'` or one http(s) origin | stack: react-vite | Done: `frontend/react-vite/scripts/check-dist.ts` (D-030) |
| Dev and preview servers on `127.0.0.1` with pinned ports and `strictPort`; docs name no other host | stack: react-vite | Done: `frontend/react-vite/scripts/servers.ts` and its test (D-030) |
| A form for the page's action; test helpers for `fetch` stubs | stack: react-vite | Done: `frontend/react-vite/src/App.tsx`, `src/test-fetch.ts` |
| The source project named once, as a link; its name kept out of the templates by a check | common | Done: this file, `scripts/check_source_name.py` (D-031) |

## 15. CodeQL and the Maven wrapper (spec 009)

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| The Maven release the wrapper downloads cached in CI, keyed on `maven-wrapper.properties`; four tries with back-off | stack: java | Done: Java's `backend-setup`, the Java CLI's `cli-setup`, their check scripts (D-033) |

## 16. Backend hardening (spec 010)

New items from the To Do app's template feedback (items 43 to 47), each triaged in `../specs/010-backend-hardening/spec.md`.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| A `Host` allow-list in every backend (`ALLOWED_HOSTS`, loopback names plus `HOST`), 421 in the error shape before routing | type: backend | Done: each backend stack, `combined/contract/contract/examples/host-not-allowed.json` (D-034) |
| Write and idle timeouts as Go settings, set in `newServer`, tested through a real server | stack: go | Done: `backend/go/internal/config/`, `backend/go/cmd/server/` (D-035) |
| Read, write and idle timeouts on the Node server | stack: typescript | Done: `backend/typescript/src/node-server.ts` (D-035) |
| Header read, handling and write deadlines on a hyper server, since `axum::serve` has none | stack: rust | Done: `backend/rust/src/server.rs` (D-035) |
| Tomcat's connection and keep-alive timeouts from range-checked settings | stack: java | Done: `backend/java/src/main/resources/application.properties`, `BackendProperties` (D-035) |
| Set but empty settings refused in TypeScript and Rust, as in Go | type: backend | Done: `backend/typescript/src/config.ts`, `backend/rust/src/config.rs` (D-034) |
| A note on persisting in Go: a save hook, the file in a package of its own | stack: go | Done: `backend/go/README.md`, Persisting |
| The Go backend's default host and port as constants for other parts' tests | stack: go | Done: `backend/go/internal/config/config.go` |
| A check that lists a generated project's common files older than the templates' | common | Left out: it needs a version stamp or manifest per project and a way to fetch the current files; a spec of its own |

## 17. Review and testing lessons (spec 011)

Practices the source project added after the templates were built: its D-224 (an adversarial review of every code
pull request, scaled by risk), the redesign rule of 2026-12-17, the flaky-test rule of 2026-12-16 and its testing plan
of 2026-12-15.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| Every code pull request reviewed before it merges by an agent or person that didn't write it and hasn't read the author's notes | common | Done: `common/docs/review.md`, `common/AGENTS.md` step 7 (D-037) |
| Review depth set by risk: deep for the threat model's areas, normal for other code, tests, scripts, CI and the build, none for docs only | common | Done: `common/docs/review.md`, its deep row a placeholder the project fills |
| What to look for, in order: security, correctness, rules, tests, records; every finding verified with quoted lines and a concrete input | common | Done: `common/docs/review.md` |
| Redesign over patching: two rounds in a row with a new problem in the same area stop the patches for a simpler design | common | Done: `common/docs/review.md`, Redesign |
| The review recorded in the PR description (commit, depth, findings with status), never as review comments | common | Done: `common/.github/pull_request_template.md`, `## Review` |
| The review record checked in CI; editing the description reruns it | common | Done: `common/scripts/guard.py check-review`, the `common` job (D-037) |
| A flaky test fixed at its cause or recorded the day it's seen; CI never rerun to get past it | common | Done: `common/docs/testing/README.md`, Flaky tests |
| No test runner set to retry (Playwright, Vitest, Jest, Surefire, Failsafe, Gradle, nextest) | common | Done: `common/scripts/check_no_retries.py` |
| When to add contract, load, chaos, soak, differential, benchmark and model-based tests | common | Done: `common/docs/testing/README.md`, Other kinds of tests |
| Load, chaos, soak and differential test code in each stack | common | Left out: what is worth testing depends on the project; the guidance says when to add each |

## 18. License notices (spec 012)

The source project's license notices for its release binaries (its D-230 and spec 199, with the fixes its review
found), carried over to every part a generated project ships.

| Item | Bucket | Where it goes, or why not |
| --- | --- | --- |
| A notices file and a license folder per part, written from the part's own build by one stdlib script with `update` and `check` | common | Done: `common/scripts/third_party_notices.py`, each part's `THIRD-PARTY-NOTICES.md` and `third-party-licenses/` |
| An allowlist of SPDX ids, a map from POM license names to ids (by URL for an ambiguous name), and the texts of the licenses used | common | Done: `common/config/license-allowlist.json`, `common/config/license-texts/` |
| A license outside the allowlist, a name with no mapping and a package with no license fail until a person allows it for that package, with a reason | common | Done: exceptions in the part's `third-party-notices.json`, naming the license as reviewed; a stale one fails |
| Only what ships: runtime dependencies, for each target the part is built for | common | Done: the readers, the targets in each part's settings |
| Each NOTICE file whole in a fence longer than any in it; other license files copied; two copies whose names differ only in case fail | common | Done: `third_party_notices.py` |
| `check` names each file that differs, a missing one and one no longer shipped, and the `update` command; tests drive `main` | common | Done: `third_party_notices.py`, `common/scripts/tests/test_third_party_notices.py` |
| Maven: the dependency plugin's runtime list parsed strictly, POM licenses through parents, copyright and NOTICE files from the jar's `META-INF` | stack: java | Done: the Maven reader; the Java CLI's POM pins the plugin |
| A row for what the toolchain compiles in that no build file lists | type: cli | Done: Native Image (Java CLI), Go's and Rust's standard libraries and musl, in each stack's settings; Spring Boot's loader and Vite's helpers too |
| The release archives carry the notices and every file they link, checked before release | type: cli | Done: `cli/_shared/scripts/package.sh`, `release-check.sh`; `cli-release.yml` runs `check` before building |
| `install.sh` puts the notices beside the binary's folder (`share/doc/NAME`, or `DIR/NAME` for a folder given), never touches a folder it didn't write, and only warns when the default one can't be written | type: cli | Done: `cli/_shared/scripts/install.sh --doc-dir`, checked by `release-check.sh` |
| The web app's bundle carries the notices, served at `/third-party-notices.md` | stack: react-vite | Done: `frontend/react-vite/scripts/notices.ts`, `check-dist.ts`, a browser check |
| The copied license files keep their bytes in git: no line-ending conversion | common | Done: `common/.gitattributes` (`-text`), and this repository's |
| A backend's container image carries the notices | type: backend | Left out: no image template yet; a backend keeps them in its folder (plan 012, Open questions) |
| The Homebrew formula installs the notices | Source-only | The templates have no Homebrew formula |
| Hand-written credits (the source project's color themes) kept beside the generated part between markers | Source-only | A generated project has no hand-written credits; the script writes the whole file |
