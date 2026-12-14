# Backend: TypeScript on Node

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `backend/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| Node LTS pinned in `.nvmrc` and `engines`; `package-lock.json` committed; `npm ci --ignore-scripts` in CI | stack: typescript |
| `tsc --noEmit` in strict mode; ESLint with type-aware rules | stack: typescript (build checks) |
| Vitest unit and integration tests; fast-check property tests | stack: typescript |
| A lint rule or test: `fetch`/`http` clients, `child_process` and `process.env` only in their own modules | stack: typescript (code conventions) |
| `npm audit --audit-level=high` (or osv-scanner) on lockfile changes and nightly | stack: typescript |
| Stryker mutation testing nightly | stack: typescript |
| CodeQL `javascript-typescript` | stack: typescript |
| Dependabot `npm`, grouped | stack: typescript |

## TODO (phase 2)

1. Pick the HTTP framework (none chosen yet).
2. A sample endpoint with its OpenAPI contract, contract test and integration test.
3. The `backend` CI job with the npm cache.
