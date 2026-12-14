# {{PROJECT_NAME}} — Decisions

Decision log. Each entry records what was decided, why, and what was rejected.
Status values: **Accepted** (settled), **Proposed** (recommended, not yet confirmed), **Open** (needs an answer before
the related work starts).

Last updated: {{DATE}}

---

## Decision index

| ID | Decision | Status |
| --- | --- | --- |
| D-001 | Start from the spec-driven development templates: the common process core plus {{PARTS_LIST}} | Accepted |
| D-002 | The agent that writes a spec merges its pull request once every CI check passes and it is `MERGEABLE` | Accepted |

---

## D-001 — Start from the spec-driven development templates

**Decision.** The repository starts from the templates' `common/` core (spec flow, constitution, checks, guards) and
the parts {{PARTS_LIST}}.

**Why.** The process, checks and guards exist before the first line of code, so every feature goes through them.

**Rejected.** Writing the process later; a process kept outside the repository.

**Source.** Project start, {{DATE}}.

## D-002 — The agent that writes a spec merges green pull requests

**Decision.** The agent that wrote the spec merges its pull request with a merge commit (`gh pr merge --merge`) when
every CI check passes, GitHub reports it `MERGEABLE` against the current default branch, its tasks are ticked and any
PR it depends on is merged. Other open PRs get the default branch merged in only when they conflict. Never `--admin`,
never a push to the default branch.

**Why.** Waiting for a person's merge after every green PR holds the queue; the finished spec's docs say what changed,
so they can be read after the merge.

**Rejected.** Merging with a failing check; squash or rebase merges; merging master into every PR after each merge (it
re-runs CI for nothing).

**Source.** Project start, {{DATE}}. Change it here if a person merges.

---

## Questions and answers

| # | Question | Answer | Why it mattered | Decision |
| --- | --- | --- | --- | --- |
| Q1 | Who merges green pull requests? | The agent that wrote the spec, under the conditions in D-002 | Merges waited on a person | D-002 |
