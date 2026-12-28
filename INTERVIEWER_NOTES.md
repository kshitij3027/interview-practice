# FlowTrace — interviewer notes

**POST-PRACTICE ONLY.** Do not open before the timed exercise.

## Underlying structure and strong approaches

This is longest common substring over at least K distinct source runs (not subsequence, not pairwise-only LCS), with a lexicographic tie and occurrence provenance. Each redaction splits a run into fragments but fragments from the same run share an owner. Rank action codes by ASCII lexicographic order; keep original sequence and owner metadata. Concatenate fragments with a different separator token at every fragment boundary, outside the action alphabet. Different suffixes cannot share a prefix containing a unique separator. Alternatively use a boundary-aware LCP implementation. Empty fragments need not be materialized.

A robust solution constructs a generalized suffix array, e.g. prefix doubling with integer ranks and pair sorting, then adjacent LCP values (Kasai). Scan suffix-array windows maintaining counts of distinct run owners and the minimum adjacent LCP in the window (monotone deque or another range-minimum mechanism). Whenever at least K owners are present, evaluate the common prefix length and shrink from the left, evaluating before removal. A separator-start suffix has no owner; it cannot produce a positive common prefix with a real suffix. The invariant: any positive length-L behavior occupies a contiguous suffix-array interval; it qualifies exactly when that interval has K distinct owners. For every feasible interval the scan visits a contained feasible window with LCP at least L, so the maximum is not missed. For an equal positive length, lower suffix rank gives a lexicographically no-greater action prefix; avoid constructing and comparing long slices at every tie. Use only the winning slice at the end. Recover all supporting owners and earliest original seq by expanding the winning suffix interval while adjacent LCP >= winning length, then aggregate per owner; alternatively scan all fragments once with exact KMP for the chosen pattern. Sort final evidence by run ID. If no positive length qualifies, emit none.

For N total normalized events plus inserted separators (O(N) with empty fragments omitted), prefix doubling using comparison sorting takes O(N log² N) time and O(N) storage; radix/counting sorting ranks can reduce this to O(N log N). LCP, window search, and recovery are O(N), plus O(R log R) evidence ordering and code ranking. Python tuple sorting may be viable for 240k events, but measure time and memory. Avoid slicing suffixes or allocating a set per suffix. If implementing a suffix tree or automaton, correctly aggregate distinct owners without copying large sets per state; a naive owner-set propagation can become quadratic. Exact suffix-array length search by scanning LCP groups for each trial length is a simpler O(N log N) postprocessing alternative.

A binary search over length with rolling fingerprints and per-run deduplication can be practical, since feasibility is monotone. Hash collision handling must preserve exact grouping and lexicographic selection; merely verifying the final winner does not prove the search never accepted a false feasible length or rejected a true group hidden by collisions. Discuss worst-case repetitive inputs and exact fallback (e.g. suffix ranks). A small brute-force oracle is valuable for tests, not a production solution. External LLMs provide no special advantage for normalized exact symbols; a hybrid can use AI for development or propose candidates with a complete exact verification/search fallback. No preference for a particular vendor.

## What the data reveals / traps

- Refund fixture is unsorted, has a retry, a sparse final seq and overlapping evidence. Support exceeds threshold; return all owners and the earliest occurrence, not first encountered suffix.
- Tie fixture chooses the lower-support lexicographically smaller behavior; length first, then token list, not support or concatenated text.
- Repeated occurrences or multiple redaction fragments from a single run cannot count as multiple owners.
- Redactions are hard boundaries; missing numeric positions are not. Do not filter null then concatenate.
- Whole run vs interior substring: behavior may start anywhere and finish anywhere. Pairwise best results do not generalize to K>2.
- ASCII codes may share string prefixes, and concatenating strings destroys token identity. Use token ranks.
- No match, empty run, repeated investigation ID and K greater than available owners are ordinary cases. Never reuse state across investigations.
- Beware selecting an arbitrary maximal group with enough owners, returning only K witnesses, ranking by most frequent pattern, or reporting normalized offsets instead of original seq.

## Fixture answers (independently enumerated)

One JSON result per row here, in order; the CLI returns a JSON array.

```jsonl
{"id":"refund-regression","status":"ok","actions":["OPEN","LOAD","SAVE"],"support":4,"evidence":[{"run":"run-a","start_seq":11},{"run":"run-b","start_seq":5},{"run":"run-d","start_seq":6},{"run":"run-z","start_seq":1}]}
{"id":"tie-review","status":"ok","actions":["A","Z"],"support":2,"evidence":[{"run":"a","start_seq":1},{"run":"z","start_seq":4}]}
{"id":"retries-are-not-runs","status":"none"}
{"id":"redacted","status":"ok","actions":["A"],"support":2,"evidence":[{"run":"r1","start_seq":0},{"run":"r2","start_seq":5}]}
{"id":"overlap","status":"ok","actions":["PING","PING","PING"],"support":2,"evidence":[{"run":"one","start_seq":1},{"run":"two","start_seq":2}]}
{"id":"code-boundary","status":"none"}
{"id":"empty","status":"none"}
{"id":"empty","status":"none"}
```

## Hidden checks

Use sequences below as ordered events with seq equal to zero-based position unless specified. Each row denotes an independent investigation. Verify original positions and sorted evidence, not only actions.

1. K=3, runs a=[X,Y,Z], b=[X,Y,Z], c=[Y,Z,W], d=[X,Y]. Winner [Y,Z] with a:1,b:1,c:0. Pairwise max is not the answer.
2. K=2, a=[A,null,A,null,A], b=[B]. None; fragments are not owners.
3. K=2, a=[A,B,C], b=[B,C,D], c=[A,B,E]. Winner [A,B] with a:0,c:0 despite other qualifying behavior.
4. K=2, a=[A,AA], b=[AA,A]. Winner [A] with a:0,b:1; token lex order not numeric/interning order.
5. K=2, a=[X,X,X,X], b=[X,X,X], c=[X,X,X,X,X]. Winner three X; all three start at 0. A repeated sequence must not cause quadratic substring copies.
6. K=2, a=[A,null,B], b=[A,B]. Winner [A], not [A,B]; check all-redacted and consecutive-null cases too.
7. K=2, a=[Q,R,Q,R] at seq [2,20,200,2000], b=[Q,R] at seq [9,90]. Winner [Q,R], a:2,b:9. Permute arrival order and duplicate an event; output unchanged.
8. K=2, a=[AB,C], b=[A,BC]. None even though concatenation agrees; case variants are distinct.
9. K=3, two identical nonempty runs. None. Empty array is legal; malformed final investigation with a conflicting event should produce no partial stdout.
10. Scale: two runs each 120,000 copies of X, K=2. Winner 120,000 X, evidence two rows. Verify linear-size output; avoid per-occurrence slicing or repeated full exact comparison.
11. Scale: 25,000 runs of nine X tokens each, K=25,000. Winner nine X, all owners. Add redactions in a variant; no support inflated by fragment count.
12. Skew: a with 239,990 X tokens and b with ten Y tokens, K=2. None. No all-pairs materialization; no positive answer from repetition within a.
13. Randomized differential checks: 250 seeded cases, 0–6 runs, 0–9 events per run, alphabet A/AA/B/null, K=2–7; shuffle input and use sparse seq. Compare with exhaustive exact enumeration. See evaluator/check_report.py.

## Likely AI-agent mistakes

LLMs often implement longest common subsequence or compare only the first two runs; copy all suffix slices into memory; count every matching occurrence; use a common delimiter that permits cross-boundary matches; retain a stale minimum when the left edge advances; binary-search length with collision-prone equality; choose by support before lex order; or stop after finding K examples. Ask the candidate to inspect complexity of generated Python code, including hidden slice/string costs and repeated evidence collection.

## 60-minute pacing and walkthrough

0–8 min: read customer contract and inspect fixtures; identify the distinct-owner and boundary invariants. 8–15: choose representation and search strategy; write tiny counterexamples. 15–40: implement exact length/tie selection, then provenance. 40–52: verify fixture and adversarial cases, measure one larger case; 52–60: explain design, complexity, limitations and AI-assisted changes. If blocked, a tested small oracle plus a credible scalable plan is better than pretending an exhaustive solution is production-ready.

Inspect normalization preservation, boundary markers, support accounting, tie logic, evidence gathering, and the worst-case cost of operations in the hottest loops. Ask why the chosen feasibility invariant implies global optimality, whether input mutation occurs, and how to reproduce a failure. Run `python3 evaluator/check_report.py` from a completed implementation with evaluator materials available; optional `--scale` exercises large repetitive inputs. Do not merge evaluator materials into a candidate branch. The checker is expected to fail against the intentionally unfinished starter. Targets are not benchmarked guarantees.
