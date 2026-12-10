# ShiftWire — HARD 60-minute AI-assisted full-stack interview

## Context
A factory operations team publishes shift handoff notices. Some notices target specific roles; others are for everyone. Operators switch between sites and need to catch up without missing backdated notices published during a shift.

## Existing behavior
The Node HTTP app lists site readers, shows the site-wide publication log (newest publication first), supports text search and lets an operator publish a notice. This log is intentionally an administrative view of all site notices. Publication is append-only and assigns a site-local increasing sequence and ID. Preserve this log, its search and validation. All state resets on restart.

## Customer problem
Operators currently scroll the log and mentally track what they have read. New publications can move results between pages, including notices with old occurrence times. Acknowledging a notice for one operator must not acknowledge it for anyone else.

## Primary feature request
Build a personal handoff inbox: select a reader, browse a stable paginated view of relevant notices, acknowledge exactly the notices they select, and see their current unread total. Integrate it into the existing browser console alongside the administrative log.

## Supplied data
`fixtures/sites.json` has site-local readers (`id`, `name`, `role`) and notices (`id`, `seq`, `occurredAt`, `category`, `message`, `audience`). Empty audience means everyone at that site; otherwise it lists eligible roles (exact strings). IDs and sequences are unique within a site but may repeat across sites. Sequence denotes publication order, not occurrence time. All timestamps are canonical UTC ISO strings with seconds and no fractional seconds. Notice contents and reader roles are immutable. The fixture starts with no acknowledgements.

## Acceptance criteria
1. Add GET `/api/inbox?site=...&reader=...&category=...&q=...&limit=...&cursor=...`. Site and reader are required; unknown or cross-site reader returns 404. Category is optional (blank = all, otherwise one of safety, quality, maintenance); q is optional and matches the message using trim + case-insensitive substring. Limit defaults to 3, integer 1–50. Invalid query values return 400. Only notices whose audience includes the reader's role or is empty are visible. Order by occurredAt descending, then ASCII ID ascending. Return `{rows,nextCursor,unreadTotal}`; rows contain notice fields and boolean `read`. `nextCursor` is null when no further matching rows exist.
2. A new traversal (no cursor) includes exactly publications present at its start. Continuing with the returned cursor must neither skip nor repeat matching notices if new notices arrive, including backdated notices and identical occurrence times. Newly published notices are excluded until a fresh traversal. Acknowledgements must not change page membership/order; read flags are current at each fetch, not frozen. Cursor must be bound to the site, reader, normalized query/category and limit. Invalid or mismatched cursors return 400; cursors issued before server restart may return 400. No silent restart on malformed cursor. The unreadTotal counts all currently published eligible unread notices for this reader at this site, regardless of search, category or traversal boundary (so it may exceed the number visible in this traversal).
3. Add POST `/api/acknowledge?site=...&reader=...` with `{ids:[...]}` (1–50 distinct nonempty strings). Validate the entire batch before changing anything: malformed/duplicate IDs return 400; unknown or ineligible IDs return 404, including IDs that exist only at another site. Acknowledging already-read notices succeeds without double-counting; return `{acknowledged:[...],unreadTotal}` with all requested IDs sorted ASCII and the authoritative current unread count. Only the specified reader at this site changes; no other notice or reader changes. Do not accept client-provided counts or roles. Read status is monotonic during one server run. Requests may overlap or be retried after a lost response.
4. Browser inbox: choose reader, category and search, see unread total, read flags, selected rows, Next and Refresh. Next continues the current traversal; Refresh starts anew while preserving filters. Selection is page-local and cleared on navigation or context change. Acknowledge selected IDs explicitly (never auto-ack on fetch or page navigation); allow retry of the same selection after failure. On success update flags and authoritative count without advancing the page or losing its continuation. A failed/late request must not overwrite newer context, pages or counts; while an acknowledgement is in flight, either prevent competing inbox reads or ensure they cannot overwrite its result. On a stale/invalid cursor show a useful error and offer refresh. Existing publication and log search still work; after publishing, show the new notice in the log and allow inbox refresh to discover it.
5. Add focused tests for audience, deterministic ordering, new publication during traversal, acknowledgement atomicity/isolation and retry. Demonstrate end-to-end behavior with two readers and a backdated publication.

## Constraints
Node 20+, single process, native modules, no external services. Target 100,000 notices/site, 1,000 readers/site, 50 rows/page; avoid a copy of the whole feed per cursor or a dense reader-by-notice matrix. Aim for sub-second local page requests. ASCII IDs; no secret cursor signing requirement, but malformed/mismatched tokens must be rejected. All stored fixture notices are valid. Existing admin endpoints are deliberately not an authorization model.

## Out of scope
Authentication, editing/deleting notices, changing roles, permanent persistence, marking unread, push notifications, production distributed coordination and visual polish.

## Setup / run / test
No installation. From the root:

```sh
npm run build
npm test
npm start
```
Open http://127.0.0.1:8080. Two tabs can simulate competing publications. Tests use ephemeral HTTP ports.

## Interview instruction
60 minutes, AI assistance permitted. Inspect the app and fixtures, build a vertical slice, verify real outputs incrementally, and explain your design, tradeoffs and unfinished work. Do not replace the browser app with a CLI.
