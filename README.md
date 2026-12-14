# ReserveWatch — Dispatch reserve audit

**HARD · 60-minute AI-assisted customer interview · Node.js 20+**

> Our microgrid operators schedule battery dispatch and charging from multiple planning systems. They revise a dispatch after a customer changes their plans, sometimes moving it to a different minute. Before approving a schedule, we need to know when the projected reserve first falls below an operator's safety floor and how low it gets during a review window. Our spreadsheet replays all dispatches for every review and sometimes raises false alarms when simultaneous adjustments cancel. Can you give us a trustworthy review engine that responds to corrections as they arrive?

Build one reserve audit capability. Choose your own technical strategy (deterministic, heuristic, LLM-assisted or hybrid); outputs must satisfy the exact contract. Use AI tools as on the job: inspect the fixture, implement incrementally, verify outputs, and defend your design within **60 minutes**.

## Supplied data

`fixtures/session.json` contains `sites` (records `{id, opening}`) and `operations` in arrival order. Each site starts with its opening reserve in integer Wh, before minute zero. IDs are case-sensitive ASCII letters, digits, hyphen or underscore, 1–48 characters. The loader validates all documented fields; extra fields are ignored. Site IDs must be unique. All minutes are integers 0..10^12; opening, delta and floor are signed integers of magnitude at most 10^9. Revision is an integer 1..10^9. Boolean/string numbers are invalid. Site IDs in operations must exist. A malformed session is rejected before replay.

Operations have one of three shapes:

- `{"kind":"set","site":"A","dispatch":"x","rev":1,"at":10,"delta":-40}`: the dispatch contributes its signed energy delta at minute `at`.
- `{"kind":"void","site":"A","dispatch":"x","rev":2}`: the dispatch contributes nothing.
- `{"kind":"review","site":"A","id":"q1","start":0,"end":20,"floor":80}`: request a review over `[start,end)`, with start strictly less than end. Review IDs may repeat and are independent.

A dispatch ID is local to its site. Set and void operations describe complete replacements, not patches. Negative reserve values are legal for auditing. Input contains at most 200,000 operations and 10,000 sites; the entire file is available before processing, but results must reflect the arrival order, not the final snapshot.

## Primary request

Implement `replay(session)` in `engine.mjs`; it receives validated input. Return an array with one result per operation in arrival order. Do not mutate the supplied session.

For each set/void, compare the revision with the latest accepted revision of that site/dispatch (if any). A higher revision or a previously unseen dispatch is accepted: remove any previous contribution and install the new one (if set). A lower revision is ignored as `stale`. Equal revision and identical documented payload is `duplicate`; equal revision with different kind, minute or delta is `conflict`. Neither stale, duplicate nor conflict changes state. Voiding a never-seen dispatch is valid and retains its revision; a later higher set may reactivate it. Output exactly `{kind,site,dispatch,rev,status}` with status `applied`, `stale`, `duplicate` or `conflict`.

For a review, projected reserve at integer minute t is opening plus all current dispatch deltas at minutes <= t, including minutes before the window. All contributions at the same minute take effect together; there is no intermediate state. Compute:

- `first_breach`: earliest integer minute in `[start,end)` with reserve strictly below floor, or null if none. If already below at start, return start even if no dispatch occurs there. Equality is safe.
- `minimum`: minimum projected reserve over all integer minutes in the window.
- `closing`: projected reserve at minute `end-1`.

Output exactly `{kind:"review",site,id,first_breach,minimum,closing}`. No future operation can change an earlier review result. A site with no dispatches has constant opening reserve. A contribution exactly at end is excluded. All sums remain exactly representable as JS safe integers under the stated bounds. Example: opening 100, deltas -30 and +20 at minute 5, then -15 at 8. A review [4,8) with floor 95 returns first_breach 5, minimum 90, closing 90. A review [8,9) returns first_breach 8, minimum 75, closing 75.

## Constraints and scope

Target 10 seconds and 512 MiB peak RSS on an ordinary laptop for 200,000 operations, including a single busy site, many corrections and overlapping review windows. Minute coordinates can be sparse and unordered. Explain complexity and any unverified scale assumptions. No actual battery controls, forecasting, UI, persistence or external credentials are required. The starter deliberately does not calculate reviews yet. Add helpers and tests as needed, keep the CLI contract (one JSON result per line, in input order).

## Setup and verification

From the repository root, with Node.js 20+ (no npm install):

```sh
node --check engine.mjs
node --check cli.mjs
node --test tests/*.test.mjs
node cli.mjs fixtures/session.json
```

The starter tests verify ingestion and CLI wiring, not the requested business capability. The baseline outputs a single not_implemented marker. Replace it with the requested result array and verify representative cases yourself. Deliver runnable code, tests and a short verbal walkthrough of correctness, scale and tradeoffs at the end of the hour.
