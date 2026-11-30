# RepeatLens — grading rubric (100 points)
POST-PRACTICE ONLY

Score the evidence in the code, tests, demo and walkthrough. No prescribed language internals or AI strategy; judge whether the output and resource bounds are credible.

| Area | Points | Full-credit evidence |
|---|---:|---|
| Problem decomposition | 12 | Separates latest-revision snapshot from historical query semantics (4), identifies per-buyer threshold and latest-in-window as distinct concerns (5), exploits batch availability and merchant boundaries (3). |
| Approach and invariants | 20 | Chooses an appropriate reusable representation (8), explains why each qualifying buyer contributes exactly once (6), maintains correct count and amount as the report window changes (6). |
| Functional correctness | 25 | Correct counts for all four thresholds (9), correct latest-only cents (8), half-open time boundaries and deterministic ties (5), original output order and exact result shape (3). |
| Complexity and scalability | 18 | Avoids full scans per report on skewed merchant (8), analyzes time and space including preprocessing (6), plausible memory and batch targets with workload evidence or credible estimates (4). |
| Edge cases | 10 | Empty windows/void-only merchants (2), same-minute payments/zero amounts (2), revisions/retries and tenant scoping (3), repeated IDs and malformed input preserved (3). |
| Verification | 8 | Focused tests for boundaries, threshold and weighted results (4), differential or property testing (2), representative scale smoke test (2). |
| Code quality | 4 | Clear interfaces, readable invariants, no unintended mutations or dependencies. |
| Walkthrough and tradeoffs | 3 | Defends choices, AI use, exactness, limitations and failure modes. |

Total: 100. Award partial credit within categories. Cap at 55 for happy-path-only solutions missing major edge cases or a solution that rescans all relevant payments for each report with no credible scalable implementation; cap at 60 for an otherwise correct brute-force solution that explicitly demonstrates and explains its bottleneck. A design-only scalable proposal cannot earn full implementation points. Do not penalize use of AI itself; penalize unsupported claims, non-exact outputs and unverified code. Heuristics or LLM-assisted approaches can earn full credit if exactness is established and the resource envelope is credible. No extra points for external integrations.
