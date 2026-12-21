# POST-PRACTICE ONLY — ManifestTape interviewer notes

Do not read before the timed exercise.

## Underlying structure

This is a directed multigraph Euler-trail reconstruction with fixed endpoints and indistinguishable parallel edges. Counts are multiplicities, not weights or capacities to optimize. The additional insight is that common prefix over an entire set of equal-length sequences equals the common prefix of the lexicographic minimum and maximum of that set; apply the same fact to reversed journeys for common suffix. The two reversed extremes are generally NOT the reversals of the two forward extremes. No enumeration of all trails is necessary.

## Strong solution

1. Aggregate records by ordered station pair, track total multiplicity M and in/out degrees including self-loops. For distinct endpoints, out-minus-in must be +1 at first, -1 at last, zero elsewhere; for equal endpoints every vertex must be balanced. If M>0, start must participate. All nonzero-degree vertices must be in the same weakly connected component as first. Alternatively combine degree checks with a full-consumption check after traversal. Handle M=0 separately.
2. Build sorted outgoing destination lists (or lists with remaining counts) from the aggregate. Run iterative Hierholzer traversal starting at first: follow the smallest remaining destination, decrement multiplicity, and when no edge remains, pop the stack into a postorder list. Reverse that list. Unlike forward greedy output, postorder splices cycles before terminal dead ends; the sorted version gives the lexicographically smallest Euler trail. The usual exchange/splicing argument is that the smallest feasible next choice is retained, while a choice that prematurely terminates a residual walk is spliced after the necessary cycle. Check path length M+1 and endpoints as defensive verification. Maintain independent state for each traversal.
3. Run the same construction choosing the largest remaining destination for the lexicographic maximum. Compare both sequences for the longest common prefix. Equality proves uniqueness; then both forced lengths are M+1 and the remaining traversals can be skipped.
4. Otherwise reverse each directed edge (keeping multiplicity) and swap first and last. Compute lexicographic minimum and maximum in the reversed instance. Their longest common prefix is the original forced suffix. Reversal is a bijection between possible station sequences. Keep the canonical forward minimum as output.

Proof of certainty: if the extremes share the first k positions then any sequence strictly between them must have those same positions; if the extremes differ at k, both are feasible witnesses that the position is not guaranteed. Identical parallel movements cannot create a difference in a station sequence.

Let V be participating stations, R distinct input records, D distinct ordered pairs, M total movement multiplicity. Aggregation and degree/connectivity checks O(R+V+D), sorting destinations O(sum d(v) log d(v)) <= O(D log D), each traversal O(M+D+V) with constant-time consumption; four traversals preserve that order. Space O(R+V+D+M) including input, output and stack; a compressed count representation avoids allocating duplicate adjacency entries. Expanded adjacency lists sorted once cost O(M log M) time and O(M+V) space, defensible at the stated envelope if measured. Use iterative stacks, not recursion. Avoid copying whole adjacency structures at every step. ASCII string order matches Python's ordering for this alphabet.

Alternative: sorted adjacency with a heap per station gives O(M log D) worst-case consumption, still potentially reasonable for the workload; decrement counts and pop only when exhausted. A feasibility-oracle greedy procedure that chooses the first feasible destination can be correct, but repeated graph traversals are too expensive unless the candidate supplies a sound efficient oracle. Exhaustive search is useful only as a tiny-case independent reference. An external model might help explain evidence to an operator but must not be trusted for exact construction or certainty without a complete independent proof/check.

## Fixture oracle

Independently enumerated distinct station sequences for these tiny snapshots; expected outputs in file order (repeated parcel IDs remain independent):

| Parcel | Canonical stations (or impossible) | Unique | Prefix | Suffix |
|---|---|---|---:|---:|
| PK-814 | IN,QC,IN,OUT | true | 4 | 4 |
| PK-815 | DOCK,A,B,A,C,A,SHIP | false | 2 | 2 |
| PK-816 | A,A,A,A | true | 4 | 4 |
| PK-817 | impossible | — | — | — |
| PK-818 | impossible | — | — | — |
| PK-819 | HOLD | true | 1 | 1 |
| PK-819 | impossible | — | — | — |
| PK-820 | A,B,A,B,A,B | true | 6 | 6 |
| PK-821 | A,Z,A,a,A | false | 1 | 1 |
| PK-822 | IN,X,X,Y,X,MID,OUT | false | 2 | 3 |
| PK-823 | impossible | — | — | — |
| PK-824 | A,A,Z,Z | true | 4 | 4 |

## Hidden checks and traps

- A terminal edge is lexicographically smaller than a required detour: A→B, A→Z, Z→A; first A, last B. Expected A,Z,A,B, unique and both forced lengths 4. Naive forward greedy fails.
- Equal endpoints, but evidence only on a different station: A to A with B→B count 3 is impossible.
- Equal degrees but disconnected nonzero-degree components: A→B→A and C→D→C with first=last=A is impossible.
- Nonempty movement evidence with incorrect endpoints or degree differences: no partial result.
- Parallel edges with separate IDs and exact retry copies: count contributions correctly, no artificial ambiguity from permuting record IDs.
- Self-loops at a junction and one or more cycles: check first differing position and reversed extremes. Self-loop multiplicity alone does not imply ambiguity.
- ASCII ordering: station 'Z' precedes 'a'; compare entire IDs, not numeric substrings or locale sort.
- Empty evidence and matching or mismatching endpoints, repeated parcel IDs, and arbitrary record ordering.
- Reverse certainty adversary: first=last=A, moves A→B, B→A, A→C, C→B, B→D, D→A (one each). Enumerate tiny complete trails and compare all common prefix/suffix values; simply reversing forward extremes is not a general solution. The executable evaluator includes a randomized small oracle for this class.
- Scale: a 100,000-station chain, a 500,000-movement single self-loop record, and a hub with tens of thousands of distinct excursions. No recursion-limit failure, factorial enumeration, or repeated all-edge scan. Verify exact length, pair counts, endpoint and unique/ambiguity summaries. A realistic performance target is not proved by passing toy fixtures.

## Likely AI-agent errors and what to discover

Agents may generate a shortest-path search, deduplicate different record IDs, use a greedy forward walk, test only degree balance, mistake multiple edges for multiple station sequences, return a lexicographic minimum of edge IDs, assume the first two trails found establish all certainty, or compute suffix from forward extrema. The candidate should discover the difference between local plausibility and global completion, the independent retry/count semantics, and the asymmetry of the suffix requirement.

## 60-minute prioritization and walkthrough

0–10 minutes: inspect fixture and loader; articulate invariant and endpoint cases. 10–30: implement and verify exact feasibility and canonical reconstruction. 30–45: derive certainty, including reverse reasoning. 45–55: tests against oracle, disconnected components and long chains; improve complexity. 55–60: explain proof, cost, AI prompts, and remaining issues. During walkthrough ask why postorder is necessary, why comparing extremes is sufficient, and whether the chosen data structures reset correctly. Inspect input mutation, record-order independence, handling of empty input, stack depth, full consumption, and whether tests verify the exact business contract rather than merely a status code.

Run the evaluator after transferring a completed candidate implementation to a local copy of this branch: `python3 evaluator_checks.py`. It is intentionally not part of the starter test suite.
