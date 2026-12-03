# ParcelGrid interviewer notes — POST-PRACTICE ONLY

## Intended approach
The unit of review is a depot-scoped selection of immutable stop identities plus observed policy and stop revisions, not the currently visible list. Implement a shared, pure recommendation function that takes one stop and the active depot zones. Check manual protection first, then missing coordinate, then half-open containment with exclusion rectangles. Select by descending priority and ascending ASCII ID. Compare the winning team to the existing assignment/source. Both preview and apply should use the same function. A full scan is defensible: O(B*Z*(1+C)) with B<=200, Z<=1000, C<=10, plus sorting B output rows, using O(B+Z) auxiliary space. Indexing or sorting zones once can improve early exit but is unnecessary for the target; don't require a spatial library.

For preview, validate the complete list including type/duplicates/scope; return copies with current revisions and reasons. For apply, validate every entry and visibility first, check depot policy revision, then compute outcomes per stop. Under the starter single-threaded server, no interleaving occurs inside an HTTP handler. A stale stop produces an individual status even if its current recommendation is unchanged. A stale policy produces no writes at all. Mutate only assign rows, retaining all other stop fields, and leave the policy revision unchanged. No idempotency key is required: stale stop revisions make exact replay safe, and a new preview shows unchanged. If switching to a threaded server, protect validation plus mutation with a transaction or lock.

On the browser, use a depot-scoped set of selected IDs that survives search and re-render; separate reviewed inputs from mutable selection and visible results. Track request generation/depot/selection and invalidate review when selection changes or a local edit is attempted. A stale response may need to trigger a quiet authoritative refresh but cannot replace current review or results. Preserve selected IDs on uncertain response and require explicit re-preview; never silently rerun apply. Rendering via textContent keeps fixture content safe. Keep the ordinary note and zone actions functional.

## Concrete fixture checks (initial west)
- S01 at (0,0): Bike via z-core, assign. Zero isn't missing; disabled Express cannot win.
- S02 (35,35): Van via a-river, assign; the z-core cutout does not erase another zone.
- S03 (60,60): Van via a-river, assign despite existing auto Bike. Equal priority uses ID, not fixture order.
- S04 (100,70): Truck via z-wide, assign; both higher zones exclude their upper boundaries.
- S05 (20,20): Truck via z-wide, assign; cutout lower boundaries are included.
- S06: manual, no winner or recommendation, revision 4 preserved.
- S07: missing_location, no winner even though y=0.
- S08: outside, no winner; preserve existing Truck and revision.
- S09: Truck via z-wide, unchanged, negative coordinate valid.
- East S01: East Crew via its own z-core; identical IDs must not alias west.

## Hidden checks and walkthrough
1. Reverse zone array and stop input order; recommendations unchanged and result rows sorted by ASCII ID. Test cutout upper edge x=40 or y=40 with nonoverlapping other zones, and outer upper edge separately. Add negative coordinates and a higher-priority disabled zone. Add a manual stop with missing coordinates: manual wins.
2. Preview twice and compare whole workspace before/after. Duplicate IDs, bool revisions, empty list, >200, malformed entry or cross-depot E02 cause batch error and no writes. Mixed valid and unknown IDs must not partially apply. Check a same-ID stop in the other depot remains unchanged.
3. Preview S01/S02/S06, edit S02 note using existing endpoint, then apply old preview. S01 applied once (revision 1), S02 stale with authoritative revision 2 and unchanged team/note, S06 manual. Replay old batch: no new mutation; S01 stale. Fresh preview S01 unchanged. Apply unchanged rows does not bump revisions. Verify policy revision stays 3. 
4. Preview at west policy 3 then disable z-core using existing endpoint; apply old preview returns 409 and no stop writes. No-op policy edit leaves revision unchanged; an east policy edit does not invalidate west. A tampered client team must not affect assignment.
5. Browser: select a stop under one filter, select another under another filter, preview both; change search without changing selection, confirm reviewed IDs only. Switch depot while preview/apply is in flight, or change selection before the response; old results must not replace current review. Simulate dropped apply response (server may already have committed), refresh/re-preview, verify no duplicate change. Check ordinary note/zone edit invalidates preview even while request is pending; reload data and require explicit review.
6. Scale: generated 1000 zones with 10 cutouts and 200 stops; measure local preview rather than asserting a fixed machine-dependent timing. No external geocoder necessary. Inspect repeated lookups if total fleet size grows. Validate outputs without relying on fixture IDs.

## Common AI-agent failures
Truthiness for zero, inclusive upper bounds, sorting priority ascending, skipping cutouts or treating them globally, choosing first matching zone, leaking same-ID stops across depots, trusting preview payload from client, treating all stale stops as an all-or-nothing batch, changing note revisions twice, treating stale replay as a new mutation, using visible checkbox DOM as selection state, and late asynchronous responses overwriting newer UI. Some agents create extra map infrastructure instead of integrating the working app.

## Suggested time allocation
0–8 min: inspect fixture, domain, HTTP and UI. 8–25: recommendation and domain tests. 25–38: preview/apply validation and conflict behavior. 38–50: UI selection/review/apply plus stale-state handling. 50–60: run starter and focused tests, demo mixed outcome, explain risks. Accept other sequencing and approaches with the same behavior.

## Interview questions
Why is a policy conflict global but a stop conflict local? What makes replay safe without a receipt? What happens if the server becomes multithreaded? How is selection separated from visible rows? What does the user see after a lost response? Which rules did you verify and what remains untested? How would you profile and extend coverage to arbitrary polygons without changing API semantics?
