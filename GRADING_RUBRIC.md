# CoatLedger — grading rubric (100 points)

POST-PRACTICE ONLY. Grade the delivered capability, not the choice of language or AI provider. Equivalent designs receive equivalent credit.

| Dimension | Points | Evidence |
|---|---:|---|
| Customer problem decomposition | 10 | Defines the four independent metrics, clipping, physical-edge exclusion, units, and invariants; chooses a feasible scope. |
| Technical strategy and data representation | 20 | Chooses an exact representation that avoids expanding physical pixels or Cartesian products of coordinate boundaries; maintains enough information to derive areas and internal boundaries. Explains why the design works. |
| Core correctness | 25 | Bare/single/excess area (12), internal masking length including holes and simultaneous changes (13). Exact integer results and area conservation. |
| Scale and complexity | 15 | Credible near O(n log n) or equivalent output-independent behavior (10); memory proportional to input rather than coordinate magnitudes or combinations, and meaningful measurement or analysis (5). |
| Edge cases and integration | 15 | Clipping and empty footprints (3), coincident/touching passes and retry semantics (4), boundary exclusion and holes (4), repeated IDs/independent snapshots and large exact integers (4). |
| Verification | 8 | Focused cases with independently derived expected values (4); randomized or adversarial comparisons and invariants (4). |
| Code quality | 4 | Clear interfaces, readable helpers, no mutation, preserves CLI behavior. |
| Walkthrough and tradeoffs | 3 | Can explain AI-generated code, rejected approaches, correctness and remaining risks. |
| Total | 100 | |

A happy-path or quadratic/brute-force solution that ignores production scale and major edge cases is capped at 55. A correct small-input oracle with a credible but unimplemented scalable design is capped at 60. Do not impose a specific algorithm if an alternative meets the contract. LLM or heuristic assistance is fine for exploration, planning or candidate generation, but approximations cannot replace exact final measurements; assess cost, reproducibility and verification. No penalty for disclosing incomplete work beyond the missing functionality itself.
