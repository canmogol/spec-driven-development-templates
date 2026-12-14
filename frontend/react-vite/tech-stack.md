# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| Frontend | Node, TypeScript, React, Vite | The page and its build | `frontend/.nvmrc`, `frontend/package-lock.json` |
| Frontend | ESLint, Prettier, `tsc`, Vitest, Playwright, axe | Checks and tests | `frontend/package-lock.json` |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| JavaScript of the built page | 100 kB gzip | `frontend/scripts/check-dist.ts` (`BUDGET`) |
| CSS of the built page | 5 kB gzip | `frontend/scripts/check-dist.ts` (`BUDGET`) |
| Status text shown from the API | 200 characters | `frontend/src/api.ts` |
