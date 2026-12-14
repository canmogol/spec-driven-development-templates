# Spec 003 — Frontend stack template

Status: In progress · Phase: P2 · Created: 2026-12-14

## Summary

Fill `frontend/react-vite/`: a TypeScript + React + Vite app with one page that calls a backend URL set at build time
and shows the result or an error; strict type, lint and format checks; Vitest unit tests; Playwright browser checks
that run in CI against `vite preview`, with an accessibility scan; a Content-Security-Policy with a check that the
build has no inline script; a bundle budget; npm audit, CodeQL and Dependabot. `new-project.sh` places the stack's
workflow, Dependabot entry and testing rows in the project's root files, and this repository's CI generates the
stack and runs its checks.

## Roadmap items

- `frontend/react-vite`: build, tests, checks, browser check and CI job

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A project with a web frontend starts with its build, tests, checks and browser checks already in CI | User, 2026-12-14 |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | The generated `frontend/` builds with `npm ci` from a committed `package-lock.json` (exact versions, install scripts off, Node pinned in `.nvmrc`) and `npm run check` passes: Prettier `--check`, ESLint with typescript-eslint strict type-checked, react-hooks and jsx-a11y at `--max-warnings=0`, `tsc -b` strict, Vitest, `vite build`. |
| AC-02 | The page calls `GET {VITE_API_URL}/health` (URL read and validated at build time, a bad value fails the build) and shows the status, or an error for an HTTP error, an unreachable API or a bad body; server text is shown as text. Vitest and Testing Library tests prove each state; fast-check cases prove the parser throws only its own error. |
| AC-03 | The built `index.html` carries a CSP meta tag with no `'unsafe-inline'` or `'unsafe-eval'`; `npm run check:dist` fails on an inline `<script>`, an `on…=` handler, a `javascript:` URL, a missing or unsafe policy, and on JavaScript over 80 kB or CSS over 5 kB gzip, and writes the sizes to the job summary. Its rules have unit tests. The README gives the header to serve (`frame-ancestors` included) and `vite preview` sends it. |
| AC-04 | Playwright checks on Chromium run in CI against `vite preview`: the result at 360, 768 and 1280 px, the error state, an axe scan with no violations, the security headers, and the CSP blocking an unlisted origin and inline script. The browser build follows the `@playwright/test` version in the lockfile and is cached by it; failures upload screenshots and traces. The README records why WebKit and Firefox are not in CI. |
| AC-05 | The project's `.github/workflows/frontend.yml` runs those checks on every PR and push to the default branch, `npm audit --audit-level=high` on every PR and nightly, and CodeQL `javascript-typescript` on every PR and nightly; every `uses:` is pinned to a full SHA with `# vX.Y.Z`, and actionlint passes. Dependabot gets an `npm` entry for `/frontend`. |
| AC-06 | `new-project.sh` copies a stack's `.github/workflows/` to the project's, appends its `.github/dependabot.yml` entries to the project's, appends its `testing.md` rows to the matching tables of `docs/testing/README.md` (refusing a mismatched header), and copies its README as `TYPE/README.md` when the stack has files; `check_generated.py` reports a missing stack file or workflow. Script tests cover each. |
| AC-07 | The generated `docs/testing/README.md` lists every frontend test and check, notes that the browser checks run in CI, and lists what is not done and why; `docs/inventory.md` has the stack's rows and the type rows marked done; this repository's CI lints the stack's workflow, checks its pins, and generates a frontend project that runs `npm ci`, `npm run check`, `npm audit` and the browser checks. |

## Out of scope

- The branch protection script, the generator's default branch and the merge switch (spec 002).
- A typed client checked against the backend's API contract: no backend template has a contract file yet.
- Mutation testing (Stryker) and WebKit and Firefox in CI: listed under "Not done and why".

## Dependencies and assumptions

- Spec 001's `common/` and generator.
- GitHub's `ubuntu-24.04` runners can install Chromium's system libraries with `playwright install-deps`.

## Open questions

- Should a stack add rows to the generated `docs/threat-model.md` too (XSS and CSP for the frontend)? Not done here.
