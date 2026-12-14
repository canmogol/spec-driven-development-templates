# Frontend: TypeScript + React + Vite

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `frontend/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| Vite + React + TypeScript (strict); Node LTS pinned; `package-lock.json` committed | stack: react-vite |
| `tsc -b`, ESLint with the React hooks rules | stack: react-vite (build checks) |
| Vitest with Testing Library; fast-check for parsers and formatters | stack: react-vite |
| A Playwright browser check (pinned browsers) at three widths | type: frontend (viewer check) |
| `vite build` in CI with the bundle size in the job summary | stack: react-vite |
| CodeQL `javascript-typescript`; `npm audit` nightly | stack: react-vite |
| Dependabot `npm`, grouped; React and Vite majors alone | stack: react-vite |

## TODO (phase 2)

1. A sample page that calls the backend through the generated client.
2. The `frontend` CI job.
3. Decide whether the browser check runs in CI (see the open questions).
