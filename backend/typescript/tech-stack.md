# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| Backend | Node, TypeScript, Hono | Server (portable to Workers and Lambda@Edge) | `backend/.nvmrc`, `backend/package-lock.json` |
| Backend | ESLint, Prettier, `tsc`, Vitest, Stryker | Checks and tests | `backend/package-lock.json` |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| Name length on `/api/hello` | 64 characters (1 to 1024) | `MAX_NAME_LENGTH` |
| Time to read a request | 10 s (1 to 300) | `READ_TIMEOUT_SECONDS` |
| Time with nothing moving while a request is handled | 10 s (1 to 300) | `WRITE_TIMEOUT_SECONDS` |
| Time a kept-alive connection waits for its next request | 60 s (1 to 3600) | `IDLE_TIMEOUT_SECONDS` |
| Host names a request may name | `localhost`, `127.0.0.1`, `::1`, `HOST` (1 to 16) | `ALLOWED_HOSTS` |
| Request headers | 16 KB | `backend/src/node-server.ts` |
