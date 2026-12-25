# POST-PRACTICE ONLY — PulsePack interviewer notes

Do not read until the timed exercise is complete.

## Underlying structure and strong approach

After normalizing the input, index the n readings 0..n-1 and boundaries 0..n. A packet [i,j) is legal when j-i is in [L,U], its byte sum is at most B, its max-min signal spread is at most S, and all epochs agree. For fixed i, ignoring the minimum length, the feasible end boundaries form a contiguous interval up to R[i]. Legality is hereditary under removing a reading, because byte sizes are positive and spread cannot increase. Consequently R[i] is nondecreasing as i advances, with R[i]=i for an individually oversized reading. An epoch recurrence after another epoch does not restore the same contiguous run.

Compute R[i] with a sliding window maintaining sum and monotonic max/min deques; cap length at U and reject an epoch change. On a failed extension do not corrupt the window; either test the prospective value using current extrema or extend and roll back carefully. If the window is empty and the first element is illegal, advance both boundaries appropriately. Each reading enters and leaves once, so O(n) time and space. Alternatively compute independent bounds for byte sum, spread, epoch run and length then take their minimum; prefix sums plus binary search for byte bounds is O(n log n). Sparse range extrema queries plus binary search are also defensible if memory is controlled.

The optimization is a shortest-path problem on an implicit acyclic graph of boundaries, but materializing all legal transitions is quadratic. Use suffix dynamic programming:

- dp[n] = 0, count[n] = 1. An unreachable state has cost +infinity and count 0.
- For i from n-1 down to 0, consider j in [i+L,R[i]]; an empty range or no reachable j makes i unreachable.
- dp[i] = fee[i] + min(dp[j]) over reachable continuations. count[i] = sum(count[j]) for all minimizing j, modulo M. Store the smallest minimizing j as next[i].
- A segment tree over already-computed boundary states storing (minimum cost, sum of counts at that minimum, smallest boundary) supports range queries and point updates in O(log n). Merge disjoint sets: choose lower cost, or sum counts and choose smaller index on equal finite cost. Infinite states contribute nothing. Use a neutral unreachable identity. Never decide reachability from the modular count.
- If dp[0] is finite, follow next from zero until n; emit readings[j-1].seq for each boundary j. Since seq strictly increases, the first differing boundary decides lexicographic order; suffix optimality recursively handles the remainder. Do not compare total packet counts or entire lists.

Planning complexity O(n log n) time and O(n) auxiliary space; normalization O(n log n) for sorting plus O(raw) deduplication, O(n) retained records, and raw JSON parse overhead. Reconstruction is O(number of packets). For Python, a tree with parallel arrays or iterative tree of tuples is practical; watch allocation churn and memory at 300k records. A bounded brute-force DP can serve as an oracle only. A more advanced O(n) suffix scan is possible because the query interval endpoints move monotonically in reverse; a two-stack aggregate queue with the same associative min/count/index aggregate can insert newly eligible smaller j and evict expired larger j. Each state enters/leaves once; skip or empty windows must be handled explicitly. No requirement to implement this optimization. A forward approach may calculate the same minimum/count but needs additional care for globally smallest boundary sequence; storing complete paths per state is quadratic.

## What to discover in the supplied export

The records are not sorted by time or seq, and a duplicated delivery must not count as an extra reading. Fees can be zero, so fewer packets need not be preferable. north-press repeats as an export ID but is independent. west-pump has many tied plans, sparse seq including zero, equal values and exact max_spread=0. east-line contains a recurring epoch with no legal plan. south-line exposes exact byte/spread equality and a case where largest-packet-first is more expensive. The second north-press has a legal longest first packet but that choice strands a suffix shorter than min_samples. oversize and offline distinguish impossible and empty.

## Fixture answers (verified independently by exhaustive boundary enumeration)

In original export order:

| ID | Status | Cost | Ways | Ends |
|---|---|---:|---:|---|
| north-press | ok | 7 | 1 | [50,90] |
| west-pump | ok | 0 | 13 | [0,2,4,8,12] |
| east-line | impossible | — | — | — |
| south-line | ok | 13 | 1 | [1,4,6,9] |
| north-press | ok | 11 | 1 | [2,4] |
| oversize | impossible | — | — | — |
| offline | ok | 0 | 1 | [] |

## Hidden checks (not part of the candidate branch)

1. All-zero fees, n=100, L=1, U=100, single epoch, uniform value, size 1, max_bytes=100: cost 0, ways pow(2,99,1000000007), every seq in ends. This catches count overflow and tie preference for fewer packets.
2. n=4, L=2,U=3, all other limits loose, fees [4,2,7,0]: only valid complete plan is lengths [2,2], cost 11. Reject greedy longest-first.
3. n=3, L=1,U=3, values [0,4,8], max_spread=4, sizes 1, fees [2,1,9], one epoch: optimal lengths [1,2], cost 3, ways 1. Adjacent differences alone incorrectly allow [3].
4. n=4, L=1,U=4, epochs [A,B,B,A], all values equal, sizes 1, fees [1,5,0,2], loose limits: cost 8, ways 2, lex smallest ends all four seq values. Crossing an epoch boundary is illegal even with recurring A.
5. n=3, L=1,U=3, sizes [2,3,2], B=5, fees [2,5,5], same epoch/value: cost 7, ways 2, lex smallest ends after first and third readings. Exact byte equality is legal; tie must compare first cut.
6. A single oversized reading at beginning, middle and end, including n=1. All impossible; no window stalls or dropped readings.
7. Empty export when L>1 gives exactly one zero-cost plan. Empty batch gives []; repeated export IDs preserve independent results in input order.
8. Conflicting retry even at an unreachable reading rejects whole input with no stdout; identical retry with changed extra undocumented field is ignored; float and boolean integers are rejected.
9. Deep export: n=300000, L=1,U=n, uniform epoch/value, size 1, max_bytes=n, fees zero. Cost 0, ways pow(2,n-1,M), ends all seq values; no quadratic memory/time or recursion overflow.
10. Random differential testing: n=0..12, random fees 0..7, signed values, positive bytes, random epoch labels including recurrences, varying L,U,B,S. Enumerate every cut subset, reject any illegal packet, then compare minimum fee, modulo count and smallest end list. Shuffle delivery order, inject exact retries, and assert input is unchanged.
11. Review aggregate behavior when a reachable minimum has a zero modular count (can unit-test aggregation with synthetic states); finite cost must remain reachable and retain the minimum index.
12. Wide numeric bounds: sparse seq near 10^12, values -10^9 and +10^9, exact spread 2*10^9, large byte sums and fees; no float or 32-bit overflow.

## Common AI-agent failure modes

A one-shot LLM often chooses greedy longest packets, enumerates legal cuts, recomputes each packet's extrema, stores every optimal plan, or finds a minimum cost but loses tied counts. Check whether the candidate challenged those choices and tested against an independent oracle. Look for off-by-one around [i,j), index-versus-seq confusion, double counting equal minima in aggregate queries, incorrect reachability on count=0, and window corruption after a failed extension. A model may propose an LLM for the numeric optimization; it must still enforce exact outputs and justify cost/latency at scale.

## Suggested 60-minute prioritization

0–8 min: inspect fixture, clarify the objective and legality. 8–20: derive the feasibility interval and correctness baseline; choose the state and aggregation. 20–42: implement efficient planning, counting and reconstruction. 42–55: compare targeted and randomized cases against an independent small oracle; check a skewed large case. 55–60: walk through invariants, complexity, measured results and gaps. If behind, a verified correct small-case implementation plus a precise scale plan is better than a broken optimized one.

## Walkthrough

Ask why the feasible endpoint range is contiguous, how an oversized reading is handled without stalling, why the minimum length is imposed separately, why the recurrence is globally optimal, and why the smallest optimal next boundary yields the required ordering. Ask how the count aggregate avoids double-counting and how reachability survives modulo zero. Inspect worst-case allocation patterns and repeated scans, test exact ties and an impossible suffix, and ask for concrete evidence of verification and how AI helped. The 15-second and memory targets are requirements, not measured results for this unfinished starter.
