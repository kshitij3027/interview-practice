# NoticeGrid — 100-point grading rubric

POST-PRACTICE ONLY. Award partial credit for independently verified work; do not award points merely because an AI tool generated plausible code.

| Area | Points | Full-credit evidence |
|---|---:|---|
| Problem decomposition | 10 | Distinguishes occurrence multiplicity, distinct notices, and witness ordering; models normalization, duplicate IDs, tenant boundaries and aliases before implementing. |
| Algorithm/data-structure choice | 17 | Recognizes shared phrase structure and avoids repeated per-rule corpus scans and per-occurrence expansion; designs a sound approach to all three metrics. |
| Core correctness | 22 | Exact occurrence counts (8), exact distinct notice counts (8), earliest witness with correct zero-based start (6). |
| Edge cases and invariants | 13 | Overlaps and nested phrases (4), tenant isolation and alias rules (3), notice boundaries and empty/no-match cases (3), output order and preserving loader/CLI semantics (3). |
| Complexity and scalability | 15 | Subquadratic search and aggregation with convincing bounds (8), memory discipline and handling of skew/adversarial repetition (5), realistic performance verification or discussion (2). |
| Verification and testing | 10 | Independent small oracle or expected cases (4), targeted edge tests (4), reruns starter and CLI (2). |
| Code quality | 5 | Clear responsibilities, reliable state isolation, reproducible setup, manageable implementation. |
| Walkthrough and tradeoffs | 8 | Explains invariants and why approach works (4), AI verification, alternatives and honest gaps (4). |
| **Total** | **100** | |

## Calibration

- 90–100: strong correctness, efficient shared work, robust tests and convincing tradeoffs.
- 75–89: good core solution, perhaps a manageable scale or edge-case gap.
- 60–74: substantial partial solution with a significant remaining challenge.
- 0–59: happy-path only, unsafe or impractical.
- Cap at 55 if the implementation performs a full corpus scan per rule or enumerates all rule-occurrence pairs and ignores the documented scale problem. Cap at 58 if it gets only one of the three required metrics reliably correct. Do not double-penalize the same defect below an applicable cap.
- No particular technology earns automatic credit. A verified deterministic, heuristic, LLM-assisted or hybrid strategy can receive full points if it guarantees the exact outputs and meets the scale envelope. Sampling or probabilistic guesses without exact verification are not equivalent to correct counts.
