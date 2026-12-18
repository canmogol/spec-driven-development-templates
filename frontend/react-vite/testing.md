# Rows for docs/testing/README.md

new-project.sh appends each table row below to the table under the same heading of the project's
`docs/testing/README.md`. This file is not copied.

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (frontend) | The page's states (result, HTTP error, unreachable API, hostile text shown as text), the response parser (with fast-check property cases), the API URL setting, the dist checks, the notices put into the bundle | `frontend/src/*.test.ts(x)`, `frontend/scripts/*.test.ts` (Vitest, Testing Library) | CI `frontend` job, every PR |
| Browser (frontend) | Playwright on Chromium against `vite preview` of the production build: the result at 360, 768 and 1280 px, the error state, axe accessibility scan before and after a check, the security headers, CSP blocking an unlisted origin and inline script, the license notices served at `/third-party-notices.md` with a file they link. The API is answered by `page.route`, and one check goes through the preview proxy to a stand-in backend (`e2e/stand-in-api.ts`), so no real backend or network. Screenshots and traces of failures are uploaded as the `playwright-report` artifact | `frontend/e2e/` | CI `frontend` job, every PR (unlike projects that keep browser checks manual, these run in CI) |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| Prettier `--check` | CI `frontend` | A file not formatted as `frontend/.prettierrc.json` says |
| ESLint, `--max-warnings=0` (typescript-eslint strict type-checked, react-hooks, jsx-a11y strict, no `dangerouslySetInnerHTML`) | CI `frontend` | Any finding |
| `tsc -b` (strict, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`) | CI `frontend` | A type error |
| `npm ci` with `ignore-scripts` (`frontend/.npmrc`) | CI `frontend` | A lockfile out of step with `package.json`; no dependency install script runs |
| `npm run check:dist` (`frontend/scripts/check-dist.ts`) | CI `frontend` | An inline `<script>`, an `on…=` handler or `javascript:` URL in the build; a missing or unsafe CSP meta tag; JavaScript over 100 kB or CSS over 5 kB gzip; no `third-party-notices.md`, or a file it links missing (and `vite build` itself fails when the bundle has code from a package the notices don't list). The sizes go to the job summary |
| `npm audit --audit-level=high` | CI `frontend` (`frontend/check.sh`), every PR; `frontend audit` (`frontend-nightly.yml`), nightly | A high or critical advisory in any npm dependency |
| CodeQL `javascript-typescript`, `security-extended` | CI `frontend codeql` (`frontend-codeql.yml`), every PR and nightly | A code scanning alert (results in the Security tab) |
| Dependabot `npm` (`/frontend`), weekly | GitHub | — (opens PRs: minor and patch grouped, React and Vite each grouped, majors alone) |

## Manual checks

| Check | When | How |
| --- | --- | --- |
| The page in Firefox and Safari at 360 and 1280 px | Before a release, after a layout change | `npm run build && npm run preview`, open `http://127.0.0.1:4173` |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| WebKit and Firefox in the CI browser checks | Each adds a browser download and about a minute per run, for one page with no engine-specific code | Chromium in CI; the manual check above. Add a project in `frontend/playwright.config.ts` when the UI grows |
| Mutation testing (Stryker) | Cheap to add, little to mutate in a one-page template | Add it nightly when the frontend has logic worth it |
