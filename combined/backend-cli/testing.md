# Rows the generator adds to the project's docs/testing/README.md when it has a backend and a CLI

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| End to end (CLI and backend) | The built CLI's commands against the real backend on 127.0.0.1 (`cli/scripts/smoke-backend.sh`, `scripts/backend.py run`) | `cli/scripts/` | CI `e2e-cli`, every PR |
