# POST-PRACTICE ONLY — CoatLedger interviewer notes

## Intended structure and strong approaches

This is a rectangle union/multiplicity and interior perimeter problem. Clip to the panel first; discard empty intersections after validation/deduplication. Treat each distinct pass as one independent layer. Use x-coordinate sweep events (start/end) and coordinate-compressed y intervals, including 0 and H. Maintain a range-add segment tree with local cover count, physical interval length, lengths covered at least once and at least twice, number of contiguous covered components, and flags for coverage at the two interval ends.

Pull rules: if local cover >=2 both lengths are full; if cover=1 then length>=1 is full and length>=2 is the sum of children's length>=1 (zero at leaf); if cover=0 then lengths are sums of corresponding child lengths (zero at leaf). For component count and flags, any positive local cover means one covered component and both flags true. Otherwise merge children, subtracting one component if adjacent child endpoints are both covered; uncovered leaf has zero components and false flags. Do not lose child state when the parent becomes fully covered. Matching insert and remove updates use the same canonical range decomposition so local counts never become negative.

For a slab of width dx between event coordinates, add dx*L2 to excess, dx*(L1-L2) to single; bare can be W*H minus their sum. Internal horizontal boundary length in that slab is dx*(2*components - lower_covered - upper_covered), since the y=0 and y=H edges are outside the masking contract. Between adjacent slabs at an interior event coordinate, the vertical boundary is the measure of the symmetric difference of their covered y sets. Equal total covered lengths can conceal a large symmetric difference. Process all additions at that x before removals: sum absolute changes in L1 for individual events (equivalently, use union length at the intermediate state and both endpoints: 2*L_intermediate-L_before-L_after). The intermediate coverage is the union of before and after; monotonic additions then removals prove the expression. Ignore vertical contributions at x=0 and x=W. Do not integrate temporary event states as slabs. A fully covered panel has zero mask length even if its layer counts vary.

For n clipped nonempty rectangles, there are <=2n+2 endpoints per axis, O(n log n) time and O(n) space, including sorting. Across panels sum these costs. Compact arrays or a carefully chosen node representation avoid Python object overhead. The area may be 10^18; use integer arithmetic, not float. The perimeter may be much larger than a panel edge and must not use 32-bit arithmetic.

Alternative: compute union boundary with a sweep in each orientation (measure symmetric difference across interior events, no component count required), and compute multiplicity areas in one sweep. This is still O(n log n), often easier to implement in an hour at the cost of another sort and pass. An exact geometry library may be defensible if it handles multiplicity, integer precision and pathological overlap and is demonstrably scalable; pairwise intersections or repeated polygon unions may blow up. A small compressed grid is an excellent oracle but not the production approach. LLM/heuristic methods can assist discovery, testing or optimization; they must verify exact results rather than estimate.

## What the candidate should notice in the data

P-101 has clipping on two edges, a duplicate retry, a distinct coincident pass and an outside pass; P-102 forms a hole; P-103 has simultaneous ending and starting footprints with both shared and disjoint y extents; P-104 is huge and fully coated with an inner excess layer; P-105 has no passes; the second P-101 is independent with point contact. The conflicting retry outside the panel is still invalid.

Fixture answers (independently computed using elementary rectangular cells; columns bare, single, excess, mask):

| snapshot in input order | bare | single | excess | mask |
|---|---:|---:|---:|---:|
| P-101 | 28 | 56 | 36 | 19 |
| P-102 | 16 | 48 | 0 | 16 |
| P-103 | 48 | 52 | 0 | 21 |
| P-104 | 0 | 3999999996 | 999999996000000004 | 0 |
| P-105 | 63 | 0 | 0 | 0 |
| P-101 | 17 | 8 | 0 | 12 |

Last three outputs are invalid_panel with IDs P-106, P-107, null respectively. The validation counts are 6 valid, 3 invalid, 17 distinct passes across valid snapshots.

## Hidden checks (documented, not candidate-visible tests)

Each tuple below is (bare,single,excess,mask). Rectangles use x0,y0,x1,y1 and distinct IDs unless noted.

1. 10x10, (1,1,9,9) three times: (36,0,64,32). Tests saturation and nested local coverage. Same ID repeated three times instead gives (36,64,0,32).
2. 10x10, (0,0,5,10), (5,0,10,10): (0,100,0,0). No artificial seam at shared x, regardless of input order.
3. 10x10, (1,1,5,3), (5,7,9,9): (84,16,0,24). Equal covered lengths across x=5 do not imply zero vertical boundary.
4. 10x10, (1,1,5,5), (5,3,9,7): (68,32,0,28). Partial shared edge cancels exactly; overlap area is zero.
5. 10x10, (-2,-2,6,6), (2,2,12,12): (16,68,16,16). Clipping, excess, and external edge exclusion.
6. 10x10, (2,2,8,8), (3,3,7,7), (4,4,6,6): (64,20,16,24). Excess is union of depth>=2; inner third layer adds no area or mask.
7. 10x10, (10,0,20,10), (-5,-5,0,0): (100,0,0,0). Empty clipped rectangles must not create boundary events. Same pass ID with different outside coordinates still invalidates panel.
8. Generate random small integer panels (1..12 per dimension), 0..25 rectangles including negatives, duplicate retries, shuffled order, and coincident bounds. Compare to brute-force cell counts and internal adjacent-cell XOR lengths. Assert area conservation and order invariance. Generate malformed rows separately; no partially valid panel output.
9. Scale: 200,000 distinct small disjoint rectangles in a huge panel with many distinct x/y boundaries, and a separate adversarial case of many identical or nested rectangles. For disjoint unit interior rectangles expect single=n, excess=0, mask=4n, bare=W*H-n. Check time/memory, never materialize all x*y cells. Include same-coordinate events and large uncovered spans. Do not claim the 40s target is met without measurement.
10. Metamorphic: swap x/y and width/height, permute passes, add a duplicate retry, or split a footprint into two adjacent non-overlapping pieces with new IDs (remove original); all metrics must remain identical. Repeat with a completely coated panel containing internal excess.

## AI-agent failure modes and walkthrough

Watch for coordinate compression that still allocates a quadratic matrix, cell counts rather than physical lengths, treating same-coordinate events as independent geometry, using only abs(total before-total after), counting outside edge, double-counting triple-covered area, grouping by coordinates instead of ID, mutating input, using float geometry or recomputing all y intervals after every x. Inspect state pull and removal semantics; ask the candidate to derive the area identity and vertical symmetric difference, explain exact units and memory on 400k boundaries, and trace one fixture by hand. Ask which generated code they verified and what an adversarial test revealed.

Suggested 60-minute pacing: 0–8 inspect fixtures and contract; 8–18 derive state and plan tests; 18–38 implement area and event bookkeeping; 38–48 implement/verify mask boundary; 48–56 differential and stress testing; 56–60 explain complexity, tradeoffs and incomplete work. Prioritize correct area and a clear scalable design if time is tight; do not hide a missing mask calculation behind guessed outputs.
