# CureLine grading rubric — POST-PRACTICE ONLY

Score the submitted state at the end of 60 minutes. Award partial credit for demonstrably correct work; do not award points for an AI-generated claim without evidence.

| Category | Points | Evidence |
|---|---:|---|
| Problem decomposition and model | 12 | Identifies ordered contiguous runs (4), exact objective rather than utilization (4), independent boundaries and feasibility (4). |
| Algorithm/data structure choice | 20 | Correct prefix recurrence or equivalent (7), efficient treatment of changing maxima (7), efficient feasible-start selection and reconstruction (6). |
| Functional correctness | 24 | Minimum total duration (10), exact capacity and valid runs (5), minimum run count (4), specified reverse-start tie-break (5). |
| Scalability | 16 | Credible subquadratic worst-case time (9), bounded memory and no quadratic copies (4), reproducible scale evidence (3). |
| Edge cases and contract | 12 | Overweight first job and empty shifts (3), recipe/cleaning boundaries (3), zero prep and large integers (2), equal/monotone durations and independent snapshots (4). |
| Verification/testing | 8 | Independent oracle or hand-checked counterexamples (4), regression/CLI tests (2), adversarial workload (2). |
| Code quality | 4 | Clear responsibilities, invariants and maintainable interfaces. |
| Walkthrough and tradeoffs | 4 | Explains correctness and complexity, acknowledges unresolved gaps. |
| **Total** | **100** | |

Apply caps after summing: an otherwise correct exhaustive/quadratic method that cannot meet the stated scale is capped at 58. A greedy or happy-path-only implementation with no credible global optimum and boundary handling is capped at 55. An output that violates hard feasibility constraints cannot exceed 45. A runnable correct optimized solution need not use the suggested implementation or an LLM. Prioritize observed correctness over polished documentation.
