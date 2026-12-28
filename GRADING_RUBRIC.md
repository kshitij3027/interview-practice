# FlowTrace — grading rubric (100 points)

POST-PRACTICE ONLY. Score the implementation and walkthrough together. Award equivalent credit for any defensible strategy; no specific algorithm, programming language beyond runnable compatibility, or AI vendor is required.

| Area | Points | Evidence |
|---|---:|---|
| Problem decomposition | 12 | 5: exact longest uninterrupted behavior and distinct-run support; 4: ties, evidence, and boundaries separated from search; 3: clear implementation plan informed by fixture and envelope. |
| Algorithm and representation choice | 20 | 8: avoids enumerating all behaviors; 6: correct distinct-run feasibility logic; 6: handles highly repetitive and skewed traces without per-occurrence expansion. |
| Core correctness | 22 | 8: finds true global maximum length; 5: exact support threshold; 5: lexicographic token-list tie-break without favoring extra support; 4: all supporting runs and earliest original seq. |
| Complexity and scalability | 18 | 8: credible time bound and no quadratic all-pairs or substring generation; 6: near-linear working storage and bounded output; 4: scale experiment or concrete bottleneck measurements with credible extrapolation. |
| Edge cases and invariants | 10 | 3: redactions and run boundaries; 2: duplicate/overlapping occurrences and sparse positions; 2: empty/insufficient/no-match cases; 2: code identity and ties; 1: preserves validation and input immutability. |
| Verification | 8 | 3: fixture assertions; 3: independent small-case oracle or adversarial tests; 2: test quality, reproducibility and failure diagnosis. |
| Code quality | 5 | 3: understandable decomposition and meaningful names; 2: maintains the runnable CLI and reasonable error behavior. |
| Walkthrough and tradeoffs | 5 | 2: explains correctness invariant; 2: compares alternatives, AI-generated code risks and performance; 1: honest limitations and next steps. |
| **Total** | **100** | |

Cap a correct-on-small-data exhaustive substring or all-pairs approach that cannot plausibly meet the envelope at 58/100. Cap a happy-path solution that ignores important boundary, support, or evidence invariants at 55/100. Apply the lower applicable cap; do not double-penalize the same fault. A partially implemented scalable design can earn reasoning credit but not unearned correctness or testing points. Heuristic/LLM/hybrid approaches earn full credit only if they demonstrably preserve exactness, including negative cases and ties; unsupported probabilistic claims or per-event inference with no credible cost/latency bound do not earn full scalability credit. Passing the starter tests alone earns no core correctness credit.
