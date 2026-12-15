# POST-PRACTICE ONLY — Interviewer notes

## Intended solution outline
This is a full-stack analytics contract, not a statistical experiment-design question. The key is the distinction between raw delivery, logical event, account, experiment cohort and eligibility denominator. Validate canonical dates and as-of, including real calendar days and a bounded date range. Read the workspace revision, configured arms and active events within the same snapshot. The starter serializes all requests on one connection; preserve that guarantee or explicitly use a consistent transaction if changing concurrency.

A straightforward implementation selects active rows for the workspace with at < asOf, deduplicates by logical eventId, groups by account, then sorts exposures of the chosen experiment by (at,eventId). Select the first exposure BEFORE applying cohort dates. For each included account, compute the seven-day window in UTC; look for later differently assigned exposures and any activation inside the window. Classify crossover first, maturity second, activation third. Accumulate counts for all configured arms, then compute rates from eligible accounts only. Reuse this same domain result for report JSON and CSV (standard csv.writer, text buffer, explicit attachment response). A matching export revision is necessary; stale requests return 409 without a CSV body. Never expose another workspace's rows. No need to retain snapshots across revisions.

Expected complexity: O(D log D + A log A) time and O(D + A) space for D deliveries, A cohort accounts, using one scoped fetch and grouped sorting; sorting only per-account groups may be cheaper. Another valid approach uses SQL CTEs with distinct logical events, window functions for first exposure and grouped flags; verify plans and avoid correlated full scans (indexes where appropriate). In either case avoid fetching all rows separately for each account. The performance target is for the report, not an obligation to redesign the raw log.

## What the data should reveal
For north/welcome, start=2026-12-01, end=2026-12-10, asOf=2026-12-10T12:00:00Z, revision 4:
- acme / A / 2026-12-01T09:00:00Z / converted (duplicate exposure plus activation exactly at start)
- cedar / A / 2026-12-02T10:00:00Z / excluded (e05 beats e06 despite file order; same timestamp crossover)
- delta / B / 2026-12-02T00:00:00Z / not_converted (activation exactly at window end)
- elm / B / 2026-12-08T09:00:00Z / pending (even with observed activation)
- fir / A / 2026-12-03T00:00:00Z / not_converted (activation withdrawn, other experiment irrelevant, crossover at window end)
- birch is not in the cohort: first exposure predates start.
A: cohort 3, excluded 1, pending 0, eligible 2, converted 1, rateBps 5000.
B: cohort 2, excluded 0, pending 1, eligible 1, converted 0, rateBps 0.
C: all counts zero, rateBps null.
Withdrawing d01 alone keeps acme in A; withdrawing both d01 and d02 removes acme from cohort, not just conversion. Restoring d13 changes fir to converted. No-op restore of an active delivery does not increment revision. South's acme is independent.

## Hidden checks
1. Reverse delivery input order; report/CSV unchanged. Duplicate one exposure or activation many times; same result. Withdraw one of two copies versus both.
2. First exposure just before start and later in-range exposure: absent. First exactly start included; first exactly end absent. Earliest exposure of another experiment irrelevant.
3. Equal-time distinct exposure IDs, with later array element winning. Crossover at same timestamp after first by eventId excludes; crossover exactly window end does not. Same-arm repeated exposures do not restart the window.
4. Activation before exposure, at exposure, one second before end, at end; repeated activations. Check converted vs pending when asOf is one second before maturity or exactly maturity. Crossover before asOf excludes even if converted or pending; at asOf is not observed.
5. Empty experiment cohort and an unused configured arm both return zeros and null rate. Eligible 3, converted 1 yields 3333 bps. Invariants cohort=excluded+pending+eligible and converted<=eligible.
6. Invalid calendar day, noncanonical timestamp, reversed range, range >90 days, asOf before end, unknown experiment/workspace, malformed revision. Cross-workspace duplicate IDs never leak.
7. Generate CSV for same filters/revision, parse with a real CSV parser and compare statuses and totals. Inject account containing comma, quote or newline (ASCII) and verify quoting and order. No-op correction preserves valid export; real correction invalidates it. Check 409 contains current revision and not a CSV attachment. New report and export after correction reconcile.
8. UI simulate report A delayed, report B returns first; A must not replace B. Change workspace/filters during download, change and revert inputs, and overlap requests with identical inputs. Failure retains filters, does not download JSON. A successful local correction invalidates current report. Two tabs demonstrate remote conflict.
9. Generate synthetic 200k deliveries with one hot account, many duplicates and 50k accounts. Measure elapsed time and memory. Look for N+1 queries or scanning all events for every account.
10. Raw log remains raw, search still returns duplicate deliveries, revision and no-op tests still pass.

## Likely AI-agent failure modes
Filtering by dates before choosing first exposure; grouping by delivery ID instead of logical event ID; treating inactive copies as canceling active ones; conflating event and ingestion order; using latest exposure/last arm; counting early activation as conversion or including immature accounts in denominator; treating timestamp end as inclusive; floating-point percent rounding; dropping empty arms; generating CSV in browser from aggregate data or using separate calculation with inconsistent rules; checking revision only on report; accidentally downloading JSON conflict; resetting form input after failure; guarding only by current workspace rather than request generation; replacing the existing raw log with deduped report data.

## Recommended prioritization (60 minutes)
0–8 inspect the fixture, model and HTTP/UI contracts; confirm business invariants. 8–30 implement and test shared cohort computation and validated report API. 30–40 export with revision and matching rows. 40–52 wire simple UI, request invalidation and correction behavior. 52–60 run regression checks, demonstrate boundary and competing-tab behavior, explain gaps. Flexible ordering is fine; mathematically correct report plus usable workflow outranks visual polish.

## Walkthrough inspection
Ask the candidate to trace birch, cedar, delta and elm using their actual implementation. Show how duplicate withdrawal changes active logical events. Ask where the snapshot boundary lives, what revision covers, and why export is consistent. Inspect SQL parameterization, date parsing, rate calculation and CSV quoting. Verify browser handles late requests after changing inputs back and stale export. Have the candidate describe actual evidence from tests, runtime cost and what would change with durable ingestion or multi-process hosting.
