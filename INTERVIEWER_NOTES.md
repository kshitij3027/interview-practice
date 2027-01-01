# POST-PRACTICE ONLY — GrantBridge interviewer notes

## Underlying structure and strong approaches

This is a capacitated bipartite transportation / min-cost maximum-flow problem with lexicographic objectives. For each program use a source, one vertex per fund, one per request, and a sink. Source-to-fund capacities are balances; fund-to-request capacities are offer caps with per-cent fee costs; request-to-sink capacities are demands. Missing offers are absent edges. Fund and request vertices must remain distinct even when their textual IDs match.

The first objective is maximum flow regardless of its cost. To encode urgency before fees for a fixed flow, put a penalty B on each standard request-to-sink edge, zero on urgent ones, where B = U * max_fee + 1 and U = min(sum balances, sum demands). The actual fee difference between any two feasible plans is at most U * max_fee. Therefore reducing standard flow by one cent always dominates any fee improvement. Send maximum flow, not just flow whose incremental cost is negative. The penalty is artificial; recompute actual fees from allocations. Ruby Integer avoids overflow. An equivalent exact two-phase approach computes maximum flow and then solves a fixed-flow min-cost problem with the penalty, or explicitly optimizes urgency and fixes it before fees. A pair-valued lexicographic cost implementation is also defensible with correct shortest-path comparisons. An integer-capable optimization library is acceptable if setup, integrality and numerical behavior are demonstrated; floating-point objective scalarization can break priority. No external solver is necessary.

A practical approach is successive shortest augmenting paths on a residual network with paired forward/reverse arcs, maintaining node potentials for nonnegative reduced costs and using Dijkstra with a binary heap. Original edge costs are nonnegative. For each shortest path push its full residual bottleneck, update both directions, then update potentials for reached vertices only. Do not stop when path cost is positive. Reverse edges may undo earlier transfers and must have negative original costs. Extract each original offer's net flow from its residual capacity, compute actual objective totals independently, omit zero allocations, sort by pair. Stable iteration/tie policy gives deterministic output; equal optimum allocation identities need not match an oracle.

Let V = F+R+2 and E = F+R+O. Space O(V+E), including reverse edges (plus input/output). With a heap, A augmentations take O(A E log V) time; A is not guaranteed O(V) or O(E), and worst-case successive shortest paths can be pseudo-polynomial in flow value. Full-bottleneck pushes usually make the supplied sparse generator practical; do not claim strong polynomiality. If using a simple O(V^2) shortest-path scan or Bellman-Ford/SPFA, compare actual measurements and explain worst-case limitations. Cost-scaling algorithms or specialized transportation solvers are alternatives for more adversarial workloads. The candidate is not required to implement a theoretically optimal solver in an hour. Benchmark the completed implementation rather than promising a hard timing guarantee.

## What the data reveals and why naive approaches fail

- The north program includes duplicate F1/B, zero balance F0, zero demand Z, a zero-cap offer and a positive urgent request that cannot be funded. Deduplicate identical offer records before any capacity is counted.
- The south program demonstrates the need to change earlier decisions. Taking cheap F1/A first strands F2; the optimal plan uses F1/B and F2/A.
- North demonstrates that maximizing urgent count, or optimizing fees before urgent cents, is the wrong objective. Funded cents always come first.
- Choosing the cheapest currently eligible edge, sorting donors by balance, or sorting urgent requests first cannot generally find global optimum. A maximum-flow-only solution may fund the wrong mix or incur excess fees. Separate urgent and standard greedy passes can destroy feasible total flow.
- Do not model each cent as an edge/iteration, use a fixed arbitrary penalty, cast to floats, count duplicate offers as extra cap, or share vertex IDs between programs. Artificial costs can exceed both JavaScript safe integer and signed 64-bit ranges.

## Fixture oracle (totals: funded, urgent_funded, fee_total)

- north: (19, 13, 19). One optimal allocation: F1/A 2, F1/B 6, F2/A 6, F2/C 1, F3/C 4. Independently checked by enumerating feasible allocations on this small fixture.
- south: (10, 5, 75). F1/B 5, F2/A 5.
- empty: (0, 0, 0); no allocations.
- large: (2000000000, 1000000000, 2000000000000000000); both offers fully allocated.

Check feasibility and objective totals rather than exact allocation identities if ties exist.

## Hidden checks (construct additional inputs after the interview)

1. Urgency outranks fees: one fund balance 1, one urgent and one standard request each demand 1; offers cost 1000000000 and 0 respectively. Expect (1,1,1000000000).
2. Total outranks urgency: fund X balance 2, Y balance 1, urgent A demand 2, standard B demand 2. Offers X/A cap 2 fee 0, X/B cap 2 fee 9, Y/A cap 1 fee 0. Expect (3,2,9) by reallocating one cent; do not accept a plan with total 2.
3. Fee optimization independently: two funds and two standard requests each capacity 1; costs X/A=1, X/B=2, Y/A=2, Y/B=100; all caps 1. Expect (2,0,4), not 101. Verify reverse arcs.
4. Duplicate offer cap: repeat X/A cap 2 fee 0 twice, balance/demand 5; expect (2,0,0), not 4. A conflicting duplicate must be rejected by existing loader.
5. Ten disjoint fund/request pairs each with balance/demand/cap/fee 1000000000, half urgent: expect (10000000000,5000000000,10000000000000000000). No overflow or float rounding. Add a one-cent tie-break fee difference on a large-cost alternative.
6. Identical textual IDs as fund and request, multiple programs with same IDs, zero caps, empty funds/requests/offers, isolated vertices. No leakage; output one row per program even if all zero.
7. Equal-cost alternate allocations: rerun identical input twice; output must be byte-identical except permissible whitespace. Permuting records must preserve optimal objective tuple, not necessarily allocations. Check positive amounts, ordering and aggregate invariants.
8. Differential test: generate tiny random programs (1–3 funds/requests, 0–3 balance/cap/demand, fees 0–5). Enumerate all integer choices per offer, discard infeasible plans, maximize tuple (total, urgent, -fee). Compare solver totals across hundreds of seeds; recompute feasibility separately. Include disconnected and duplicate cases.
9. Run production-shaped generator and measure wall time and peak memory; construct skewed one-to-many, long alternating rerouting chains and saturated expensive offers. No per-cent operations. Do not assume generator performance proves a universal bound.

## AI-agent failure modes and walkthrough

Agents often produce a plausible greedy allocator, incorrectly freeze urgent transfers, use an arbitrary penalty (e.g. 1000), add reverse edges with the wrong sign, forget to update paired residual capacities, update potentials for unreachable vertices, confuse residual capacity with net flow, terminate on positive path cost, or accidentally report transformed cost as fees. They also tend to compare exact allocation arrays on tied solutions, claim polynomial complexity without an augmentation bound, or test only the friendly fixture.

Suggested prioritization: 0–10 min understand contract/inspect fixtures and sketch model; 10–35 min implement correct allocation core and report; 35–50 min verify with adversarial examples and independent small oracle; 50–60 min benchmark or reason about scale and explain tradeoffs. A candidate may adapt timing.

Walkthrough inspection: ask candidate to trace south, identify original versus reverse edges and explain when a previous payment can be undone inside planning (no real payment is executed). Ask why B dominates all fees and why max flow must precede the other objectives. Inspect extraction, exact arithmetic, deterministic ordering, loader preservation and test oracle independence. Ask what they would change for much larger networks or if donors prohibited partial awards. Evaluate design reasoning, not memorization of algorithm names.
