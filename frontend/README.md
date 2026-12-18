# Frontend templates

A web app in the browser. `scripts/new-project.sh --part frontend/STACK` copies one stack's files to the new project's
`frontend/`. A stack folder's README becomes the project's `frontend/README.md`; its `.github/workflows/` go to the
project's `.github/workflows/`, its `.github/dependabot.yml` entries and `testing.md` rows are merged into the
project's (`scripts/new_project.py`).

## What every frontend stack gets

From the inventory's **type: frontend** rows (`../docs/inventory.md`).

| Item | Check that enforces it |
| --- | --- |
| A typed client generated from (or checked against) the backend's API contract | A test that fails when they differ |
| Unit and component tests | CI frontend job |
| Browser checks that drive the built app at several widths, with an accessibility scan | CI on every PR (user, 2026-12-14); other browsers by hand before releases |
| Escaping of every server value; a Content-Security-Policy with no inline script | Tests on hostile strings; a build check for inline scripts; a browser test on the served headers |
| A manual-checks table: browsers, widths, results | `docs/testing/README.md` |
| Lockfile, `npm ci` with install scripts off, audit on every PR and nightly | `scripts/check_lockfiles.py`; CI |
| Works with the backend out of the box: same-origin calls, the dev and preview servers proxy `/health` and `/api` to `127.0.0.1:8080` | A browser check through the proxy; the templates' `fullstack` CI job |
| One check script, `frontend/check.sh`, that the CI job calls | CI frontend job |
| The `frontend` CI job is a required check (`.github/required-checks`, `scripts/protect_branch.py`) | `check_required_checks.py` |
| License notices of every package in the bundle, served with it at `/third-party-notices.md` | `scripts/third_party_notices.py check frontend` in `check.sh`; the dist check and a browser check |

## Stacks

| Stack | Folder |
| --- | --- |
| TypeScript + React + Vite (spec 003) | `react-vite/` |
