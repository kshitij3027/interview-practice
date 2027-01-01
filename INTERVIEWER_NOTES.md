# PerfAtlas — POST-PRACTICE ONLY

Do not read before attempting the exercise. Estimated difficulty 9/10 for 60 minutes with AI.

## Structure and strong approaches

This is a weighted offline 3D dominance-reporting problem with strictness in at least one coordinate, grouped by workload. Each qualifying point contributes a count, weight and minimum lexical ID. The aggregate operation is componentwise addition of count/weight and minimum of witness (null is identity). It is associative and commutative.

One strong approach: group by workload; sort by (latency, memory, cost); process runs of identical triples. For each run, query the already inserted points with memory <= current memory and cost <= current cost, then insert the entire run. Lexicographic order guarantees every qualifying distinct triple precedes this run; the remaining two bounds exclude incomparable earlier points. Equal triples cannot qualify for each other; batch query before insert. Aggregate each equal run into count, sum and min ID for insertion. Reuse its query result for all its members.

A compressed two-dimensional Fenwick structure works: compress memory; for each potential insertion point, register its cost in every outer Fenwick update bucket. Sort/deduplicate each bucket's costs, then allocate inner Fenwick cells storing count, traffic and min witness. Use upper_bound for inclusive queries and lower_bound for exact insertions; prefix queries visit disjoint regions, so no double counts. Min witness is valid because this is insert-only and prefix decomposition uses disjoint sets; no subtraction of minima. Compact arrays and integer ID ranks may reduce object overhead. For n active points in a workload, O(n log² n) time and O(n log n) auxiliary space; plus sorting and O(n) output. Building inner coordinate lists can also cost O(n log² n). Process one workload at a time; retain final result ordering. Loader uses O(R) memory/time plus sorting, R raw revisions.

A lower-memory alternative: offline CDQ divide-and-conquer over lexicographically ordered distinct-triple groups, aggregating contributions only from left groups to right groups with inclusive memory/cost comparisons. At each merge, order by memory and query a 1D compressed cost Fenwick structure. Reset cells touched by the merge (minimum is not invertible). Each earlier/later group pair crosses exactly one split. O(n log² n) time with O(n) auxiliary storage is possible with careful implementation; avoid sorting and rebuilding oversized arrays at every recursive node. Other exact range-query approaches or optimized compiled implementations are acceptable. A spatial index may work in practice but must explain worst-case skew; vectorized all-pairs still scales quadratically. Hybrid proposals must retain exact guarantees; probabilistic sampling or model rankings cannot certify counts.

## Why naive approaches fail

Pairwise comparison is 10^10 comparisons at 100k profiles in one workload. Sorting by only one metric cannot account for tradeoffs in the other two. A single total score loses the partial-order semantics. Filtering to a Pareto frontier loses qualifying non-frontier alternatives and their traffic. Deduplicating metric triples loses multiplicities; including self then subtracting counts/weight does not fix lexical minimum witness. A dense grid cannot fit sparse 10^12 coordinates.

## Discoveries and traps

The fixture includes out-of-order revisions, a retry with extra metadata, a workload move and a retired winner. Equal triples represent distinct IDs, zero traffic does not imply no witness, and large traffic needs exact integer arithmetic. Inclusive ties in individual metrics differ from all-equal exclusion. Witness order is ID order, not metric order, not highest traffic. Same-workload filtering is mandatory. No queries should depend on input ordering or previous calls.

Independent expected fixture results (id, count, traffic, witness; dash = null):
```
edge-a 1 100 edge-d
edge-b 1 100 edge-d
edge-c 0 0 -
edge-d 0 0 -
edge-e 0 0 -
edge-f 5 242 edge-a
edge-g 5 242 edge-a
edge-h 8 374 edge-a
edge-z 4 152 edge-a
isolated 0 0 -
move 0 0 -
s-a 0 0 -
s-b 2 2000000000000 move
s-c 0 0 -
s-d 4 2000000000002 move
```

## Hidden checks

1. All metrics identical, 100k distinct active IDs: all answers zero/null, no mutual improvements.
2. Strictly increasing triples in one workload: profile at position i has i alternatives (zero-based) and prefix traffic; lexical witness need not be the immediately previous ID.
3. Antichain with latency increasing while memory decreases: no improvements, even if costs equal.
4. Equal latency and memory but different cost: inclusive comparisons.
5. Equal latency and cost but different memory: inclusive comparisons.
6. Equal memory and cost but different latency: inclusive comparisons.
7. Several equally measured qualifying alternatives, some zero traffic: count all, min ID even when its traffic is zero.
8. Workload migration, retirement and later reactivation in nonchronological deliveries; conflict on a stale revision must reject the whole input.
9. One isolated workload with very poor metrics and several superior profiles in other workloads: no cross-workload results.
10. Sparse coordinates near 10^12, traffic sums > 2^32, arbitrary ID order including uppercase/lowercase.
11. Repeated shuffles of the same records; identical output; repeated calls to review do not leak state.
12. One large skewed workload with repeated triples and distinct coordinate values; compare sampled queries to independent pairwise oracle and measure time/memory separately.
13. Empty export and singleton, malformed documented fields, booleans in integer positions and conflicting retries.

## Likely AI-agent failure modes

Agent emits a quadratic nested loop after reading a tiny fixture; implements a Pareto front only; uses strict inequality in all coordinates; inserts equal triples one-by-one; subtracts self but returns self as min witness; uses zero traffic to detect empty results; collapses IDs with equal measurements; treats newest delivery as latest revision; copies a Fenwick sum template with an incorrect min reset; assumes evenly sized workloads. Ask candidate to construct counterexamples and test invariants rather than simply trust generated code.

## 60-minute priorities and walkthrough

0–8 min: read data/loader and explain exact comparison, output, and skew. 8–18: choose algorithm and articulate how ties, aggregation and witnesses work; write a small brute-force oracle if helpful. 18–42: implement the core, first on one workload then integrate. 42–55: test small adversarial inputs, randomized oracle and representative scale if time permits. 55–60: explain complexity and gaps. Inspect equal-triple processing, inclusive bounds, coordinate sparsity, aggregation identity, witness selection, memory allocation, and whether correctness evidence extends beyond the fixtures. Ask what the candidate delegated to AI and how they validated it. Do not require a specific algorithm if another design meets the contract.

The executable evaluator suite is separate from the starter tests. Run after implementation from the repository root: python3 -m unittest discover -s evaluator -v. It includes independent small exact checks, not timed production benchmarking. The scale cases described above are additional manual checks.
