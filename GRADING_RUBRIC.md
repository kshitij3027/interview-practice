# Grading rubric — POST-PRACTICE ONLY

Total: **100 points**. Score the submitted implementation, evidence and walkthrough, not the choice of language or AI assistant. Do not award correctness for a plan that was not implemented.

| Dimension | Points | Full-credit evidence |
|---|---:|---|
| Problem decomposition | 10 | Separates catalog, historical state, spatial membership, sign counts, result ordering; states the exact observable invariants before coding. |
| Algorithm/data-structure choice | 20 | Designs and implements a sparse historical range-query mechanism that shares work across queries; explains why it scales under skew, not just on tiny fixtures. |
| Core correctness | 25 | Exact inclusive cutoff (5), half-open spatial range (5), signed sum (5), distinct positive and negative cell counts including transitions (8), correct result cardinality/order (2). |
| Complexity and scalability | 15 | Credible asymptotic time (6) and memory (5) bounds; representative benchmark with realistic worst-case/skew discussion (4). |
| Edge cases and invariants | 12 | Same-time updates (3), duplicate deliveries and repeated request IDs (2), warehouse separation and empty results (3), wide signed arithmetic and extreme coordinates (2), preserves invalid-catalog/query semantics (2). |
| Verification and tests | 8 | Targeted assertions with actual expected answers (4), randomized comparison against a simple independent oracle or equivalent strong checks (3), green starter suite (1). |
| Code quality | 5 | Readable boundaries, meaningful names, no accidental persistent state, no excessive copies or fragile assumptions. |
| Walkthrough and tradeoffs | 5 | Explains how the code works, cost and limitations of alternatives, and what was verified versus assumed. |

**Scoring guardrails:** A solution that replays or scans essentially the full warehouse per query, or pre-materializes each historical snapshot, cannot exceed 58 even if exact on small cases. Happy-path-only work that misses sign transitions, boundaries or time semantics cannot exceed 55. An unimplemented audit cannot exceed 25. Apply the lowest applicable cap. Do not double-count one defect across sub-items unnecessarily. A well-tested correct partial implementation with a credible scaling strategy is worth meaningful partial credit, but do not award scale points merely for proposed code.

Suggested interview outcome: 85–100 strong; 70–84 credible with gaps; 55–69 partial; below 55 substantial correctness or design gaps.
