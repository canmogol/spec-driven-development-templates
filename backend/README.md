# Backend templates

A server that the frontend and the CLI talk to. `scripts/new-project.sh --part backend/STACK` copies one stack's files
to the new project's `backend/`. Status: phase 2 (each stack holds only its README for now).

## What every backend stack gets

From the inventory's **type: backend** rows (`../docs/inventory.md`).

| Item | Check that enforces it |
| --- | --- |
| An HTTP API contract file (OpenAPI) and a generated API reference | A test that fails when the code, the contract and the reference differ |
| Unit, integration and contract tests; integration tests start their real dependencies | CI build job, every PR |
| Outbound network, processes and the environment reached through one module each | An architecture test per stack |
| Processes started with argument lists only, never a shell command string | The architecture test |
| Limits (request size, timeouts, page size) read from configuration, never removed | Tests at each limit |
| Structured JSON logs or audit events with a server-stamped envelope for every action | Tests on the events |
| Property tests on parsers and validators; fuzzing nightly; mutation testing nightly on security code | CI build job; nightly workflow |
| CodeQL for the stack's language; a known-vulnerability scan on manifest changes and nightly | `codeql.yml`; `dependencies.yml` |
| Coverage as a report in the job summary, not a gate | CI build job |
| Threat model rows for the API: authentication, authorization, input validation | Security tests named in `docs/threat-model.md` |

## Stacks

| Stack | Folder |
| --- | --- |
| Java (Maven) | `java/` |
| Go | `go/` |
| TypeScript on Node | `typescript/` |
| Rust | `rust/` |
