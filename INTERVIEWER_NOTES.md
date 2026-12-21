# INTERVIEWER NOTES — CaseMesh

**POST-PRACTICE ONLY. Do not open before the 60-minute attempt.**

## What the interview is testing

This is an offline dynamic connectivity problem with aggregate metadata. The challenge is to recognize that the groups can split when evidence expires: ordinary union-find can merge but not delete arbitrary edges. Queries are all supplied together, and only queried minutes matter. There is no need to create a group snapshot for every possible minute or to simulate every time tick. All outputs are exact; a model may help interpret requirements or generate tests but cannot approximate the result.

Inspect the fixture before designing: L1 arrives twice with reversed endpoints; L2 is independent parallel evidence and survives L1's expiration; L4's expiry at 18 does not break connectivity because L5 temporarily closes a cycle. At 19 the group really splits. At 25 one relationship expires exactly as another activates. L6 and L7 never expire; their effort totals exceed signed 32-bit range. C10 sorts before C2 in ASCII order. Z is isolated and self-membership is true. The two q entries are independent and cannot be keyed solely by ID.

## Strong approach

1. Intern each case ID into a dense integer index; initialize parent, size, effort and representative arrays. Sort distinct query timestamps and associate queries with their original positions. For each link, binary-search the first queried time >= start and first queried time >= end (or number of times for null). Skip an empty range.
2. Build a time segment tree (iterative power-of-two layout is fine). Store each edge's index in the canonical nodes covering its active half-open range of queried time indices. No need to materialize a graph for each time.
3. Traverse that tree. On entering a node, save the length of a history stack, union the endpoints of its stored edges, and update size, effort and minimum representative on the surviving root. Use union by size/rank without ordinary path compression. For each successful union, record the changed parent and all changed root fields (or enough to restore them exactly). Redundant edges/self-links require either no history record or a consistent no-op marker.
4. At each leaf answer all its queries using root lookup; write by original query index. On leaving the node roll back exactly to the saved stack size, including metadata. Output in original order. No changes to source records.

Correctness invariant: the edges applied along a root-to-leaf path are exactly those active at that leaf's query timestamp. Union closure equals reachability in an undirected graph. Disjoint-set roots represent disjoint groups, so combining root sums counts each case once. Undoing successful unions in reverse order restores the exact state at the parent, including the representative, so sibling times cannot contaminate each other. This also explains why edges with distinct IDs and equal endpoints need no special counting after they have been correctly mapped to validity ranges.

Let N=cases, E=distinct links, Q=queries, T=distinct query times. Sorting and indexing cost O(Q log Q + E log(T+1)). Each edge is stored in O(log(T+1)) nodes; union-by-size bounds each find to O(log(N+1)) worst case. Total time O(Q log Q + (E log(T+1)+Q) log(N+1) + T + N). Space O(N+Q+T+E log(T+1)) including output, tree buckets and history; the current path contains at most N-1 successful unions, not all edge copies. Numeric effort fits Number exactly (<=10^14), but a typed Int32Array or bitwise coercion for effort is wrong; Float64Array or normal numbers work. Tree recursion is logarithmic, not linear in N. Avoid one object per edge occurrence; store edge indices in compact buckets and use numeric arrays. Allocating a dense array indexed by the minute value is impossible.

## Alternative defensible designs

- Time-block decomposition: for each block, union edges active throughout it once, then temporarily apply the block's changing edges for each distinct time and roll back. Valid if queries are concentrated or volatility is low; explain costs in terms of number of blocks and changing edges, not just average behavior. Worst-case can approach O(E * number_of_blocks + T * E) plus finds, so benchmark adversarial intervals and honestly state limitations.
- Grouping equal timestamps and rebuilding per distinct time is a useful independent oracle or partial solution, not production-scale when T is large. A sophisticated fully dynamic connectivity data structure could handle a sweep with add/remove events, but implementation complexity is disproportionate to one hour. A library is acceptable if it really supports deletion and group aggregates, is reproducibly installed, and the candidate explains its guarantees.
- Divide-and-conquer across time with edge ranges passed down, not preallocated buckets, is equivalent if it maintains restoration; account for edge copying and transient memory. Path compression is acceptable only if *every* mutated parent is logged and complexity is reassessed.

## Fixture oracle

Independently calculated by repeatedly expanding the set reachable through active evidence for each query, summing distinct case weights. Output order matters.

| id | size | effort | representative | peer_in_group |
|---|---:|---:|---|---|
| q | 4 | 80 | C10 | true |
| before | 1 | 20 | C2 | false |
| start | 2 | 35 | C10 | true |
| cycle-break | 4 | 80 | C10 | true |
| split | 2 | 45 | C3 | false |
| parallel | 2 | 35 | C10 | true |
| switch | 3 | 65 | C2 | false |
| end | 1 | 5 | C4 | false |
| wide | 3 | 3000000000 | C5 | true |
| self | 1 | 1 | Z | true |
| q | 4 | 80 | C10 | true |

## Hidden checks and test protocol

- Cases A/B/C with efforts 1/2/4; links A-B [1,3), A-B [2,5) (different IDs), B-C [3,4). Query A vs C at 1,2,3,4,5 in shuffled order: sizes 2,2,3,2,1; efforts 3,3,7,3,1; membership false,false,true,false,false; representative A throughout. The active parallel edge must survive expiry of the other.
- Triangle A-B [1,9), B-C [2,4), A-C [3,6). At 3 and 4 all three remain connected; at 6 C splits. Query C before and after; verify minimum representative and sums restore on both sides of split. Include a self-link, repeated endpoints, repeated timestamps and queries of both directions.
- Case IDs 'C10','C2','a','A' in one group; representative A regardless of input order or union root. Three 10^9 efforts require 3,000,000,000; 100,000 of them total 10^14.
- Links that are active at no query time, end at first query, start at last query, or extend indefinitely; use timestamps 1 and 10^12 and many queries at one time. Empty queries must return [] and not crash. No links means all singleton groups.
- Same link ID reversed and missing/null end: normalized retry. Same ID changed start/end or endpoints: validation fails before stdout. Different link IDs with identical payloads are legal. Check input snapshots before and after calling report twice, shuffle link/case order, repeat query IDs, and compare outputs by position.
- Differential test: generate hundreds of tiny random batches (N<=12, E<=30, Q<=30), compute active adjacency for each query, traverse from requested case, compare size, effort, min, membership and order. Include cycles and duplicate timestamps. This is a correctness oracle only.
- Scale: run node generate.mjs 100000 and then time the completed CLI with stdout redirected; monitor peak RSS (e.g. /usr/bin/time -v on Linux). The generator produces 100k cases, 200k links and 200k queries; ingestion alone was measured, not the completed algorithm. Add adversarial exports with a single huge component, overlapping long intervals, all distinct query times, many duplicate timestamps, repeated split/rejoin, and links outside queried minutes. Track elapsed computation separately from parsing/serialization if possible. Do not treat the generator as a proof of worst-case feasibility.

## Typical AI-agent failure modes

- A one-shot agent sweeps time and calls union on starts but ignores deletions, or attempts to remove a parent edge from union-find. Both are wrong.
- A per-query BFS or rebuilding union-find passes fixtures but scales as O(Q(N+E)) in the worst case.
- Rollback without undoing size, effort or representative; compression modifies parents outside history; snapshot history counts attempted unions differently from successful ones.
- Treating end as inclusive, null as zero, timestamps as dense integers, or dropping the second parallel interval when the first expires.
- Deduplicating queries by id, returning sorted time order, comparing representative with localeCompare/natural sort, or using 32-bit integer arithmetic for effort.
- Mutating normalized records, rewriting validation to allow bad references, or using sample-derived assumptions about link lifetimes. Agent-produced performance claims without actual timing.

## Interview pacing and walkthrough

0–8 minutes: inspect customer contract and data; identify deletion/split issue and exact aggregation. 8–15: choose design, map data and state invariants, decide how to validate. 15–40: implement core, restore state reliably and wire queries. 40–52: compare fixture and random oracle, resolve boundary and rollback bugs. 52–60: demonstrate working CLI, run scale if feasible, explain tradeoffs and incomplete parts. Reward honest partial progress.

Ask the candidate to trace L4 expiry at 18 and L5 expiry at 19, then show the exact operation that restores effort and representative before a sibling time. Ask what happens to history for a redundant edge. Inspect how the query minute maps to [start,end), repeated query ordering, integer representation, memory per edge copy and complexity when all times are distinct. Ask for the most useful test they wrote and how they checked any AI-generated reasoning. If a naive oracle is all that works, ask for a concrete scalable migration plan; apply rubric caps rather than awarding full design points.
