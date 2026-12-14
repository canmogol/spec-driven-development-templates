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
| `cli/{java-graalvm,go,rust}/` | CLI stacks (phase 2) |
| `scripts/new-project.sh` | Puts `common/` and the chosen stacks together into a new folder |
| `docs/inventory.md` | Where every template item comes from |
| `product/`, `specs/` | This repository's own process |

## Start a project

1. Clone this repository.
2. Make the project in a new folder outside it:

   ```sh
   scripts/new-project.sh --name "To Do" --description "A to-do list with a web app, a server and a CLI." \
     --part backend/go --part frontend/react-vite --part cli/rust --git ../todo
   ```

   Types are `backend`, `frontend` and `cli`, one stack each. The target must be new or empty. The default branch
   is `master` (`--default-branch` to change it); `--merge person` makes a person merge green PRs instead of the
   agent.
3. In the new folder: read `AGENTS.md`, fill in `product/mission.md`, `product/user-stories.md` and Phase 1 of
   `product/roadmap.md`, and make the first commit.
4. If your coding agent runs pre-tool hooks, merge `scripts/agent-settings.json` into its project settings.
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
| Every acceptance criterion traced to a task; every constitution article answered | CI |
| shellcheck, actionlint, ruff | CI |
| Frontend: format, lint, types, unit and browser tests, CSP and bundle budget, npm audit, CodeQL | CI `frontend` jobs |
| Backend: format, lint, types or `-Werror`, unit, HTTP and architecture tests; vulnerability scan, fuzz or mutation nightly; CodeQL | CI `backend` jobs |
| Required checks name real pull-request jobs | CI |
| A pull request and the required checks before a merge | GitHub branch protection |

## License

MIT, see `LICENSE`.
