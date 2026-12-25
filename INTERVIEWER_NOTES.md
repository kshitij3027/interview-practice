# MarketLens — POST-PRACTICE ONLY

Do not read until the 60-minute exercise is over. The original customer objective is a weighted purchase-price benchmark for repeated historical review windows. The intended structure is a static range weighted order-statistic query plus weighted absolute deviation, after global latest-revision reconciliation. It is not a live update problem; all rows are available and queries refer to the final snapshot.

## Strong solution
1. Scan unique delivered revisions and retain the largest revision for each global lot ID. Only then filter to settled and partition by (market, sku). Do not filter pending/void first or group before resolving the winner.
2. Sort settled lots within each group by effective minute. Binary-search the first index at each query boundary (lower_bound for both start and end). Equal timestamps at a boundary must all be included/excluded together. The resulting half-open range length is the lot count.
3. Coordinate-compress distinct integer unit prices per group. Build persistent segment-tree prefix roots over price ranks: each newly inserted lot increments quantity and extended value (units * price) along the path. Root zero is empty. Use integer index nodes in a contiguous vector; allocate only touched nodes. A query is the difference of two roots. Root quantity difference gives total units. For nonempty range select rank ceil(total units / 2) by descending using left-child quantity difference. Equal prices are aggregated. While descending accumulate the quantity and extended value strictly below the selected price, or compute these with another prefix traversal.
4. Let m be selected price, W total quantity, S total extended value, B quantity strictly below m, T extended value strictly below m. Adjustment = m*B - T + (S-T) - m*(W-B). Lots equal to m contribute zero in the second term. All quantities and extended values use int64_t, including multiplication and rank calculation. No float, no median averaging. Empty query returns NA, not zero benchmark.
5. Format results in original query order, even when grouping internally. No need to hold every group's index concurrently: process each group and release its tree after answering that group's queries.

With N raw deliveries, M settled winners, Q queries and P distinct prices in a group, revision selection expected O(N) with hash map or O(N log N) ordered map; sorting/compression O(M log M); building O(M log P); each query O(log M + log P), excluding formatting. Persistent node memory O(M log P) worst case plus O(N+Q) input/result storage. For P=200000 depth <=18, at most 3.8 million nodes with two 32-bit child indices and two 64-bit sums (~91 MB at 24 bytes/node; verify sizeof). Reserve capacity or avoid holding references across vector growth. Even a single skewed group should fit 512 MiB with compact nodes. For P=1 handle leaf directly. No need to allocate one node per possible price (up to 10 million). Benchmark actual wall-clock and RSS, not just theory.

## Alternatives
A weighted wavelet tree/matrix with per-level prefix quantity and extended-value sums can answer rank and deviation queries in O(log P), O(M log P) storage, with good locality. Correct offline parallel binary search over price plus Fenwick range sums on time ranks can find weighted median and below-price aggregates with O((M+Q) log P log M) work and O(M+Q) or modest extra memory; discuss constants and actual timing. Mo's algorithm with an incremental compressed-price Fenwick tree (quantity and value) is defensible if measured, but worst-case pointer movement and logarithmic updates may miss 8 seconds. A simple exact sorting oracle for small cases is valuable even if not viable for production. LLM-assisted design is welcome; any approximate or guessed result is not acceptable. No external service needed.

## Fixture answers (tabs shown as spaces for readability)
These were independently computed by expanding the tiny fixture's unit quantities only; never expand production units.

    audit ok 3 10 0 500
    audit ok 3 16 100 660
    boundary ok 2 5 100 0
    east ok 1 7 140 0
    empty empty 0 0 NA 0
    zero ok 1 5 0 0
    missing empty 0 0 NA 0
    other ok 1 20 999 0

Discover L2 relocates to EAST, L3's higher revision appears first and changes its minute and quantity, L5 is void, L6 is a retry, L7 pending, L8 a different SKU. The first audit contains exactly five zero-price units and five units at 100, so zero wins the lower tie. The second audit includes minute 30 but not minute 10. The boundary query excludes minute 25. Query ID audit repeats. Zero price is not missing.

## Hidden checks and differential verification
- Query before all purchase rows: still sees final snapshot. Shuffle all purchase rows and place queries between them, preserve query relative order; answers invariant.
- Revisions 1 settled, 3 pending, 2 settled delivered later: no purchase. Then revision 4 settled in another market and SKU: exactly one purchase in the new group and time. Conflicting obsolete revision invalidates the whole export (existing loader).
- Two lots at the same minute, same price and distinct IDs count twice; duplicate revision delivery counts once. Query ending at that minute excludes both; starting there includes both.
- Equal weights 2 at 10 and 2 at 20 -> benchmark 10, adjustment 20; 3 units at 0 and 4 at 10 -> benchmark 10, adjustment 30. One giant cheap lot beats many expensive one-unit lots. All same-price yields adjustment zero; empty result has NA.
- 100,000 lots of 1,000,000 units each at price 0 and 100,000 at price 10,000,000: total units 200,000,000,000; median 0; adjustment 1,000,000,000,000,000,000. Use all lots within one window. Confirm signed 64-bit multiply before aggregation.
- Same query ID in different groups; unknown market or sku; empty input, no queries; no state leak. Repeated calls should not mutate Batch.
- Differential test random small snapshots with revisions/retries and repeated times; reference selects largest global revision, filters matching settled lots for each query, sorts by price, accumulates quantity until rank, then calculates cost via direct sum. Compare exact output lines, not just medians.
- Stress: python3 generate.py > /tmp/marketlens-large.txt ; /usr/bin/time -v ./marketlens /tmp/marketlens-large.txt > /tmp/marketlens-results.txt . Check 150000 output rows, elapsed and RSS. Add full-window queries with one-minute boundary shifts, single-price extreme, all-distinct prices and one dominant group. Generator exercises size/skew but not revisions or every adversarial pattern. Use smaller oracle batches and selected sampled full-scale queries for correctness. Baseline validation alone does not prove report performance.

## Likely agent failure modes
Agents may implement arithmetic mean, ordinary median of lots, interpolate an even median, expand units, scan/sort a range for each query, or use a net signed cost. Other common failures: grouping before revision selection, using last row rather than largest rev, accidentally treating zero as absence, including the end minute, overwriting repeated query IDs, integer overflow via 32-bit multiplication, allocating a full price universe per group, references invalidated by vector reallocation, and silently materializing all prefix states.

## Suggested interview progression
0–8 min: inspect input and contract, confirm tie semantics, identify static final snapshot. 8–18: resolve revisions, grouping, get a small exact oracle. 18–40: implement reusable query state and rank/cost logic; use incremental checks. 40–52: fixture plus edge/differential tests; build optimized and stress test. 52–60: explain invariants, complexity and remaining limitations. If time runs short prioritize correct exact small results and a clear scalable plan rather than hiding incomplete behavior.

## Walkthrough inspection points
Ask candidate to trace L2 and first audit, explain why both boundaries use lower_bound, why root subtraction is valid, why choosing the lower weighted median minimizes absolute adjustment, and show derivation of the cost equation. Inspect integer types, memory layout, one-price and empty paths, results keyed by index, preservation of loader, test independence, and evidence of performance rather than agent claims. Ask what would change if live revisions and queries were interleaved with arrival-time semantics; this is not required implementation. Discuss whether exactness permits external LLM calls and how they would be verified.
