# ShelfView — grading rubric (100 points)

**POST-PRACTICE ONLY.** Award partial credit within each category for demonstrated behavior and justified choices, not merely polished AI-generated code.

| Category | Points | Evidence |
|---|---:|---|
| Problem decomposition | 12 | 5: separates product and variant identity and recognizes same-variant conjunction; 4: distinguishes full result from self-excluding facet report; 3: explains independent snapshot requests and output semantics. |
| Strategy and representation | 18 | 8: appropriate reusable search representation; 6: handles selectivity and self-exclusion without redundant full scans; 4: sensible distinct-product accounting and ranking. |
| Functional correctness | 25 | 7: exact total and OR/AND semantics; 9: exact self-excluding bucket counts; 5: product dedup per bucket and no cross-variant joins; 4: ordering, top limit and requested facet shape. |
| Scalability and complexity | 18 | 7: avoids per-query whole-catalog work for selective queries; 5: memory proportional to observed data, bounded cache; 4: broad and skewed cases, avoids dense Cartesian expansion; 2: credible measurements or quantitative analysis. |
| Edge cases and integration | 10 | 3: shop isolation, listed/available; 3: unknown/missing attributes, empty filters/results/shop; 2: ties, duplicates, repeated filters; 2: preserves invalid requests and original order. |
| Verification | 9 | 4: targeted adversarial business tests; 3: independent small oracle or differential tests; 2: runnable regression and scale probe. |
| Code quality | 4 | Clear interfaces, limited duplication, maintainable names and no accidental global state. |
| Walkthrough and tradeoffs | 4 | Explains choices, correctness invariants, limits, AI verification and next improvements. |
| **Total** | **100** | |

Score actual evidence. Any correct technology is acceptable: postings, relational query engine, bitmaps, other data structures, or hybrid assistance. LLM/heuristic guesses cannot substitute for exact counts. No bonus simply for using or not using AI. A happy-path implementation that ignores scale or edge cases is capped at 55; an otherwise correct brute-force full-catalog-per-request implementation without a credible production strategy is capped at 60. A stub is not a functional solution. A demonstrably correct selective solution with a candid broad-query limitation can score well. The scale targets are workload-dependent; do not invent a benchmark or require all worst-case batches to meet the typical target.
