# Benchmarks

**English** · [Русский](README.ru.md) · [Project](../README.md)

Test 12 uses release v6.3 and two fresh controls. Tests 01–11 cover development drafts of the Canon AE-1 workflow and share the original camera control.

| Test | Skill version | Export ceiling | Export triangles | Geometry budget | Reference fidelity | Uncached input + output |
|---|---|---:|---:|---|---|---:|
| [12 — Shure Super 55 · Workflow 6.3](shure-super-55-v6.3/README.md) | 6.3 | 5,000 | 4,996 | PASS | PASS (delivery review) | 207,149 |
| [12 — Blender skills without Workflow](shure-super-55-v6.3/README.md) | — | Self-set 300,000 | 207,956 | Within own target | — | 91,435 |
| [12 — no 3D skills](shure-super-55-v6.3/README.md) | — | Not supplied | 451,710 | N/A | — | 61,657 |
| [11 — 500-triangle budget, spatial relief bake](canon-ae1-500-draft13/README.md) | 6.3-draft.13 | 500 | 500 | PASS | PARTIAL | 174,553 |
| [10 — 500-triangle budget, relief bake](canon-ae1-500-draft12/README.md) | 6.3-draft.12 | 500 | 498 | PASS | PARTIAL | 143,504 |
| [09 — 1K game-ready brief](canon-ae1-1k-draft11/README.md) | 6.3-draft.11 | 1,000 | 1,000 | PASS | FAIL | 135,644 |
| [08 — 5K, single atlas](canon-ae1-5k-draft10/README.md) | 6.3-draft.10 | 5,000 | 4,998 | PASS | FAIL | 154,090 |
| [07 — 5K budget](canon-ae1-5k-draft9/README.md) | 6.3-draft.9 | 5,000 | 4,970 | PASS | FAIL | 124,823 |
| [06 — brief and single material](canon-ae1-10k-draft8/README.md) | 6.3-draft.8 | 10,000 | 9,716 | PASS | FAIL | 135,894 |
| [05 — independent acceptance](canon-ae1-10k-draft7/README.md) | 6.3-draft.7 | 10,000 | 9,990 | PASS | FAIL | 144,417 |
| [04 — fidelity regression](canon-ae1-10k-draft6/README.md) | 6.3-draft.6 | 10,000 | 9,826 | PASS | FAIL | 137,443 |
| [03 — master and export](canon-ae1-10k-draft5/README.md) | 6.3-draft.5 | 10,000 | 9,936 | PASS | FAIL | 119,687 |
| [02 — 10K stress test](canon-ae1-10k-triangle-budget/README.md) | 6.3-draft.4 | 10,000 | 9,958 | PASS | FAIL | 112,358 |
| [01 — paired workflow](canon-ae1-target-polygon-budget/README.md) | 6.3-draft.2 | 60,000 | 43,976 | PASS | FAIL | 165,513 |
| [01 — no-skill control](canon-ae1-target-polygon-budget/README.md) | None | Not supplied | 222,444 | N/A | Approximation | 85,420 |

The three rows for test 12 share one request. Only the Workflow run received a user-specified limit. The Workflow parent session used 207,149 tokens excluding cached input. Two passes in a separate review session added 89,284, bringing the combined count to **296,433**.

Each case preserves its prompt, conditions, measured JSON, comparison images, and limitations. A change in the budget, prompt, or QA scope is not a controlled A/B test. Technical metrics and visual fidelity are evaluated separately. Session tokens do not measure billing or subscription quotas.

Token counts in the table cover parent sessions only; separately metered reviewer usage for the new tests: Draft 8 — 27,169; Draft 9 — 34,117; Draft 10 — 44,329; Draft 11 — 60,914; Draft 12 — 34,056; Draft 13 — 125,100 uncached input plus output tokens.
