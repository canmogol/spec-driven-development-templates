# {{PROJECT_NAME}} — Plan

How {{PROJECT_NAME}} is built: the architecture, the parts, how each phase is tested, and the top risks. Why each choice
was made is in `decisions.md`; what each feature does is in `../specs/`.

Last updated: {{DATE}}

## 1. Architecture in one page

<A diagram or a few bullets: the parts, what each owns, how they talk (protocols, formats), where data lives.>

## 2. Parts

| Part | Stack | Folder | Owns |
| --- | --- | --- | --- |
| <Part> | <Stack> | <folder/> | <What only this part does> |

## 3. Contracts

| Contract | Between | Where it is defined | Checked by |
| --- | --- | --- | --- |
| <HTTP API, CLI flags, file format, event format> | <Parts> | <File> | <Contract test> |

## 4. Testing approach

The layers and where each runs are in `../docs/testing/README.md`. Every acceptance criterion has a test; every
security bug becomes a regression test.

## 5. Top risks

| Risk | Mitigation |
| --- | --- |
| <Risk> | <How the plan handles it> |
