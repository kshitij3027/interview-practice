# POST-PRACTICE ONLY — PatchScope interviewer notes

Do not open during the timed exercise. This is a suggested solution and evaluation guide, not a requirement to use any specific architecture.

## Underlying structure and strong approach

This is persistent ordered-map comparison with exact canonical structural sharing and output-sensitive range traversal. Each release is a new immutable root, with a single earlier parent or empty root. It is not an edit-log comparison: two different histories may produce identical state.

A compact offline design:
1. Collect and sort the distinct keys across all edits. Map keys to integer ranks. Use a fixed binary partition of ranks, padding to a power of two if convenient; handle zero keys separately. Represent an entirely absent range by node ID 0.
2. Intern nonempty leaf nodes by exact value (including empty string), and internal nodes by exact child ID pair. Distinguish leaf/internal types (or use separate tables), and if a representation permits varying partition shapes, include level/shape in the identity. For an all-empty pair return 0. Exact tuple/string equality resolves hash-table collisions; never accept a digest collision as semantic equality. Node IDs are canonical for their partition. Store child IDs in compact arrays if memory requires it.
3. Process publication order. Get the parent's root or 0. For each edit, path-copy only the affected route, then intern rebuilt nodes. A delete sets the leaf to 0; unchanged content reuses the old canonical identity. Save the new root under the release ID. Intermediate edits may be collapsed by key to the final edit in a release, but not across releases. Existing roots must never mutate.
4. For a request, determine the eligible rank interval from the literal prefix and exclusive cursor. The lower bound is max(bisect_left(keys,prefix), bisect_right(keys,cursor)). For nonempty prefix use bisect_left(keys,prefix plus a character greater than every allowed ASCII key character, e.g. '~') as the exclusive upper bound; empty prefix uses K. If lower >= upper return empty. Prefix is literal; no slash boundary. 
5. Traverse the two roots together in rank order; prune ranges outside the interval and any pair with equal node IDs. At a differing leaf emit key and old/new value (null only for absence). Stop after limit+1 eligible differences, then truncate and set has_more from that extra result. The empty node represents absent descendants. Compare before/after in direction; never mutate shared structures. A range may contain enormous differences; only inspect enough to fill this page.
6. Keep request results in order. Avoid per-request copies, unnecessary full-state comparisons and per-key history replay.

Let K be distinct keys, E edit records, R releases, Q reviews, and P the number of returned changes plus at most one lookahead. Sorting O(K log K) and updates O(E log(K+1)) expected time with hash-table interning; memory O(K + R + E log(K+1)) plus input and output. Query O((P+1) log(K+1)) worst-case node visits with canonical equality and range pruning (plus string comparison costs bounded by key/value length); a full equal snapshot or empty interval can terminate immediately. With exact interned nodes equality is valid across independent roots, not just siblings. At E=300k and K=200k there are up to about 5.7m attempted node constructions, fewer after deduplication. Python tuple dictionaries may be the memory bottleneck; packed child arrays and encoded pair keys, dropping input buffers and interning tables once roots are built, or a compiled implementation are reasonable. Output memory itself is O(sum returned page lengths); 5m materialized Python dictionaries can exceed budget, so discuss a compact/streamed output path if needed and distinguish typical from maximum batches. CLI may be improved without changing its external JSON contract. No production benchmark is supplied; the starter is not a performance implementation.

## Other defensible approaches

A canonical persistent radix trie over the allowed key alphabet works, with explicit terminal values (a key can itself be a prefix) and ordered children; a compressed trie needs careful canonical shape after deletion. Complexity depends on key length and fanout rather than rank depth. A deterministic fixed-shape ordered tree with exact interning is also good. A Merkle tree using cryptographic digests as a fast rejection filter is fine if equality pruning has an exact collision-safe mechanism; digest-only equality does not strictly meet exactness. A small materialized-map oracle is valuable for testing but not production. Offline methods exploiting repeated version pairs or sparse changes may work if they handle adversarial forks, independently equal states and arbitrary cursors without unbounded copies. No requirement to use an LLM; an LLM may help implement or analyze, but exact comparisons and resource limits still apply.

## Why naive approaches fail / likely AI-agent failures

Full dict copies cost O(RK) space in dense forks; comparing every setting costs O(QK). Replaying parent chains per request repeats edits and fails on deep chains. Diffing edit lists confuses reverts, transient edits and independently equal states. Plain path copying without canonical equality still visits large equal regions created through unrelated histories. Common generated errors: hash-only equality, mixing empty string and absence, using mutable child maps, assuming release IDs have chronological order, using prefix + slash as the boundary, inclusive cursor, computing has_more from page length alone, scanning every difference before truncating, or sorting all differences per page. Beware Python recursion along publication chains; rank traversal depth is only logarithmic.

## Data discoveries and private expected checks

Fixture answers below were independently calculated using full materialized maps as a small oracle. Each entry lists changes in order as (key, before, after), then has_more. Use the exact output objects from the README in evaluation.

- r1: (api/retry, "2", null), (api/timeout, "30", "45"); true.
- r2: (new/flag, null, "off"), (ui/banner, "", "Bienvenue"); false. Exactly full page does not imply more.
- r3 (blue vs green), r4 (base vs rollback), r6 (canary vs copy), r7 (base vs manual), and first r10 (green vs cleanup): no changes, false. They exercise independent histories, rollback, no-op delete and copy.
- r5: (api/zeta, "enabled", null); true, because api2/timeout also matches literal prefix api and occurs after cursor api/u. Reverse direction matters.
- r8: (ui/banner, "Bienvenue", null); false.
- r9: no changes, false (cursor after eligible range).
- second r10: (API/timeout, null, "10"), (ui/banner, "Bienvenue", "ようこそ"); false. Repeated ID is independent.
- r11: (ui/banner, null, ""), (ui/theme, null, "light"); false.
- r12 unknown_release; r13 invalid_request; null row invalid_request with null id.

Additional hidden scenarios to construct during review (not included in candidate tests):
1. Empty catalog and requests; several empty roots with valid comparisons; K=0. No exceptions or invented settings.
2. Key set a, a-, a., a/, a0, aa, A, _ and z; prefix a, cursor a, limit 2. Verify ASCII order and exact continuation, including key a itself on initial page.
3. Two releases independently insert 40k identical keys in opposite edit order. Compare repeatedly with different prefix/cursor; no differences and no full scan per request. Restore a changed setting to original, then compare again.
4. A 60k-deep chain with one edit per release and arbitrary old comparisons. No recursive reconstruction of publication ancestry; original roots unchanged.
5. Dense root plus thousands of siblings modifying the same key to different values. Compare distant siblings, then original to a sibling; verify isolation and memory.
6. Many unequal keys but limit=1, cursor near end and prefix disjoint or very narrow. Ensure bounded search and no all-difference materialization.
7. Values empty, "0", non-ASCII and null; overwrite twice within one release, delete nonexistent key and recreate later. Verify exact absence and direction.
8. Random small release forests and queries: materialize independent maps and sort union of keys filtered by prefix, cursor and inequality, then slice and compare all results. Include requests reversed, repeated and permuted. Seed randomness for reproducibility.
9. Generate a representative batch with 150k distinct keys, 100k releases, sparse edits, deep forks and 50k requests mixing equal, few-difference and wide pages. Measure peak memory and processing time; avoid testing only immediate parent/child pairs. Scale down on interview hardware, report measured size. Test invalid catalogs and malformed requests separately.

## Suggested 60-minute interview priorities

0–8 min: inspect records and articulate final-state semantics, exact identity and bounds. 8–18 min: choose representation, design update/query interfaces, establish a small oracle. 18–38 min: implement immutable updates and comparison with correct bounds and page lookahead. 38–50 min: test independent equality, reverts, directional deletions and pagination; fix AI-generated errors. 50–60 min: run a small scale workload, explain complexity/memory and tradeoffs. If time is short, prefer a correct functional baseline plus explicit scalability plan rather than a broken optimization.

During walkthrough ask: What makes two states equal despite different histories? How do you prove that pruning is exact? What happens for a prefix that is a key, or a cursor outside the prefix? What costs are paid once versus per review? Can old roots be corrupted? How do you know there is another page? Inspect actual allocation counts, collision handling, memory representation, test/oracle coverage, output handling and the candidate's understanding of generated code. Do not give algorithm hints unless deliberately scoring an assisted recovery.
