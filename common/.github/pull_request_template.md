## Spec

`specs/NNN-<slug>/` (or: no spec, because it is a typo, docs, a dependency update or a bug fix with its test)

## What changed

-

## Acceptance criteria

| AC | Proven by |
| --- | --- |
| AC-01 | |

## Review

<!-- Written by the reviewer, an agent or person who didn't write the change (docs/review.md); never as review
comments. scripts/guard.py check-review fails CI until it is here; editing this description reruns it.
Docs only (`*.md`, `docs/`, `CHANGELOG.md`): replace the lines below with `none (docs only)`.
A finding row: | R1 | high | src/api.ts:42 | An empty name is stored: POST {"name": ""} returns 201 | open |
Its status becomes `fixed in <sha>` or the reason it stands; none may stay open or empty. -->

Reviewed at <sha>, depth <deep or normal>

| ID | Severity | Where | Problem | Status |
| --- | --- | --- | --- | --- |

## Checklist

- [ ] Tasks in `tasks.md` ticked, "CI green" last
- [ ] `python3 -I scripts/check_specs.py` passes
- [ ] Roadmap items ticked; decisions recorded (if any)
- [ ] `docs/testing/README.md` and `docs/threat-model.md` updated (if tests, checks or boundaries changed)
- [ ] Reviewed at the head's code, every finding fixed or answered (`## Review`)
- [ ] Depends on: none
