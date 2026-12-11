# POST-PRACTICE ONLY — ReclaimDesk interviewer notes

Do not open this document before the 60-minute exercise.

## Intended underlying structure

The archive is a rooted forest, and each blob defines a set (or multiset) of referencing folders. For each subtree we need both a weighted distinct-reference aggregate and a weighted all-references-contained aggregate. These are different questions. A virtual super-root joins separate roots for computation only; it never appears in output. Retention only changes reclaimability. The task is a read-only what-if calculation, not a deletion plan.

## Strong approach A: common ancestors and additive subtree totals

Map folder IDs to compact integer indices. Iteratively traverse the forest from the virtual root, recording preorder entry, depth, parents and reverse traversal order. Precompute a lowest-common-ancestor (LCA) query structure (binary lifting is sufficient; an Euler tour plus RMQ is another possibility). Group referencing folder indices by blob. For each referenced blob with weight pair (1, bytes):

- Footprint: sort its referencing folders by preorder, optionally deduplicate identical folder indices. Add the weight pair to an accumulator at every referencing folder; subtract the same pair at the LCA of each consecutive pair of referencing folders in that sorted list. Do not add a wraparound pair.
- Reclaim: if not held, add its weight pair exactly once at the LCA of all its referencing folders. The LCA of first and last preorder references suffices. With only one reference, its own folder is the anchor. If this anchor is the virtual root, no real folder reclaims it.
- Ignore unreferenced blobs entirely. Held blobs still contribute footprint. Zero byte blobs contribute a count.
- Accumulate child deltas into parents in reverse traversal order, separately for both metrics. The accumulated values at each real folder are the output. Sort by folder ID.

Why footprint works: the references in a subtree form a contiguous block in the sorted list for each blob. If that block contains k references, exactly k-1 adjacent-pair LCAs lie inside the subtree (an LCA is in a subtree iff both endpoints are in it). Thus net contribution is k-(k-1)=1 when k>0, otherwise zero. Duplicate folder references also cancel correctly if not deduplicated. Why reclaim works: all references are contained in a subtree iff their common ancestor anchor is in that subtree. A single weight anchored there contributes exactly to its ancestors through the accumulation.

Let F be folder count, B blob count, R file-reference count. Binary lifting costs O(F log F) time and memory. Sorting reference groups costs O(sum r_b log r_b) <= O(R log R), queries O(R log F), accumulation O(F+B+R), output sorting O(F log F). Space O(F log F+B+R), plus parsing and output. Ruby uses arbitrary-precision integers, but compact numeric indices and arrays are important for heap use. Avoid recursive calls on a deep chain.

## Strong approach B: destructive small-to-large aggregation

Maintain a map of blob ID to number of references in the subtree, and global reference totals per blob. In postorder merge smaller subtree state into the larger and incorporate direct files. Track weighted distinct footprint when a key first appears, and weighted reclaim when a count reaches its global total and the blob is unheld. Store each finished child's four scalar answers before its map is reused or freed. Keep no full map copies for old answers. Use subtree reference weight (not just distinct-key count) as the size criterion for merging to support a clean doubling argument even with highly overlapping keys. Expected hash-based work O(R log(R+1)+F+B), plus sorting output; working space O(F+B+R) with destructive ownership and releasing obsolete references. An iterative traversal is required. A hybrid using offline subtree distinct queries and LCA anchors is equally defensible. An LLM may assist implementation or analysis but must not approximate exact counts.

## Discover from the supplied data

The archive root contains all copies of shared and local; work contains all local copies but not all shared copies. photos has two different files pointing to local but counts that physical blob once and cannot reclaim it because work itself has another reference. cross appears across roots; held is not reclaimable even though all its references are local. zero adds to counts without adding bytes. orphan is absent from both metrics. single forces large byte arithmetic. The repeated work and f4 rows are retries.

Exact expected fixture rows, independently calculated by scanning ancestry. Columns: folder, footprint_blobs, footprint_bytes, reclaimable_blobs, reclaimable_bytes.

| folder | footprint_blobs | footprint_bytes | reclaimable_blobs | reclaimable_bytes |
|---|---:|---:|---:|---:|
| archive | 5 | 1000000001110 | 3 | 1000000000140 |
| contracts | 2 | 170 | 0 | 0 |
| empty | 0 | 0 | 0 | 0 |
| inbox | 2 | 900 | 1 | 0 |
| photos | 3 | 1000000000140 | 1 | 1000000000000 |
| vault | 2 | 900 | 1 | 0 |
| work | 3 | 1000000000140 | 2 | 1000000000040 |

## Hidden checks / adversarial cases

1. One root with two children; each has one file referencing the same unheld 9-byte blob. Each child footprint (1,9), reclaim (0,0); root both (1,9). Add a third reference directly at the root: no output changes.
2. Move one copy to a second root; both roots have footprint (1,9), reclaim (0,0). Remove that copy: remaining root and its containing child reclaim it. Compare independent snapshots, not sequential simulated deletion.
3. Single folder, three distinct file IDs for one held zero-byte blob: footprint (1,0), reclaim (0,0). Toggle hold false: reclaim (1,0). Exact retries of those file IDs and metadata extras do not change output.
4. A root with an empty child and a blob with no references: both rows all zero. Empty arrays: output [].
5. A 150,000-node chain, reversed declarations, one blob referenced in every node: all footprints count one; only the root reclaims. No recursion overflow. Test a second case with every folder holding a unique blob to expose quadratic materialization.
6. A wide forest and one blob with 100,000 references split across roots; no root reclaims it. Test many held blobs and skewed blob sizes; totals can exceed the JavaScript safe integer range.
7. Random small forests, duplicate file deliveries, cross-root references and holds. Compare every row against an independently written brute-force oracle that enumerates descendant sets and checks each blob's full reference set. Shuffle all three arrays and assert identical reports. Check input remains unchanged.
8. Reject cycles, missing parent/blob/folder, conflicting duplicate even if seemingly unused, malformed JSON. CLI must emit no stdout on invalid input. Check sorted IDs such as A, Z, a, d10, d2.

## Naive and AI-agent failure modes

Summing file bytes instead of distinct physical blobs; summing child distinct totals without accounting for shared blobs; assigning every blob to a random or first reference folder; calculating reclaim by comparing byte totals rather than reference coverage; excluding held blobs from footprint; treating the virtual root as a reported directory; using a single traversal order without considering separate roots; assuming input parent order; recursive traversal over deep chains; constructing a descendant set for every node; keeping aliased mutable maps for previously computed rows; subtracting the LCA of a circular pair in addition to consecutive pairs; using numerical ID sorting; converting exact byte totals to floating point. A convincing fixture result alone cannot establish scalability.

## Recommended prioritization / walkthrough

0–10 min: inspect data, pin down two invariants and choose approach. 10–35: implement iterative hierarchy traversal and core aggregates with exact counts. 35–45: compare against hand-calculated fixture and independent tiny cases; fix cross-root and duplicate issues. 45–55: run scale generator, inspect time/heap and preserve CLI; improve obvious bottlenecks. 55–60: explain correctness, complexities and remaining gaps. Reward sound partial implementation rather than premature optimization or excessive abstraction.

Ask the candidate why a shared blob contributes to more than one footprint but not more than one sibling reclamation; how their implementation treats references directly at internal folders; why memory doesn't scale with the sum of subtree sizes; what happens on a deep chain; why a held zero-byte blob still matters; how they independently verified correctness rather than trusting agent-generated tests. Inspect the actual aggregation path, reference-count equality, output ordering and whether their tests catch the deliberate fixture traps. The starter's scale generator is not an exhaustive benchmark; the finished algorithm must be measured separately.
