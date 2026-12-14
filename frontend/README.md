# Frontend templates

A web app in the browser. `scripts/new-project.sh --part frontend/STACK` copies one stack's files to the new project's
`frontend/`. Status: phase 2.

## What every frontend stack gets

From the inventory's **type: frontend** rows (`../docs/inventory.md`).

| Item | Check that enforces it |
| --- | --- |
| A typed client generated from (or checked against) the backend's API contract | A test that fails when they differ |
| Unit and component tests | CI frontend job |
| A browser check script that drives the built app at several widths | Manual by default, before releases and after UI changes; see the open questions |
| Escaping of every server value; a Content-Security-Policy with no inline script | Tests on hostile strings; a test on the served headers |
| A manual-checks table: browsers, widths, results | `docs/testing/README.md` |
| Lockfile, `npm ci --ignore-scripts`, audit on lockfile changes and nightly | `scripts/check_lockfiles.py`; CI |

## Stacks

| Stack | Folder |
| --- | --- |
| TypeScript + React + Vite | `react-vite/` |
