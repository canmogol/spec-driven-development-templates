# Spec-driven development templates

Start a project with the process already in place: specs with acceptance criteria, a constitution check in every
plan, checks and guards that run in git hooks and CI, and pinned dependencies. An agent writes the code, the checks
verify it, and tools find the problems before a reviewer does.

## Layout

| Path | What it is |
| --- | --- |
| `common/` | What every project gets: `AGENTS.md` with the spec flow, `product/` skeletons, `specs/000-template/`, testing index, threat model, PR template, Dependabot, CI, checks and guards |
| `backend/{java,go,typescript,rust}/` | Backend stacks: Spring Boot, `net/http`, Hono, axum |
| `frontend/react-vite/` | Frontend stack: TypeScript, React, Vite, Vitest, Playwright browser checks in CI |
| `cli/{java-graalvm,go,rust}/` | CLI stacks: picocli on GraalVM Native Image, cobra, clap |
| `combined/` | Files for parts that work together: the API contract and its replay, the browser checks and the CLI against the real backend |
| `scripts/new-project.sh` | Puts `common/` and the chosen stacks together into a new folder |
| `docs/inventory.md` | Where every template item comes from |
| `product/`, `specs/` | This repository's own process |

## Start a project

1. Clone this repository.
2. Make the project in a new folder outside it:

   ```sh
   scripts/new-project.sh --name "To Do" --description "A to-do list with a web app, a server and a CLI." \
     --repo OWNER/todo --cli-name todo --part backend/go --part frontend/react-vite --part cli/rust --git ../todo
   ```

   Types are `backend`, `frontend` and `cli`, one stack each. The target must be new or empty. The default branch
   is `master` (`--default-branch` to change it); `--merge person` makes a person merge green PRs instead of the
   agent. `--repo` fills install URLs and Go module paths; `--cli-name` names the CLI's command (default: the slug
   without dashes).

   For a repository that already exists (made on GitHub with a README, LICENSE and `.gitignore`, then cloned), use
   `--into ../todo` instead of a target folder: LICENSE is kept, README replaced, `.gitignore` merged, the default
   branch and `--repo` come from the clone, and any other file both have stops the run before anything is written.
3. In the new folder: read `AGENTS.md`, fill in `product/mission.md`, `product/user-stories.md` and Phase 1 of
   `product/roadmap.md`, and make the first commit.
4. If your coding agent runs pre-tool hooks, a developer copies `scripts/agent-settings.json` into the agent's own
   project settings (not committed; an agent never edits its own settings).
5. Push to a new GitHub repository. Then a developer, never an agent, turns on branch protection:
   `python3 -I scripts/protect_branch.py` (`--dry-run` first to see the `gh api` calls). It requires a pull request
   and every check in `.github/required-checks`, and refuses force pushes and deleting the branch.

## What a generated project checks

| Check | Runs in |
| --- | --- |
| No commit on or push to the default branch, no force push, no `--no-verify` | Git hooks, agent hook |
| No attribution lines in commits and PRs | Git hooks, agent hook, CI |
| Every manifest has a lockfile; no floating versions | Pre-commit hook, CI |
| Every action pinned to a commit SHA | CI |
| Every acceptance criterion traced to a task; every constitution article answered `Yes`, `—` or `Exception (...)` past Draft | CI |
| shellcheck, actionlint, ruff | CI |
| Frontend: format, lint, types, unit and browser tests, CSP and bundle budget, npm audit, CodeQL | CI `frontend` jobs |
| Backend: format, lint, types or `-Werror`, unit, HTTP and architecture tests; vulnerability scan, fuzz or mutation nightly; CodeQL | CI `backend` jobs |
| CLI: format, lint, `-Werror` or clippy, tests on the built binary, release pieces; vulnerability scan; fuzz or mutation nightly; CodeQL | CI `cli` jobs |
| With a backend and a client: the contract examples replayed against the real backend; the page and the CLI run against it | CI `contract`, `e2e-frontend`, `e2e-cli` jobs |
| Required checks name real pull-request jobs | CI |
| `<Placeholders>` left in the docs: warnings, errors once Phase 0 is ticked | CI |
| Toolchain pins (`rust-toolchain.toml`, `.nvmrc`, `go.mod`, Maven wrapper) not older than the newest stable release (Maven: of its major line) | Nightly `toolchains` workflow |
| A pull request and the required checks before a merge | GitHub branch protection |

## Keeping the stacks current

Dependabot can't read the CLI stacks' Go, Cargo and Maven manifests or the Go backend's `go.mod` (they hold
placeholders), and it moves no toolchain pin, so those are updated by hand; govulncheck on every generated Go
project's PR flags a vulnerable module; the nightly `toolchains` workflow (`common/scripts/check_toolchains.py`)
is the signal that one is behind. Generated projects get the same nightly check. See `CONTRIBUTING.md`.

## License

MIT, see `LICENSE`.
