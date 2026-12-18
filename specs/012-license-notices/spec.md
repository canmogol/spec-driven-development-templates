# Spec 012 — License notices from the build

Status: In progress · Phase: P4 · Created: 2026-12-17

## Summary

Most open-source licenses ask that their text, copyright lines and NOTICE files go with every copy of the software.
A generated project ships a CLI's release archives, a frontend's bundle and a backend's build, each built from
third-party libraries, and today nothing lists them. This spec gives every part a `THIRD-PARTY-NOTICES.md` and a
`third-party-licenses/` folder written from the part's own build, a license allowlist, and a CI check that fails when
the files differ from the build or a license isn't allowed, so a new or changed dependency can't merge without its
notice. The CLI's release archives and the frontend's bundle carry them. It follows the source project's spec for the
same thing (its D-230), once that has merged.

## Roadmap items

- License notices for every part, written from its build and checked in CI

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | Someone who downloads a generated project's CLI, or opens its web app, can find every library in it with its license and copyright | The source project, D-230, 2026-12-16 |
| — | A dependency bump or a new dependency can't merge without its notice, and an unknown license stops for a person | The source project, D-230 |

## Design

| Part | Choice |
| --- | --- |
| Script | `common/scripts/third_party_notices.py update [PART...]` and `check [PART...]`, Python standard library only, one reader per ecosystem; the stack's `check.sh` calls `check` |
| Part settings | `PART/third-party-notices.json` from the stack: the ecosystem, the targets read, built-in rows for what the toolchain compiles in (Go's and Rust's standard libraries, musl, Native Image, Vite's and Rolldown's helpers, Spring Boot's loader) and the part's license exceptions |
| What counts | Only what ships: runtime dependencies, never test or build-only ones |
| Maven (Java backend, Java CLI) | `mvn dependency:list -DincludeScope=runtime` after compile (the plugin pinned in the stack's POM); licenses from POMs (following `<parent>`), copyright and NOTICE files from each jar's `META-INF` |
| Go (backend, CLI) | `go list -deps -json` of the main package, for the modules actually linked; `go mod download -json` for each module's folder and its `LICENSE*`, `NOTICE*` and `COPYING*` files; the license read from a known-text match of the file |
| Rust (backend, CLI) | `cargo metadata --format-version 1` with the dependency graph of the binary, normal dependencies only; the `license` field (SPDX), files from each crate's folder |
| npm (TypeScript backend, frontend) | `package-lock.json` packages not marked `dev`; the `license` field and files from `node_modules/<name>/` |
| Allowlist | `config/license-allowlist.json` in the generated project: SPDX ids allowed (default Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, 0BSD, Unicode-3.0, Zlib) and a map from POM license names to ids; per-package exceptions, each with the license as reviewed and a reason, in the part's `third-party-notices.json`; license texts in `config/license-texts/` |
| Files | `PART/THIRD-PARTY-NOTICES.md`: one row per package and version (license, copyright lines, at most three), then each NOTICE file whole; other license files copied to `PART/third-party-licenses/<package>@<version>/` and the texts of the licenses used to `PART/third-party-licenses/ID.txt`, each linked. Both files are written whole by the script |
| Shipping | The CLI release workflow puts both in every archive and `install.sh` installs them, with the README and LICENSE, in `share/doc/NAME` beside the binary's folder (`--doc-dir`); the frontend build copies them into the bundle at `/third-party-notices.md`; a backend keeps them in its folder |
| Templates | Each stack carries its notices as its build writes them, so a generated project passes `check` on day one; CI's `generate` and `cli` jobs run each stack's `check.sh`, so a stack whose notices are behind its manifest fails here first |
| CI | Each part's PR job runs `check` through `check.sh`; the script's tests run in the `common` job |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | For each stack, `update` lists every runtime dependency of the part as built, with version, license and copyright, and no test or build-only dependency; a generated project of every stack passes `check` on day one. |
| AC-02 | Each package's NOTICE file is in the part's `THIRD-PARTY-NOTICES.md` whole; its other license files and the text of each license used are in `third-party-licenses/`, each linked. |
| AC-03 | `check` fails, naming what differs and the `update` command, when the files differ from the build; it fails on a license outside the allowlist, a name with no mapping and a package with no license. Tests show each for every ecosystem against small real projects, and that adding a dependency changes the output. |
| AC-04 | A CLI release archive carries both, and `install.sh` installs them; the frontend's built bundle serves `/third-party-notices.md`; checked by the release and frontend checks. |
| AC-05 | Each stack README and the generated `CONTRIBUTING.md` say how to regenerate and what to do with an unknown license; the testing index, tech stack, inventory and roadmap rows are updated; CI is green. |

## Out of scope

- Licenses of tools that build or test a project (Maven, Go, cargo, npm, Playwright): they don't ship.
- Classifying works vendored inside a package: their files are carried, not checked.
- Legal advice on which licenses to allow: the default list is a starting point the developer reviews.

## Dependencies and assumptions

- Spec 011 merged.
- The source project's license-notices pull request merged, so its final design and the problems its review found
  carry over.
- Each ecosystem's own command lists the shipped dependencies; no new tool download.

## Open questions

Each has a default meanwhile, in `plan.md` (Open questions), until the lead records the answer.

- Whether the frontend serves the notices at `/third-party-notices.md` or only puts them in the bundle's folder.
- Whether a backend that later gets a container image ships them in the image: no image template exists yet.
