# GRADING RUBRIC — POST-PRACTICE ONLY

Score demonstrated behavior, not promises. Accept equivalent designs and route-internal structures. Total: 100.

| Area | Points | Full-credit evidence |
|---|---:|---|
| Dispatch workflow | 22 | (5) schema/limits/visibility; (7) all-or-nothing eligibility and exclusive reservation; (5) exact state/revisions, custody unchanged; (5) list/detail contract and deterministic IDs/order. |
| Receipt business logic | 22 | (6) normalization and manifest-only match; (5) distinct-specimen ambiguity precedence and duplicates; (6) exact received/missing custody, release and revisions including empty receipt; (5) immutable row/receipt details and validation. |
| Consistency and retry | 16 | (6) atomic read-check-write against shared lock, including notes; (6) exact historical successful replay, key scope and canonical request comparison; (4) stale/closed and changed-key conflict, failed keys reusable. |
| Frontend | 18 | (5) usable station/selection and dispatch; (5) receive and receipt display; (4) explicit retry, same key/payload and useful conflict handling; (4) contextual loading, stale-response suppression and inventory refresh. |
| Integration and regressions | 8 | (4) real browser-to-API contract, correct statuses; (4) existing inventory search, note edits, revisions and lab isolation remain intact. |
| Tests and verification | 9 | (4) focused domain tests for adversarial fixtures; (3) HTTP/concurrency/retry tests; (2) actual commands and demonstrated end-to-end behavior. |
| Code quality and walkthrough | 5 | (2) clear boundaries and readable code; (2) explanation of invariants, complexity and tradeoffs; (1) candid scope/limitations. |
| Total | 100 | |

Use proportional partial credit for each subcriterion. Cap at 60 if the implementation is happy-path only and ignores atomic reservations, ambiguity or replay. Cap at 45 if it can move unverified specimens or corrupt custody on a failed batch; cap at 55 if there is no working integrated UI. Apply the lowest relevant cap, not additional arbitrary deductions. An unfinished but correct vertical slice can earn partial credit; do not give points for code that was not exercised or inspected.
