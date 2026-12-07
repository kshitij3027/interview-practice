# PatchScope grading rubric — POST-PRACTICE ONLY

Total: **100 points**. Grade the delivered implementation and walkthrough together, not whether it matches a particular implementation. Use the documented customer contract; do not require an undisclosed library or technique.

| Dimension | Points | Evidence |
|---|---:|---|
| Problem decomposition and data understanding | 12 | 4 identifies immutable final states and ordered edits; 4 separates release initialization from repeated comparisons; 4 identifies pagination, prefix and equality invariants. |
| Technical strategy and data representation | 20 | 8 avoids full snapshot copies; 8 avoids full scans of equal regions even for unrelated histories; 4 supports efficient bounded ordered retrieval. |
| Core correctness | 23 | 7 correct branching and parent inheritance; 6 exact set/delete/overwrite semantics; 5 correct directional differences and values; 5 lexicographic page and exact has_more. |
| Complexity and scalability | 18 | 6 sound preprocessing time and space analysis; 6 defensible output-sensitive query behavior; 6 credible memory and performance evidence or quantified analysis. |
| Edge cases and invariants | 12 | 3 independent equal/reverted states; 3 empty versus absent, repeated edits and no-op deletes; 3 literal prefix/cursor range interactions; 3 independent queries, empty roots and no mutation. |
| Verification and testing | 8 | 4 targeted tests covering tricky outputs; 2 comparison with a small independent oracle; 2 realistic scale or adversarial benchmark. |
| Code quality | 3 | Clear boundaries, readable code, reproducible setup. |
| Walkthrough and tradeoffs | 4 | Explains design, exactness guarantees, AI-generated code validation and limitations. |

**Calibration:** cap a correct-on-small-input full-copy/full-scan implementation at 58; cap a happy-path implementation ignoring snapshot semantics or pagination invariants at 50. Apply the lower cap if both apply. A candidate may deliver a good partial solution and earn substantial strategy credit, but do not award unimplemented correctness. An approximate equality method with unchecked collisions loses exactness credit. A probabilistic, heuristic, LLM or hybrid design is equally eligible for full credit if it demonstrates exactness, bounded resources and reliable reproducibility; using an LLM is not independently worth points. No hardcoded fixture answers.

Suggested bands: 90–100 strong hire; 75–89 credible solution with manageable gaps; 60–74 substantial progress but material limitations; below 60 incomplete for production constraints. Judge measured performance in context of hardware and output volume.
