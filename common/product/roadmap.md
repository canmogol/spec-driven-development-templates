# {{PROJECT_NAME}} — Roadmap

Features in build order. Each phase ends with a gate it must pass before the next starts. Each item is covered by a
spec in `../specs/`; an item is ticked when that spec is finished. Why each choice was made is in `decisions.md`.

Last updated: {{DATE}}

---

## Phase 0 — Foundation

- [ ] The guards are on: `core.hooksPath` is `.githooks`, the agent hook is wired, branch protection on `{{DEFAULT_BRANCH}}` requires pull requests and the CI checks
- [ ] The mission, user stories and tech stack are written
- [ ] Each part builds, tests and lints in CI ({{PARTS_LIST}})

**Gate:** CI is green on `{{DEFAULT_BRANCH}}`; a commit on `{{DEFAULT_BRANCH}}` and an attribution line are refused by the hooks.

## Phase 1 — <Title>

- [ ] <Item: one user-visible capability, small enough for one spec>
- [ ] <Item>

**Gate:** <What must be true, measured or demonstrated, before Phase 2 starts.>

## Later

- <Ideas that are not planned yet.>
