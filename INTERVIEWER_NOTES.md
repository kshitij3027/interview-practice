# POST-PRACTICE ONLY — Interviewer notes

Do not read until the 60-minute attempt is over.

## Intended solution outline
Index both snapshots by placement ID, storing screen ID and original index plus the three editable fields. The screen array itself is unordered. For each screen, derive the rank in the filtered sequence of placements whose IDs exist in that same screen on both sides; filter independently on each side, but with the same membership predicate. Rank is a comparison of common-stayer order, not a minimum-edit script or absolute index. Iterate union of IDs; added/removed take precedence. Compare screen and editable values separately, compare filtered rank only for stayers. Sort changes by ID; keep exact original before/after indices. A pure function should require O(n log n) time including output sorting and O(n) space (n = total placements), with linear rank construction. Avoid searching entire lists per ID or performing an LCS; the specified rank semantics do not require either.

Store approval as the approved revision per campaign (or a field on Campaign). Under the existing store mutex, obtain current state, reject stale revision, recompute the authoritative changes or use an immutable revision-keyed cache, compare exact unique IDs, and set approval. A real draft save increments revision, so equality with approved revision determines validity; explicitly clearing on mutation is also fine. Reordering outer screens alone is a no-op; content reverting to a previously approved value at a new revision is not approved. No need for durable request IDs because same-current-revision approval is idempotent. Return a consistent snapshot; never validate outside the lock and then write without rechecking. Alternative: snapshot computation outside lock and compare revision again atomically before commit. UI should keep editor, review revision and confirmations separate; use a request generation or cancellation to guard async responses, preserve draft text, and require explicit confirmation after stale state.

## Expected fixture results
Airport revision 4: five changed rows, ordered p1, p2, p3, p4, p6.
- p1 reordered: gate-a index 0 -> 2; common-stayer rank 0 -> 1; fields unchanged.
- p2 removed: gate-a index 1 -> null.
- p3 reordered, edited: gate-a index 2 -> 1; rank 1 -> 0; muted false -> true.
- p4 moved, edited: gate-a index 3 -> gate-b index 0; seconds 5 -> 8.
- p6 added: null -> gate-a index 0.
- p5 omitted: gate-b index 0 -> 1 because p4 moved in; rank stays 0.
Museum revision 1 has no changes and cannot be approved. Approve airport with exactly p1,p2,p3,p4,p6 in any order, revision stays 4. Saving identical data with screen array reversed preserves revision/approval. A real edit to any item increments to 5; retry of approval for 4 returns 409.

## Hidden checks and subtle traps
- Insert one placement at front of a screen with 100 unchanged placements: one added row only. Remove first placement: one removed only. Move placement between screens at front: no false reorder on either screen.
- Swap two surviving IDs with same asset: both reordered, even though identical asset strings. Three-way rotation changes each rank; do not report minimal moved subset. Same ID moved and edited gets both kinds in order; same screen reordered and edited gets both kinds in order.
- Change asset only, duration only, muted true to false: each edited, not moved. Compare full values and preserve false. Original index can differ even for omitted rows.
- Empty screens and zero changes use [] not null for changes. Exact IDs and ASCII output order. Unknown campaign gives 404 without exposing another campaign's approval.
- Duplicate, missing, unknown, null or non-string approval IDs; missing/noninteger revision; stale revision even when changes IDs are unchanged. No writes on failure. Approval response must not change revision, draft or live.
- Race two requests: if save wins, prior approval must fail; if approval wins, save must invalidate it. Real save and later revert to original approved data still invalidates. No-op at current revision leaves approval. Repeat same approval after lost response while revision still current, then after a real edit. Campaigns share p1 but approval is isolated.
- UI: edit unsaved JSON, fetch review, verify editor not overwritten; switch campaign while a delayed review resolves; fail request, retry without automatically confirming new content. After saved changes, old selections not usable; no-op approval state remains.

## Likely AI-agent failure modes
Using absolute indexes or asset names; conflating screen and placement order; using LCS semantics; dropping edited when moved; trusting client rows or only count of selected IDs; accepting stale approval when IDs match; clearing approval on any PUT; missing mutex; treating null arrays as valid; disabling UI only without server checks; rendering untrusted strings as HTML.

## Suggested time allocation and walkthrough
0–8 min inspect code and fixture; 8–23 implement/test comparison; 23–35 implement atomic approval and revision tests; 35–49 connect review UI; 49–60 exercise stale state and explain remaining gaps. Ask candidate to show how rank membership is computed, why absolute indexes are retained only for display, how approval survives no-op but not revert, and where save/approve synchronization occurs. Inspect tests and network responses, not just generated code. Ask how a revision-keyed cache might improve throughput and what would change with durable multi-process writes. Prefer correct vertical slice over styling.
