# INTERVIEWER_NOTES — RelayReach

**POST-PRACTICE ONLY. Do not open during the timed exercise.**

## Underlying structure and intended solution

This is all-vertex single-failure reachability on a directed graph with multiple sources. Add a synthetic super-source with outgoing arcs to every ingress, including ingresses that are themselves endpoints. Only nodes reachable from that synthetic root are relevant. For a reachable vertex x, an endpoint y becomes unreachable after deleting x exactly when **every** path from the synthetic root to y contains x. This includes x=y. In graph terminology, x dominates y. The subtree of x in the immediate-dominator tree contains exactly the vertices x dominates. Unreachable vertices get zeros and a missing top, not an impact report for endpoints that were already down.

A strong solution uses Lengauer–Tarjan on the reachable directed graph, then aggregates in the resulting dominator tree. Build integer indices, successor and predecessor adjacency; use iterative DFS from the synthetic root, assigning DFS indices and parent links. Ignore predecessors that lack a DFS number. Compute semidominators in reverse DFS order using link/eval and buckets, resolve provisional immediate dominators, then perform the forward correction pass. Keep DFS parent, union-find ancestor, label, semidominator and immediate-dominator arrays separate; they are not interchangeable. The root is never an output row. Review an implementation against a known algorithm or small oracle rather than trusting AI-generated pseudocode.

For each reachable node initialize (count, sum, best) from its own endpoint flag and volume, otherwise (0, 0, none). Aggregate its dominator-tree children in iterative postorder, combining counts and long sums and taking the greater-volume best, then ASCII-smaller ID. Zero-volume endpoints still supply a best candidate. Sort original node IDs once for output, including unreachable nodes. The tree can have depth 100,000; use iterative DFS, aggregation and path compression or otherwise guarantee stack safety. No graph mutation is necessary.

The standard simple Lengauer–Tarjan implementation with simple linking and path compression is O((V+E) log V) time with O(V+E) space; a more sophisticated implementation achieves almost linear amortized time. Tree aggregation is O(V); sorting output costs O(V log V). Java boxed collections can be acceptable if measured; indexed arrays or compact adjacency avoid expensive per-node objects. All aggregate volumes fit long, not int. Parsing is already supplied; consider measuring actual peak RSS and heap separately.

## Alternative defensible designs

Semi-NCA or another correct general-graph dominator implementation is fine with a justified complexity and benchmarks. Iterative immediate-dominator computation in reverse postorder (Cooper–Harvey–Kennedy) is often fast in practice, and is a realistic hour-long solution; it has potentially quadratic or worse work on difficult graphs, so require adversarial measurements and an honest limitation rather than awarding full scale points automatically. A verified library is acceptable if dependencies/setup remain reproducible and the candidate can explain its assumptions. A DAG-only predecessor-LCA approach is valid on acyclic inputs but not as the entire solution. Per-outage BFS is useful as an oracle on small graphs and as a partial solution, not a production approach (O(V(V+E))). Dominator-set bitsets may work on small graphs but have quadratic worst-case space. SCC contraction alone is not sufficient: different vertices within one strongly connected component can dominate different destinations. LLM assistance is welcome, but a probabilistic answer or per-node LLM call cannot satisfy exactness or scale.

## Fixture discoveries and independent oracle

The supplied topology has 12 distinct components and 16 distinct directed links. East is both ingress and endpoint; metrics remains reachable via either ingress, so removing west or backup does not impact it. Hub and bridge are mandatory for billing, catalog and archive even though hub and aux form a cycle and billing/catalog are reciprocal. Catalog is mandatory for archive; billing is not mandatory for catalog. Dead and island are initially unreachable despite the dead-to-hub link. Archive has zero volume but still counts. Billing and catalog tie on volume; billing wins when both are impacted.

Independently calculated fixture output (tabs):

```text
archive	1	0	archive
aux	0	0	-
backup	0	0	-
billing	1	20	billing
bridge	3	40	billing
catalog	2	20	catalog
dead	0	0	-
east	1	4	east
hub	3	40	billing
island	0	0	-
metrics	1	1000000000000	metrics
west	0	0	-
```

Oracle procedure: compute initial reachable set with all ingresses; for each candidate removal, initialize a new visited set with every ingress except the removed vertex, traverse directed links without entering the removed vertex, subtract from the initial reachable set, retain endpoints, and compute the three metrics. Use this independently on tiny randomized graphs (e.g. 1–25 nodes, arbitrary loops, cycles, repeated arcs, disconnected and random ingress/endpoint flags, mixed zero and large volumes). Compare every sorted output row, not just totals.

## Hidden checks / traps

- Empty topology: no report lines. With nodes but no ingress, all rows have count=0, volume=0, best=- even when endpoint flags are set.
- Isolated ingress that is also an endpoint with zero volume: its own row is count=1, volume=0, best=its ID. Other isolated unreachable endpoints have zero impact.
- Directed diamond from one ingress to a shared service, plus a cycle in one branch: neither individual branch failure disconnects the service. Removing the sole ingress does.
- Two ingresses with a reciprocal arc, and each with an independent route to a shared endpoint: neither ingress dominates the shared endpoint, but each ingress-endpoint still loses itself upon removal.
- SCC with distinct entry paths: construct A->B, B->C, C->B, C->D with only A as ingress. B dominates C and D despite B and C sharing an SCC; if A->C is added, B no longer dominates C or D.
- Unreachable node pointing into the reachable graph: it must not contaminate predecessor calculations or count toward any impact.
- Mixed ASCII IDs e.g. A, a, a-1, a_1; equal endpoint volumes including all-zero groups. IDs are case-sensitive and ordering is ASCII, not locale-aware.
- Reordered declarations and links, retries, reciprocal links and self-loops: all output rows must be unchanged. Conflicting retry and unknown link references must still fail before stdout.
- 100,000-node chain, first node sole ingress, every node endpoint with volume 10^12: row i (0-based) count=100000-i, volume=(100000-i)*10^12, best=lexically smallest descendant when IDs are zero padded. Reverse input order to catch accidental topological assumptions. No recursion overflow, no int overflow.
- Dense shared downstream graph with many roots, a deep cyclic chain and difficult DFS cross edges; use generator plus custom adversarial cases. Measure parsing, reporting and output, with 512 MiB peak RSS, not just a small sample. The starter's scale check only validates input.

## Common AI-agent failures

Agents may implement undirected articulation points, equate a DFS tree with mandatory paths, treat immediate predecessors as the only dependencies, accidentally collapse whole SCCs, or perform one BFS per component then claim linear work. Watch for incorrect union-find eval/label compression, reverse DFS order mistakes, bucket processing before linking, omitted final idom correction, predecessor entries from unreachable nodes, root initialization errors, and recursive code that blows the stack on long chains. Aggregation bugs include counting non-endpoints, losing zero-volume top candidates, using int sums, and counting the synthetic root. Require the candidate to explain how a diamond and multiple ingresses behave.

## Suggested time allocation / walkthrough

0–10 min: read contract, inspect the fixture and clarify reachable versus already-down services. 10–25 min: pick approach, build indexed graph and test a small independent oracle. 25–43 min: implement mandatory-path analysis and aggregate. 43–55 min: verify fixture, differential cases and deep chain; measure and fix. 55–60 min: explain correctness, complexity, caveats and incomplete work. A credible partial exact baseline plus well-explained scalable design is better than pretending an unverified advanced implementation works.

Ask to inspect: synthetic source construction, reachable indexing, predecessor filtering, DFS versus idom parent distinctions, postorder aggregate and tie-breaking, result order, randomized oracle, and evidence of memory/time. Ask why SCC contraction alone is wrong; why deleting x can never create a new reachable endpoint; why dominator descendants are exactly impacted; how they would validate a library or AI implementation; and what changes if two components fail together (out of scope).
