# DispatchWindow — Interviewer notes
**POST-PRACTICE ONLY — do not read before the exercise.**

## Intended structure and one strong approach

This is a resource-constrained, time-dependent directed routing problem, with a batch of shared destination/deadline pairs and a bounded number of services and express transfers. The reverse direction matters: the objective is latest feasible departure, not shortest travel duration or earliest arrival. Time always advances during a service. The maximum downstream departure is a sufficient feasibility witness for an incoming service because waiting is allowed and handling constraints are lower bounds, not upper bounds.

Group requests by (destination, deadline). For each group, maintain layers for exactly k services and exactly w express transfers used (k=1..6, w=0..1). Each state at a hub stores its latest feasible first departure and the smallest first service ID among options at that departure. Unreachable is a separate sentinel (minute zero is valid). A direct service arriving at destination by the deadline seeds the k=1,w=0 layer; no handling time after the final service, no waiver on the initial departure. Do not seed routes departing destination or continue after first reaching it.

For k>1, consider a service u->v at (d,a) whose head is not destination and whose tail is not destination. With normal handling, it can precede a reachable previous-layer state at v with the same w if a + normal[v] <= latest[v,k-1,w]. With express handling it can precede the state at v with w-1 if express exists and a + express[v] <= that state's latest. The resulting first departure is d and first ID is the incoming service ID, not the downstream state's first ID. For each (u,k,w), keep the best departure, then smallest service ID. The previous-layer maximum is enough even if the lower-bound handling would also permit earlier connections; any maximizing downstream route is valid. Exact usage is safe because the contract allows spending express even when normal suffices. No need to reconstruct downstream routes. Strictly use the previous layer, never in-place reuse that permits additional services.

For each request consider all reachable k<=max_legs, w<=express_budget at its origin. Reject values below ready. Rank by departure descending, k ascending, w ascending, ID ascending. Handle origin=destination separately. Preserve repeated request IDs and request order. A lower bound on first departure cannot make a smaller departure preferable when the largest fails.

Let G be distinct destination/deadline groups, H hubs, E services, L=6, B=2 usage states, Q requests. A simple layer-by-layer scan is O(G L B (E+H) + Q L B) time, with O(L B H + E + Q) working space when processing one group at a time. Dense integer hub indices and compact arrays or reachable-state maps are reasonable. Preprocess services once. Store results by request position, not ID. At G<=8 the upper bound is tens of millions of simple service/state checks, not Q independent graph traversals. Keep only necessary layers for the group's requests if memory is tight; do not retain all groups. Performance depends on Python representation, hardware, and I/O; no benchmark is provided as proof.

Alternatives: bounded reverse event propagation on a time-expanded timetable, with sorted per-hub departures and efficient suffix feasibility queries, can be exact but may be more elaborate. An exact constraint solver or hybrid may work if it reuses work across requests and demonstrates scale; naive per-request solving or LLM itinerary generation is not acceptable at this envelope. A forward search that preserves all nondominated states can be correct but needs a credible batch acceleration strategy. For a small oracle, enumerate feasible bounded itineraries (including normal and express choices) and compare summaries by the specified ordering; do not deploy enumeration at production scale.

## Data discoveries and common failure modes

The fixture is unordered. One service is an identical retry, two are parallel equal-time services, RNO express is nonzero, SLC express is zero, PHX normal is zero, DEN has a strict normal wait and no express. Some arrivals exactly equal the deadline; one nominally earlier arrival is impossible due to a one-minute transfer shortfall. A repeated request ID is independent. Cycles exist in the timetable but cannot cause infinite feasible service use because time advances and legs are bounded. A late first departure can be preferable to an earlier route with better arrival time. Do not apply origin/destination handling or spend a waiver per leg. Do not infer reachability from static connectivity. Common AI-generated errors include greedy earliest arrival, sorting by destination only, conflating at-most and exact layer semantics, dropping the express dimension, using a global visited set, choosing a lexicographically smaller first ID before minimizing resource use, treating minute zero as false, and caching by origin alone.

## Fixture oracle

Independently enumerated on the compact fixture. Each tuple is (latest_departure, legs, express_used, first_service), in request order, with unreachable as indicated.

1. q1: (135,2,1,o3)
2. q2: (100,2,0,o1)
3. q3: unreachable
4. q4: (90,1,0,direct)
5. q5: (130,3,0,o2)
6. q6: (150,3,1,b1)
7. q7: unreachable
8. q8: unreachable
9. q9: (260,0,0,null)
10. q10: (180,1,0,r2)
11. q11: (130,2,0,o2)
12. q1: (240,1,0,late)
13. q12: (150,4,0,b1)

## Hidden checks / review scenarios

- Same departure minute with direct and two-leg feasible routes: direct wins even if its ID sorts later.
- Same first departure and leg count, normal and express options: normal wins even if express first ID sorts earlier.
- Equal departure, legs, and express uses across distinct IDs: ASCII first ID wins; shuffle services and repeat.
- Exact arrival deadline, exactly minimum transfer time, ready equality, departure zero, and zero express wait are legal. A one-minute deficit is not.
- Two distinct transfers each need a waiver: a budget of one cannot make the itinerary feasible; test that an early path requiring two never leaks into the one-waiver state.
- Destination reached before a proposed extra service: itinerary stops at first arrival. A disconnected origin and a hub with no outgoing services are unreachable.
- Cyclic topology and a timetable with repeated hub visits, including a tempting earlier arrival requiring more legs. Respect both temporal feasibility and max legs.
- Same origin and deadline but different destinations, same destination with different deadlines, repeated request IDs and different ready times; preserve independence and order.
- Equal duplicate records with extra irrelevant metadata deduplicate; conflicting same-ID services reject before stdout. No input mutation.
- Scale check: 400k services, 100k hubs, 150k requests over eight shared keys, concentrated at one hub with many simultaneous events. Include a long sparse time range and both dense and unreachable origins. Do not assume a dense time grid, enumerate all pairs of incoming/outgoing services, or rerun all services for each request. Time the implementation and record RSS/environment, not just a complexity claim.

The executable evaluator fixture check is deliberately separate from starter tests. The rest are hidden review scenarios; generate concrete cases or a small randomized exhaustive oracle during evaluation.

## 60-minute prioritization and walkthrough

0–8 min: read the contract and fixture; derive the feasibility invariant. 8–20 min: implement a small exact baseline or the core state model, with a direct-service example. 20–40 min: complete handling, resource limits and shared-query strategy. 40–52 min: adversarial tests and complexity sanity check. 52–60 min: explain behavior, benchmark if feasible and document gaps. Ask the candidate to trace q1 and q5, explain why the downstream state summary is sufficient, show where exact layer boundaries and terminal behavior are enforced, demonstrate tie precedence, and explain how group reuse controls runtime. Inspect actual tests and how AI output was challenged, not merely accepted. If a partial solution is delivered, distinguish implemented correctness from proposed optimizations.
