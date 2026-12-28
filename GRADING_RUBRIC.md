# GRADING_RUBRIC — RelayReach

**POST-PRACTICE ONLY.** Score the submitted work as it stands at minute 60. Award partial credit for working slices and verified reasoning; do not award points for claims unsupported by code, tests or a convincing complexity argument.

| Category | Points | Full-credit evidence |
|---|---:|---|
| Problem decomposition | 10 | Correctly defines initial reachability, independent removal, multiple ingress semantics and endpoint-only impact (6); separates topology processing from metric aggregation/output and explains invariants (4). |
| Algorithm/data-structure choice and implementation | 25 | Identifies the all-path bottleneck property and computes it with a defensible directed-graph algorithm (10); correct implementation on general cyclic, multi-entry graphs (12); reuses computation across outages rather than simulating each one independently (3). |
| Business correctness | 25 | Correct impacted sets for all nodes including removed ingress/endpoint (10); distinct endpoint count and exact volume (7); largest impacted endpoint with required tie-break and sentinel (5); ASCII-sorted output, no mutation and stable CLI contract (3). |
| Complexity and scalability | 15 | Near-linear or otherwise convincingly bounded work for the stated envelope (7); bounded memory, compact indexing and no quadratic structures (4); safe traversal on deep chains and meaningful scale measurements (4). |
| Edge cases | 10 | Unreachable islands and no ingress (3); cycles, self-links and alternate ingress paths (3); zero-volume endpoints, ties and large sums (2); empty graph and duplicate/reordered declarations (2). |
| Verification and testing | 8 | Existing tests preserved and useful focused business tests (3); independent oracle/differential checks on small directed graphs (3); scale or adversarial checks with results (2). |
| Code quality | 4 | Clear naming, maintainable traversal/aggregation boundaries, limited unnecessary dependencies. |
| Walkthrough and tradeoffs | 3 | Can explain correctness, complexity, AI-generated code, alternative designs and remaining risks. |
| **Total** | **100** | |

Caps: a happy-path-only submission or per-outage full reachability simulation that ignores scale is capped at 55, even if its small examples are exact. A solution fundamentally treating the graph as undirected, or silently excluding cycles, is capped at 50. Unimplemented report is capped at 20. Apply the lowest applicable cap after scoring. Do not penalize a different provably correct and scalable solution merely for not using the suggested algorithm.
