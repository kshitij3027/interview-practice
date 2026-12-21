# GRADING RUBRIC — CaseMesh

**POST-PRACTICE ONLY — 100 points**

Score observable behavior and the candidate's explanation, not whether they used a particular named algorithm or AI tool. Award partial credit within each row only for demonstrated work. Do not require every optimization to be implemented in the hour if the candidate has an honest, concrete remaining plan.

| Category | Points | Evidence |
|---|---:|---|
| Problem decomposition | 12 | 5 for modeling time-specific groups from independent evidence; 4 for separating input identity, evidence lifetime and query identity; 3 for choosing a focused deliverable and stating invariants before coding. |
| Algorithm/data-structure choice | 20 | 8 for a sound way to reuse work across historical times with deletions; 7 for efficient component queries and aggregate maintenance; 5 for a coherent implementation of time isolation and restoration, or an equally defensible design. |
| Functional correctness | 24 | 8 for exact direct/transitive membership; 5 for exact distinct case counts; 5 for exact effort and representative; 3 for peer membership including self; 3 for output order, shape and repeated request IDs. |
| Complexity/scalability | 16 | 6 for subquadratic time under the actual envelope; 4 for sparse time handling and repeated timestamps; 3 for bounded memory and safe numeric representation; 3 for measured representative scale or a reproducible benchmark and candid analysis. |
| Edge cases | 12 | 3 for start/end boundary and open-ended links; 3 for parallel evidence, reversed retries and conflicts; 3 for cycles, redundant/self links and aggregate restoration; 3 for disconnected groups, empty queries and shuffled inputs. |
| Verification/testing | 8 | 3 for existing baseline remaining green; 3 for focused regressions or independent small-case oracle; 2 for interpreting observed outputs rather than trusting generated code. |
| Code quality | 4 | Readable interfaces, appropriate state ownership, no input mutation, maintainable error behavior. |
| Walkthrough and tradeoffs | 4 | Explains why the design is correct, what dominates runtime/memory, alternatives, and remaining gaps. |
| **Total** | **100** | |

## Calibration and caps

- 90–100: credible scalable implementation, exact results, strong adversarial verification and explanation.
- 75–89: sound architecture and most correctness, some bounded gaps in edge coverage or performance.
- 60–74: partial working implementation with meaningful progress and a credible route to finishing.
- 0–59: significant gaps. A per-query full rebuild or happy-path-only implementation that ignores deletions, parallel evidence, or the production envelope is capped at 55, even if it passes small fixtures. A merely described scalable approach with no working core is capped at 60.
- Never grant scale-test points for generating or parsing a large input alone. No extra credit beyond 100. AI-generated code is acceptable; inability to explain or verify it loses the corresponding points.
