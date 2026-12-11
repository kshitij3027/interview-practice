# POST-PRACTICE ONLY — Grading rubric (100 points)

Do not open before finishing the exercise. Award partial credit based on behavior, evidence and walkthrough, not the amount of generated code.

| Area | Points | Full-credit standard |
|---|---:|---|
| Problem decomposition | 10 | Separates physical footprint from actual reclamation, explains reference ownership, retention and independent hypothetical deletions; identifies scale and forest constraints before coding. |
| Algorithm / data-structure choice | 20 | Uses a defensible shared computation across the hierarchy; explains why it works for both metrics, including cross-root references. Avoids per-folder scans or copying all descendant data. |
| Functional correctness | 25 | Exact distinct blob counts and weighted byte totals (10); exact all-reference containment and hold semantics (11); sorted complete report and nonmutation (4). |
| Complexity and scalability | 15 | Correct complexity bounds (6), deep hierarchy and high-fanout handling (4), representative scale run with measured time/memory and honest analysis (5). |
| Edge cases | 15 | Cross-root and ancestor/descendant sharing (4), duplicate file references and delivery retries (3), held/orphan/zero-byte blobs (4), empty forest/subtrees and large totals (2), preserves invalid-input behavior (2). |
| Verification and testing | 8 | Independent small oracle or hand-calculated cases (3), adversarial or randomized checks (3), runs baseline and CLI (2). |
| Code quality | 4 | Clear ownership of state, focused helpers, understandable output construction, no unnecessary dependencies. |
| Walkthrough and tradeoffs | 3 | Explains invariants, alternatives, failure modes and unfinished work without relying on AI output as proof. |
| **Total** | **100** | |

Calibration: 90–100 exceptional; 75–89 strong; 60–74 meaningful partial; below 60 insufficient. Cap a happy-path-only or per-folder brute-force solution that ignores scale at 55 even if all tiny fixture rows happen to be correct. Cap a solution that confuses footprint with reclaimable bytes or can falsely report held/shared content as reclaimable at 60. Do not deduct merely for using AI or for choosing a different exact approach. Judge timings in context; require measured evidence or a candid limitation, not a hardware-independent guarantee.
