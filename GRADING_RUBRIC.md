# PulsePack grading rubric — 100 points

POST-PRACTICE ONLY. Score demonstrated behavior and defensible reasoning, not whether the candidate chose a particular tool or named a particular algorithm.

| Category | Points | Evidence |
|---|---:|---|
| Problem decomposition | 12 | Distinguishes normalized order, local packet legality, global complete-plan optimization and reconstruction; correctly interprets first-reading fees and inclusive limits. |
| Algorithm/data-structure choice | 18 | Identifies exploitable structure in feasible boundaries and overlapping suffix decisions; proposes an efficient way to aggregate competing continuations, with a credible correctness argument. |
| Core correctness | 23 | Exact minimum cost (9), correct optimal-plan count modulo the required modulus (7), globally lexicographically smallest sequence-number boundaries (7). |
| Complexity/scalability | 17 | Near-linear or O(n log n) planning with O(n) space or comparably credible bounds (12); distinguishes parse/sort cost and actual measured performance from estimates (5). |
| Edge cases/invariants | 12 | Impossible and empty exports (3), lower/upper limits and exact equality (3), epoch recurrence/oversize/sparse IDs (3), tie handling, modulo-zero reachability and nonmutation (3). |
| Verification/testing | 10 | Focused tests and independent expected results or small oracle (6); runs baseline and validates CLI/error behavior (2); checks a representative large or adversarial workload (2). |
| Code quality | 4 | Clear state representation, readable interfaces and bounded memory; no unnecessary framework. |
| Walkthrough/tradeoffs | 4 | Can explain why the chosen approach works, alternative approaches, AI-generated code verification and remaining gaps. |
| **Total** | **100** | |

Award partial points proportionally; a clean quadratic baseline can receive correctness credit but not scale credit. Cap happy-path-only or brute-force solutions ignoring the production envelope at 58, even if the small fixture works. Cap an approximation that cannot guarantee the exact contract at 55. Do not penalize a candidate for using an LLM to explore designs or generate code; assess the resulting implementation. A heuristic or hybrid strategy can earn full credit if it proves or verifies exact results at the required scale; unverified LLM outputs do not constitute correctness. A partial, honest solution with sound complexity reasoning deserves credit for the demonstrated categories, not for promised work.

90–100 excellent; 75–89 strong; 60–74 partial with meaningful gaps; below 60 insufficient. Apply caps after summing categories.
