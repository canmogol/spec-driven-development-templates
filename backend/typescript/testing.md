# Rows the generator adds to the project's docs/testing/README.md

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (backend) | Settings and their limits (set and empty is refused), `ALLOWED_HOSTS` and its default from `HOST`, the greeting rule | `backend/test/` | CI `backend`, every PR |
| HTTP (backend) | `GET /health` and `GET /api/hello` through the Hono app (`app.request`); 421 for a `Host` not allowed, on every path and method | `backend/test/app.test.ts` | CI `backend`, every PR |
| Server limits (backend) | Through the real Node server: a slow request, a slow answer and an idle connection are cut off; headers over 16 KB are 431 | `backend/test/node-server.test.ts` | CI `backend`, every PR |
| Property (backend) | The greeting rule on generated strings (fast-check; the seed is printed on failure) | `backend/test/app.test.ts` | CI `backend`, every PR |
| Mutation (backend) | Stryker on `src/` (but the Node entry files); fails below the `break` score | `backend/stryker.config.json` | Nightly |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| `npm ci --ignore-scripts` | CI `backend` (`backend/check.sh`) | A `package.json` that differs from `package-lock.json` |
| Prettier `--check` | CI `backend` | A file not in Prettier's format |
| ESLint, typescript-eslint `strictTypeChecked`, `--max-warnings 0` | CI `backend` | Any finding |
| Portability and architecture rules (`backend/eslint.config.js`) | CI `backend` | Node modules or globals outside `src/node.ts` and `src/node-server.ts`; `fetch` outside `src/outbound/` |
| `tsc --noEmit`, strict with `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes` | CI `backend` | A type error |
| `npm audit --audit-level=high` | CI `backend vulnerabilities`: nightly and when `package.json` or the lockfile change | A high or critical advisory |
| CodeQL `javascript-typescript`, `security-extended` | CI `backend codeql`: PRs touching `backend/`, pushes, weekly | Its alerts (code scanning) |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Coverage report (backend) | Needs another package; mutation testing measures the tests better | Stryker nightly |
| OpenAPI file and generated clients (backend) | The sample has two endpoints; add `contract/openapi.yaml` with the first real one and generate the frontend's and CLI's clients from it | HTTP tests on the responses; with a frontend or CLI part, `contract/examples/` replayed against the running backend in CI `contract` |
| Workers and Lambda@Edge entry files (backend) | Only Node is deployed for now | The lint rules keep `src/app.ts` portable |
