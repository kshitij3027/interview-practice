# POST-PRACTICE ONLY — Grading rubric (100 points)

Score the submitted implementation, not its proposed future work. Award partial credit within each category. A polished happy path that ignores cohort semantics, boundary cases and stale export is capped at 60/100; unsafe cross-workspace leakage or incorrect denominator caps at 55.

| Category | Points | Full-credit evidence |
|---|---:|---|
| Functional correctness | 18 | Report and audit download run end-to-end; all arms and statuses reconcile, no existing regression. |
| Backend/domain behavior | 20 | First exposure over all history, exact logical-event deduplication, scoped queries, correctly ordered crossover, mature window and account-wide activation, integer rates. |
| Edge cases and failure semantics | 22 | Boundary timestamps, equal-time ties, duplicate withdrawal, zero denominator, empty cohorts, invalid filters, stale/no-op corrections and isolation. |
| Frontend behavior | 13 | Usable filters, readable counts and null rates, clear invalidation, retry and late-response protection. |
| Integration/API contract | 10 | Consistent revision/snapshot and audit rows; valid CSV attachment; structured failures, no client-trusted computation. |
| Tests | 9 | Focused domain and HTTP tests spanning both cohort semantics and revision conflicts; retains starter tests. |
| Code quality/scalability | 5 | Understandable shared computation, parameterized SQL, bounded work and no per-account full scans. |
| Verification/debugging | 3 | Demonstrates real outputs and a competing correction, runs checks, explains tradeoffs and gaps. |
| Total | 100 | |

Calibration: 90–100 excellent, 75–89 strong, 60–74 incomplete but credible, below 60 weak. Do not award the same point twice for one missing behavior: e.g. score the mathematical rule under domain and the specific adversarial test under edge cases.
