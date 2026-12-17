# Spec-driven development templates — Roadmap

Phases in build order. Each phase ends with a gate. Why each choice was made is in `decisions.md`.

Last updated: 2026-12-17

---

## Phase 1 — Process core

- [x] Inventory of a real project's rules, files, jobs and checks, sorted into common, type, stack and project-only (`docs/inventory.md`)
- [x] This repository's own process: `AGENTS.md`, constitution, CONTRIBUTING, README
- [x] `common/`: the spec flow, `product/` skeletons, spec template, testing index, threat model, PR template, Dependabot, CI, checks and guards, each script tested
- [x] Layout for `backend/`, `frontend/` and `cli/` stacks, and `scripts/new-project.sh`
- [x] CI that lints, tests and generates a project and checks it
- [x] One `ci` check that needs every CI job, required on `master` by branch protection (spec `../specs/008-ci-summary-check/`)
- [x] CodeQL findings caught on pull requests, not first on master; the Maven wrapper's download cached (spec `../specs/009-codeql-upload/`)

Spec: `../specs/001-process-core/`

**Gate:** CI green; a project generated with every type passes its own checks.

## Phase 2 — Stack templates

- [x] `backend/java`, `backend/go`, `backend/typescript`, `backend/rust`: build, tests, checks and CI job each (spec `../specs/002-backend-stacks/`)
- [x] `frontend/react-vite`: build, tests, checks, browser check and CI job (spec `../specs/003-frontend-stack/`)
- [x] `cli/java-graalvm`, `cli/go`, `cli/rust`: build, tests, checks, CI job and release workflow each (spec `../specs/004-cli-stacks/`)
- [x] CI generates one project per stack and runs its build, tests and CodeQL job (specs 002 to 004, `../specs/005-follow-ups/`)
- [x] Follow-up fixes: no secrets in generated checks, the frontend's required check, a nightly toolchain check, hand-kept versions documented (spec `../specs/005-follow-ups/`)

**Gate:** every stack's generated project is green in CI on Linux.

## Phase 3 — First real use

- [x] A To Do app with `backend/`, `frontend/` and `cli/` in one repository, generated from these templates ([canmogol/todo-app](https://github.com/canmogol/todo-app), released as v0.1.0)
- [x] The setup lessons (the To Do app's template feedback, items 1 to 23) folded back into the templates (specs `../specs/005-follow-ups/`, `../specs/006-todo-lessons/`)
- [x] The later lessons (the To Do app's template feedback, items 24 to 42) folded back into the templates, with checks of the parts together (spec `../specs/007-more-todo-lessons/`)
- [x] The hardening lessons (the To Do app's template feedback, items 44 to 47) folded back into the templates: the `Host` check and server timeouts in every backend (spec `../specs/010-backend-hardening/`)
- [x] The last lesson (the To Do app's template feedback, item 43), a check that shows when a generated project's copies are behind the templates': not built; a project uses the templates only when it is generated (D-036)

**Gate:** the To Do app reaches its first release through the spec flow alone.

## Phase 4 — Lessons from the source project

- [ ] Independent review of every code pull request, redesign over patching, flaky tests fixed at the cause, more kinds of tests (spec `../specs/011-review-and-test-lessons/`)
- [ ] License notices for every part, written from its build and checked in CI (spec `../specs/012-license-notices/`)

**Gate:** CI green; a project generated with every type passes its own checks, the review check and the notices check included.
