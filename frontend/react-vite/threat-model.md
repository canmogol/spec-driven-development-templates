# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Browser to frontend | The page; the API's replies | Replies checked by `parseHealth` and shown as text; CSP without `'unsafe-inline'`; `frame-ancestors 'none'` |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | An API reply runs as script in the page (XSS) | Text-only rendering (ESLint refuses `dangerouslySetInnerHTML`), CSP `script-src 'self'`, no inline script in the build | `frontend/src/App.test.tsx` (hostile text), `frontend/e2e/page.spec.ts`, `npm run check:dist` |
| T-NN | Another site frames the page (clickjacking) | `frame-ancestors 'none'` header | `frontend/e2e/page.spec.ts` (security headers) |
| T-NN | The page sends data to an origin it should not | `connect-src 'self'` (or the API's origin when `VITE_API_URL` names one) | `frontend/e2e/page.spec.ts` (CSP), `frontend/scripts/check-dist.test.ts` |
