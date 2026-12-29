# FieldFolio — offline inspection sync

## Context
A facilities maintenance company inspects equipment at sites with intermittent connectivity. Technicians export inspection records to offline tablets, make changes, and return batches later. Supervisors continue editing those same records online.

## Existing behavior
The working console switches sites, searches assets, opens an inspection with its revision history and saves online edits. Online edits require the latest revision, create one new historical snapshot on a real change, and reject stale revisions. A no-op preserves the revision. IDs are site-local. State resets on server restart. Preserve these behaviors and the existing API.

## Customer problem
Offline uploads currently require manual re-entry. Rejecting every outdated record loses safe work; blindly overwriting records loses supervisor changes. Technicians need to sync independent changes while seeing exactly which fields need human resolution, including after an uncertain network response.

## Primary feature request
Add an end-to-end offline inspection sync workflow: paste an exported JSON batch into the existing console, submit it to the server, review the outcome of every row/field, and refresh the current inspection view. The sync capability is not implemented yet.

## Supplied data
`fixtures/sites.json` contains sites and inspections. Each inspection has a site-local ID, asset name and ordered `history` of full snapshots with revisions starting at 1. The last snapshot is current. Editable fields are `condition` (exactly `ok`, `watch`, `repair`), `note` (string up to 240 Unicode code points; preserve whitespace), and `clearanceMm` (null or integer 0–500, not boolean). Null is a valid explicit measurement removal. `fixtures/offline.json` is a representative tablet batch for site north. It deliberately includes stale baselines, independent changes, conflicts and a missing record. Historical snapshots are trusted and never edited.

## Acceptance criteria
1. Add POST `/api/sync?site=...` with JSON `{batchId,rows:[{id,baseRevision,changes}]}`. `batchId` is a nonblank ASCII identifier matching `[A-Za-z0-9_-]{1,80}`. Rows must be an array of 1–100 objects with distinct nonempty string IDs; reject an invalid envelope, duplicate ID or extra envelope/row keys with JSON 400 and no writes. Unknown site returns 404. Missing or invalid baseRevision/changes values are row-level failures, not envelope failures (missing id is an envelope failure). Process rows in input order. Never reveal another site's records.
2. For each row, return `not_found` for an unknown local ID, `invalid` for a nonpositive/noninteger baseRevision (boolean invalid), non-object/empty changes, unknown field or invalid field value, and `unknown_base` for a valid revision absent from that record's history. Check in that order. A failed row changes nothing; valid siblings still process. A valid changes object is a patch: absent fields are untouched, explicit null only valid for clearanceMm.
3. For a valid row, compare each submitted field with the historical value at baseRevision and its current value. If proposed equals base, mark `unchanged` and leave current alone, even if online changed it. Otherwise if proposed equals current mark `converged`; otherwise if current equals base mark `applied`; otherwise mark `conflict` and keep current. These are the only four field outcomes. Field order is ASCII name order. Apply all safe fields even when other fields in the same row conflict. Do not invent or normalize values.
4. Append exactly one new full snapshot if any field was applied; otherwise keep the revision. Never mutate previous snapshots, asset name or omitted fields. For a valid row return `status` = `merged` if any field applied (including mixed conflicts), `conflict` if no field applied but any conflicted, else `no_change`. Return `{id,status,revision,fields}` where revision is the post-row current revision and fields is an array of `{field,outcome,base,current,proposed}` using the pre-row current values. Failed rows return `{id,status,revision:null,fields:[]}`. Response 200 is `{batchId,rows}` even when all rows fail.
5. A valid envelope's batchId is site-scoped. Repeating the same batchId with the same JSON payload returns the original 200 response exactly, even if an online edit or another batch has since changed the records. JSON object key order is irrelevant; array order matters; compare parsed types strictly (true is not 1, and integer 1 is distinct from fractional representation 1.0). Reusing the same key with a different payload returns 409 and changes nothing. Invalid envelopes do not consume IDs. Concurrent duplicate requests must not apply changes twice, and no online edit may interleave inside a batch. State and replay history may be in memory.
6. Add a sync panel alongside the existing editor, with a JSON text area, submit/retry, and readable per-row/per-field outcomes (including base/current/proposed for conflicts). Preserve the text on all failures and keep it available after success. On transport failure show an explicit unknown-outcome message and allow retrying the same batch without changing its ID. On 409 explain that a changed batch needs a new ID. Disable duplicate in-flight submits. Scope results to the submitted site; switching sites while pending must not show the previous site's response. Refresh list/detail for the active site after success without discarding an unrelated unsaved online edit or silently changing its revision. Existing stale online edits must still be rejected.

## Constraints and scope
60-minute AI-assisted live coding interview. Use any AI tools, but inspect the fixture and existing behavior, implement incrementally, verify, and be ready to explain choices, tradeoffs and remaining gaps. Aim for correct behavior over styling. No new infrastructure, auth, tablet app, automatic conflict resolution, persistent replay store or offline transport is required. Target up to 10,000 records/site, 100 rows/batch and 100 snapshots/record; avoid copying the entire site for every row. The API must remain authoritative. You may change any source or add tests.

## Setup and verification
Python 3.11+ and Node.js 18+ (only for JS syntax verification). No packages required.

```sh
python3 -m compileall -q domain.py store.py server.py tests
node --check web/api.mjs
node --check web/app.mjs
python3 -m unittest discover -s tests -v
python3 server.py
```

Open http://127.0.0.1:8080. Use site north and inspect A-01's history. The online editor and tests pass before the feature is implemented. Read `fixtures/offline.json` to begin. Restart the server to reset all state.
