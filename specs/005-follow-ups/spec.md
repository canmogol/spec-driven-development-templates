# Spec 005 — Follow-up fixes

Status: In progress · Phase: P2 · Created: 2026-12-14

## Summary

Fixes from the first review of the stack templates, approved by the user on 2026-12-14: no generated check needs a
repository secret (the Java CLI scans with osv-scanner, like the Java backend), the frontend's CI job is a required
check, a nightly check flags pinned toolchains that fall behind the newest stable release, the templates' CI proves
each stack's CodeQL job on its generated project, and the hand-kept versions are documented.

## Roadmap items

- CI generates one project per stack and runs its build, tests and CodeQL job
- Follow-up fixes: no secrets in generated checks, the frontend's required check, a nightly toolchain check, hand-kept versions documented

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A new project's checks all run on day one, with no secret to set up, and say when a toolchain is behind | User, 2026-12-14 |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | `cli/java-graalvm` has no OWASP dependency-check and no `NVD_API_KEY`: `scripts/nightly.sh` runs osv-scanner (a pinned release, checked by SHA-256, amd64 and arm64) on `./mvnw cyclonedx:makeBom`'s list, test scope included, and fails on any finding; `cli-nightly.yml` passes no secret; the stack's `testing.md`, README, `cli/README.md` and the inventory say so. Its `check.sh` and `nightly.sh` retry the wrapper's Maven download three times. |
| AC-02 | `frontend/react-vite/.github/required-checks` names `frontend`; a generated frontend project's required checks are `common` and `frontend` and `check_required_checks.py` passes on it (`test_the_frontend_job_is_a_required_check`). `check_required_checks.py` counts only a `paths:` or `paths-ignore:` under `on.pull_request` as a filter, so a step's `paths:` (the CodeQL config) or a `push:` filter isn't one (`test_a_paths_key_outside_the_triggers_is_no_filter`, `test_only_a_pull_request_paths_filter_counts`). |
| AC-03 | `common/scripts/check_toolchains.py` finds `rust-toolchain.toml`, `.nvmrc`, `go.mod` and `.mvn/wrapper/maven-wrapper.properties` (only files that exist, skipping built folders), compares each pinned version with the newest stable release from the official https feed (Rust stable channel manifest, Node index LTS, go.dev/dl JSON, Maven Central metadata), prints what to bump and exits 1 when one is behind; a pin that is no version is skipped; an unreadable or unexpected feed is "unknown" and exits 0. Tests use file:// stand-in feeds. `common/.github/workflows/toolchains.yml` runs it nightly and on demand, never on pull requests; this repository's `toolchains` workflow runs it on every stack. |
| AC-04 | The templates' CI has one `codeql` job with a row per stack that generates the project, reads the stack's CodeQL job with `scripts/codeql_job.py` (tested; refuses unknown steps), runs its setup, init, build and analyze with `upload: never` and no `security-events` permission, and fails on any finding, printing each. A test checks that the matrix covers every stack and that the job uses the stacks' CodeQL action pin. Its times are recorded in `plan.md`. |
| AC-05 | `README.md` and `CONTRIBUTING.md` say which manifests and pins are updated by hand (the CLI manifests, which hold placeholders; the toolchain pins) and that the nightly `toolchains` workflow is the signal; the templates' Dependabot points at the CLI's real folders. |
| AC-06 | The generator's default branch is `master` (`test_no_parts_and_default_values`, `test_git_turns_the_guards_on`). |
| AC-07 | D-013, D-014 and D-015 record the choices; inventory section 12 lists the new items; the roadmap items are ticked; the testing index has the toolchain row. |
| AC-08 | `frontend/react-vite/scripts/check-dist.ts` ends a script at `</script` followed by anything up to `>`, as browsers do, so CodeQL `js/bad-tag-filter` has nothing to report; two regression tests (`</script\t\n bar>`, `</SCRIPT foo>`) are refused as inline scripts. The `codeql (frontend/react-vite)` row passes with no finding (it found this one before the fix). |

## Out of scope

- Updating Dependabot for `common/` and the stacks' own workflows (kept in step by hand, as before).
- The other items of the To Do app's template feedback (a later spec).

## Dependencies and assumptions

- Specs 002, 003 and 004 merged.
- osv-scanner v2.7.1, the same release `backend/java` uses.

## Open questions

- The Maven check compares with the newest unqualified release of any line, so Maven 4.0.0 will flag 3.10.x the night
  it ships. Keep that, or compare within the pinned major line?
