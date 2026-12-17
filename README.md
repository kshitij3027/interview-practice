# ClockDesk — support response clock

## Context
A B2B support team promises a first-response SLA measured in staffed minutes, not wall-clock time. Customers span different office calendars. Waiting for customer information pauses the clock.

## Existing behavior
The console lists tickets by team, searches subjects/IDs, and edits internal notes using ticket revisions. The API exposes raw ticket records and team calendars. Note edits are workspace-scoped, increment the ticket revision only on change, and do not alter the ticket history. State is stored in a local JSON file and survives refresh; reset it by deleting `.runtime/state.json` when the server is stopped.

## Customer problem
Agents cannot tell which tickets are approaching a response breach. Wall-clock age is misleading over weekends, holidays, daylight-saving changes and overlapping holds from separate systems.

## Primary feature request
Add a live SLA queue view to the existing console, with server-computed response-clock status for each ticket at an operator-selected review instant and a filter/sort that helps agents prioritize overdue work. This feature is not implemented.

## Supplied data
`fixtures/desk.json` defines teams and tickets. Team IDs are unique; ticket IDs are unique only within a team. Each team has an IANA timezone, weekday windows (`1` Monday through `7` Sunday), and date overrides keyed by local `YYYY-MM-DD`. A window is `[start,end]` in local `HH:MM`; multiple non-overlapping windows may exist per day. Overrides replace the entire weekday schedule, including an empty array for closure. Windows are half-open, within one day, and their endpoints never fall in ambiguous/nonexistent local clock times. A ticket has `openedAt`, `firstResponseAt` (nullable), `budgetMinutes`, `holds` (each `{start,end}`, end nullable), `subject`, `note` and `revision`. All event instants are canonical UTC `YYYY-MM-DDTHH:MM:SSZ` on minute boundaries; holds may overlap, repeat, extend outside ticket lifetime or appear unordered. Budgets are positive integers; data is otherwise valid. An open-ended hold means the hold is still in effect. No other event type pauses the clock.

## Acceptance criteria
1. Add `GET /api/sla?team=...&asOf=...`. Require a real canonical UTC minute-aligned instant, in 2025–2027 inclusive (reject invalid with JSON 400); unknown team returns 404. Return `{team,asOf,rows}` with one row for every ticket opened at or before asOf in that team, sorted by ASCII ticket ID. Each row includes `id,revision,elapsedMinutes,remainingMinutes,status,breachedAt`. Read-only; no note or state changes.
2. Count actual staffed elapsed minutes between opening and the earlier of first response (if at/before asOf) and asOf. Convert each local calendar window to UTC using its date-specific timezone offset; count only its intersection with the ticket lifetime. Subtract time covered by ANY hold, clipped to that same interval and staffed time; overlapping/duplicate holds must never subtract twice. A hold ending at the review instant is no longer active. All ranges are half-open. A response or hold beginning in the future must not affect the current report. A ticket opened exactly at asOf has zero elapsed time.
3. `remainingMinutes = max(0,budgetMinutes-elapsedMinutes)`. `breachedAt` is the earliest UTC instant the cumulative staffed, unheld time reached the budget, or null if it never did by the evaluation cutoff. Reaching the budget exactly counts as a breach, including at a shift end or at a response instant. Never move an already attained breach timestamp forward because of a later pause, overnight closure or response.
4. Status precedence: if a first response occurred by asOf, `responded_late` when breached, otherwise `responded_on_time`. Else if breached, `breached`; else if any hold contains asOf, `paused`; else `running` (even outside staffed hours). Return timestamps in canonical UTC format. No forecasting of future breaches is required.
5. Browser: add a review-time input (explicit UTC), refresh action, status filter and SLA priority sort: breached, running, paused, responded_late, responded_on_time; within status order by remaining minutes ascending, then ASCII ID ascending. Show elapsed, remaining, status and breach time beside ticket data. Search still applies to ticket subject/ID and note edits remain functional. Status filtering/priority sorting must apply to the currently searched rows, not change the administrative ticket data. A team or review-time change must invalidate old metrics immediately; while loading or on failure do not label old results as current. Provide a visible retry preserving the selected review instant and search. Late success/error responses for an older team/time or superseded refresh cannot overwrite newer state. After note edit, refresh ticket and SLA data or explicitly mark metrics unavailable until refreshed.
6. Add tests covering clock calculation and API behavior. Demonstrate the UI and explain how you verified tricky calendar and interval boundaries.

## Constraints
PHP 8.2+ with built-in DateTime timezone support, browser ES modules, no packages required. One local PHP server process. Up to 5,000 tickets per team, 30 holds per ticket, 90 calendar days between opening and cutoff (fixtures are smaller; production ticket openings are within this bound). Target a report under 2 seconds locally on representative data; avoid scanning every minute of every ticket. You may change existing interfaces if current behavior is preserved. Use minute precision and actual elapsed time, not assumed 24-hour local days.

## Out of scope
Authentication, calendar editing, outbound notifications, multi-process writes, pagination, future deadline forecasts and second-resolution events.

## Setup / run / test
From repo root:

```sh
php tests/build.php
php tests/domain.php
php tests/http.php
php -S 127.0.0.1:8080 -t public public/router.php
```

Open http://127.0.0.1:8080. The HTTP test starts its own temporary server and state file. No dependency installation is required; Node 18+ is used only for the JS syntax check in the build script.

## 60-minute AI-assisted interview
You have 60 minutes. AI assistants are permitted. Inspect the fixtures and working behavior before coding. Build incrementally, verify your own outputs, and be prepared to explain business semantics, performance, failure handling and incomplete work. The existing tests cover only the starter application.
