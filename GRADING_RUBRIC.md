# POST-PRACTICE ONLY — ManifestTape grading rubric

Score out of 100. Grade the demonstrated behavior and reasoning, not the presence of a particular library or algorithm.

| Area | Points | Evidence |
|---|---:|---|
| Problem decomposition | 12 | Identifies the directed movement multiplicities, fixed endpoints, distinct station sequences, and the two independent certainty requirements; separates malformed input from impossible evidence. |
| Strategy and data structures | 17 | Chooses a defensible scalable construction, explains why it produces valid complete sequences and why the selected extremes characterize certainty; appropriate handling of counts and iteration. |
| Feasibility and reconstruction | 19 | Correct impossibility detection (5), uses all movements exactly once with correct endpoints (7), lexicographically smallest sequence (7). |
| Certainty | 18 | Correct uniqueness (6), forced prefix over all complete journeys (6), forced suffix over all complete journeys (6). |
| Scalability | 14 | Sound complexity analysis (5), avoids enumerating journeys or repeatedly rescanning the remaining evidence (5), bounded memory and nonrecursive long-path handling (4). |
| Edge cases and input contract | 8 | Parallel counts, retries, self-loops, disconnected balanced components, empty evidence, ASCII ordering, independent snapshots and immutability. |
| Verification | 6 | Adversarial tests, independent small-case oracle or invariants, and meaningful scale checks. |
| Code quality | 3 | Readable helpers, reliable CLI and no unnecessary dependencies or side effects. |
| Walkthrough | 3 | Explains design tradeoffs, AI usage, remaining limitations and a practical validation plan. |
| **Total** | **100** | |

Calibration: a happy-path or exhaustive solution that fails realistic scale and misses major edge cases is capped at 55; a correct but fundamentally unscalable implementation is capped at 60. An implementation that fabricates movements or reports certainty from sampled routes cannot receive full correctness or certainty credit. Partial credit for a correct canonical reconstruction even if certainty is unfinished. An LLM, heuristic or hybrid approach earns equal credit if its outputs are verified exactly and its cost, latency and failure modes meet the contract. A probabilistic claim about uniqueness is not an exact result. No external API is needed.
