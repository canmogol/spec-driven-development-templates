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
| none | Docs only (see The report): `*.md` files but the ones agents and guards read | No review; the description says `none (docs only)` |
| none | Dependabot's pull requests, while only Dependabot has pushed to them | No review; CI skips the check, and their tests, pins and lockfile checks still run. A push by anyone else (or an edit of the description) runs the check: review that change |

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

The reviewer writes it into the pull request's `## Review` section, never as review comments, in this exact, plain
format, which `scripts/guard.py check-review` reads:

```text
## Review

Reviewed at 1a2b3c4, depth normal

Reviewed at 5d6e7f8, depth normal

| ID | Severity | Where | Problem | Status |
| --- | --- | --- | --- | --- |
| R1 | high | src/api.ts:42 | An empty name is stored; `POST /api/items {"name": ""}` returns 201 | fixed in 5d6e7f8 |
| R2 | low | src/api.ts:50 | The error names the field `title`, the spec says `name` | stands: the spec is wrong; spec 004 fixes it |
| R3 | medium | src/api.ts:61 | A name of 10,000 characters is stored | open |
```

| Rule | Why |
| --- | --- |
| Exactly one `## Review` heading; the section runs to the next `#` or `##` heading | One record, no doubt which |
| No HTML, comments, code blocks (fenced or indented 4 spaces), quotes (`>`) in the section | What the check reads is what a person sees |
| One `Reviewed at <sha>, depth <deep or normal>` line per round, at the start of its line, the sha a commit of the PR | The newest one must be at the head's code: no code changed after it |
| Every table has a `Status` column; every row starts and ends with `\|`, has the header's cell count; a blank line follows the table | Each finding is one row the check reads |
| A status is `fixed in <sha>` (commits of the PR, joined by `, ` or ` and `) or `stands: <reason>` | Anything else, `open` included, holds the merge |

| Column | Holds |
| --- | --- |
| ID | `R1`, `R2`, … in order; a later round goes on numbering |
| Severity | `high` (security, data loss, a wrong result users see), `medium` (a missed case, a rule broken), `low` (records, clarity) |
| Status | `open` while it is new; then `fixed in <sha>` or `stands: <reason>` (the author's answer, which the reviewer accepts) |

Docs only means every changed file is a regular, non-executable `*.md` file, but not `AGENTS.md`, `CLAUDE.md` or
`SKILL.md` (anywhere) or a file under `.claude/` or `.github/`: agents and the guards read those. Such a pull request
needs no review; its section says `none (docs only)`.

## After the review

1. The author fixes each finding on the branch, with a test where a test can show it, and sets its status to
   `fixed in <sha>`, or `stands: <reason>`.
2. A fix that changes reviewed code is reviewed again: a new round, a new `Reviewed at` line at the new commit.
   `check-review` fails while the pull request's own code changed after the newest `Reviewed at` commit. Code merged
   in from the default branch doesn't count, unless the merge touches a file the pull request also changes: then the
   merged result is new code and needs a fresh review.
3. The pull request may merge (step 7 of `AGENTS.md`) once the last round is at the head's code and every status is
   `fixed in` or `stands:`. `check-review` checks the record; the people involved keep it honest.

## What the check can't do

`check-review` catches honest mistakes: no record, a record older than the head's code, a finding left unfinished.
It can't stop a record written to mislead on purpose: a `fixed in` for a fix that wasn't made, or Markdown crafted so
GitHub shows something other than what the check reads. That is why the reviewer is someone who didn't write the
change, and why people read the record before the merge. Don't harden the check against deliberate tricks; keep the
format plain so an honest record is easy to write and easy to read.

## Redesign

When two rounds in a row each find a new problem in the same area, the author stops patching. They write a simpler
design for that area into the pull request's description, and the next round reviews that design before any more
code. A fix that keeps exposing new edge cases is a sign the design is wrong, not that one more patch is missing.

## Changing this procedure

Through a decision in `product/decisions.md`, like any guard rule.
