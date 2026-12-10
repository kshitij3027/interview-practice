# POST-PRACTICE ONLY — ShiftWire grading rubric (100 points)

Score independently by category; do not award points for intent alone. The happy path without snapshot, isolation and failure correctness is capped at 60/100, even with an attractive UI.

| Category | Points | Evidence |
|---|---:|---|
| Functional correctness | 16 | 6 usable inbox, 5 navigation/refresh, 5 explicit acknowledgement and accurate count |
| Backend/domain semantics | 18 | 5 audience and site-reader lookup, 5 exact filtering/order, 4 current read/count semantics, 4 monotonic state |
| Edge cases and integrity | 24 | 8 stable membership under concurrent/backdated publications, 5 cursor scope and invalidity, 6 whole-batch validation and reader/site isolation, 5 overlap/retry and deterministic output |
| Frontend behavior | 14 | 4 usable filters/context and read flags, 3 page-local selection, 3 current response guards, 4 retry/error/cursor handling and preservation of page |
| API/integration | 10 | 4 coherent request and response contract, 3 existing admin behavior preserved, 3 authoritative counts and status/error handling |
| Tests | 10 | 4 traversal under insertions and ties, 4 acknowledgement validation/retry/isolation, 2 regression or frontend/integration checks |
| Code quality and scalability | 5 | Sparse acknowledgement state, bounded cursor storage, readable separation, no duplicated business rules, credible scale discussion |
| Verification/debugging/walkthrough | 3 | Runs baseline, demonstrates two readers/backdating, explains assumptions and remaining defects |
| Total | 100 | |

Award partial credit proportionally for partially correct behavior. If the feature cannot run end-to-end, maximum 70; if it can acknowledge another reader's data or partially mutate an invalid batch, maximum 60 until corrected. Avoid double-deducting the same error within a category. 90+ excellent; 75–89 strong; 61–74 substantial partial; <=60 happy path or unsafe/incomplete.
