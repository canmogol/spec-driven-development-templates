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
