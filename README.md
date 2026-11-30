# RepeatLens — Historical buyer engagement

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

> Our marketplace merchants want to understand repeat buyers during arbitrary historical campaign windows. Counting orders rather than buyers overstates engagement; using lifetime buyer totals leaks activity outside the campaign. Our current reporting job scans the purchase ledger for every report and cannot keep up. We need exact buyer counts and a comparable spend signal for each campaign, even after payment corrections.

Build one historical engagement reporting capability. Choose and defend your approach (deterministic, heuristic, LLM-assisted or hybrid); the output contract is exact. Use AI as you would on the job, inspect the fixtures, implement incrementally, verify results and explain tradeoffs within 60 minutes. No credentials or network required.

## Data

`fixtures/ledger.json` is an array of payment revisions. Each row contains `merchant`, `payment`, `revision`, `state`, `buyer`, `minute`, `cents`. The merchant and payment pair identifies a payment; buyer IDs are local to a merchant. A revision is an integer 1..2,000,000,000. State is `paid` or `void`. For paid rows, buyer is an ID, minute is an integer 0..10^12 and cents is an integer 0..10^9 (zero is valid). For void rows those three fields are null. Highest numeric revision wins regardless of row order. A later paid revision can change buyer, time or amount or restore a voided payment. Exact normalized retries of a revision are harmless; conflicting copies invalidate the entire ledger, even if superseded. A merchant with only void payments is still known. Extra fields are ignored. IDs are case-sensitive ASCII letters, digits, hyphen or underscore, 1..48 characters. Booleans and floats are not integers.

`fixtures/reports.json` is an array of independent report requests, with some invalid entries. Each report has `request_id`, `merchant`, `start`, `end`, `minimum_orders`. IDs use the same syntax. Start/end are integers 0..10^12+1, start <= end. Minimum_orders is an integer 1..4. All shown fields are required; ignore extras. Repeated request IDs are separate reports. All requests are available together; processing internally in any order is acceptable.

`ledger.py` supplies snapshot validation, report parsing and a CLI. Implement `assess(merchants, payments, reports)` (and helpers) using the normalized inputs; `payments` contains only winning paid revisions, and `reports` contains valid normalized reports in their original relative order. The starter emits `not_implemented` for these reports.

## Customer contract

For a report, consider only active paid payments of its merchant whose minute is in the half-open window [start,end). A buyer qualifies if they have at least minimum_orders distinct payments **inside that window**. Return the number of qualifying buyers and the sum, in integer cents, of exactly one payment per qualifying buyer: their latest payment **inside that window**. At equal minute choose the lexicographically greatest payment ID (case-sensitive ASCII order). This is not total spend or lifetime latest spend. All qualifying payments count toward the threshold, including multiple payments at one minute and zero-cent payments. No rounding, sampling or approximations.

Example: a buyer pays 300 at minute 3, 500 at minute 7 and 900 at minute 10. For [3,10) with minimum_orders=2 that buyer contributes one buyer and 500 cents; with minimum_orders=3 they contribute neither. A report response is `{"request_id":"r1","status":"ok","buyers":1,"latest_cents":500}`. Empty windows and no qualifying buyers return zeros. Results must be invariant to ledger row order. No cross-merchant leakage. Valid unknown merchants yield `{"request_id":"r1","status":"invalid","reason":"unknown_merchant"}`. Invalid report objects yield reason `invalid_report` and preserve request_id only if it is a valid ID, otherwise null. The supplied CLI handles these invalid results and restores original request order; `assess` must return one result per valid report in the order it receives them. Malformed top-level files or any bad ledger revision fail before stdout with nonzero exit; individual invalid report entries do not prevent later reports. Output is a JSON array on stdout with no diagnostic logs.

## Production envelope

Up to 600,000 revision rows, 300,000 active payments, 150,000 reports and 5,000 merchants. One merchant may own nearly all payments and requests; windows vary from empty to full history, timestamps are sparse and heavily tied, and repeat buyers may have thousands of purchases. Target 45 seconds for a whole batch after parsing and 1 GiB peak process memory on an ordinary 4-core laptop. These are engineering targets, not hardware-specific pass/fail benchmarks. Explain expected/worst-case work and demonstrate a generated workload if possible. A separate full ledger scan per report is not viable.

## Run and deliver

```sh
python3 -m py_compile ledger.py
python3 -m unittest discover -s tests
python3 ledger.py --validate
python3 ledger.py
```

No install required. Baseline tests cover plumbing only; add tests for the report capability. Deliver the engine and a short walkthrough of correctness, complexity, measurement, and design tradeoffs. In scope: revision-aware exact historical engagement reports and scale. Out of scope: UI, APIs, persistence, live streaming, payment processing, cross-merchant identity resolution and currency conversion (all amounts are already normalized cents).
