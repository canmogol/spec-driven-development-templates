# {{PROJECT_NAME}} — Frontend (TypeScript, React, Vite)

TypeScript (strict) + React + Vite. One page that calls the backend's `GET /health` on its own origin (Vite proxies
it to the backend in development) and shows the result, or an error.

## Commands

Run from `frontend/`, with Node from `.nvmrc`.

| Command | Does |
| --- | --- |
| `frontend/check.sh` (from the project root) | Everything the CI `frontend` job runs: `npm ci`, `npm run check`, the browser checks and `npm audit` |
| `npm ci` | Installs exactly what `package-lock.json` names; `.npmrc` turns install scripts off |
| `npm run dev` | Dev server with hot reload on `http://127.0.0.1:5173` (no CSP: Vite's dev client uses inline scripts) |
| `npm run check` | Prettier, ESLint, `tsc -b`, Vitest, the production build and `check:dist`: everything CI runs but the browser checks |
| `npx playwright install --only-shell chromium` | Once per Playwright version: the browser the checks run in |
| `npm run e2e` | Playwright against `vite preview` of the build on `http://127.0.0.1:4173` (build first), with a stand-in backend; `E2E_BACKEND=../backend/serve.sh npm run e2e` uses the real one |
| `npm run format` | Rewrites files with Prettier |

## Talking to the backend

The page calls the API on its own origin (`/health`, `/api/...`), so the frontend and the backend work together with
no CORS setting:

| Where | How `/health` and `/api` reach the backend |
| --- | --- |
| `npm run dev`, `npm run preview` | Vite forwards them to `VITE_API_PROXY` (default `http://127.0.0.1:8080`, where every backend template listens): start the backend, then the frontend |
| Production | Serve the built page and the API from one origin: a reverse proxy or the host's routing sends `/health` and `/api` to the backend |
| An API on another origin | Build with `VITE_API_URL=https://api.example.invalid npm run build`; the backend must then answer CORS for the page's origin, which the backend templates don't do |

`VITE_API_URL` is read at build time (default empty: the page's own origin); a value that is not an absolute http(s)
URL without query, fragment or credentials fails the build. The CI job builds with the default, so the browser checks
always test the page against a local backend; a deploy workflow that builds for an API elsewhere sets `VITE_API_URL`
itself (from a repository variable, for example). `VITE_API_PROXY` is read by the dev and preview servers only and
never built in. For local work, copy `.env.example` to `.env.local`. A browser check proves the page reaches its
backend through the preview proxy: a stand-in in the `frontend` job, the real backend in `e2e-frontend` when the
project has one.

The dev and preview servers run on `127.0.0.1` with pinned ports (`scripts/servers.ts`, `strictPort`): a busy port
stops Vite with an error instead of moving the page to another origin. `scripts/servers.test.ts` checks the settings
and that the docs name no other host.

## Content-Security-Policy

| Where | What |
| --- | --- |
| `<meta>` in the built `index.html` | `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'` (`scripts/csp.ts`) |
| HTTP header, wherever the page is served | The same policy plus `frame-ancestors 'none'` (a meta tag can't carry it), with `X-Content-Type-Options: nosniff` and `Referrer-Policy: no-referrer`. `vite preview` sends them (`securityHeaders` in `scripts/csp.ts`); copy them to the host's config |

`connect-src` is `'self'` while the page calls its own origin, and the API's origin when `VITE_API_URL` names one:
the proxy and the CSP go together, so an API elsewhere needs both the build setting and CORS on the backend.

The policy has no `'unsafe-inline'`, so the build must not emit inline scripts or styles; `npm run check:dist` fails
if it does, and a browser check proves the policy blocks inline script and unlisted origins. Render server values as
text: ESLint refuses `dangerouslySetInnerHTML`.

## Browser checks that wait for the server

For a control the page changes only after the server answers (a checkbox, a toggle), `click()` it and then
`expect(...).toBeChecked()`. Playwright's `check()` fails when the state doesn't change at once ("Clicking the checkbox
did not change its state"), which passes on a fast machine and fails in CI.

## Browsers

The CI browser checks run on Chromium only (headless shell). Its build is fixed by the `@playwright/test` version in
`package-lock.json`, and CI caches it under that version. WebKit and Firefox are left out: each adds a download and
about a minute to every run, for a page with no engine-specific code. Check them by hand before a release
(`docs/testing/README.md`); add a `projects` entry in `playwright.config.ts` when the UI grows.

## Bundle budget

`scripts/check-dist.ts` fails when the JavaScript passes 100 kB gzip or the CSS 5 kB. The template's page uses about
69 kB (React and ReactDOM about 60 kB), which leaves about 30 kB for the app's own code; the job summary shows the
sizes. Raise `BUDGET` only in a spec that needs it, with the reason in its plan.

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party package in the bundle, with the helpers Vite and Rolldown write into
it, with its version, license and copyright, and carries each NOTICE file whole; `third-party-licenses/` holds the
packages' other license files and the text of each license used. Both are written from `package-lock.json` (no dev
packages) and `node_modules/` by `scripts/third_party_notices.py` (settings: `third-party-notices.json`); `check.sh`
fails when they differ from it or a license isn't allowed.

1. After a dependency change: `npm ci` in `frontend/`, then, from the project's top folder,
   `python3 -I scripts/third_party_notices.py update frontend`; commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. The build copies both into the bundle (`scripts/notices.ts`): the page's origin serves `/third-party-notices.md` and
   the files it links; `npm run check:dist` and a browser check fail without them. The build also fails when the
   bundle has code from a package with no row, such as one installed with `-D` but imported by the page: move it to
   `dependencies`, then update.

## Remove the sample

The sample is the API status page: one button that calls `GET /health`. Replace it with the first real page and
keep what every page needs (the CSP, the proxy, the dist checks). The places (a test in the templates checks that each
path exists):

| Where | What |
| --- | --- |
| `frontend/src/App.tsx` | The status page |
| `frontend/src/api.ts` | `Health`, `parseHealth`, `fetchHealth`; `ApiError` is for the real client |
| `frontend/src/App.test.tsx`, `frontend/src/api.test.ts` | The status page's cases; `src/test-fetch.ts` stays for the real client |
| `frontend/e2e/page.spec.ts` | The status checks; keep the proxy, accessibility and CSP checks, pointed at the new page |
| `frontend/e2e/stand-in-api.ts` | Answers `/health`; add what the new page's proxy check calls |
| `docs/testing/README.md` | The status page in `Unit (frontend)` and `Browser (frontend)` |
