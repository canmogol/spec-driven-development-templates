# Plan 003 — Frontend stack template

Spec: `spec.md` · Status: Draft · Created: 2026-12-14

## Approach

- `frontend/react-vite/` is a working app; `new-project.sh` copies it to `frontend/`. Its `README.md` becomes the
  project's `frontend/README.md`.
- Root files a stack needs are kept in the stack folder and placed by the generator: `.github/workflows/*.yml` go to
  the project's `.github/workflows/`, `.github/dependabot.yml` entries are appended to the project's, and
  `testing.md` rows go into the tables of `docs/testing/README.md` under the same headings. The other stacks can use
  the same rule.
- Versions are exact; ESLint 10 with jsx-a11y 6.10.2 needs an `overrides` entry because the plugin's peer range stops
  at ESLint 9 (ESLint 9 is out of support); TypeScript stays on 6.0 because typescript-eslint supports `<6.1`.
- The CSP is built from the API origin in `scripts/csp.ts`; Vite adds it as a meta tag at build time only, since the
  dev server injects inline scripts. `vite preview` sends it as a header with `frame-ancestors`.
- `scripts/check-dist.ts` runs on the frontend's Node with no dependencies (Node strips the types), tested by Vitest.
- Playwright runs Chromium's headless shell only. WebKit and Firefox are left out of CI (time and downloads, one page
  without engine-specific code) and listed as a manual check.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | New rows in `docs/inventory.md` section 9; the type rows point to this spec | Yes |
| II Nothing private | Test URLs use `example.invalid`; no names, paths or tokens; no attribution | Yes |
| III Neutral process | The frontend runs on npm scripts and a workflow; no plugin or agent tool | Yes |
| IV Tested and linted | Generator changes have script tests; `check-dist.ts` is TypeScript in the frontend's toolchain, tested by Vitest and linted by ESLint rather than POSIX sh or Python | Exception (frontend build tooling stays in the frontend's own toolchain, which every check of it already needs) |
| V Generated projects work | CI generates a frontend project and runs its checks and browser checks | Yes |
| VI Pinned | Actions pinned by SHA; npm exact versions and a lockfile; Node in `.nvmrc`; browsers fixed by the Playwright package | Yes |
| VII Spec and green PR | This spec; branch `003-frontend-stack`; the lead merges | Yes |

## Design

| Piece | Where |
| --- | --- |
| Page, API client, URL setting | `frontend/react-vite/src/` |
| CSP and dist checks | `frontend/react-vite/scripts/csp.ts`, `check-dist.ts`, `vite.config.ts` |
| Browser checks | `frontend/react-vite/e2e/`, `playwright.config.ts` |
| Project CI and Dependabot | `frontend/react-vite/.github/workflows/frontend.yml`, `.github/dependabot.yml` |
| Testing rows | `frontend/react-vite/testing.md` |
| Generator | `scripts/new_project.py`, `scripts/check_generated.py`, `scripts/tests/test_new_project.py` |
| Template CI | `.github/workflows/ci.yml` (`frontend` matrix entry), `.github/dependabot.yml` |

## Checks

- [x] `npm run check` and `npm run e2e` in a generated project
- [x] `python3 -m unittest discover -s scripts/tests -t scripts/tests`, ruff, actionlint, action pins
- [ ] CI green

## Risks

| Risk | Response |
| --- | --- |
| jsx-a11y breaks on a later ESLint 10 release | The lint step fails loudly; drop the override when the plugin widens its range |
| A new npm advisory blocks unrelated PRs | Intended: fix by updating the dependency; a suppression needs a reason and an end date |
| The three phase-2 specs edit the generator and CI at once | Each adds its own blocks; merge `master` in and keep both sides |
