# ReserveWatch grading rubric — POST-PRACTICE ONLY

Score out of 100. Assess the actual code and observed behavior, not how polished an AI-generated explanation sounds.

| Dimension | Points | Evidence |
|---|---:|---|
| Problem decomposition | 10 | Identifies arrival order, effective time, dispatch identity and review boundaries as separate concerns. |
| Algorithm and data-structure choice | 17 | Supports point replacement/removal, prefix reserve, interval minimum and earliest threshold crossing efficiently. |
| Core correctness | 23 | Correct per-operation output, revision rules (8), reserve/closing (5), minimum (5), earliest breach (5). |
| Complexity and scalability | 15 | Near-logarithmic updates/reviews (10), memory linear in input/coordinates (3), realistic measured or reasoned performance (2). |
| Edge cases | 15 | Simultaneous netting (3), start/end/equality (4), moving/voiding/reactivating dispatches (4), site isolation and sparse/large coordinates (4). |
| Verification and debugging | 10 | Targeted assertions, independent small oracle or equivalent, repeatable tests, adversarial checks. |
| Code quality | 5 | Clear state ownership, readable interfaces, no input mutation, consistent output. |
| Walkthrough and tradeoffs | 5 | Explains invariants, why a naive method fails, alternative and limits. |
| **Total** | **100** | |

Caps: an implementation that only works for simple happy paths, or scans all active dispatches for each review with no defensible bound, scores at most 55. A solution missing a major review output or ignoring revision/site semantics cannot exceed 60. Apply the lowest applicable cap after summing points. Award partial credit for a coherent, tested subset. An alternate design earns full credit if it meets the same observable behavior and scale. Do not require an LLM or external service.
