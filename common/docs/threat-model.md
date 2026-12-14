# {{PROJECT_NAME}} — Threat model

What {{PROJECT_NAME}} protects, from whom, and which test proves each mitigation (constitution Article VI). A spec that
adds a trust boundary, an entry point or a secret updates this file.

Last updated: {{DATE}}

## Assets

| Asset | Why it matters |
| --- | --- |
| <User data, credentials, tokens> | <What a leak or change would cost> |

## Actors

| Actor | Can | Wants |
| --- | --- | --- |
| Anonymous network client | <Reach the public endpoints> | <Read or change others' data> |
| Signed-in user | <Use their own data> | <Reach other users' data> |
| Dependency or build tool | Run code at build time | <Steal CI secrets, plant code> |

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Network to backend | <HTTP endpoints> | <Validation, authentication> |
| Browser to frontend | <Forms, URLs, stored content> | <Escaping, CSP> |
| Shell to CLI | <Arguments, environment, config files> | <Parsing, path checks> |
| CI to repository | Pull requests, Dependabot updates | Pinned actions, `permissions: contents: read`, no secrets in PR jobs |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-01 | An action's tag is moved to malicious code | Every action pinned to a commit SHA | `scripts/check_action_pins.py` in CI |
| T-02 | A dependency resolves to a different version than reviewed | Lockfiles committed, no floating versions | `scripts/check_lockfiles.py` in CI |
| T-03 | <Threat> | <Mitigation> | <Test that fails if the mitigation goes> |

## Out of scope

- <Threats not addressed, and why>

## Findings

| Date | Finding | Regression test | Fixed in |
| --- | --- | --- | --- |
