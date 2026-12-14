# ReserveWatch interviewer notes — POST-PRACTICE ONLY

Do not read before the practice hour. These notes describe solution ideas, checks and walkthrough prompts rather than a required implementation.

## What the candidate should discover

There are two independent notions of time: operation arrival and effective dispatch minute. A dispatch is a versioned replacement, so accepting a correction may require undoing a contribution at a different minute. Tombstones keep revision identity even when energy is zero. The physical reserve is a piecewise-constant prefix sum of net energy per minute; it is not monotone. A query needs a prefix at its start, the minimum over the remainder of the interval, the first crossing of a strict floor, and the final sum. All same-minute contributions must be combined before calculating a prefix. The entire file is available for preparing coordinates, but not for applying future changes early.

## Strong solution approach

For each site, collect all set minutes (including stale/conflicting candidates; they are harmless as coordinate placeholders), sort/deduplicate numerically, and initialize a segment tree of zero net deltas. Keep a map from dispatch ID to latest accepted normalized record. For each applied update, subtract the old set delta at its old coordinate, then add the new one if applicable. No review occurs between these changes. A void retains its record. Use exact equality of normalized fields and explicit revision comparisons; never deduplicate review IDs.

Each tree node represents a contiguous ordered slice of effective minutes. Store total sum S and minimum prefix P, allowing the empty prefix: leaf (d,min(0,d)); combine ordered children L,R with S=L.S+R.S and P=min(L.P,L.S+R.P). Neutral element (0,0). Associativity follows from splitting any prefix at the boundary. Order matters even if sums commute.

For review [start,end), binary search a = upper_bound(start), b = lower_bound(end). Obtain base = opening + sum([0,a)), which includes all updates at start. Query [a,b) for (S,P); minimum=base+P; closing=base+S. If base < floor, first_breach=start. Else, if base+P >= floor, no breach. Otherwise scan the O(log M) canonical interval blocks left-to-right, carrying the accumulated reserve; skip a block when running+P >= floor, updating running by S. Descend into the first unsafe block, skipping its safe left child and carrying its sum before visiting the right child. The leaf coordinate is the first unsafe minute. Since the incoming reserve is safe, an empty prefix cannot falsely identify an event. No fictitious time before start is included, and an end coordinate is excluded. Empty coordinate slices behave as (0,0).

Per-site trees plus maps use O(U+N+sites) space where U is distinct set minutes and N operations/results. Sorting O(N log N); each operation O(log M) for M site coordinates, plus amortized map lookup. A simpler binary search for earliest crossing using monotone predicates on prefix minima costs O(log^2 M) per crossing, not a binary search on reserve itself. It is defensible if measured within budget. A balanced augmented treap keyed by minute supports true online coordinates with expected O(log M); deletion of zero totals is optional. Block decomposition with maintained sum and minimum may be defensible if measured on skewed stress data; a sorted array with linear shifts/scans is not enough. LLMs can assist parsing or engineering but approximate numeric answers are not acceptable.

## Expected fixture answers

Operations 1–3 applied. Reviews at positions (one-based):
- 4: first_breach null, minimum 80, closing 80.
- 5: first_breach 5, minimum 40, closing 40.
- 10: first_breach 20, minimum 80, closing 80.
- 15: first_breach 0, minimum -5, closing -5.
- 16: first_breach 999999999998, minimum 120, closing 120.
- 17: first_breach null, minimum -5, closing -5.

Mutation statuses at 6–9: applied, stale, duplicate, conflict. At 11–14: applied, applied, stale, applied. Require one result per input operation in order, with exact keys and no extraneous diagnostic lines.

## Hidden checks and stress protocol

- Start at a positive jump: opening 0, set +10 at 5, review [5,6) floor 5 => no breach, min/closing 10. Including the pre-start state produces a false alarm.
- Same-minute net: opening 100, -120 and +120 at minute 7, review [0,9) floor 1 => no breach, min/closing 100. Reverse arrival order of those sets before the review and expect identical answers.
- Nonmonotonic: opening 100, -60 at 2, +100 at 3, -80 at 4, review [0,5) floor 70 => first 2, min 40, closing 60. Searching on raw reserve misses early crossings.
- End boundary: opening 10, -100 at 9, review [1,9) floor 10 => no breach, min/closing 10.
- Move one dispatch across both boundaries, review before and after correction, then void and reapply with a higher revision. Include a same-revision void vs set conflict and a stale set after a never-seen void.
- Repeated IDs across sites, repeated review IDs with different floors, zero delta and negative opening; verify input remains unchanged and repeated replay is independent.
- Use sparse numeric times near 10^12, at least 10^5 Wh adjustments near 10^9 each, and signed sums beyond 32-bit range. Check numeric sorting and avoid bitwise operations on values/timestamps.
- Generate 100,000 unique set operations at minutes (i*1000003) modulo 10^12, alternating +/-1e9 with occasional repeated times, then 50,000 reviews over varied overlapping ranges interleaved with 50,000 corrections of early IDs to later minutes. All on one site; also test 10,000 sites. Time end-to-end, peak RSS, and compare sampled results against an independent slow oracle. For small random sessions, recompute active dispatches from scratch, aggregate by minute, sort, compute base at start and scan changes in the window; compare every output. Include empty sessions. Do not mistake passing the loader for passing the exercise.

## Common AI-agent failure modes

Final-snapshot preprocessing leaks future edits; lower-revision retry overwrites a tombstone; replacing a set adds new delta without subtracting old; per-record intermediate minima falsely breach at simultaneous adjustments; query uses prefix minima from before start or includes end; minimum of subranges is combined without translating by preceding sum; binary search assumes monotone reserve; right-to-left canonical block traversal returns a later breach; dense arrays index by minute; JS bitwise truncation silently changes energy. Generated tests may mirror these bugs instead of detecting them.

## Suggested interview pacing and walkthrough

0–10 min: read customer message and fixture, clarify time semantics and choose an approach. 10–25 min: establish replay/version handling and a correct basic query; 25–45 min: efficient range aggregates and crossing search; 45–55 min: focused fixture and randomized checks; 55–60 min: explain complexity, limitations and tradeoffs. A candidate may choose a different order.

Ask the candidate to trace a move across start/end, explain why minimum prefix includes zero only after computing the post-start base, show how left-to-right search avoids false crossings, explain the memory profile under a single busy site, and demonstrate a test that would catch a plausible AI-generated bug. Inspect state mutation and numeric precision, not merely happy-path output. If scale is unmeasured, distinguish demonstrated correctness from a justified complexity claim.
