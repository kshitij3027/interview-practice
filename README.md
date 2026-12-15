# TrialPulse — activation cohort report

## Context
A SaaS growth team measures whether onboarding experiments produce activated accounts. Vendor telemetry arrives late, may be delivered repeatedly, and can be withdrawn by an operator.

## Existing behavior
The working SQLite-backed browser console lists workspaces and experiments, searches raw event deliveries, and lets staff withdraw or restore a delivery using the workspace revision. No-op updates leave the revision unchanged. The raw log intentionally includes withdrawn and duplicate deliveries. Keep this behavior and workspace isolation. The database is seeded in memory at process startup.

## Customer problem
The growth team currently counts raw events in spreadsheets, inflating rates and mixing incomplete cohorts with mature ones. They need a defensible seven-day activation report and a matching account-level CSV for audit, even when another operator corrects telemetry.

## Primary feature request
Add a report panel to the existing console: select an experiment, exposure-date range and as-of timestamp, calculate activation cohorts on the server, display per-arm results and download the matching account-level audit CSV. The report does not exist yet.

## Supplied data
`fixtures/data.json` contains workspaces, experiment arms and deliveries. Each delivery has a workspace-local `id`, logical `eventId`, account, UTC `at` (YYYY-MM-DDTHH:MM:SSZ), kind (`exposure` or `activation`), experiment and arm (null for activation), and `active` boolean. Multiple deliveries of one logical event have identical payloads apart from delivery ID/active. All supplied payloads are valid, IDs are ASCII, and account/event IDs may repeat across workspaces. An activation is account-wide, not tied to an experiment. Array order has no meaning. The raw log is not a deduplicated event stream.

## Acceptance criteria
1. Add GET `/api/report?workspace=...&experiment=...&start=...&end=...&asOf=...`. Start/end are valid UTC calendar dates, start inclusive/end exclusive, start < end, at most 90 days; asOf is a valid canonical UTC timestamp at or after end midnight. Reject malformed filters with 400, invisible workspace/experiment with 404. Return the workspace revision and one row for every configured arm, sorted by ASCII arm ID. Read-only; use one consistent workspace snapshot.
2. Only active deliveries count; collapse deliveries of the same logical event into one (one active copy suffices). Ignore events at or after asOf. For each account, its first exposure to the selected experiment across all history determines arm and cohort timestamp; compare by at then ASCII eventId. Only include accounts whose first exposure is in [start midnight,end midnight). Do not reassign accounts to later exposures or count exposures from another experiment. Accounts with no exposure are not a cohort.
3. Observation window is [first exposure timestamp, first exposure + 7 days). Any exposure to a different arm of the same experiment strictly after the first exposure in (at,eventId) order and inside the observation window, before asOf, makes the account `excluded` (even if immature or activated). Otherwise if asOf < window end it is `pending`. Otherwise it is `converted` if at least one activation is inside the window, or `not_converted` if none. Activation at the start counts; at the end does not. Repeated activations never count twice. Exposures at the same time are ordered by eventId; earlier activations do not count. A crossover after the window has no effect.
4. Each arm row has `{arm,cohort,excluded,pending,eligible,converted,rateBps}`. Eligible = converted + not_converted. Cohort = excluded + pending + eligible. rateBps = floor(10000 * converted / eligible), null if eligible is zero. Include empty arms. The CSV audit has exactly header `account,arm,firstExposure,status` and one row per cohort account sorted by ASCII account, using standard CSV quoting. Add GET `/api/export` with the same filters plus positive integer `revision`; stale revision yields 409 JSON with current revision and no CSV. At matching revision the exported statuses must reconcile to the report; respond with CSV attachment. Do not trust client totals. Withdraw/restore of a delivery changes revision exactly as before; no-op edits do not invalidate reports.
5. Browser: provide filters, per-arm counts/rates (null as unavailable, not 0%), and explicit CSV download only after a successful report for current inputs. Input/workspace changes or known successful telemetry edits invalidate the old result; stale export returns a useful error and requires new report, never downloads JSON. Preserve inputs on failure and allow retry; discard late report/export responses after newer inputs or requests. Raw event search and correction remain functional. Render untrusted text safely.
6. Add focused tests and demonstrate a report and a correction in another tab. Preserve existing tests and explain unfinished work.

## Constraints
Python 3.11+ standard library (SQLite, HTTP), modern browser, Node 18+ for syntax checks only. Single local process, 200,000 deliveries/workspace, 50,000 accounts, up to 8 arms per experiment; target a report in 2 seconds locally. Avoid per-account full scans. No external service or new infrastructure. No hard-coded fixture IDs or dates. Rates are integer basis points.

## Out of scope
Statistical significance, identity stitching, time zones other than UTC, creating experiments, ingesting new deliveries, authentication, persistent storage, distributed concurrency and visual polish.

## Setup / run / test
No installation. From root:

```sh
python3 -m compileall -q store.py domain.py server.py tests
node --check web/api.mjs
node --check web/app.mjs
python3 -m unittest discover -s tests -v
python3 server.py
```
Open http://127.0.0.1:8080. Tests include live HTTP integration on an ephemeral port. Two tabs simulate competing corrections.

## Interview instruction
60 minutes, AI assistance permitted. Inspect the working app and data before coding. Implement incrementally across the stack, verify meaningful outputs and failure cases, and leave time to explain your approach, tradeoffs, testing and unfinished work. Do not replace the browser app with a CLI.
