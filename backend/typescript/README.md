# {{PROJECT_NAME}} — Backend (TypeScript, Hono)

An HTTP API on [Hono](https://hono.dev) with web-standard APIs only, served on Node by `@hono/node-server`. The app
itself (`src/app.ts`) uses no Node module, so the same code can run on Cloudflare Workers or AWS Lambda@Edge with an
entry file of their own.

## Layout

| Path | What it is |
| --- | --- |
| `src/app.ts` | The `Host` check (421) and the routes: `GET /health`, `GET /api/hello?name=X` |
| `src/config.ts` | Settings and their limits, read from whatever environment object the runtime offers |
| `src/node.ts` | The Node entry: reads `process.env`, starts the server, stops on SIGINT or SIGTERM |
| `src/node-server.ts` | The Node server with its timeouts and header limit (`listen`) |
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
| `READ_TIMEOUT_SECONDS` | 10 | 1–300: reading a request's headers and body (Node's `headersTimeout`, `requestTimeout`) |
| `WRITE_TIMEOUT_SECONDS` | 10 | 1–300: a connection with no byte sent or received while a request is handled is destroyed (Node's server `timeout`) |
| `IDLE_TIMEOUT_SECONDS` | 60 | 1–3600: a kept-alive connection's wait for its next request (Node's `keepAliveTimeout`, plus its 1 s buffer) |
| `ALLOWED_HOSTS` | `localhost`, `127.0.0.1`, `::1`, plus `HOST` unless it is `0.0.0.0` or `::` | 1–16 host names or IP addresses, comma-separated, no ports; `*`, `0.0.0.0` and `::` refused |

An unset variable takes its default; one that is set but empty is refused. Headers are limited to 16 KB (431 past
it). Node has no deadline for a whole answer: `WRITE_TIMEOUT_SECONDS` cuts a connection on which nothing moves, so a
handler that never answers and a client that stops reading are both cut off. The timeouts are the Node server's;
another runtime's entry file sets its own.

## The `Host` check

Every request whose `Host` (without its port, in any case) isn't in `ALLOWED_HOSTS` gets 421 with the JSON error
shape, on every path and method, before routing: the first middleware in `createApp`, so it runs on every runtime.
It stops DNS rebinding: a hostile page whose own name resolves to this machine is same-origin to the browser, but its
requests carry its name. Behind a proxy or on a public name, set `ALLOWED_HOSTS` to the names clients use.

## Rules ESLint enforces

| Only in | What |
| --- | --- |
| `src/node.ts`, `src/node-server.ts` | Node modules (`node:*`, `fs`, `http`, ...), Node globals (`process`, `Buffer`, ...), `@hono/node-server` |
| `src/outbound/` | `fetch`: outbound HTTP has one owner |

`.npmrc` saves exact versions and skips install scripts; `package-lock.json` pins the rest.

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party package the server runs with, with its version, license and copyright,
and carries each NOTICE file whole; `third-party-licenses/` holds the packages' other license files and the text of each
license used. Both are written from `package-lock.json` (no dev packages) and `node_modules/` by
`scripts/third_party_notices.py` (settings: `third-party-notices.json`); `check.sh` fails when they differ from it or a
license isn't allowed.

1. After a dependency change: `npm ci` in `backend/`, then, from the project's top folder,
   `python3 -I scripts/third_party_notices.py update backend`; commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. The notices stay in `backend/`; ship them with the server's build and `node_modules/`.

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
