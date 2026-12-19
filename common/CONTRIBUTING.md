# Contributing to {{PROJECT_NAME}}

Thanks for helping. {{PROJECT_NAME}} is planned with spec-driven development: the docs in this repository are the
source of truth. `AGENTS.md` has the full flow; this file is the short version plus how to build and check.

## Before you start

1. Read `product/constitution.md`. Every change must follow it.
2. Check `product/decisions.md`. Don't contradict an accepted decision (`D-NNN`); open an issue to propose a change.
3. Find or open an issue for the work, so it can be matched to an item in `product/roadmap.md`.
4. Turn the guards on: `git config core.hooksPath .githooks`.

## How a change is made

1. Every feature has a spec folder `specs/NNN-<slug>/` with `spec.md`, `plan.md` and `tasks.md`, copied from
   `specs/000-template/`. No production code without one.
2. Work on a branch named after the spec (`NNN-<slug>`) and open a pull request to `{{DEFAULT_BRANCH}}`.
3. Tick tasks in `tasks.md` as they are done; each task names the acceptance criteria (`AC-NN`) it proves.
4. Small fixes (typos, docs, a bug with a regression test) don't need a spec.
5. A pull request that changes more than docs is reviewed before it merges by someone who didn't write it
   (`docs/review.md`); the review and its findings go in the description's `## Review` section, in the plain format
   that file shows (every status `fixed in <sha>` or `stands: <reason>`).

## Build and test

The common checks need Python 3.12+ and git. Each part has one script that runs everything its CI job runs; its
`README.md` lists the single commands and the toolchain it needs.

| Part | Checks, as CI runs them |
| --- | --- |
{{PARTS_CHECKS}}

The common checks:

```sh
python3 -m unittest discover -s scripts/tests -t scripts/tests   # the scripts' own tests
python3 -I scripts/check_specs.py                                # every AC traced, every article answered
python3 -I scripts/check_action_pins.py                          # every action pinned
python3 -I scripts/check_lockfiles.py                            # every manifest locked
python3 -I scripts/check_required_checks.py                      # branch protection names real jobs
python3 -I scripts/check_placeholders.py                         # <Placeholders> left in the docs
python3 -I scripts/check_no_retries.py                           # no test runner set to retry
python3 -I scripts/check_toolchains.py                           # toolchain pins against the newest releases (network)
python3 -I scripts/third_party_notices.py check                  # each part's license notices against its build
```

Linters, as CI runs them (install shellcheck, actionlint and ruff first):

```sh
shellcheck -S warning $(git ls-files '*.sh' '.githooks/*')
SHELLCHECK_OPTS="-S warning" actionlint
ruff check scripts
```

## What CI checks

| Check | Fails on |
| --- | --- |
| shellcheck, actionlint, ruff | Their findings |
| Script tests | A check or guard that no longer does what its tests say |
| Action pins | A `uses:` not pinned to a full commit SHA with `# vX.Y.Z` |
| Lockfiles | A manifest without its lockfile, a floating version |
| Specs | An untraced AC, an unanswered constitution article, a Done spec with open tasks |
| Required checks | A name in `.github/required-checks` that no pull-request job has |
| Placeholders | A `<Placeholder>` left in the docs once Phase 0 is ticked (a warning before) |
| No retries | A test runner set to retry failing tests (Playwright, Vitest, Jest, Surefire, Failsafe, Gradle, nextest) |
| Attribution | An attribution line in the PR's commits, title or body |
| Review | A code PR whose description has no `Reviewed at <sha>, depth <deep or normal>` line at the head's code, a Review section that isn't plain, or a status other than `fixed in <sha>` or `stands: <reason>` |
| Toolchains (nightly, `toolchains` workflow) | A pinned toolchain older than its newest stable release; the output says what to bump |
| License notices (each part's job, through its `check.sh`; the CLI release) | A part's `THIRD-PARTY-NOTICES.md` or `third-party-licenses/` that differs from its build; a license not allowed |

`docs/testing/README.md` lists every test and check, the parts' included. A finding that is right in general but wrong
in one place is suppressed in that place with a comment that says why.

### Pinned actions

Every `uses:` that isn't a local `./` action names a full commit SHA with its release as a comment:
`uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`. A tag can be moved to other code; a
commit can't. Dependabot moves the SHA and the comment together. To add or update one by hand:

1. Find the tag's object: `gh api repos/OWNER/REPO/git/ref/tags/vX.Y.Z --jq .object`.
2. If `type` is `tag` (an annotated tag), read its commit: `gh api repos/OWNER/REPO/git/tags/SHA --jq .object.sha`.
3. Put the 40-hex commit SHA after `@` and `# vX.Y.Z` after it, everywhere the action is used.
4. Run `python3 -I scripts/check_action_pins.py`.

## Third-party notices

Each part ships the licenses of what it is built from: `PART/THIRD-PARTY-NOTICES.md` and `PART/third-party-licenses/`,
written by `scripts/third_party_notices.py` from the part's own build tool, runtime dependencies only. The CLI's
release archives carry them and `install.sh` installs them; the frontend serves them at `/third-party-notices.md`; a
backend keeps them in its folder.

1. A change that adds, removes or bumps a dependency (a Dependabot pull request too) also runs
   `python3 -I scripts/third_party_notices.py update PART` after the part's install, and commits both. The part's
   check fails until it does.
2. A license the check refuses stops for a person: read the package's license and decide whether it may ship.
   - Allowed for that package only: an exception in `PART/third-party-notices.json` with `license` (the license as
     the check names it; a later change of it fails again), `allow` and `why`.
   - Allowed for every package: its SPDX id in `config/license-allowlist.json`, and its text in
     `config/license-texts/ID.txt` from <https://spdx.org/licenses/>.
   - A POM license name with no mapping: map it in `config/license-allowlist.json` (`names`).
   - Otherwise drop or replace the dependency.
3. The default allowlist is the permissive licenses; it is a starting point, not legal advice.

## Commits and pull requests

- Short imperative subjects: `Add the lockfile check`.
- One focused change per pull request; fill in the template's sections.
- No attribution lines (`Co-Authored-By:` trailers for tools, "Generated with" lines). A person who co-wrote a commit
  can be listed in `.guard/co-authors`.

## Security issues

Don't report them in public. See `SECURITY.md`.
