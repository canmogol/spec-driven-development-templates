## Spec

`specs/NNN-<slug>/` (or: no spec, because it is a typo, docs, a dependency update or a bug fix with its test)

## What changed

-

## Acceptance criteria

| AC | Proven by |
| --- | --- |
| AC-01 | |

<!-- The Review section is written by the reviewer, an agent or person who didn't write the change (docs/review.md),
never as review comments; check-review fails CI until it is complete, and editing this description reruns it. Keep
it plain: no HTML, comments, code blocks, quotes or indented lines. One line per round, at the commit reviewed:
Reviewed at SHA, depth deep|normal. Every table has a Status column; each row's status is `fixed in <sha>` (commits
of this PR, joined by ", " or " and ") or `stands: <reason>`; anything else, `open` included, fails. Docs only
(`*.md` but AGENTS.md, CLAUDE.md, SKILL.md, .claude/ and .github/): write none (docs only) instead. -->

## Review

Reviewed at SHA, depth normal

| ID | Severity | Where | Problem | Status |
| --- | --- | --- | --- | --- |

## Checklist

- [ ] Tasks in `tasks.md` ticked, "CI green" last
- [ ] `python3 -I scripts/check_specs.py` passes
- [ ] Roadmap items ticked; decisions recorded (if any)
- [ ] `docs/testing/README.md` and `docs/threat-model.md` updated (if tests, checks or boundaries changed)
- [ ] Reviewed at the head's code, every finding fixed or answered (`## Review`)
- [ ] Depends on: none
