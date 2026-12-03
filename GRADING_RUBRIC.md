# ParcelGrid grading rubric — POST-PRACTICE ONLY

Score demonstrated behavior, not promises. Total: 100 points.

| Area | Points | Evidence |
|---|---:|---|
| Functional workflow | 15 | 5 preview is read-only and complete; 6 apply changes intended rows and reports outcomes; 4 authoritative refresh shows results. |
| Domain correctness | 22 | 5 half-open geometry including negative/zero; 5 cutouts and active zones; 5 priority and ASCII tie break; 4 manual/missing/outside protection; 3 unchanged vs assign semantics. |
| Backend consistency and safety | 18 | 5 full validation and depot isolation before writes; 5 policy conflict rejects entire batch; 5 per-stop revision and partial stale outcomes; 3 safe replay, no-op revisions and note preservation. |
| Frontend behavior | 17 | 5 selection across filters and depot reset; 4 complete review and explicit confirmation; 4 pending/error/retry UI; 4 review invalidation and late-response protection. |
| Integration and regressions | 8 | 4 JSON contract/status and deterministic ordering; 4 existing search, note and zone edits still work. |
| Focused verification/tests | 10 | 4 domain boundary/priority/cutout cases; 4 stale policy, partial stale, visibility/replay integration; 2 actual run and demonstration. |
| Code quality | 5 | Clear ownership, understandable names, no fixture-specific logic, manageable complexity. |
| Walkthrough/debugging | 5 | Explains decisions, consistency model, performance, gaps and actual evidence. |
| **Total** | **100** | |

Caps: a happy-path-only solution ignoring meaningful failure cases is capped at 60; one that trusts client assignment data, overwrites manual work, or changes state despite stale policy is capped at 55. A domain-only implementation with no functioning UI is capped at 65. Apply the lowest applicable cap after scoring; do not penalize a single defect twice within a category. Award partial credit for working slices. Accept reasonable response field names for preview where README leaves them open.
