# Plan 012 — License notices from the build

Spec: `spec.md` · Status: Done · Created: 2026-12-18

## Approach

- One script, `common/scripts/third_party_notices.py`, with a reader per ecosystem: each runs the part's own tool
  (Maven's dependency plugin, `go list`, `cargo metadata`) or reads its lockfile (npm), so no tool is downloaded and
  the list is what the build uses. The source project's design carries over: the dependency plugin's list parsed
  strictly (a line it can't read under "resolved" fails), POM licenses through parents, copyright lines from the
  package's own files, NOTICE files whole in a fence longer than any in their text, other license files copied,
  `check` naming each file that differs and the `update` command.
- The script writes both files whole: the notices file has no hand-written part here, so `check` is a plain comparison
  of the file and of every file under `third-party-licenses/`, the license texts included (copied from
  `config/license-texts/`).
- Lessons from the source project's review: copied file names that collide, case included, fail (macOS keeps one);
  tests drive `main` for `check` and `update`; `install.sh` installs the docs after the binary and only warns when the
  doc folder can't be written; the release job checks the notices before it builds; no CI path filter skips a change
  to the notices (no PR workflow here has one).
- Only what ships: Maven's runtime scope; for Go, the modules `go list -deps` links for each target with no cgo; for
  cargo, normal dependencies reached from the workspace on each target, proc-macros not followed; for npm, packages
  the lockfile doesn't mark `dev` (`npm ci --omit=dev` keeps `devOptional` ones). Targets are fixed in each part's
  settings, so a Linux and a macOS machine write the same file; the CLI's release targets must be among them.
- Licenses: an SPDX expression per package (cargo and npm say one; Go's comes from a known-text match of its LICENSE
  file; Maven's from the POM names, mapped). A package needs one allowed choice of an `OR` and every part of an `AND`;
  its texts are the ones of that choice. A license the allowlist doesn't have needs an exception in the part's
  settings that names the license as reviewed, so a later change of the package's license stops again; an exception
  for a package the part no longer has fails, so none goes stale.
- Built-in rows for what the toolchain puts into the shipped file though no lockfile lists it: Go's and Rust's
  standard libraries, musl in the Rust CLI's static binary, Native Image's runtime (GFTC) in the Java CLI, Spring
  Boot's loader in the backend jar, and the module preload polyfill and runtime helpers Vite and Rolldown write into
  the bundle (both seen in a built bundle).
- Each stack carries its notices as written from a generated project, copied back; CI's `generate` and `cli` jobs
  run the stacks' `check.sh`, which runs `check`, so a manifest bump without its notices fails CI here first. The
  steps are in `CONTRIBUTING.md` (Keeping the stacks current).
- After the first review (13 findings at 3f780bd0), the checks fail closed: a Maven list with no header, a stray line
  or no artifacts while the POM has runtime dependencies; a jar in the Spring Boot jar that the list misses (the
  backend sets `includeTools=false`, so the tools jar for image layers isn't shipped); a bundled frontend package with
  no row (the Vite plugin reads the bundle's modules); a changed license file under an exception that gave the
  license (its SHA-256). After the second, a name a license template leaves open matches only the template's own
  wording or a holder from the same file's copyright lines, and a link or a `license-file` outside the package counts
  as no license file. Copies keep their bytes
  (`.gitattributes` `-text`), never through a link; the tools run without the caller's `GOFLAGS`, `go.work`,
  `CARGO_*` build settings or `MAVEN_ARGS`. `install.sh --doc-dir DIR` writes `DIR/NAME`, staged and renamed, and
  never touches a folder it didn't write.
- Email addresses: names taken from metadata (Cargo `authors`, npm `author`) lose theirs; copyright lines and license
  files are copied unchanged, as the licenses ask, and some name their authors' public addresses.

## Open questions

The lead records the answers in `product/decisions.md` once the user confirms; until then the default holds.

| Question | Default meanwhile |
| --- | --- |
| Does the frontend serve the notices at `/third-party-notices.md`, or only put them in the bundle's folder? (spec) | Served at `/third-party-notices.md`, with `third-party-licenses/` beside it, as the source project ships its notices next to what it ships; `check-dist` and a browser check prove it |
| Does a backend that later gets a container image ship the notices in it? (spec) | Yes, when an image template exists: it copies `THIRD-PARTY-NOTICES.md` and `third-party-licenses/` into the image, as every shipped copy carries them in the source project; today a backend keeps them in its folder |
| A POM that lists several licenses: must every one be allowed, or one? | Every one, as the source project settled (D-230), though Maven's POM reference reads several licenses as a choice; the Java backend's two dual-licensed jars then need exceptions |
| Where are EPL-2.0, LGPL-2.1-only and GPL-2.0-only WITH Classpath-exception-2.0 allowed (logback, jakarta.annotation-api, Spring Boot's defaults)? | As exceptions for those three jars in `backend/java/third-party-notices.json`, each with its reason; the default allowlist stays the spec's permissive list |
| Is GFTC allowed for Native Image's runtime in the Java CLI? | Yes, for that built-in row only, as the source project allows it (its D-020): free redistribution, not for a fee |
| Are Rust proc-macro crates (serde_derive, clap_derive) listed? | No: they run in the compiler and aren't linked, like build dependencies; the code they generate is the project's |
| Notices for which targets? | The Linux targets the parts are built and released for (D-012): linux amd64 and arm64 for Go, the musl and gnu triples for Rust; a macOS build may link other platform crates, and adds its targets when it ships |
| Copied copyright lines and license files that hold email addresses | Kept unchanged: the licenses ask for the notices as written; only names from metadata lose their addresses |

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory section 18, one row per item: the script, the allowlist, the notices per part, the shipping in the CLI archive, `install.sh` and the bundle, the checks | Yes |
| II Nothing private | No addresses, machine names, home paths or attribution of this repository's authors; the source project stays unnamed under the template folders (`check_source_name.py`) | Exception (third-party copyright lines and license files are copied unchanged, as their licenses require, and some name their authors' public email addresses) |
| III Neutral process | A stdlib Python script run by each part's `check.sh` and CI; no plugin or agent tool | Yes |
| IV Tested and linted | `common/scripts/tests/test_third_party_notices.py`: expressions, known texts, allowlist and exceptions, `main` for `check` and `update`, and readers against small real Go, cargo and npm projects (skipped where the tool is missing) and a stand-in Maven; the frontend's notices code has Vitest tests; `release-check.sh` covers the archive and `install.sh`; ruff, shellcheck and actionlint clean | Yes |
| V Generated projects work | Every stack ships its notices; `check_generated.py` and each part's `check.sh` (with `check`) pass in the `generate` and `cli` jobs | Yes |
| VI Pinned | No new action or tool; the Java CLI's POM pins `maven-dependency-plugin` 3.11.0 (Spring Boot's parent pins the backend's); the license texts are SPDX's, committed | Yes |
| VII Spec and green PR | This spec; branch `012-license-notices`; every task names an AC; the PR's `## Review` record is filled in by the reviewer | Yes |

## Design

| Piece | Where |
| --- | --- |
| Script and tests | `common/scripts/third_party_notices.py`, `common/scripts/tests/test_third_party_notices.py` |
| Allowlist and license texts | `common/config/license-allowlist.json`, `common/config/license-texts/` |
| Part settings | `backend/*/third-party-notices.json`, `cli/*/third-party-notices.json`, `frontend/react-vite/third-party-notices.json` |
| Notices per stack | `TYPE/STACK/THIRD-PARTY-NOTICES.md`, `TYPE/STACK/third-party-licenses/` |
| Checks | Each `backend/*/check.sh`, `frontend/react-vite/check.sh`, `cli/_shared/check.sh`; `cli/_shared/.github/workflows/cli-release.yml` |
| CLI shipping | `cli/_shared/scripts/package.sh`, `install.sh` (`--doc-dir`), `release-check.sh` |
| Frontend shipping | `frontend/react-vite/scripts/notices.ts` (Vite plugin), `scripts/check-dist.ts`, `e2e/page.spec.ts` |
| Other checks | `common/scripts/check_placeholders.py` and `scripts/check_generated.py` skip the copied third-party texts |
| Docs | Stack READMEs (Third-party notices), `common/CONTRIBUTING.md`, testing and tech-stack fragments, this repository's `CONTRIBUTING.md`, `docs/inventory.md`, `product/roadmap.md` |

### Each ecosystem

| Ecosystem | Packages | License | Files |
| --- | --- | --- | --- |
| maven | `dependency:list -DincludeScope=runtime` | POM names through `<parent>`, mapped by `names` (by URL when one name means several licenses) | The jar's `META-INF` license, notice and copying files |
| go | `go list -deps -json` of `main`, per GOOS/GOARCH, `CGO_ENABLED=0`; the main module and the standard library out | Known text of `LICENSE*`/`COPYING*`: MIT, ISC, 0BSD, BSD-2-Clause, BSD-3-Clause whole, Apache-2.0's sections 1 to 9 from its SPDX text | Top-level `LICENSE*`, `NOTICE*`, `COPYING*`, `COPYRIGHT*` |
| cargo | `cargo metadata --filter-platform` per target; normal dependencies from the workspace | `license` (SPDX; old `A/B` read as `A OR B`) | The same, plus `license-file` |
| npm | `package-lock.json` packages not `dev` or links; installed under `node_modules/` | `license` of the package's package.json | The same |

## Checks

- [x] `python3 -m unittest discover -s common/scripts/tests -t common/scripts/tests` and `scripts/tests`
- [x] A generated project per stack: `check_generated.py`, and `third_party_notices.py check` after the part's install
- [x] Each stack's `check.sh` where its toolchain is here (Java backend and CLI, Go, TypeScript, Rust, frontend)
- [x] `release-check.sh` on a built CLI; the frontend's `npm run check` and browser checks
- [x] ruff, shellcheck, actionlint, action pins, source name, ci gate, inventory totals, specs
- [ ] CI green

## Risks

| Risk | Response |
| --- | --- |
| A Dependabot bump in the templates or a project fails the check | Intended: the bump can't merge without its notice; `CONTRIBUTING.md` says how to refresh them |
| A Go module's LICENSE is a text the matcher doesn't know | It fails, naming the module; a person reads it and adds an exception with `license` and `why` |
| An npm package that is optional and platform-specific isn't installed on this machine | `check` fails naming it; none of the stacks has one today |
| A package name that a `.gitignore` or the generator skips (`dist`, `target`) as a folder under `third-party-licenses/` | Each copy's folder ends in `@VERSION`, so only a scoped or nested name could match; CI's `check` would fail on the missing file |
| Tool output that changes between releases (Maven's list format) | The parser fails on a line it can't read instead of skipping it |
| A restriction written into a copyright holder's own name, with no sentence break ("Copyright 2020 Ada the software may not be sold"), reads as a name and the text still matches | Stands: the line is copied verbatim into the notices, so it shows in the diff `update` writes, where the person refreshing them reads it; a length cap or word list would only move the edge |
| The notices grow with the dependencies (the Java backend's is about 40 jars) | Text, compressed in the archive and the bundle; carried because the licenses ask for it |
