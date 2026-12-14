# Rows the generator adds to the project's docs/testing/README.md when it has a backend and a frontend

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| End to end (frontend and backend) | The browser checks against `vite preview` and the real backend behind its proxy (`E2E_BACKEND=../backend/serve.sh`) | `frontend/e2e/`, `frontend/e2e-backend.sh` | CI `e2e-frontend`, every PR |
