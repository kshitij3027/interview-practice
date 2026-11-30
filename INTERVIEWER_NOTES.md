# POST-PRACTICE ONLY — RepeatLens

Do not read before attempting the exercise.

## Underlying structure and a strong approach

This is an offline range aggregation problem with a small variable occurrence threshold and weights tied to the latest occurrence. Normalize revisions once (starter does this), then partition payments and reports by merchant. Within each merchant order payments by (minute, payment ID), and assign positions 1..n. A report corresponds to position interval [L,R] where L is the first position with minute >= start and R is the count of positions with minute < end. Empty intervals return zero.

Process reports in increasing R (retain original ordinal, not request ID). Sweep payments up to R. For each buyer retain its most recent four positions and the latest amount. For each k=1..4, keep two Fenwick trees or equivalent range-sum structures: at the buyer's kth most recent position place count 1 and the amount of its most recent payment; if fewer than k occurrences exist, place nothing. Before appending a payment remove the old contribution for each available k, then add the new contribution at its new position using the new latest amount. Positions are distinct even for equal-minute purchases. For threshold k query suffix [L,n] (equivalently [L,R]) of its count and amount structures. The kth most recent occurrence is >=L iff the buyer appears at least k times in the window. Its most recent payment is then necessarily also within the window. This proves both metrics and avoids double counting. The amount at a kth position is NOT the amount of that kth payment. All updates apply even when the amount is zero. Never process a partial equal-minute group for a report boundary.

For K=4, N active payments and Q valid reports, sorting is O(N log N + Q log Q) worst case; boundary lookups and sweep are O((KN+Q) log N), with O(KN+Q) working space worst case in addition to normalized input. Per-merchant processing allows reuse of arrays. Compact signed 64-bit storage suffices (max sum 3e14 cents); Python ints also exact. Using reverse sweep or equivalent segment trees is fine with a correct invariant. Pre-sort only by end and use binary search for start; grouping reports by k and doing separate sweeps is equally valid. An offline Mo's algorithm with per-buyer deques/counters and aggregate counts/weights for each threshold can be defensible if complexity and constants meet constraints. A carefully justified database or compiled implementation is acceptable; a naive SQL join/range scan is not. A small brute-force implementation makes a useful oracle but not the final scaled engine. An LLM may help develop the exact logic; model calls per report or estimated counts do not meet the requirements.

## Hidden checks (manual or automate separately)

1. Fixture valid responses in relative order, as (buyers,latest_cents): (2,950), (1,900), (1,500), (1,450), (1,3000), (0,0), (0,0), (4,1000001350), (3,950). Invalid entries remain in their original slots.
2. A buyer with five payments and a threshold of four: slide the start across the second oldest payment, then the third; verify contribution disappears precisely when fewer than four remain. Vary end before/at/after latest, include later payments outside window.
3. Several distinct payment IDs at one minute, including P2 and P10, verify lexical rather than numeric tie-breaking and threshold counts. A latest zero-cent payment still contributes buyer count.
4. Reorder ledger revisions and query rows, including duplicate request IDs with different windows; verify results by ordinal. Same buyer/payment IDs in different merchants cannot interfere.
5. Voided and subsequently restored payments, revisions changing buyer/time/amount, conflicting obsolete revision, unknown merchant and a void-only known merchant.
6. Empty window, no active payments, k greater than number in range, timestamp 10^12, end 10^12+1, sums above 32-bit range; ensure no floats.
7. Generate tiny random ledgers with tied timestamps; compare all four thresholds over all endpoint pairs to a simple oracle grouping window payments by buyer and selecting max(minute,payment). Include permutations and duplicated revision rows.
8. Generate a skewed merchant with 300k active payments, 150k varied reports, a handful of heavily repeated buyers plus many one-time buyers, sparse minutes, and interleaved thresholds. Measure runtime and peak RSS, compare selected windows to oracle. Do not require hardware-specific times on an interviewer laptop; inspect complexity.
9. Invalid report types (bool, float, null, missing), bad catalog and duplicate IDs; preserve atomic failure and per-report validation already provided by starter.

## What to watch for

Candidate should discover that the latest global payment is not necessarily the latest within a report, that payment IDs are scoped by merchant, and that both the threshold and weight must be evaluated against the same historical window. Fixture P2 changes buyer/time/amount; P6 is void; P7 is restored; P8 is duplicated. P10 sorts before P2. SEA is known but empty. The dataset intentionally includes repeated request IDs and invalid entries.

Common AI failures: a prefix subtraction of distinct counts (not additive), summing the kth payment instead of the latest, using lifetime counts, counting a buyer multiple times, sorting ties numerically, using inclusive end, using request IDs as result keys, rescanning per report, allocating arrays indexed by raw minute, failing to remove stale weights when a buyer purchases again, and testing only k=1. A shallow generated implementation can look plausible on the first report while failing most hidden checks.

## 60-minute prioritization

0–8: inspect data/contract, clarify merchant and time boundaries. 8–18: write small examples and choose representation; articulate the per-buyer invariant. 18–40: implement core batch computation and preserve order. 40–52: differential tests, boundaries, ties and thresholds. 52–60: scale smoke test and walkthrough; disclose limitations. In walkthrough ask what happens when a buyer's third or fifth purchase arrives, why the contribution position and amount differ, how duplicate IDs are handled, how sorting cost/memory changes with skew, and what the candidate verified after accepting generated code.
