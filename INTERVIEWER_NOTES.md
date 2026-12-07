# POST-PRACTICE ONLY — CueBridge interviewer notes

## Underlying structure

This is weighted sparse sequence alignment: each eligible pair (i,j) is a point; feasible links form a strictly increasing chain in both indices. Optimize lexicographically by maximum length, minimum total drift, then the reverse list of endpoint coordinates. This is not general bipartite matching, nearest neighbor, or sorting by timestamps alone. A cue cannot be linked twice. The sparse eligible-pair guarantee is the central production clue.

## Strong approach

Group current cues by normalized nonempty label in playback order, retaining original j and time. For each previous cue, locate its inclusive time window within the corresponding group by binary search or advancing monotone bounds. Enumerate only eligible pairs; grouping by label alone followed by scanning all occurrences can still be quadratic. Blank labels have no matches.

Process previous indices in order. For each eligible pair (i,j), query the best chain ending at a strictly smaller current index, then append this pair and add its absolute drift. A Fenwick tree or segment tree over current indices can return the best predecessor and record an improved ending state in logarithmic time. Use an empty state of length 0 and cost 0. Batch updates until all candidates for i have been queried, or visit the candidates in descending j order before updating; otherwise chains may reuse i. A 1-based tree maps j to j+1, queries prefix j, not j+1.

Compare states first by greater length, then smaller cost, then smaller last i and j. Each endpoint is constructed once using its best predecessor, so if last endpoints are equal the state is the same (or compare its already-canonical predecessor). This suffices for the reverse-list tie rule: when extending a common endpoint, the prior reverse lists determine the tie, and the chosen predecessor was canonical. The optimal substructure follows because future feasibility depends only on the endpoint indices, and future drift is additive. Keep predecessor pointers, not complete lists, and reverse the reconstructed chain. Mark used indices and emit unmatched IDs in original order. Do not mutate asset data.

Let n,m be cue counts and E the number of eligible pairs, L total text length. Group and normalize in O(L+n+m); binary bounds cost O(n log(m+1)), pair enumeration O(E), range state updates/queries O(E log(m+1)), reconstruction/output O(n+m). Space O(n+m+E+L) including labels and states. One can discard state arrays between assets. JS numbers are exact for the stated maximum drift (150,000 * 60,000 = 9e9), but 32-bit bitwise arithmetic on cost is unsafe. Use compact arrays or objects with numeric parent IDs; avoid building nested copies. A sparse map or compressed current index range is defensible; two-pointer per-label eligibility enumeration is also possible. An equivalent segment-tree solution or sparse LCS variant is valid if it implements the exact cost and tie contract. Full DP is a useful small-input oracle but not a production solution; a hybrid can use it for tiny assets.

## Fixture results (independently checked with exhaustive small dynamic programming)

| Asset position | Expected count | Drift | Expected links |
|---|---:|---:|---|
| training (first) | 4 | 280 | p1-c1, p2-c2, p3-c3, p5-c5 |
| crossing | 1 | 0 | a-b |
| tie | 1 | 5 | p0-c0 |
| drift | 1 | 1 | p1-c0 |
| empty | 0 | 0 | none |
| bad | invalid_asset | — | no links field |
| training (last) | 0 | 0 | none |

First training leaves p4 and c4 unmatched. Choosing p2-c1 because it is nearer prevents two YES links. Crossing shows why reused IDs and equal times are not identity; p index 0 wins the reverse tie. The accent and tab cases exercise normalization, not fuzzy meaning. The last training record is independent and punctuation remains significant.

## Hidden checks (not in starter)

- Single previous cue at t=10, three current cues at t=10 with identical label: only one link, smallest current index wins. Mirror with three previous cues and one current. This catches same-row updates and nonstrict prefix queries.
- Two previous times 0,100; current times 90,190; all same text, tolerance 100: both links, drift 180. Nearest-first returns only one.
- Previous times 0,10; one current at 9, same label, tolerance 10: choose later previous cue even though its index is larger, because drift wins before tie.
- Equal timestamps, previous labels A,B and current B,A: one link, choose pair (0,1), not (1,0). Repeated identical cue IDs across streams do not imply eligibility.
- Construct competing equal-length, equal-cost chains with same final pair and differing earlier pairs; use tiny exhaustive oracle to check canonical predecessor recursively, not just final ID.
- Tolerance 0 with equal timestamps; exactly boundary difference versus one millisecond beyond; blank and ASCII whitespace-only placeholders; NFC composed/decomposed text; punctuation difference; non-ASCII whitespace preserved by supplied label helper.
- Verify every ID occurs exactly once either in links or unmatched output, no mutation on repeat invocation; reuse asset ID with different content and ensure no leakage. Invalid catalog row between valid rows must not suppress valid results.
- Scale: 150k repeated short labels on each side with nonoverlapping time windows (E=0), then narrow windows (E about n); dense equal-time blocks of 600x600 (360k pairs) within bound; skewed label groups, disjoint ranges, and large output. No repeated scans of entire groups, no n*m table, no full-path cloning.
- Sum drift beyond signed 32-bit: 50k unique corresponding labels, times spaced 120001ms and shifted by 60000ms; count 50k, drift 3,000,000,000. This fits the production bound.
- Property checks: enumerate all ordered link chains on random arrays of length <=6 and rank by (-count,cost,reversed index pairs). Compare exact links, drift and unmatched order.

## Likely AI-agent failure modes

Agents often produce ordinary LCS with an n*m table; treat matching as independent nearest-neighbor or general assignment; update a prefix tree immediately in ascending j; query inclusive current index; retain path arrays on every state; accidentally use lexicographic ID or forward ordering for ties; count a whitespace placeholder as a legitimate match; scan all identical-label occurrences; mishandle Unicode or JS integer/bitwise operations; change baseline CLI error contracts. Ask the candidate to point at the guard or invariant that prevents each relevant bug, not merely assert that AI tested it.

## Suggested hour and walkthrough

0–8 min: inspect fixture/README, explain objective hierarchy and sparse bound. 8–18: plan representation and eligibility, establish small sanity checks. 18–42: implement optimal ordered selection and reconstruction. 42–53: add adversarial tests and compare against a small oracle. 53–60: benchmark generator or explain remaining bottlenecks and tradeoffs. Prioritize correct feasible links and cardinality, then drift/tie and scale. Inspect eligibility bounds, strictness of both coordinates, comparator, parent pointers, result partition, independent batch handling, and tests. Ask how the solution changes if the sparse-pair promise disappears or cues can be split/merged; these are out of scope, not extra requirements. Do not require a particular library or external LLM. The baseline scale generator only tests ingestion before implementation; a completed algorithm must be measured independently.
