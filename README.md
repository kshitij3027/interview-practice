# ParcelGrid — HARD 60-minute AI-assisted full-stack interview

## Context
A last-mile courier uses dispatch zones to assign delivery stops to local teams. A depot can publish overlapping service areas, including cutouts for restricted blocks. Dispatchers sometimes manually assign a stop for a special arrangement.

## Existing behavior
The Python HTTP server and browser console already let staff select a depot, search stops, inspect their coordinates and assignments, edit notes, and enable or disable service zones. Notes require the current stop revision; zone edits require the current depot policy revision. No-op edits preserve revisions. State resets on restart. Preserve these behaviors, including depot isolation.

## Customer problem
Staff currently assign unassigned stops by hand and miss exceptions near service boundaries. They need to review automatic routing suggestions for a batch and apply the reviewed assignments without overwriting manual work or using outdated policy. Other dispatchers can edit stops or zone availability while the review is open.

## Primary feature request
Build one end-to-end service-area assignment workflow: select multiple stops in the existing console, preview their recommended team and reasons, then apply eligible reviewed assignments, reporting individual outcomes. No assignment workflow exists yet.

## Supplied data
`fixtures/workspace.json` contains depots, zones and stops. Coordinates are integer local-grid meters, not GPS. A zone has an ID, team, priority (larger wins), active flag, outer rectangle `bounds` and zero or more rectangular `cutouts`. Rectangles are `[xmin,ymin,xmax,ymax]` with strictly increasing bounds. Stops have nullable x/y, nullable team, source (`manual`, `auto`, or `none`), revision and note. Stop IDs and zone IDs are unique only within a depot. The fixture deliberately includes overlapping zones, shared edges, cutouts, missing coordinates, manual assignments and disabled zones.

## Acceptance criteria
1. Add a read-only `POST /api/preview?depot=...` accepting `{stopIds:[...]}`. Require 1–200 distinct nonempty string IDs; reject duplicate IDs or malformed requests with 400. Unknown or other-depot IDs must not expose any data; return 404 for a batch containing one. Return depot policy revision and one row per requested stop, sorted by ASCII ID, with stop ID/revision, current team/source, recommended team (nullable), winning zone ID (nullable), and reason (`manual`, `missing_location`, `outside`, `unchanged`, or `assign`).
2. Rectangles contain a point exactly when xmin <= x < xmax and ymin <= y < ymax. An active zone covers a stop only if it is inside the outer rectangle and outside every cutout. A cutout removes coverage from that zone only, not other zones. Choose the highest priority covering active zone, ties by smallest ASCII zone ID. Array order is not precedence. Coordinates may be zero or negative; either null coordinate means missing. Manual stops are always protected, even if their team differs or location is missing. For manual/missing/outside rows, recommendation and winning zone are null. Otherwise return the winning team and zone; `unchanged` means the stop is already auto-assigned to that team, `assign` means a change is needed. Never clear an assignment merely because coverage is missing.
3. Add `POST /api/apply?depot=...` accepting `{policyRevision,stops:[{id,revision}]}` from a reviewed preview (all selected rows or a subset). Require integer revisions (not booleans), same batch limits and visibility validation as preview. A stale policy revision returns 409 with current policy revision, with zero changes. Recalculate authoritative recommendations; do not accept a client-supplied team or reason. Return `{policyRevision,results:[{id,status,revision,team,source}]}` sorted by ID. For each row whose revision differs return `stale` with current values; other rows can proceed. Otherwise assign only `assign` rows, set source to `auto`, increment that stop's revision exactly once and return `applied`. For the other rows return the preview reason as status, without changing any fields. Malformed or invisible batches must change nothing. Preserve notes and unrelated stops. A lost response followed by the same request may report stale for previously applied rows; it must never apply them twice. A fresh preview can show `unchanged`.
4. Browser: support selecting stops across text filters within a depot and show selection count; changing depot clears selection. Show preview rows and clear reason/status labels, including protected and noneligible stops. Explicit confirmation applies the reviewed selection (not silently the current filter). Selection changes or known local edits invalidate the review. Disable apply while in flight. Show per-stop results, refresh authoritative stop data, preserve selection for retry, and on policy conflict or uncertain network outcome require a fresh preview. Old preview/apply responses cannot replace the review or status of a different depot or newer selection. Existing note and zone edits remain usable.
5. Add focused tests for boundary, overlap, cutout, protection, stale policy and partial stale-stop behavior; demonstrate a working end-to-end flow and explain gaps.

## Constraints
Python 3.11+, standard library only. One local process; requests are serialized by the starter HTTP server. Up to 200 stops per batch, 1,000 zones per depot, 10 cutouts per zone; target preview under one second locally. No network services needed. All fixture policy records are valid. Do not hard-code fixture IDs or team names.

## Out of scope
Map rendering, geocoding, arbitrary polygons, authentication, editing zone geometry, driver scheduling, distributed persistence and UI polish.

## Setup / run / test
From repo root:
```sh
python3 -m compileall -q domain.py server.py tests
node --check public/api.mjs
node --check public/app.mjs
python3 -m unittest discover -s tests -v
python3 tests/smoke.py
python3 server.py
```
Open http://127.0.0.1:8080. Node 18+ is used only for JS syntax checks. Two tabs can simulate competing edits.

## Interview instruction
60 minutes, AI assistance permitted. Inspect the working app and fixtures, implement a vertical slice incrementally, verify real outputs and explain the design, failure handling, tradeoffs and unfinished work. Do not replace the app with a CLI.
