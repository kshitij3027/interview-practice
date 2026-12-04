# ShelfView — interviewer notes

**POST-PRACTICE ONLY — do not inspect before the exercise.**

## Intended structure and strong approaches

This is disjunctive faceting over a variant-level inverted index with a distinct-product projection. The unit of matching is a variant, not a product. Build per-shop postings keyed by (facet,value), using integer variant IDs and mapping each eligible variant to its product and sparse attributes. Ignore unlisted or unavailable variants after catalog validation. OR values within each selected facet, intersect across selected facets. The full result's cardinality is the number of distinct product IDs projected from the surviving variants. For a requested facet F use all masks except F; if F is unselected the full result is reusable. Aggregate unique (value, product) pairs for F from the eligible variants, omitting missing F. Sort by (-count,value) or use bounded top-k selection. Missing values should not become synthetic values.

A practical Python solution uses set postings, intersections starting with the smallest selection, and per-query reuse of unions. Avoid copying a huge universe for a selective query: start from a nonempty filter set where possible. A zero-sized posting intersection must not be confused with absence of filters. For selected facets, prefix/suffix intersections or other reusable combinations can reduce repeated work, but may cost memory if broad intermediate results are materialized; an adaptive smallest-first intersection is fine. With at most eight facets, computing each exclusion separately can be perfectly reasonable. Cache identical canonical filter combinations within a batch only with bounded memory; cache counts or rankings instead of large candidate sets when appropriate. The requested limit must be applied after counting, not during candidate selection.

Alternative: compact sorted postings with merge/intersection or compressed bitmap indexes (e.g. Roaring), plus product projection and per-facet aggregation. Dense bitsets per distinct value can explode with 10k values; use compressed/sparse representation or a frequency-dependent hybrid. A local SQL/columnar engine with indexed variant attributes and exact COUNT(DISTINCT product), possibly grouped queries, is defensible if measured on skew and does not rescan everything. LLM assistance is useful for coding/test generation, not guessing counts. A heuristic may choose query execution strategy but must preserve exactness.

## Complexity expectations

Let N be eligible variants, A total present attributes (at most 8N), P products, F selected facets (<=8), R requested facets (<=8), and S_f the union of postings for selected values of facet f. With sparse sets, preprocessing O(N+A) expected time and space (plus parsed catalog). For each query the cost to form selected unions is O(sum of posting sizes), once per query or cached. For each of full and exclusion calculations, a smallest-first hash-set intersection has expected cost bounded by the sum of smaller operand sizes at each step, and memory bounded by intermediate set sizes. In a broad case it can be O(FN) per calculation, not constant. An unfiltered eligibility set can be referenced rather than copied. If C_0 and C_r are candidate counts, distinct projection and per-facet counting take O(C_0+sum C_r) expected time and O(C_0+max C_r) temporary space if processed sequentially, plus bucket ranking O(sum V_r log V_r) for V_r distinct positive values, or O(sum V_r log k) using top-k. Cached results must be bounded; sorting small V is fine. Dense per-value masks can cost O(VN/word) storage; compressed postings avoid this worst case for sparse values. Broad exact counts can inherently require substantial work without preaggregation; demonstrate typical selectivity, do not promise adversarial 40-second performance. Python object overhead and loader allocations matter under 1 GiB; integer IDs, arrays or compact postings and releasing transient raw records can help. Timing targets are design targets, not measured properties of the empty starter.

## Why naive approaches fail

- Product-level intersection fabricates combinations across sibling variants.
- Counting variant IDs overcounts products, even when duplicate catalog rows were removed.
- Reusing the fully filtered result for every sidebar suppresses alternative values. Conversely dropping all filters overstates alternatives.
- Summing per-value product counts does not give the full distinct-product count.
- A catalog scan for each query/facet can reach billions of checks on a hot shop. Precomputing every combination of facet values is similarly infeasible.
- Applying limit before aggregating or sorting ties by iteration order produces incorrect or unstable output.

## Discover from the fixtures

North tee has red S and blue XL variants but its red XL is unavailable; north polo alone qualifies for red XL. Two available blue XL tee variants differ by fit and must count once per blue bucket. Hoodie has red M and green XL; linen has missing color or missing size. Archive is unlisted, orphan has no variants. Outlet repeats local IDs with different stock. An exact duplicate variant has a different key order. Queries include unknown value, duplicate selected values, no facets, empty shop and malformed entries.

## Hidden checks (evaluate after implementation)

Use the checked-in fixture queries, then independent generated snapshots. Array positions below are zero-based. The following expectations were computed independently by direct enumeration on the supplied fixture.

1. Query 0: total 1; color blue:2, green:1, red:1; size M:1, S:1, XL:1; material cotton:1; fit regular:1. Detect cross-variant AND and duplicate variants.
2. Query 1: total 2; color blue:1, green:1 (red ties but falls outside limit 2); size XL:2, M:1; material cotton:2, poly:1. Detect whole-selection removal, union and top-k tie.
3. Query 2: total 4; color red:3, blue:2; size XL:4, M:1; material cotton:3, linen:1; fit regular:2, relaxed:1. Check unfiltered projection, ties and missing attributes.
4. Query 3: total 0 but color red:3, blue:2, green:1, white:1; size empty. A failed selected facet can recover only its own options.
5. Query 4: outlet total 1 and red:1, XL:1; query 5: total 0 and color empty; query 6: total 4 with empty facet object; query 7: total 1, color white:1, size XL:1. Last four requests must be invalid_query in place.
6. Synthetic product has two eligible variants with color red and different sizes plus a third blue variant; red count must be one, blue one, total one. Insert 1,000 duplicate sibling variants with distinct IDs; counts stay unchanged. Duplicate declaration conflict must still fail catalog loading.
7. Generate seeded tiny random catalogs (2 shops, 1–5 facets, missing attrs, repeated product IDs, availability/visibility flags), random filters including unknown values, arbitrary requested facets and limits. Compare every result against a direct scan: filter variants independently for full and each excluded facet; build sets of product IDs per value, sort and truncate. Shuffle catalog and query order and compare appropriately. Do not rely on the candidate's implementation as oracle.
8. Scale probe: one hot shop with 200k variants, 50k products and 8 attributes; include skewed common values and rare values, high-cardinality facet, multiple sibling variants. Run 3k requests with at least 85% of requested facet computations retaining <=2k variants after exclusion, plus broad, empty and repeated requests. Use a small sampled direct oracle; time after parse, observe RSS, and record machine/spec and measured results. Compare growth when doubling selective-query count and catalog size. Avoid checking in giant data.
9. High-cardinality stress: 10k distinct attribute values with tied positive counts and limit 1 or 20; deterministic case-sensitive sort, no giant dense matrix, and repeated filters in different order must produce same answer. Request an unselected facet while other filters are impossible; must return an empty list.

## Likely AI-agent mistakes

One-shot code often intersects product IDs rather than variants, counts rows, removes only one selected value rather than an entire facet, treats absent attributes as wildcard, conflates an empty set with the no-filter universe, uses default dict order for ties, or performs full scans under an impressive-looking cache. Another failure is caching by incomplete filter keys (missing shop, ignored facet, or limit). AI may overpromise constant-time bitset operations or benchmark only tiny fixtures. Ask the candidate to inspect code rather than trust generated explanations.

## 60-minute prioritization

0–8 min: read customer request, fixture and normalized interface; clarify count semantics. 8–18: choose data representation, establish correctness invariants and small test. 18–38: implement total and facet exclusion/counts with reusable selective execution. 38–50: verify traps and randomized small inputs, fix issues. 50–60: scale reasoning/probe, cleanup and walkthrough. If time is short, preserve exactness, working interface and honest complexity limitations before micro-optimizing.

## Walkthrough

Ask candidate to trace north tee for red XL and explain why color options still include blue/green. Ask what happens when one filter is impossible, what keys are cached and when cache is bounded, how they avoid duplicate product counts across variants, and how much memory high-cardinality values consume. Inspect the actual hot path for selectivity, intermediate copies and per-query whole-shop scans. Ask how they'd measure latency and memory, what changes for live updates (out of scope), what AI generated and which results they independently verified. Credit a well-defended alternative with exact results, not terminology alone.
