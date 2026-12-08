# POST-PRACTICE ONLY — VeilRoom grading rubric

Total: 100 points. Score observed behavior and code, not promises. Award partial credit per item. Do not count a check twice within a category.

| Area | Points | Evidence |
|---|---:|---|
| Functional domain correctness | 30 | 12: correct byte/scalar/UTF-16 coordinate conversion with character boundaries; 8: exact anchor validation and decision semantics; 6: transitive overlap handling, stable provenance and adjacency behavior; 4: byte-preserving output and no mutation. |
| Backend and API contract | 20 | 6: scoped preview response with correct shapes/status; 6: authoritative release with exact bytes, content type, attachment and revision validation; 5: consistent revision check and snapshot during edits; 3: errors contain no confidential snippets and blocked output is absent. |
| Frontend workflow | 18 | 6: ready/blocked panel and meaningful preview; 5: actual server download only for reviewed revision, no error body; 7: selection/revision/async invalidation, retry/conflict recovery and usable feedback. |
| Integration and regression | 8 | 4: existing review/search/isolation behavior preserved; 4: demonstrated end-to-end flow with mixed units and revision changes. |
| Edge cases and scale | 12 | 6: adversarial Unicode, duplicate/overlapping/adjacent/empty ranges, precedence and no accepted findings; 4: efficient handling of large text and many findings; 2: deterministic outputs independent of fixture order. |
| Tests | 7 | 4: meaningful domain tests of tricky ranges/blockers and exact text; 3: HTTP tests including stale and blocked releases and isolation. |
| Code quality | 3 | Clear responsibilities, shared business rules, readable types, safe errors, minimal unnecessary changes. |
| Verification and walkthrough | 2 | Runs checks, demonstrates failures as well as success, explains tradeoffs and unfinished work. |
| **Total** | **100** | |

## Scoring gates
- Happy-path-only implementation, missing Unicode boundary validation or stale safety: maximum 60.
- Any blocked/stale release that returns transcript content, or release using unreviewed original content: maximum 45, regardless of polish.
- Backend only or UI-only mock: maximum 65. Do not award points for unimplemented behavior.
- A defensible different architecture earns full credit if observed behavior and scale are equivalent. No specific framework required.
