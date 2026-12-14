# Combinations

Files for parts that work together. `scripts/new-project.sh` adds `combined/NAME/` after the parts when the project
has them (the table is in `scripts/new_project.py`'s docstring): its `.github/` and `testing.md` are placed as a
stack's are, and everything else goes to the project's top folder as it lies here.

| Folder | Added with | Adds |
| --- | --- | --- |
| `contract/` | a backend and a frontend or a CLI | `contract/` (example requests and answers), `scripts/backend.py` (starts the real backend; replays the examples), its tests, the `contract` job |
| `backend-frontend/` | a backend and a frontend | `frontend/e2e-backend.sh`: the browser checks against the real backend; the `e2e-frontend` job |
| `backend-cli/` | a backend and a CLI | `cli/scripts/smoke-backend.sh`: the built CLI against the real backend; the `e2e-cli` job |

Every backend stack starts the same way, so these files work with any of them: `backend/serve.sh build` builds it,
`backend/serve.sh run` runs it in the foreground on `HOST` and `PORT`, and `.github/actions/backend-setup` installs
its toolchain in a workflow. The CLI stacks' `.github/actions/cli-setup` does the same for the CLI.
