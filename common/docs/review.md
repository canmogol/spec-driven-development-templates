# Review

Every pull request that changes more than docs is reviewed before it merges, by someone who tries to show what is
wrong with it. The review is recorded in the pull request's description; `scripts/guard.py check-review` fails CI until
the record is there with every finding answered. This holds for `merge: agent` and `merge: person` alike.

Last updated: {{DATE}}

## Who reviews

- An agent or a person that didn't write the change and hasn't read the author's notes, plans or chat about it.
- The reviewer starts from the diff, the spec and the repository's docs, as a stranger would.
- The author doesn't review their own change, and doesn't tell the reviewer what to conclude.

## Depth

| Depth | For | How |
| --- | --- | --- |
| deep | <Areas from docs/threat-model.md> | Every changed line, every caller of changed code, and an attempt to break each trust boundary the change touches |
| normal | Other code, tests, scripts, CI and the build | Every changed line; callers where behaviour changed |
| none | Docs only: `*.md`, `docs/`, `CHANGELOG.md`; never `AGENTS.md`, `CLAUDE.md` or an executable file | No review; the description says `none (docs only)` |

A change that touches a deep area is reviewed deep, however small. When in doubt, the deeper row.

## What to look for, in order

1. Security: input that crosses a trust boundary unchecked, secrets, permissions, injection, paths, limits removed.
2. Correctness: wrong results, missed cases (empty, large, concurrent, failing dependency), errors swallowed.
3. Rules: the constitution, accepted decisions, `AGENTS.md`, the conventions of the part.
4. Tests: each AC proven by a test that would fail without the change; tests that pass for the wrong reason.
5. Records: `tasks.md`, `docs/testing/README.md`, `docs/threat-model.md`, decisions, the roadmap.

## Every finding is verified

A finding is reported only with:

1. The lines it is about, quoted, with `file:line`.
2. A concrete input or sequence of steps that shows the problem, run where it can be.
3. What should happen instead.

A suspicion that can't be shown this way is a question for the author, not a finding.

## The report

The reviewer writes it into the pull request's `## Review` section, never as review comments:

```text
Reviewed at 1a2b3c4, depth normal

| ID | Severity | Where | Problem | Status |
| --- | --- | --- | --- | --- |
| R1 | high | src/api.ts:42 | An empty name is stored; `POST /api/items {"name": ""}` returns 201 | open |
```

| Column | Holds |
| --- | --- |
| `Reviewed at` | The commit reviewed (a commit of the pull request) and the depth, `deep` or `normal` |
| ID | `R1`, `R2`, … in order; a later round goes on numbering |
| Severity | `high` (security, data loss, a wrong result users see), `medium` (a missed case, a rule broken), `low` (records, clarity) |
| Status | `open`, then `fixed in <sha>` or the reason it stands (the author's answer, which the reviewer accepts) |

## After the review

1. The author fixes each finding on the branch, with a test where a test can show it, and sets its status to
   `fixed in <sha>`, or answers why it stands.
2. A fix that changes reviewed code is reviewed again: a new round, a new `Reviewed at` line at the new commit.
   `check-review` fails while code (anything but docs) changed after the newest `Reviewed at` commit.
3. The pull request may merge (step 7 of `AGENTS.md`) once the last round is at the head's code and no finding is
   open. A status that says it isn't done (empty, open, todo, TBD, pending, `-`, n/a) counts as open.
   `check-review` checks the record; the people involved keep it honest.

## Redesign

When two rounds in a row each find a new problem in the same area, the author stops patching. They write a simpler
design for that area into the pull request's description, and the next round reviews that design before any more
code. A fix that keeps exposing new edge cases is a sign the design is wrong, not that one more patch is missing.

## Changing this procedure

Through a decision in `product/decisions.md`, like any guard rule.
