# Spec 009 — CodeQL database upload

Status: In progress · Phase: P1 · Created: 2026-12-14

## Summary

Master's push runs of `ci` failed three times in a row (runs 49307241333, 49322153884, 49340621033), only on
`codeql (backend/rust)`, while pull requests stayed green. The log's `Maximum retry attempts exhausted (4), aborting
database upload` was an error line but not what failed the job: it was followed by a warning, and the job failed in
its own `No findings` step, on two `rust/log-injection` findings in `backend/rust/tests/http.rs` (assert messages
that print the reply read from the socket). Pull requests never saw them: CodeQL's diff-informed analysis reports
only findings in a PR's changed lines, and the generated project is never in the diff. The database upload is
attempted on default-branch pushes only, and is refused because the job has no `security-events` permission.

This spec fixes the finding in the Rust backend template (every generated Rust backend would have had the alert),
makes the templates' `codeql` job run full analysis on pull requests too, turns off its database upload, and caches
the Maven release the wrapper downloads, with a longer retry, after Maven Central refused a runner on PR 10.

## Roadmap items

- CodeQL findings caught on pull requests, not first on master; the Maven wrapper's download cached

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A maintainer sees a CodeQL finding in the sample code on the pull request that brings it, not on master afterwards | The lead, 2026-12-14 |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | `backend/rust/tests/http.rs` prints nothing read from the network in its assert messages; the `codeql (backend/rust)` job finds nothing. |
| AC-02 | The templates' `codeql` job sets `CODEQL_ACTION_DIFF_INFORMED_QUERIES: "false"`, so a pull request gets the same findings as a push; its analyze step sets `upload-database: false` next to `upload: never`. |
| AC-03 | A `workflow_dispatch` run of `ci` on this branch (no pull request, so no diff-informed analysis, as on master's pushes) passes every `codeql` job. The database upload itself is tried on the default branch only; `upload-database: false` is proven on the first push to master after the merge. |
| AC-04 | Java's `backend-setup` and the Java CLI's `cli-setup` actions, and the templates' `generate (backend-java)` job, cache `~/.m2/wrapper/dists` keyed on `maven-wrapper-properties`; `backend/check.sh`, `cli/scripts/check.sh` and `cli/scripts/nightly.sh` try the wrapper four times, 15, 30 and 60 seconds apart. |
| AC-05 | D-033 records the cause and the choices; the inventory and roadmap have their rows. |

## Out of scope

- Generated projects' CodeQL workflows: they have `security-events: write`, upload SARIF and the database, and gate
  nothing on findings; diff-informed analysis there is CodeQL's default and stays.
- The "Cannot find Git repository root" warning: the templates' job analyzes a generated project with no `.git`;
  it only affects file metadata, which nothing reads since nothing is uploaded.

## Dependencies and assumptions

- Spec 008 merged.
- The pinned CodeQL Action (v4.39.6) reads the `CODEQL_ACTION_DIFF_INFORMED_QUERIES` override from the environment
  (`src/feature-flags.ts`).

## Open questions

- None left open.
