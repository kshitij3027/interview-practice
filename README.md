# RelayBench — specimen custody handoff

## Context
A testing laboratory moves sealed specimens between receiving, preparation and instruments. Staff scan labels using keyboard-wedge readers. A specimen may have a primary barcode and legacy labels; only a verified receipt should change its custody.

## Existing behavior
The Ruby HTTP app lists laboratories, stations and specimen inventory, searches IDs/labels, and edits specimen notes with revision protection. A no-op note edit leaves its revision unchanged. IDs are laboratory-local. State resets on restart. Preserve these behaviors, especially notes and laboratory isolation.

## Customer problem
Paper manifests do not prevent two dispatchers sending the same specimen or receivers claiming the wrong barcode. Missing specimens must stay with the sender; network retries must not repeat a handoff.

## Primary feature request
Build a custody handoff workflow: dispatch a selected manifest from one station to another, then reconcile the receiver's scan list and close the handoff, moving only unambiguously received specimens. Integrate this into the existing browser console. No handoff capability exists yet.

## Supplied data
`fixtures/labs.json` contains lab-local stations and specimens. A specimen has `id`, `station`, `barcode`, `aliases`, `note`, `revision`. Station is current custody, not intended destination. IDs and labels are ASCII; labels can collide (including primary vs alias). Normalization is trim surrounding whitespace and uppercase; do not remove punctuation or internal spaces. Fixture order has no significance. All fixtures are synthetic.

## Acceptance criteria
1. Add POST `/api/handoffs?lab=...` with `{requestId,from,to,ids}`. Require a nonblank ASCII requestId (max 80 characters), two distinct known stations, and 1–100 distinct nonempty string specimen IDs. Validate before mutating: malformed input 400; unknown lab/station/specimen 404; any specimen not currently at from or already reserved by another open handoff 409. A failed batch changes nothing. Successful creation returns `{id,from,to,ids,status:"open",revision:1}` with IDs sorted ASCII; reserve every specimen exclusively, leave custody at from, increment each specimen revision once. Notes remain editable while reserved. Server generates lab-local handoff IDs. Add GET `/api/handoffs?lab=...` returning all handoffs, including closed ones, sorted by ID, with closed receipt details. Extend inventory response with nullable `handoffId` so reservation is visible. Preserve existing fields.
2. Add POST `/api/receive?lab=...` accepting `{requestId,id,revision,scans}` with valid requestId, positive integer revision and 0–200 string scans of at most 120 characters each (blank is allowed). Unknown handoff 404; closed or stale revision 409, except successful retry below. Evaluate scans in input order against the original manifest's labels. Normalize each scan as above. Blank or no manifest match is `unexpected`; more than one distinct manifest specimen matches is `ambiguous` (even if one already received); exactly one match is `received` the first time that specimen is matched, `duplicate` thereafter, including scans through another alias. Repeated equivalent labels on one specimen do not make it ambiguous. Only received/duplicate rows identify a specimen; do not expose nonmanifest specimens. Return one `{scan,status,specimenId}` per input scan (original scan string, null for unexpected/ambiguous). No scan error aborts other rows.
3. Receiving closes the entire handoff atomically, even with zero scans. Each uniquely received specimen moves to `to`; every missing specimen stays at `from`. Release ALL reservations and increment each manifest specimen revision once, preserving latest notes and unrelated inventory. Set handoff status `closed`, revision 2, and store receipt `{rows,receivedIds,missingIds}` with both ID arrays sorted ASCII. Return the full closed handoff. Closed receipts are immutable; later custody or note edits do not change them. Check reservation/custody invariants before applying; never move specimens from a different handoff. A note revision change alone is not a reason to reject receipt.
4. Both POSTs are retry-safe within a process. A successful requestId is scoped by lab and endpoint; identical semantic request returns the original success payload even after subsequent changes (check replay before current-state conflicts). For creation, ID order is irrelevant; for receipt, scan order and original scan strings matter. Other fields must match exactly; changing payload with same successful key yields 409 without mutation. Failed requests do not consume keys. Check and mutate atomically with respect to other requests, including note edits. Do not trust any client-supplied destination or matched IDs at receipt. Unknown lab always returns 404.
5. Browser: select origin/destination and multiple eligible specimens, dispatch explicitly, then select an open handoff and enter newline-separated scans (empty input means no scans). Show scan outcomes and missing/received IDs after closing; retain closed receipts for review. Show reservations and updated custody in existing inventory without a full page reload. Prevent accidental double-submit, retain the same requestId and payload on retry after an uncertain network result, and show actionable validation/conflict errors. A changed payload is a new intent, not a retry. On conflict refresh authoritative state without silently resubmitting. Lab changes or newer selections must not be overwritten by late results; preserve typed scans on retry in the same context. Keep existing note edit/search functional. UI polish not required.
6. Add targeted tests and demonstrate the flow including a competing dispatch, mixed scan results, and retry. Explain the guarantees, limitations and unfinished work.

## Constraints
Ruby 3.2+ with WEBrick and Minitest, Node 18+ only for JS checks, modern browser. Single process, in-memory state, up to 20,000 specimens/lab, 1,000 handoffs/lab, 100 specimens/manifest and 200 scans/receipt. Aim for sub-second requests locally; no scanning all lab specimens per scan. No external services. Do not hard-code fixture IDs.

## Out of scope
Authentication, actual scanner integration, specimen disposal, transfer cancellation (empty receipt closes without moving anything), multi-process persistence, audit compliance certification and real patient data.

## Setup / run / test
```sh
ruby -v
gem list --local webrick minitest
# Only if missing: gem install webrick minitest
ruby tests/domain_test.rb
ruby tests/http_test.rb
ruby tests/build.rb
ruby server.rb
```
Open http://127.0.0.1:8080. Two tabs can simulate competing edits. Restart server to reset fixture.

## Interview instruction
60 minutes, AI assistance permitted. Inspect the running app and fixtures, implement a vertical slice incrementally, test failure paths, and explain the design and tradeoffs. Keep the existing app working. A happy-path demo alone is not sufficient.
