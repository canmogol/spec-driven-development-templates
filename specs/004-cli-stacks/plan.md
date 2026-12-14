# Plan 004 — CLI stack templates

Spec: `spec.md` · Status: Done · Created: 2026-12-14

## Approach

- What every CLI shares sits once in `cli/_shared/`: the release and smoke scripts, the three workflows, the release
  docs and testing rows. The generator adds it before the stack, by the same placement rule as stacks.
- A stack supplies `.github/actions/cli-setup` (toolchain, CodeQL language and build mode as outputs) and
  `scripts/version.sh`, `build.sh`, `check.sh`, `nightly.sh`. The shared workflows call only these, so they need no
  per-stack branches.
- The command-line contract (help, version, JSON, exit codes 0/1/2) is the same in all stacks; `smoke.sh` checks it on
  any binary; exit 1 is tested by writing to `/dev/full`.
- The templates' CI generates each CLI into the workspace root, so `uses: ./.github/actions/cli-setup` runs the
  project's own action.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory rows marked, section 10 for the new items | Yes |
| II Nothing private | No addresses but `example.invalid`, no home paths; `OWNER/REPO` and `test-owner/test-repo` stand-ins | Yes |
| III Neutral process | Plain scripts and workflows; nothing tool-specific | Yes |
| IV Tested and linted | Generator changes tested; CLI scripts shellchecked here and in generated projects; `release-check.sh` tests `install.sh` and `package.sh`; `smoke.sh` runs in CI | Yes |
| V Generated projects work | The `generate` jobs run the common checks with each CLI; the `cli` jobs run its build and checks | Yes |
| VI Pinned | Actions by SHA; Maven, Go, Cargo locked; cargo-deny, rustup-init and Maven checked by SHA-256 | Yes |
| VII Spec and green PR | This spec; branch `004-cli-stacks` | Yes |

## Design

| Piece | Where |
| --- | --- |
| Shared release pieces, workflows, docs, testing rows | `cli/_shared/` |
| Go CLI | `cli/go/` |
| Rust CLI | `cli/rust/` |
| Java CLI | `cli/java-graalvm/` |
| Generator: `_shared/`, `.github/actions/` | `scripts/new_project.py`, `scripts/check_generated.py`, `scripts/tests/test_new_project.py` |
| Templates CI | `.github/workflows/ci.yml` (lint, pins, `cli` job), `.github/dependabot.yml` |

## Checks

- [x] `python3 -m unittest discover -s scripts/tests -t scripts/tests`
- [x] shellcheck, actionlint, ruff, action pins, inventory totals, specs
- [x] Each stack generated and its `cli/scripts/check.sh` and `release-check.sh` passing locally
- [x] Go and Java nightly scripts run once locally
- [x] CI green

## Risks

| Risk | Response |
| --- | --- |
| A private repository has no arm64 runners or no attestations | `cli/docs/releasing.md` says which rows or jobs to remove |
| google-java-format 1.36+ fails inside Spotless 3.12 | Pinned to 1.35.0 with a comment; Dependabot proposes updates |
| `gh attestation verify` flags change | `install.sh` refuses on any failure; `release-check.sh` pins the arguments it passes |
