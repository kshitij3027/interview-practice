# PatchScope — Configuration rollout review

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

> We operate a configuration service for enterprise applications. Engineers fork published snapshots for experiments, roll back settings and promote changes across environments. Before approving a rollout, a reviewer wants to browse the exact differences between two snapshots, sometimes restricted to a namespace. Our current tool materializes both snapshots and compares every setting on every page. It times out even when only one setting differs, or when two teams independently arrive at identical configurations. Can you build a reliable, fast review capability?

Build one snapshot comparison capability. Choose and defend your own design (deterministic, heuristic, LLM-assisted or hybrid); results must satisfy the exact contract. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the fixtures, implement incrementally, verify outputs and explain tradeoffs in **60 minutes**.

## Supplied data

`fixtures/releases.json` is an array of release records, in publication order. Each has `id`, `parent` (null for an empty starting state, otherwise an earlier release ID) and `edits` (ordered array of objects with `key` and `value`). A string value sets/replaces a setting; null deletes it. Deleting an absent key is harmless; an empty string is a real value. A release starts from exactly its parent's final state, or empty if parent is null. Apply its edits in order; the last edit to a key wins. Older versions remain unchanged. Multiple roots and forks are valid, as are empty releases and independently constructed identical states. No tenant isolation is needed: this export belongs to one customer.

Release IDs are unique, case-sensitive ASCII letters, digits, underscore or hyphen (1–48 characters). Keys are 1–80 ASCII characters from letters, digits, slash, underscore, hyphen and period. Keys are opaque strings; slash is not special. Values are Unicode strings of at most 128 code points or null. All documented fields are required; extra fields ignored. Unknown or forward parents, repeated IDs (even identical), invalid fields or malformed JSON reject the whole catalog before any output. The starter handles these validations.

`fixtures/reviews.json` is an array of independent requests (including invalid entries). Each valid request has `id`, `before`, `after` (known release IDs), `prefix` and `cursor` (strings of 0–80 characters from the key alphabet; empty cursor means no lower bound), and `limit` (JSON integer 1–50, not boolean). Repeated request IDs are independent. Prefix is literal, case-sensitive, not a glob or a path segment rule. Cursor need not exist or match the prefix. All requests are available together and may be processed internally in any order.

## Primary capability

Implement `review(releases, requests)` in `patchscope.py`, adding helpers/files as needed. It receives validated releases in publication order and valid requests in their original relative order. Return a list of results in that same request order. Keep the CLI contract intact.

For each request compare the two final states, in the specified direction. A key differs if present in exactly one state or if its string values differ. A difference must have a key starting with `prefix` and strictly greater than `cursor` in case-sensitive ASCII lexicographic order. Return at most `limit` differences, sorted by key ascending, with old and new values (null for absence). `has_more` is true exactly when another eligible difference exists beyond the returned page. Do not count unchanged settings, transient edits, or equal values reached through different histories. Neither version may change during review. No total count is requested.

Example response (illustrative):

```json
{"id":"r1","status":"ok","changes":[{"key":"api/timeout","before":"30","after":"45"}],"has_more":false}
```

Empty results have `changes:[]` and `has_more:false`. To continue a page the client submits the last returned key as cursor with the same prefix and versions. The CLI emits a JSON array, preserving all request positions. An invalid request yields `{"id":null,"status":"invalid_request"}` (retain a syntactically valid id if available). A syntactically valid request naming an unknown version yields `{"id":"r1","status":"unknown_release"}`. These errors are handled by the starter.

## Production envelope

- Up to 100,000 releases, 300,000 edit records, 200,000 distinct keys, 100,000 reviews per batch.
- Deep chains and broad forks; any two releases may be compared. Many snapshots contain tens of thousands of settings. Most reviews have few differences; some compare completely unrelated states or states that became equal by independent edits.
- Repeated comparisons, long shared prefixes, pages near the end of the keyspace, and arbitrary cursors. At most 50 changes returned per request.
- Target: 1.5 GiB peak working memory, 30 seconds typical batch computation after parsing on a modern desktop (excluding JSON serialization). Avoid work proportional to the full configuration for every release or review. Explain worst-case behavior and benchmark a representative workload if time allows. Targets are design goals, not a promise about every machine.

## Deliverable and setup

Run from repository root with Python 3.11+; no external dependencies or credentials needed:

```bash
python3 -m py_compile patchscope.py
python3 -m unittest discover -s tests
python3 patchscope.py --validate
python3 patchscope.py
```

Starter tests cover I/O and validation; valid reviews initially return `not_implemented`. Implement the capability, add focused correctness and scale tests, and be ready to explain complexity, failure modes and what you would improve. In scope: snapshot semantics, pagination, exact comparisons and efficient batch execution. Out of scope: UI, networking, authentication, persistence, concurrent writes and deployment. Do not hardcode fixture answers. Additional libraries are allowed with documented setup; the submitted result must be reproducible.
