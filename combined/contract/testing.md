# Rows the generator adds to the project's docs/testing/README.md when it has a backend and a part that calls it

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Contract (backend) | `contract/examples/*.json` replayed against the running backend (`scripts/backend.py replay`): status, named headers, JSON body | `contract/`, `scripts/backend.py` | CI `contract`, every PR |
