# Interviewer notes — POST-PRACTICE ONLY

## Underlying problem

This is a three-dimensional offline query problem: time plus two spatial dimensions. The measures are additive only after deriving changes in each cell's balance and sign indicators. The input is a sparse set of point changes, not a dense floor; a rectangle asks for three sums over historical state. Queries are known in advance. The business need is accurate reconciled inventory, not merely net stock.

## Strong practical solution

Partition by warehouse. For each partition, sort events and indexed queries by time. Collect unique event coordinates, compress the x coordinates, and build a sparse two-dimensional Fenwick tree (outer x ranks, inner sorted distinct y coordinates for each affected outer node). Store triples of signed 64-bit values in inner Fenwick arrays. Construct inner y lists by visiting each distinct point along its x update path; sort/deduplicate before allocating counters. A warehouse with no events simply returns zeroes.

Maintain a map from (x,y) to current signed balance. For every event in timestamp order, compute old balance b and new balance c=b+delta. Update the point by the triple (delta, indicator(c>0)-indicator(b>0), indicator(c<0)-indicator(b<0)). This handles transitions from positive to negative, negative to positive, or through zero. Either group same-timestamp deltas or process all events at that timestamp before answering any query at it. The indicator changes telescope, so grouping is not required for correctness if no intermediate state is queried.

Advance the event pointer while event.at <= query.at. For each rectangle, compute the four exclusive-prefix sums F(x1,y1)-F(x0,y1)-F(x1,y0)+F(x0,y0), where F(a,b) includes only x<a and y<b. Lower-bound searches produce the number of compressed coordinates strictly below each bound, including bounds that are not event coordinates. Place the answer at the query's original array index, not by its ID. Do not change the input slices unless making copies or documenting a safe ownership contract; avoid accidental shared state across calls.

Let E be events, U distinct points, Q queries in one warehouse. Construction needs O(U log U) stored inner coordinates and counters, and at most O(U log² U) sorting work; time sorting O(E log E + Q log Q); updates and queries O((E+Q) log² U), plus input/output costs. Per-warehouse processing and compact triple arrays reduce peak memory. A typical implementation should avoid allocating a map per tree node per event or three redundant coordinate structures. Handle U=0 without special-case errors. Benchmark 150k events and 100k queries with one dominant warehouse, not only many tiny partitions. The time target is hardware dependent; require measured evidence and credible analysis, not an exact wall-time gate.

## Other defensible approaches

Offline dominance counting via divide-and-conquer over time (or an equivalent CDQ technique) can convert each sign change into an additive point update and each rectangle into four signed prefix requests; use a 1D compressed y structure during x-ordered merges. This can use O(E+Q+U) extra space with careful reuse and O((E+Q) log²(E+Q)) time. Ties must put updates at or before the relevant time cutoff and exclude points exactly on either spatial upper boundary. A sparse segment tree of compressed coordinate arrays or a range tree with point updates is also defensible. A blocked or spatial partition approach may be acceptable if it has a credible bound and actual performance on adversarial skew. LLMs may help inspect schema or produce code/test generators; external model calls are not a sensible per-query dependency for exact large-batch aggregates. Do not penalize a justified alternative that meets the contract.

## Why naive solutions fail

- Scanning all events for every query costs O(EQ), up to 15 billion event examinations before aggregation.
- Sorting by time and maintaining a map is necessary but not sufficient if each rectangle scans all live coordinates.
- Summing signs of individual deltas counts movements rather than cells. Net zero can hide one positive and one negative bin.
- Dense grids or per-cutoff copies explode with billion-unit coordinate gaps or repeated snapshots.
- A cache keyed by query ID loses independent queries; caching only by timestamp still leaves spatial work.
- A sparse 2D tree with a dense inner array per outer node can still require quadratic memory.

## Fixture discoveries and concrete checks

In the checked-in ledger m2 is duplicated; it must contribute once. OAK (0,0) is +5 at time 0, +9 at 10, zero at 20, -1 at 21, zero at 25. OAK (-4,7) is -4 at 10 and zero at 20. At time 25 the +2 and -2 at distinct cells cancel in the net but not in sign counts. OAK points (10,7) and (-4,20) lie on exclusive boundaries of several queries. SFO (0,0) is independent. The large sparse point is present only from timestamp 15.

Expected result triples in physical-line order (net_units, positive_cells, negative_cells):
1. (0,1,1)
2. (5,1,1)
3. (0,0,0)
4. (-1,0,1)
5. (99,1,0), same query ID as line 1
6. (11,1,0)
7. (27,4,1)
8. (0,0,0), known empty warehouse
9. unknown_warehouse, q8
10. invalid_query, line 10
11. invalid_query, line 11
12. (5,1,0)
13. invalid_query, line 13

Additional hidden checks:
- Single cell with +5, -12, +7 at increasing cutoffs gives (5,1,0), (-7,0,1), (0,0,0). Queries just before each change should show the earlier state.
- A cell with +5 and -5 at the same timestamp is zero at that exact cutoff; permute event order and reverse query order.
- Events at x=1000000000 or y=1000000000 are included when upper bound is 1000000001, excluded at upper bound 1000000000. Also test lower bound inclusion at -1000000000 and nonexistent boundaries between adjacent compressed coordinates.
- Put one million units into 3,000 distinct cells, ask for the entire rectangle: expect 3,000,000,000 net and 3,000 positive cells. Add matching negative cells to check cancellation and counts.
- Empty catalog with declared warehouse; zero query lines; only malformed queries; duplicate event with extra ignored metadata; conflict on a repeated event ID; invalid JSON number types; preserve no-output-on-invalid-catalog behavior.
- Seeded randomized oracle: generate 1–60 events over 2–4 warehouses and a small coordinate set, with duplicate IDs identical, many same-time events and cutoffs at exact times. For each query independently sum all deduplicated eligible events into a map, filter by half-open rectangle, count positive/negative balances, and compare all three numbers and ordering. Shuffle inputs and run twice. A naive oracle is intentionally fine for tiny test cases.
- Scale workload: 150k distinct events in one warehouse, sparse coordinates spread over the full range, timestamps shuffled, 100k queries with mixed wide/narrow rectangles and repeated cutoffs. Also generate a second variant with hot cells and a large proportion of repeated x or y values. Measure wall time and peak RSS (e.g. /usr/bin/time -v on Linux, /usr/bin/time -l on macOS) with stdout redirected to a temporary file; validate output count and sample against the independent oracle. Avoid using elapsed time alone as proof of correctness.

## Likely AI-agent failure modes

One-shot implementations often use a dense 2D array after independent x/y compression (still quadratic), use <= at both rectangle edges, count event sign rather than balance sign, neglect zero transitions, sort in place and return sorted query results, deduplicate query IDs, or group only by coordinate without warehouse. Inspect whether updates have the correct signed change for each indicator and whether queries at equal event timestamps see all updates. Check integer widths and behavior with no points. A generated benchmark containing only one query, tiny coordinate sets, or identical cached queries is not strong scale evidence.

## 60-minute prioritization and walkthrough

0–8 min: read customer requirements and fixtures; articulate cutoff, bounds, sign transitions and input contracts. 8–15: choose design and write a tiny independent oracle or explicit examples. 15–40: implement historical state and spatial aggregation; get exact fixture outputs. 40–52: verify edge cases and a seeded differential test. 52–60: benchmark, inspect memory use and explain tradeoffs or limitations. If stuck, prioritize a correct measurable partial solution and clearly identify the scaling gap rather than hiding it.

Ask the candidate to walk through a single sign-changing update, a rectangle with both lower and upper boundary points, and a query issued at a timestamp with two events. Ask why the result order remains correct when the query IDs repeat; inspect the storage allocation and asymptotic bound on a single very large warehouse. Review the actual diff and tests; ask what AI-generated code was changed after verification, what the candidate can defend independently, and what would need redesign for truly online queries.
