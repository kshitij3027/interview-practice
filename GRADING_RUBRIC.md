# Grading rubric — POST-PRACTICE ONLY

Score demonstrated behavior, not volume of generated code. Award partial points within each item. Total: **100 points**.

| Category | Points | Evidence |
| --- | ---: | --- |
| End-to-end functional delivery | 15 | Working SLA queue from team/time controls to real server results (8); correct visible values and statuses (7). |
| Backend/domain correctness | 25 | Correct local-calendar weekday and override selection (6); UTC conversion and actual minute arithmetic including DST (6); clipping to opening/response/review cutoff (5); exact earliest threshold attainment and remaining minutes (8). |
| Edge cases and invariants | 20 | Union of overlapping, repeated and open-ended holds (7); future events and exact boundaries (5); status precedence including late response and breached pause (4); unknown team, strict date validation and no mutation (4). |
| Frontend behavior | 15 | Status filter and deterministic priority sorting after search (5); clear current/loading/error states and preserved inputs (5); ignores late responses and supports retry (5). |
| Integration and regression safety | 10 | Team-local identity and stable API contract (4); note revision behavior and refresh after edit (4); existing search and data view preserved (2). |
| Tests and verification | 8 | Focused meaningful unit cases (4); API or UI integration and reproduction of a tricky bug (4). |
| Code quality and scalability | 5 | Reasonable decomposition, bounded interval/day processing, avoids minute-per-ticket loops and needless timezone work. |
| Walkthrough and tradeoffs | 2 | Explains semantics, limitations, and what was verified. |
| **Total** | **100** | |

A happy-path-only solution that skips substantive hold/DST/boundary or stale-response behavior is capped at 60. Backend-only work without an integrated UI is capped at 60. Incorrectly reporting a known breached ticket as on time is a critical defect. Do not double-penalize the same defect within the raw score; apply caps after totaling. No requirement to match the outline exactly.
