# GRADING RUBRIC — POST-PRACTICE ONLY

Score out of 100. Give partial credit for demonstrated behavior, not claims. A happy-path-only implementation is capped at 60; a disconnected UI or hard-coded fixture solution is capped at 55. Do not deduct twice for the same defect within a category.

| Category | Points | Evidence |
|---|---:|---|
| Functional quote correctness | 24 | 8 correct percent/bundle and per-SKU winner; 10 comparison of allowed outcomes, exclusive behavior and net/gross thresholds; 6 exact totals, stable tie policy and consistent breakdown. |
| Backend/domain behavior | 18 | 7 complete request and date/quantity validation; 5 authoritative active product prices and combined quantities; 4 read-only revision check and coherent snapshot; 2 bounded, sensible work at stated scale. |
| Frontend behavior | 16 | 7 accessible working quote controls and complete breakdown; 4 invalidation on basket/date/coupon/catalog edits; 5 pending/error/retry state, preserving basket and flagging unavailable items. |
| Integration | 10 | 5 API contract and browser round trip; 3 structured HTTP errors and 409 reload; 2 preserves existing catalog and basket behavior. |
| Edge cases | 16 | 4 date boundaries and coupon eligibility; 4 duplicates, quantities, free/inactive products; 4 threshold/cap/zero discount and ties; 4 late responses and stale price changes. |
| Tests | 8 | 4 meaningful pricing/domain assertions; 2 API or revision assertions; 2 frontend race/recovery verification (automated or reproducible manual script). |
| Code quality | 4 | Clear boundaries, typed/validated data, no fixture-specific logic, maintainable names. |
| Verification and debugging | 4 | Runs starter and new tests, demonstrates behavior, explains tradeoffs and acknowledges incomplete work. |
| **Total** | **100** | |

A credible 60-minute submission may be imperfect in frontend polish or automated race tests, but must calculate correct server-owned totals and demonstrate the end-to-end path. A solution that chooses the largest nominal discount without reconciling exclusive outcomes is not fully correct.
