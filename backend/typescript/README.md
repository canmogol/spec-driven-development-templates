# {{PROJECT_NAME}} — Backend (TypeScript, Hono)

An HTTP API on [Hono](https://hono.dev) with web-standard APIs only, served on Node by `@hono/node-server`. The app
itself (`src/app.ts`) uses no Node module, so the same code can run on Cloudflare Workers or AWS Lambda@Edge with an
entry file of their own.

## Layout

| Path | What it is |
| --- | --- |
| `src/app.ts` | The routes: `GET /health`, `GET /api/hello?name=X` |
| `src/config.ts` | Settings and their limits, read from whatever environment object the runtime offers |
| `src/node.ts` | The Node entry: the one file that uses `process` and the Node server |
| `test/` | Vitest tests, fast-check property tests |
| `check.sh` | Every check CI runs on a pull request |

## Run and check

Needs the Node version in `.nvmrc`.

```sh
backend/check.sh                        # npm ci, Prettier, ESLint, tsc, Vitest, build
npm --prefix backend run build && node backend/dist/node.js   # serves on 127.0.0.1:8080
curl -s '127.0.0.1:8080/api/hello?name=Ada'
npm --prefix backend audit --audit-level=high
npm --prefix backend run mutation       # Stryker, as the nightly job runs it
```

## Settings

| Variable | Default | Range |
| --- | --- | --- |
| `HOST` | 127.0.0.1 (this machine only) | An IP address; `0.0.0.0` or `::` in a container |
| `PORT` | 8080 | 1–65535 |
| `MAX_NAME_LENGTH` | 64 | 1–1024 characters |

## Rules ESLint enforces

| Only in | What |
| --- | --- |
| `src/node.ts` | Node modules (`node:*`, `fs`, `http`, ...), Node globals (`process`, `Buffer`, ...), `@hono/node-server` |
| `src/outbound/` | `fetch`: outbound HTTP has one owner |

`.npmrc` saves exact versions and skips install scripts; `package-lock.json` pins the rest.

## Remove the sample

The sample is `GET /api/hello` and its name limit; `GET /health` stays. Once the first real endpoint exists,
remove the sample from these places (a test in the templates checks that each path exists):

| Where | What |
| --- | --- |
| `backend/src/app.ts` | `greeting`, `BadName`, the `/api/hello` route |
| `backend/src/config.ts` | `maxNameLength` and `MAX_NAME_LENGTH` |
| `backend/test/app.test.ts` | The `/api/hello` and `greeting` cases, the fast-check property on names |
| `backend/test/config.test.ts` | `MAX_NAME_LENGTH` cases |
| `backend/README.md` | The `MAX_NAME_LENGTH` row and the `curl` line |
| `docs/testing/README.md` | The greeting in the `(backend)` rows |
| `contract/examples/hello.json` (with a client part) | The whole file |
