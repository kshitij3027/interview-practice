# POST-PRACTICE ONLY — Switchboard grading rubric

Score demonstrated behavior, not proposed future work. Award partial credit within each item; do not double-count failures.

| Dimension | Points | Full-credit evidence |
|---|---:|---|
| Effective policy semantics | 22 | Correct typed values and independent validation (7); inheritance and source including equal explicit values (7); locks and all warning combinations/order (8). |
| Mutation correctness | 23 | Complete strict batch validation and atomicity (8); set/reset presence and no-op semantics, unknown key preservation (8); workspace revision, lock handling, note independence and replay behavior (7). |
| Frontend workflow | 18 | Complete inspector with explicit/absent values and warnings (6); usable staged edits/reset and explicit save (6); conflict/uncertain-response recovery, draft preservation and deliberate review (6). |
| HTTP and integration | 10 | Correct routes, response shape, validation statuses and scope (6); authoritative refresh and existing behavior preserved (4). |
| Edge cases and async safety | 10 | Handles falsy/null, invalid legacy data, mixed invalid batches, cross-workspace IDs, stale or superseded UI requests (2 each). |
| Verification and tests | 9 | Focused domain and integration regression tests (6); actual run, meaningful UI demonstration or explicit evidence of tested failure cases (3). |
| Code quality and scale | 5 | Clear ownership of schema and rules, minimal duplication, bounded request work, safe rendering. |
| Walkthrough and debugging | 3 | Explains consistency guarantees, tradeoffs, tested limitations. |
| **Total** | **100** | |

Caps: happy-path-only solution ignoring stale state, malformed batches and legacy/falsy cases: 60. Server-only or browser-only implementation without an integrated workflow: 65. A solution that can overwrite unrelated overrides or accept stale writes: 60. Apply the lowest applicable cap after scoring. Do not require any particular architecture or library. A credible partial vertical slice can still earn meaningful credit.
