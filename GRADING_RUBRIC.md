# PerfAtlas grading rubric — 100 points
POST-PRACTICE ONLY

| Dimension | Points | Evidence |
|---|---:|---|
| Problem decomposition and contract | 12 | Identifies same-workload weak comparisons with at least one strict metric; separates revision handling, reporting weight and witness selection. |
| Technical approach | 20 | Correctly models the three-dimensional queries, chooses a suitable data structure/algorithm, and justifies how equal triples and aggregate witnesses are handled. Alternative provably exact strategies receive equal credit. |
| Functional correctness | 22 | Exact qualifying counts (8), traffic sums (6), lexical witnesses (6), sorted complete output (2). |
| Complexity and scalability | 18 | Avoids quadratic work for a single huge workload (10); demonstrates realistic memory bounds and measured or defensibly estimated runtime (8). |
| Edge cases and invariants | 12 | Equal triples and partial ties (4), zero weights and large values (2), revisions/retirement/workload moves (3), empty/singleton, input ordering and invalid revisions (3). |
| Verification | 8 | Independent expected values, adversarial cases, randomized comparison or representative scale checks; not merely the loader tests. |
| Code quality | 5 | Readable abstractions, consistent interface, simple reproducible execution. |
| Walkthrough and tradeoffs | 3 | Explains implementation, AI use, alternatives and limitations with evidence. |
| **Total** | **100** | |

Score actual demonstrated behavior, not stated intentions. Cap a pairwise/quadratic design with no credible scaling strategy at 60; cap happy-path-only solutions ignoring scale and critical ties at 55. Do not double-penalize minor syntax mistakes; a well-justified partial implementation gets proportional credit. Deterministic, heuristic and LLM/hybrid designs are welcome, but exactness and scalability must be established; a probabilistic suggestion alone is not an accepted report. An LLM used for coding, interpretation or testing is not itself a penalty or bonus.
