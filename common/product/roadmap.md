# {{PROJECT_NAME}} — Roadmap

Features in build order. Each phase ends with a gate it must pass before the next starts. Each item is covered by a
spec in `../specs/`; an item is ticked when that spec is finished. Why each choice was made is in `decisions.md`.

Last updated: {{DATE}}

---

## Phase 0 — Foundation

- [ ] The git hooks are on: `git config core.hooksPath` prints `.githooks`
- [ ] Branch protection on `{{DEFAULT_BRANCH}}` requires pull requests and the CI checks: `python3 -I scripts/protect_branch.py --verify` passes (a developer turns it on)
- [ ] A developer has put the agent hook into the coding agent's own settings, or noted that the agent runs no pre-tool hooks (`AGENTS.md`, Rules the tools enforce)
- [ ] The mission, user stories and tech stack are written, with no placeholders left (`scripts/check_placeholders.py`)
- [ ] Each part builds, tests and lints in CI ({{PARTS_LIST}})

**Gate:** CI is green on `{{DEFAULT_BRANCH}}`, which includes `scripts/tests/test_guard.py`: on a real repository, the hooks refuse a commit on `{{DEFAULT_BRANCH}}` and an attribution line.

## Phase 1 — <Title>

- [ ] <Item: one user-visible capability, small enough for one spec>
- [ ] <Item>

**Gate:** <What must be true, measured or demonstrated, before Phase 2 starts.>

## Later

- <Ideas that are not planned yet.>
