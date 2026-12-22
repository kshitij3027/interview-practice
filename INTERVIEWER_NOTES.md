# INTERVIEWER NOTES — POST-PRACTICE ONLY

## Intended problem and strong solution
This is a transactional custody workflow, not a fuzzy label classifier. Inventory is authoritative; an open handoff reserves a manifest without changing custody. A closed handoff is historical. Distinguish the specimen revision (which also changes for notes) from the handoff revision. Preserve existing search and note behavior.

Use lab-scoped state, a handoff record with origin/destination, manifest IDs and immutable receipt, a specimen-to-open-handoff reservation (or derive it efficiently), and a replay ledger scoped by endpoint and lab. It is fine to store these inside lab hashes or a domain object, provided all mutations and snapshots use the same mutex as notes. Store#change only locks and copies the returned value: it does NOT roll back mutations on exception. Validate all eligibility and invariants before mutation, then perform the small commit with no expected exceptions. An alternative is copy-on-write state under the same lock; explain the memory cost. Do not lock twice on the non-reentrant mutex.

Create: validate shape and lab; canonicalize IDs by sorting; under lock compare existing successful key and return detached original response if equal; conflicting key is 409. Validate stations and all specimen rows, then reserve/increment once. Save the original open response as a detached snapshot. GET returns live handoff state, not the replay ledger. Receive: compare replay first, then verify open/revision and all manifest custody/reservation invariants. Build normalized label -> set of manifest specimen IDs (not just first match). Iterate ordered scans, match only if cardinality exactly one, track received IDs separately. Do not remove already-received specimens from the label index: a later ambiguous label remains ambiguous. Commit move, release, revision increments, closed receipt, and detached successful replay in one lock scope. A note edit during an open handoff is valid and must not prevent receiving. The request contains no authoritative destination.

With N specimens, M manifest members, L total manifest labels, S scans, H handoffs: indexing lab IDs once gives O(N) preparation and O(M+L+S) matching plus O(M log M) canonicalization; a simpler per-request scan of N to locate manifest members is fine. A per-scan scan of the manifest is bounded (100*200) and defensible but do not scan all N for each scan. Space O(N+H+total manifest/receipt history) over the process; replay payload copies are bounded per request and need a production retention policy. Snapshot only necessary data. Inventory list remains O(N log N) worst case. No expectation of a distributed transaction system.

UI: choose context explicitly. Keep a retry record per pending intent (requestId + exact payload + lab + endpoint), reuse on unknown transport outcome, generate a new ID for a changed intent. Guard responses with a generation or context token; disabling competing edits is fine within a context, lab switching still needs protection. Refresh current inventory/handovers after success or conflict; do not let an old response reset a new selection. Keep successful immutable receipt visible even if inventory moves again. Use textContent for untrusted labels.

## Fixture walkthrough (fresh server)
North create from receiving to prep, IDs S05,S03,S02,S01, requestId dispatch-1. Open IDs sorted S01,S02,S03,S05; custody unchanged; revision S01=4, S02=2, S03=3, S05=2; S04 remains 5. South S01 remains revision 1. Attempt another handoff of S01+an otherwise eligible specimen (or S04 from wrong station): reject atomically. Note-edit north S01 at revision 4 to 'Checked' yields 5; original revision 3 is stale.

Receive the first handoff with revision 1, requestId receipt-1, scans in order:
- ' shared ' -> ambiguous, null
- ' old-1 ' -> received, S01
- 'N-001' -> duplicate, S01
- 'N-003' -> received, S03 (its equivalent primary/alias does not create ambiguity)
- 'OLD-3' -> duplicate, S03
- 'N-004' -> unexpected, null
- '' -> unexpected, null
- 'S-006' -> unexpected, null
- 'SHARED' -> ambiguous, null (S01 already received)

Expected receivedIds=[S01,S03], missingIds=[S02,S05], closed revision 2. S01/S03 move to prep; S02/S05 stay receiving. All handoffIds null; revisions S01=6, S02=3, S03=4, S05=3. S01 note remains Checked. S04 and south unaffected. GET receipt remains unchanged if S01 is dispatched again from prep. Retry receipt-1 with original ordered strings gives the identical closed response and no changes, even after another handoff; same key reordered scans or changed whitespace gives 409. Retry dispatch-1 with reordered ids returns the original OPEN response, not current closed state. A fresh create key can reserve S02 again. A fresh receive key on closed handoff returns 409.

## Hidden checks
1. Unknown lab, station or cross-lab-only specimen; malformed types (boolean revision, non-array IDs/scans, duplicate IDs, empty IDs, same from/to, oversized arrays/strings) fail without mutation. Lab-local IDs may repeat; same requestId can be used independently in south and in another endpoint.
2. Two simultaneous dispatches of intersecting manifests: exactly one succeeds, losing manifest untouched; parallel identical key gets same success and one revision increment. Compare full snapshots before/after failed multi-row validation. Failed key can later succeed with corrected payload.
3. Two simultaneous receive calls with distinct keys: only one closes; identical-key retry returns exact prior payload. Note edit races with receive; either a successful edit is retained or stale note receives 409, never overwrite.
4. Empty scans closes, all missing; a receipt with only unexpected/ambiguous rows does the same. Unrelated same-label specimen outside manifest cannot make a scan ambiguous. Label shared by one primary and another alias counts ambiguous; alias repeated on one specimen counts only once.
5. Unknown/invalid handoff, stale revision, changed successful key, replay after later transfer: no mutations. Compare immutable historical response and receipt after later note changes, custody transfers and GET. No client destination/received IDs trusted.
6. Verify UI in two tabs: competing dispatch -> conflict and refreshed inventory; simulate response lost after server commit (browser interception or test wrapper) -> same key and payload retry; switch labs while delayed create/receive response is pending -> new context stays intact. Typed scan list preserved on failure; no accidental submit on selection. Blank textarea means no scans; internal blank lines are blank scans.
7. Keep all 8 baseline tests green; ensure inventory search retains case-insensitive ID/barcode/alias behavior and note no-op revision stays unchanged. Build and HTTP smoke test.

## Common AI-agent failure modes
Blindly using first barcode match; deduplicating scan strings instead of specimens; changing custody at dispatch; partial writes before late validation; check-then-write outside lock; using current handoff as replay response; sharing mutable arrays between live and historical results; treating note revision as handoff revision; generating a fresh request ID on every retry; storing one global pending request across labs; stale UI reload overwriting another selection. WEBrick's query parser differs for JSON POSTs: use the existing explicit query-string parsing. A global Hash without a shared lock is not sufficient even with one process because WEBrick serves concurrent threads.

## Suggested 60-minute prioritization
0–8 inspect fixtures, store semantics, existing API/UI; 8–28 implement dispatch and receive invariants; 28–38 replay and conflict handling, targeted tests; 38–53 wire UI and refresh; 53–60 verify and explain gaps. A correct vertical slice with focused tests beats elaborate styling. In walkthrough inspect validation ordering, normalized distinct label matches, rollback assumptions, replay identity/snapshot, lock ownership, error status, context-scoped async responses and note preservation. Ask candidate to predict the mixed fixture receipt and explain how they would adapt to durable transactional storage and retention.
