# Spec 006 — Lessons from the To Do app

Status: Done · Phase: P3 · Created: 2026-12-14

## Summary

The To Do app (`backend/go`, `frontend/react-vite`, `cli/go` in one repository) was the first project made from these
templates. Its template feedback lists 23 items; spec 005 fixed items 1 and 2. This spec triages items 3 to 23 and
fixes the ones marked "now": applying the templates to an existing repository, specs that can be reviewed as drafts,
parts that work together out of the box, the repository path and the CLI's name as options, docs that the parts
fill in, one layout for every stack, a backend that listens on this machine only, and a Phase 0 that a tool can
close. It also takes the user's answer to spec 005's open question: Maven is compared within its major line.

## Roadmap items

- The setup lessons (the To Do app's template feedback, items 1 to 23) folded back into the templates

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A developer who made a repository on GitHub applies the templates to it and gets parts that work together, docs the parts filled in, and checks that say what is still left | The To Do app's template feedback, 2026-12-14 |

## Triage

The feedback's items 3 to 23 as they stood on 2026-12-14. Severity is the feedback's.

| # | Sev | Item | Verdict | How, or why |
| --- | --- | --- | --- | --- |
| 3 | High | No way to apply the templates to an existing repository | Now | `--into EXISTING` with merge rules and refusal on clashes (AC-01, D-016) |
| 4 | High | `check_specs.py` fails a spec-round draft; accepts `Pending` as Pass | Now | Draft needs only `spec.md`; strict Pass past Draft (AC-03, D-020) |
| 5 | Med | Backend and frontend don't work together (no CORS, no proxy) | Now | Same origin with Vite's dev and preview proxy, not CORS in four backends; a browser check and a `fullstack` CI job (AC-04, D-018) |
| 6 | Med | No owner/repo option; `OWNER/REPO` in URLs; module paths differ | Now | `--repo`, `{{REPO}}`, `github.com/OWNER/NAME/TYPE` in both Go stacks (AC-02, D-017) |
| 7 | Med | Binary named after the slug; no allowed place for an API client | Now | `--cli-name` (default: slug without dashes); an `apiclient` package in each CLI stack's architecture rule (AC-02, AC-06, D-017) |
| 8 | Med | Tech stack lists only slugs; Limits stay a placeholder | Now | Display names from the stack README; `tech-stack.md` fragments with tools and limits. Rejected part: version numbers in the doc (they drift from lockfiles); the rows name the file that pins each (AC-07, D-021) |
| 9 | Med | Generic placeholder rows above real ones; threat model all placeholders; nothing checks `<...>` | Now | Placeholder rows dropped from a table a part fills; `threat-model.md` fragments; `check_generated.py` and the project's `check_placeholders.py` (AC-07, AC-08, D-021) |
| 10 | Med | Agent settings: where they go; Phase 0 item no tool can check | Now | Docs say a developer copies them into the agent's own settings, not committed; Phase 0 split into checkable items; `protect_branch.py --verify` (AC-10, D-023) |
| 11 | Med | Three workflow layouts | Now | `TYPE.yml`, `TYPE-codeql.yml`, `TYPE-nightly.yml` everywhere (AC-09, D-021) |
| 12 | Med | govulncheck per PR in the Go CLI, nightly only in the Go backend | Now | Every PR in both, with `go mod tidy -diff`; nightly stays for new advisories (AC-09) |
| 13 | Med | 68.5 of 80 kB JavaScript budget used by the hello page | Now | 100 kB, about 30 kB above the template, stated in the README. Rejected: budgeting only the app's chunk (users download React too) (AC-04) |
| 14 | Low | Three check entry points in three places | Now | `TYPE/check.sh` for every part; the CI jobs call it (AC-09) |
| 15 | Low | `CONTRIBUTING.md` doesn't list the parts' checks | Now | `{{PARTS_CHECKS}}` table (AC-09) |
| 16 | Low | Testing row names differ; overlapping Binary and contract rows | Now | `Layer (part)`; shared CLI row renamed; one API-contract row in the backend (AC-09) |
| 17 | Low | Two github-actions Dependabot entries; group names differ | Now | Groups prefixed with the part; composite action folders in the root entry's `directories` (AC-09) |
| 18 | Low | Backend listens on every interface, no `HOST` | Now | `127.0.0.1` default, range-checked `HOST`, all four backends (AC-05, D-019) |
| 19 | Low | A Draft merged from another branch can't be "resumed" by switching | Now | `AGENTS.md`: create `NNN-<slug>` from the default branch (AC-03) |
| 20 | Low | Phase 0's gate has no check that proves it | Now | The gate points at `scripts/tests/test_guard.py` (AC-10) |
| 21 | Low | "Next:" output wrong for an existing clone; nothing mentions LICENSE | Now; `--license` rejected | `--into` prints its decisions, "add a LICENSE" when there is none. Rejected `--license MIT`: the license is the owner's call and GitHub offers one at creation (AC-01) |
| 22 | Low | CSP and proxy pairing undocumented | Now | README: proxy means `connect-src 'self'`; an API elsewhere needs `VITE_API_URL` and CORS (AC-04) |
| 23 | Low | The first spec needs a second PR just for the changelog | Now | Spec 001's own PR carries the first entry (AC-10) |

Nothing is deferred: each item is a template or generator change that every new project would otherwise repeat.

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | `new-project.sh --into EXISTING` applies the templates to the top folder of a git repository with a clean work tree: LICENSE and paths the templates don't write are kept, `README.md` is replaced, `.gitignore` keeps its lines and gains the template's missing patterns, and any other path both have (or a file where a folder goes) refuses the run with nothing written. The default branch and `{{REPO}}` come from the clone unless given. A dirty tree, a folder that isn't a repository's top, and a TARGET with `--into` are refused. The output prints each decision and asks for a LICENSE when there is none (`IntoTest`, the `fullstack` CI job). |
| AC-02 | `--repo OWNER/NAME` fills `{{REPO}}` (CLI install URLs and attestation commands; Go module paths `github.com/OWNER/NAME/backend` and `.../cli`); without it `OWNER/<slug>` and a "Next:" line. `--cli-name` fills `{{CLI_NAME}}`, the command and binary of every CLI stack (default: the slug without dashes); bad values are refused before anything is written (`OptionsTest`). |
| AC-03 | `check_specs.py` accepts a `Draft` folder with only `spec.md` and still checks its `Status:` line and ACs; past Draft it requires all three files and accepts only `Yes`, `—` or `Exception (<reason>)` as Pass (`Pending`, `TBD`, `?`, empty fail); a Draft may leave a Pass open but not `No` (`test_check_specs.py`). `common/AGENTS.md` says how a Draft on the default branch is resumed. |
| AC-04 | The frontend calls its own origin by default; `vite dev` and `vite preview` proxy `/health` and `/api` to `VITE_API_PROXY` (default `http://127.0.0.1:8080`); the CSP's `connect-src` is `'self'` then, the API's origin when `VITE_API_URL` names one. A browser check reaches a stand-in backend through the preview proxy; the templates' `fullstack` job runs the Go backend and the built frontend together and gets `/health` and `/api/hello` through the proxy. The JavaScript budget is 100 kB with the headroom in the README. |
| AC-05 | Every backend stack listens on `127.0.0.1:8080` unless `HOST` (an IP address) and `PORT` say otherwise; Go, TypeScript and Rust refuse a hostname or a bad address in a test; the Java stack's `server.address=${HOST:127.0.0.1}` is read by a test. |
| AC-06 | Each CLI stack has an `apiclient` package or module that its architecture rule allows to open connections, and nothing else may: the Go test walks every package under `internal/`, ArchUnit excludes `cli.apiclient`, clippy's rule says the module opts in. |
| AC-07 | A stack may ship `threat-model.md` and `tech-stack.md` (and `testing.md`), whose rows the generator merges; a table that gets rows loses its placeholder rows; `T-NN` IDs are numbered after the common ones. Every stack ships both fragments (the CLI's threat rows in `cli/_shared/`). The README layout and tech stack use each stack's display name (`FragmentRowsTest`, `test_a_project_with_three_parts_is_complete_and_filled`, `test_every_stack_readme_names_its_display_name`). |
| AC-08 | `check_generated.py` fails on a `<Placeholder>` in a part's Markdown files and on a placeholder row left in a table a part fills (`CheckGeneratedPlaceholdersTest`). The project's `scripts/check_placeholders.py` lists placeholders outside code, comments, `specs/` and `.github/`, as warnings while Phase 0 is open and errors once it is ticked; the common CI job runs it (`test_check_placeholders.py`). |
| AC-09 | Every stack has `TYPE.yml`, `TYPE-codeql.yml` and, where it has scheduled checks, `TYPE-nightly.yml`; every part has `TYPE/check.sh`, which its PR job calls and `CONTRIBUTING.md` lists; both Go stacks run `go mod tidy -diff` and govulncheck on every PR; testing rows are `Layer (part)`, with one API-contract row; Dependabot groups carry the part's name and composite action folders join the root github-actions entry. The templates' CI calls the same scripts and reads the new CodeQL workflows. |
| AC-10 | The generated roadmap's Phase 0 has checkable items (`core.hooksPath`; `protect_branch.py --verify`, which only reads and names what is missing; no placeholders) and a developer item for the agent hook; its gate points at the hook tests. The agent hook allows `--verify` (`test_guard.py`, `test_protect_branch.py`). `common/AGENTS.md` says the agent settings are copied by a developer and not committed, and that spec 001's PR carries the first changelog entry. |
| AC-11 | `check_toolchains.py` compares Maven within its pinned major line: 3.9.11 is behind 3.10.3 when 4.0.0 exists, 3.10.3 is current and the report names 4.0.0 as a new major line, 4.0.0 is current (`test_maven_is_compared_within_its_major_line`). |
| AC-12 | D-016 to D-023 record the choices; inventory section 13 lists the new items; the roadmap item is ticked; every stack's generated project still passes its own checks in CI. |

## Out of scope

- Items added to the feedback after 2026-12-14, and items 1 and 2 (spec 005).
- CORS in the backend templates (D-018 says when a project needs it).
- A `--license` option (D-016).

## Dependencies and assumptions

- Specs 001 to 005 merged.
- The To Do app's feedback file as it stood when this spec started.

## Open questions

- None left open; the proxy-over-CORS choice (D-018) was made here as the lead asked and can be revisited by a later
  decision if a project needs the API on another origin by default.
