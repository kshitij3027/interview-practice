# POST-PRACTICE ONLY — NoticeGrid interviewer notes

Do not read before the exercise. These notes are for the walkthrough and evaluation; they are not candidate-facing.

## Underlying structure and strong approach

This is multi-pattern exact token matching with three aggregate statistics per terminal phrase, not semantic classification. Aho–Corasick over token IDs provides shared matching. Its failure-link tree also expresses the relationship between the longest matching suffix at each text position and all shorter matching suffixes. Avoid output-list expansion: a text position contributes one visit to its deepest reached state. Every terminal ancestor in the failure tree must receive that contribution. Keep tenants separate, or ensure a strict equivalent partition. Several rule IDs can share a terminal; emit results separately.

1. Build the trie and failure links breadth-first, optionally interning normalized tokens. Record terminal state and phrase length per rule. Root has no matching phrase.
2. Scan notices in original order, restarting at root for each notice. At each token position increment the reached state's visit count and record the minimum (global notice ordinal, end index) there. Also associate the reached state with the notice ordinal; repeated state visits in one notice need only one association for distinct-notice aggregation. Root visits can be ignored.
3. Process failure-tree children before parents. Sum visits and propagate minimum witness pairs. For a terminal of length L, convert end index to start = end-L+1. The minimum end is sufficient for a fixed L; compare notice ordinal first. Never propagate a start computed using a different phrase length.
4. Distinct notices are not additive: a notice can visit several descendant states. Strong option: maintain sets of notice ordinals per state, destructively merge smaller into larger in postorder, and store each node's cardinality before its set ownership is transferred. Beware accidental aliasing or retaining all sets. Free child containers once merged. Complexity can be bounded by charging discarded duplicates and moved surviving entries; balanced merges give logarithmic amortized movement. Iterative postorder avoids recursion limits if the design changes.
5. Alternative exact distinct-count method: flatten failure-tree nodes in DFS order, placing each state's direct notice associations contiguously. Each terminal subtree corresponds to one interval in the flattened association sequence. Offline distinct-color range queries: sweep right endpoints, keep only the latest position of each notice marked in a Fenwick tree, and sum marks in the requested interval. Empty intervals return zero. One query per unique terminal is enough. This is particularly attractive with compact integer arrays instead of large Python sets.

For S states, P total phrase tokens, T total notice tokens, A direct state-notice associations (A <= T), R rules, and maximum phrase length L <= 256: sparse trie O(P) expected dictionary operations; conventional sparse failure construction has conservative O(S L) worst-case bound without memoization. A single text scan takes amortized O(T) expected dictionary operations because failure steps decrease depth. Count and witness propagation O(S). The flattened distinct method costs O((A+S) + (A+R) log(A+1)) with ordered/bucketed endpoints, plus O(R log R) output sorting; arbitrary sorting of queries adds O(R log R). Memory O(S+A+R) excluding normalized input and output; process tenants sequentially. Small-to-large sets often achieve O(A log(A+1)+S) expected work but Python object overhead must be measured. Full transition tables over a huge vocabulary are inappropriate. Compact arrays and token interning are useful. The 30-second target is not a measured guarantee.

## Why naive approaches fail

A full corpus scan for each rule scales as R times T. Even a correct multi-pattern matcher that explicitly emits all matching rules for each token can emit hundreds of millions of results with repetitive notices and suffix-related patterns or many aliases. Counting notice visits as occurrences overcounts distinct notices; summing child distinct counts double counts shared notices. Searching joined strings can create false token boundaries or cross-notice matches. A single LLM call cannot guarantee exact counts or reproduce witnesses, but AI can be useful for implementation, test generation or upstream normalization design.

## What to discover in supplied data

The WEST notice Z9 occurs before A1 even though its ID sorts later. R2 and R5 share normalized phrase text and R2 has a retry. R1/R3/R4 overlap; R6 ends in R2; R7 uses punctuation. The last token of A1 and first of A2 must not form R8. EU reuses IDs and demonstrates Unicode casefold and canonical equivalence. EMPTY has a rule but no notices. The Z9 retry must not be counted.

Independently calculated fixture oracle (tenant, rule, occurrences, distinct notices, first notice and start):

| Tenant | Rule | Occurrences | Notices | First |
|---|---|---:|---:|---|
| EMPTY | R1 | 0 | 0 | null |
| EU | R1 | 2 | 1 | Z9:0 |
| EU | R2 | 2 | 2 | Z9:1 |
| EU | R3 | 0 | 0 | null |
| WEST | R1 | 6 | 3 | Z9:2 |
| WEST | R2 | 3 | 2 | Z9:1 |
| WEST | R3 | 2 | 1 | Z9:2 |
| WEST | R4 | 1 | 1 | Z9:2 |
| WEST | R5 | 3 | 2 | Z9:1 |
| WEST | R6 | 1 | 1 | Z9:0 |
| WEST | R7 | 1 | 1 | Z9:5 |
| WEST | R8 | 0 | 0 | null |
| WEST | R9 | 0 | 0 | null |

## Hidden checks (manual or implement after the interview)

- One tenant, phrases a, aa, aaa (each letter a separate token), notice [a,a,a,a]. Counts 4,3,2; each distinct count 1; starts all zero.
- Phrases [b] and [a,b]; notices [a,b,b] and [b]. Counts 3 and 1; distinct 2 and 1. Both direct visits and propagated visits for b in the first notice must collapse to one distinct notice.
- A phrase [a,b] with notices [a] and [b] yields zero. Empty notices must not preserve scan state.
- Two tenants with identical rule and notice IDs: only one tenant contains the phrase. Verify zero for the other. No notices and no rules are valid independently.
- Two IDs for identical phrase; normalized repeated rule and notice IDs including metadata differences; outputs duplicate across rule IDs but not retries. Conflicting normalized duplicates fail before any output.
- First notice ID Z precedes A, each matching; Z wins regardless of lexical sort. Within Z, choose earliest start even if the matching state is deeper for that occurrence.
- Unicode decomposed accent, sharp-s, punctuation and distinct accents; compare normalized token equality exactly; do not re-tokenize.
- Random small batches: independently enumerate all contiguous token slices of each notice per rule and compare all fields; verify input is unchanged and results are sorted.
- Stress: 256 nested phrases a^1 through a^256, many alias IDs, a two-million-token corpus of a distributed across notices, with every notice length >=256. For phrase length k, occurrences sum max(0, length-k+1), notice_count is number of notices of length >=k, first start 0. No explicit rule-occurrence list should exist. Use separate moderate-scale variants first.
- Stress: many unrelated phrases, high vocabulary, long nonmatching spans, highly uneven tenant sizes. Observe memory and time rather than assuming repetitive-only performance generalizes.

## Alternative defensible designs and likely AI failures

A suffix array over tokenized notices with unique separators can identify occurrence intervals for each phrase; add exact interval distinct-color queries and minimum witness queries. Care is needed with suffix sorting complexity, separators, tenant isolation and token comparison cost. An inverted index plus carefully bounded phrase verification may work on selective workloads but must address repeated common tokens and nested phrases. An independently verified hybrid is acceptable. Common generated-code errors: materialize failure-output lists, use output list length as notice count, count direct states only, reset only at tenant boundaries, sort notices by ID, mutate shared sets after saving them, build dense transition matrices, or silently drop alias rules. Reject incorrect exactness even if the code is fast.

## 60-minute prioritization and walkthrough

0–8 min inspect fixture and contract; distinguish the three metrics and sketch shared work. 8–25 min implement shared matching and occurrence/witness aggregation. 25–43 min implement exact distinct-notice aggregation, including state ownership or interval logic. 43–53 min run small oracle tests and targeted cases, check memory/scale. 53–60 min explain tradeoffs and incomplete work. If time is short, isolate working metrics and state exactly which remains incomplete rather than disguising a slow or approximate approach.

Inspect actual scan transitions, failure tree direction, reset points, whether any loop emits every matching rule at each position, destructive set ownership, witness conversion, alias mapping, ordering and tenant grouping. Ask for a complexity bound on the nested stress case and a small hand trace explaining why distinct counts are correct. Ask how AI-generated code was checked. Hidden checks are documented, not executable starter tests; use the candidate implementation to run them.
