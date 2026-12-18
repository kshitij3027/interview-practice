# DispatchWindow — Grading rubric (100 points)
POST-PRACTICE ONLY. Grade observable behavior, not a particular implementation or use of AI.

| Area | Points | Full-credit evidence |
|---|---:|---|
| Problem decomposition | 15 | Correctly models scheduled departures, terminal arrival, intermediate handling, separate resource limits, and shared request parameters; identifies latest release rather than earliest arrival (10); defines state invariants and explicit precedence (5). |
| Core correctness | 25 | Finds optimal feasible latest departure with all connection and deadline rules (15); respects leg and express budgets and ready bound (6); exact ordered response shape and tie precedence (4). |
| Edge cases | 15 | Correct handling of zero wait and exact boundaries (4), parallel services and deterministic ties (3), no route and origin=destination (3), cycles and nonchronological order (3), independent repeated IDs and no mutation (2). |
| Strategy and scalability | 25 | Chooses and justifies a representation that avoids per-request whole-network work (12); establishes credible time/space complexity under the stated envelope (8); handles skew, large integers and memory without relying on dense time ranges or route enumeration (5). |
| Verification | 10 | Independently checked fixture and focused adversarial tests (6); representative scale experiment or honest measurement plan (4). |
| Code quality | 5 | Readable, maintainable, coherent data flow; preserves CLI and loader behavior. |
| Walkthrough and tradeoffs | 5 | Explains correctness, AI-assisted development and actual limitations, compares alternatives on latency, correctness, cost and maintainability. |
| **Total** | **100** | |

Award partial credit per item. Cap a happy-path or brute-force solution that ignores scale and substantive edge cases at 55; an exact but clearly non-scalable solution at 60. No credit for invented benchmark results. Deterministic, heuristic, external solver or LLM/hybrid designs earn equal credit when exactness and the performance envelope are defensible; a guess without verification does not satisfy correctness. Do not deduct for not using an external SDK. Evaluate the delivered code, tests and reasoning, not line count.
