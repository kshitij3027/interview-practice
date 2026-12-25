# MarketLens grading rubric — POST-PRACTICE ONLY

100 points. Score observable evidence and the walkthrough, not the choice of language or whether AI was used. Award partial credit within categories; no double counting for the same achievement.

| Category | Points | Full-credit evidence |
|---|---:|---|
| Problem decomposition | 10 | Separates revision reconciliation, eligible population, time-window selection, weighted benchmark and adjustment; understands snapshot rather than arrival semantics. |
| Algorithm/data-structure choice | 20 | Identifies repeated static subrange weighted order-statistics; chooses and correctly implements a defensible reusable query representation with bounded memory. |
| Functional correctness | 23 | Latest global revision and settled eligibility (6); market/SKU and time window (4); exact count and units (4); lower weighted median (5); absolute adjustment (4). |
| Complexity/scalability | 15 | Avoids unit expansion and repeated full scans (7); quantifies build/query and memory costs for a skewed group (5); demonstrates credible stress run or profiling (3). |
| Edge cases and invariants | 12 | Tie and zero price (3); duplicate times/prices and boundaries (3); void, reactivation, relocation, stale revision (3); empty and repeated IDs, 64-bit totals (3). |
| Verification/testing | 10 | Regression starter tests (2); concrete oracle or independent differential tests (4); targeted adversarial and scale tests (4). |
| Code quality | 5 | Readable interfaces, no unintended mutation, output order and error handling preserved, build reproducible. |
| Explanation/tradeoffs | 5 | Explains exact rank and cost logic, correctness and constraints, AI-generated changes reviewed, limitations acknowledged. |
| **Total** | **100** | |

## Caps
Apply the lowest applicable cap after summing. A happy-path or per-query scan/sort solution that cannot plausibly meet the stated scale is capped at 58. Unit expansion at production quantities is capped at 45. A solution returning approximate medians/costs or materially wrong revision semantics is capped at 60. A non-running submission is capped at 35, with credit for useful design and demonstrated partial work. Do not penalize a slower language by itself; evaluate asymptotics, measured evidence and defensible optimization. A correct scalable core with a missing secondary field may still earn substantial partial credit.

90–100: excellent; 75–89: strong with limited gaps; 60–74: credible but material omissions; below 60: insufficient evidence of production-capable behavior.
