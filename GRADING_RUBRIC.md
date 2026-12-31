# POST-PRACTICE ONLY — Grading rubric (100 points)

Score observed behavior, not code volume or UI polish. A happy-path-only implementation is capped at 60/100; any approval path that can approve an unreviewed or stale revision is capped at 60 even if other parts work.

| Category | Points | Full-credit evidence |
|---|---:|---|
| Functional correctness | 20 | Complete change rows and approval workflow from saved draft; exact before/after, sorted IDs and kind order; clear no-change behavior. |
| Backend/domain semantics | 18 | Identity across screens and repeated assets; relative ranks computed correctly; combined moved/edited and reordered/edited; linear scans plus sorting; immutable data. |
| Edge cases and safety | 22 | Add/remove rank shifts (4), cross-screen rank exclusions (4), stale/no-op/reverted draft revisions (5), complete unique approval IDs and empty review (4), atomic save/approve and campaign isolation (5). |
| Frontend behavior | 13 | Readable rows and individual confirmations (5), dirty draft and review revision gating (3), resets on real save, empty/approved state and retry (3), late responses and draft preservation (2). |
| Integration/API contract | 9 | Server owns change semantics and approval, compatible endpoints and useful HTTP errors. |
| Tests | 10 | Targeted domain checks (4), approval revision and malformed cases (4), meaningful regression or UI verification (2). |
| Code quality | 5 | Maintainable boundaries, explicit data representation, no excessive complexity. |
| Verification/debugging | 3 | Ran baseline and feature checks, demonstrated competing edits and explained remaining gaps. |
| **Total** | **100** | |

Award partial credit proportionally within each category. No points for speculative claims without code or demonstration. 90+ exceptional; 75–89 strong; 61–74 incomplete but substantive; 60 or below unsafe or happy-path only.
