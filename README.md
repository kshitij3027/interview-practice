# ScreenProof — playlist change review

## Context
A digital signage operator manages screen playlists for airports, museums and other customers. Each campaign has an immutable live playlist and a draft that editors revise. A placement is a specific scheduled occurrence of an asset; the same asset can appear many times.

## Existing behavior
The console switches campaigns, displays the live playlist and lets editors replace the draft via JSON. Saving validates the entire draft and requires the current draft revision. Changing the outer screen-array order alone is a no-op; reordering placements inside a screen is meaningful. No-op saves preserve the revision, and successful changed saves increment it once. Live playlists never change. State is in memory; preserve all these behaviors.

## Customer problem
Reviewers currently compare two raw JSON documents by eye. Insertions shift many positions, repeated assets make matching by name unreliable, and an edited draft can make an earlier review unsafe.

## Primary feature request
Build a playlist change-review workflow: show the exact differences between live and saved draft, let a reviewer confirm each change, and record approval only for the complete reviewed revision. Integrate into the existing browser console; approval does not publish the draft.

## Supplied data
fixtures/campaigns.json has campaigns with revision, live and draft arrays of screens. Each screen has id and items; each item has id (stable placement identity), asset (asset reference), seconds (1–300) and muted (boolean). Placement IDs are unique within a whole playlist, not across campaigns. A placement may move between screens or change assets without changing identity. Screen IDs are fixed between live and draft; their array order is irrelevant. Item array order is playback order. Fixture contents are valid, IDs use ASCII, and comparisons are exact (no trimming or case folding). The starter already validates draft IDs and durations.

## Acceptance criteria
1. Add GET /api/review?id=... returning {id,revision,changes,approved}. Unknown campaign returns JSON 404. Changes compare immutable live to the saved draft, never unsaved browser text. Produce exactly one change row per changed placement, sorted by ASCII placement ID. Each row has {id,kinds,before,after}. Before/after are null when absent or {screen,index,asset,seconds,muted}, with zero-based index in the original screen array. An added or removed placement has only kind added or removed respectively. Existing placement identity is its ID, never asset or array index.
2. An existing placement has kind moved if its screen differs, and kind edited if at least one of asset, seconds or muted differs. For placements that remain in the same screen, compare their relative positions among only placements present in that same screen in both versions (exclude additions, removals and placements moving in/out). If the zero-based rank in those restricted sequences differs, include kind reordered. A cross-screen move never also gets reordered. Kind order is moved, reordered, edited. A change with no kinds is omitted, even if its absolute index changed. Do not mutate either playlist.
3. Add POST /api/approve?id=... accepting JSON {revision,ids}. Revision must be a positive integer; ids must be an array of distinct nonempty strings. Malformed requests return JSON 400; unknown campaign returns 404. Stale revision returns 409, even if the IDs happen to match. The set of IDs must match exactly all current change rows, with no unknown or omitted IDs. Empty changes cannot be approved (409); incomplete/extra selections return 400. Successful approval returns the same shape as GET review with approved=true, without modifying draft/live or incrementing the revision. Repeating an identical successful approval (ID order irrelevant) for the same current revision succeeds with no extra side effect. Check and record against the same authoritative state under concurrent draft saves. A real draft save invalidates approval even if the draft later returns to identical content; a no-op save does not. Approval is campaign-local.
4. Browser: add a review panel with refresh, change kinds and readable before/after values, checkboxes for each changed placement and an explicit approve button enabled only when all changes are confirmed and the displayed revision is current. Do not approve unsaved editor content; if dirty, disable approval and explain that saved draft is being reviewed. On a successful real draft save clear old confirmations and refresh review (or visibly require refresh); no-op saves must not invalidate stored approval. Show an empty/no-change state and current approved state. On stale approval or uncertain transport outcome, show a useful message and refresh or offer explicit retry of the same saved revision; never silently approve a newer revision. Discard late review/approval responses after a campaign switch or superseding refresh. Preserve unsaved draft text on review requests/errors; existing save/reload and campaign switching must still work. Render data as text, not HTML.
5. Add meaningful tests for identity, relative ordering, combined kinds, stale/partial approval and revision invariants. Demonstrate the existing airport fixture and a competing save in a second tab.

## Constraints
Go 1.22+ standard library, browser ES modules, Node 18+ for syntax checks only. One server process; 200 screens and 20,000 placements per campaign. Target review and approval requests under 500 ms locally; avoid repeated full scans for each placement. No hard-coded fixture IDs. Existing validation and APIs must remain compatible.

## Out of scope
Publishing to screens, asset upload, authentication, multiple reviewer identities, permanent storage, distributed coordination, visual polish.

## Setup / run / test
No installation beyond Go and Node.
    
    go test ./...
    go build -o /tmp/screenproof .
    node --check web/api.mjs
    node --check web/app.mjs
    go run .

Open http://127.0.0.1:8080. Two tabs can simulate competing edits.

## 60-minute AI-assisted interview
You have 60 minutes; AI coding assistants are permitted. Inspect the running app and fixtures, implement incrementally across the stack, verify actual results and failure behavior, and explain your decisions, tradeoffs and unfinished work. Do not replace the browser application with a CLI.
