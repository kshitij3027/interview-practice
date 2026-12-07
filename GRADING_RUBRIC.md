# POST-PRACTICE ONLY — CueBridge grading rubric (100 points)

Score demonstrated behavior and reasoning rather than whether a candidate chose the reference approach. Award partial points within each category.

| Area | Points | Evidence |
|---|---:|---|
| Problem decomposition | 10 | 4: identifies strict order and one-to-one link invariant; 3: separates eligibility from optimization; 3: understands normalization, time and output semantics. |
| Algorithm/data-structure selection | 20 | 7: avoids full Cartesian eligibility search; 9: computes a globally optimal ordered alignment with suitable state; 4: reconstructs results without copying full paths. |
| Core correctness | 22 | 10: maximum cardinality even when local choices fail; 7: minimum drift among maximal alignments; 5: exact reverse-index tie rule. |
| Complexity and scalability | 16 | 6: output-sensitive pair generation; 6: subquadratic alignment for the sparse production envelope; 4: bounded memory, safe arithmetic and credible analysis or measurement. |
| Edge cases and contract | 14 | 4: inclusive cutoff and equal-time order; 3: normalized text, empty placeholders and ID independence; 4: exact unmatched arrays, empty exports and no mutation; 3: independent assets and preserved error behavior. |
| Verification/testing | 10 | 4: independently checked adversarial small cases; 3: randomized or exhaustive comparison to an oracle; 3: representative scale test and baseline preservation. |
| Code quality | 4 | Clear boundaries, names, reproducibility and readable implementation. |
| Walkthrough and tradeoffs | 4 | Explains invariants, bottlenecks, alternatives and limitations without relying on AI-generated assertions. |
| **Total** | **100** | |

Caps: happy-path-only or local-greedy implementation without evidence of global correctness: 55. Exact brute-force or full quadratic DP with no scalable implementation/design: 60. A solution ignoring key scale constraints and most edge cases: 55. Apply the lowest applicable cap; do not double-penalize individual omissions within categories. A credible partial implementation with clear scale design can earn partial credit, but an unimplemented core does not receive correctness points.
