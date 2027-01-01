# POST-PRACTICE ONLY — GrantBridge grading rubric (100 points)

Score observable evidence, not whether the candidate chose the suggested approach. Partial credit within each category.

| Category | Points | Full-credit evidence |
|---|---:|---|
| Problem decomposition | 10 | Understands divisible integer transfers, all three capacity types, independent programs, strict objective order and the difference between cents and fee units. |
| Algorithm and data structure choice | 20 | Models shared capacities and rerouting, chooses an exact global optimization method; explains how objective priority is preserved and why individual-cent expansion is unsuitable. |
| Functional correctness | 25 | Feasible transfers (8); maximum funded cents (7); maximum urgent cents conditional on total (5); minimum fee conditional on both (5). |
| Complexity and scale | 15 | Reasoned time and space analysis including augmentation/solver limits (5); batches large transfers, uses appropriate sparse representations and avoids repeated full search (5); demonstrates representative scale or supplies credible measured analysis (5). |
| Edge cases and output contract | 12 | Duplicate delivery and namespace handling (3); zero, empty, disconnected and partial cases (3); exact large integers and objective dominance (3); deterministic sorted allocation and reconciled totals (3). |
| Testing and verification | 10 | Existing tests green (2); focused adversarial tests beyond fixture (4); independent oracle/invariant checks, meaningful CLI demonstration and regression checks (4). |
| Code quality | 4 | Clear boundaries, readable naming, no hardcoded fixture assumptions; errors remain actionable. |
| Walkthrough and tradeoffs | 4 | Explains a rerouting example, optimality reasoning, arithmetic, limitations and alternative design; candid about unfinished work. |
| Total | 100 | |

Apply the lowest relevant cap after summing points (do not double-penalize within categories): happy-path-only/greedy or brute-force implementations ignoring the scale or objective ordering: **55/100**; plans violating balances, demand or restrictions: **45/100**; no runnable allocation: **35/100**. A correct alternative exact algorithm is eligible for full credit. A credible partial implementation with clear tests and reasoning can earn meaningful credit, but unverified claims do not earn correctness points.
