# CaseMesh — Historical support case grouping

**HARD · 60-minute AI-assisted customer interview · Node.js 20+**

> Our support organization groups related customer cases using evidence from several systems. Agents can withdraw evidence after discovering a false match. An audit team needs to reconstruct which cases belonged together at specific past instants, not just see today's groups. A single case may have multiple independent reasons to be linked to another. Our current report rebuilds the entire grouping for each audit question, which is too slow for large exports. Can you deliver a trustworthy report from the supplied data?

Build ONE historical grouping capability. You own the technical approach (deterministic, heuristic, LLM-assisted or hybrid); outputs must satisfy the exact contract. Use AI tools as on the job. Inspect the data, implement incrementally, verify outputs and defend your design within **60 minutes**.

## Supplied data

`fixtures/batch.json` is a complete export for one support organization, with three arrays:

- `cases`: `{id, effort}`. The effort is a fixed positive integer estimate of investigation minutes, not actual elapsed time. Case IDs are unique; repeated case declarations are invalid.
- `links`: `{id, a, b, start, end}`. Evidence with ID `id` establishes a two-way relationship between cases `a` and `b` from minute `start` inclusive until `end` exclusive. A null or omitted end means indefinitely active. `a` and `b` may be the same case. Different evidence IDs are independent even if their endpoints and validity periods coincide. Repeated declarations of an evidence ID with the same endpoints (in either order), start and end are delivery retries and count once; conflicting declarations invalidate the entire export. Input order is not chronological.
- `queries`: `{id, at, case, peer}`. Reconstruct the group containing `case` at minute `at`, and determine whether `peer` belongs to it. Repeated query IDs are independent; return one result per query in input order, including identical requests.

All IDs are case-sensitive ASCII letters, digits, underscore or hyphen, 1–48 characters. Times are positive integer minutes up to 10^12, effort is an integer 1..10^9. All report sums fit within JavaScript safe integers under the stated envelope. A finite end must exceed start. All case references must exist. All fields other than end are required; extra fields ignored. The three arrays must be present (empty arrays are legal; null is not). Invalid JSON, invalid records or conflicting evidence reject the whole export before reporting. The starter validates and deduplicates links. Evidence is not necessarily a direct indication of the full group; related cases can be connected indirectly through any number of currently valid relationships.

## Primary request

Implement `report(batch)` in `casemesh.mjs`; add helpers as needed. At the query minute consider only evidence whose validity includes that minute. Two cases belong to the same group if they are the same case or can be reached from one another through a chain of these two-way relationships. Each case is counted once regardless of how many relationships connect it. Cases with no active relationships form singleton groups. For each query return:

- `id`: the original query ID.
- `size`: number of distinct cases in the queried case's group.
- `effort`: exact sum of their investigation-minute estimates.
- `representative`: lexicographically smallest case ID in the group (ASCII order).
- `peer_in_group`: whether the requested peer belongs to the same group.

Illustrative result: `{"id":"audit-7","size":2,"effort":35,"representative":"C1","peer_in_group":true}`. Report every query in original order as a JSON array (empty queries produce `[]`). No input mutations, no approximate counts, no cross-time leakage. Preserve the CLI: invalid input fails with diagnostic stderr and nonzero exit before any stdout; `--validate` reports deduplicated counts only. The starter prints a single `not_implemented` marker until report is implemented.

## Production envelope

100,000 cases, 200,000 distinct evidence links, 200,000 queries in a batch; up to 400,000 raw link deliveries. Times may be sparse across the entire range. A case can have thousands of simultaneous links; groups may repeatedly split and rejoin; queries are often concentrated at a few timestamps but can also all be distinct. All data is available before reporting. Target: 12 seconds after parsing and 512 MiB peak process memory on a modern desktop. Explain complexity and measure representative workloads where possible. No guarantee about hardware speed; do not claim a benchmark you did not run. Avoid work proportional to the complete export per query.

## Setup, verification and deliverable

From repository root, no external services, credentials or dependencies:

```sh
node --check casemesh.mjs
node --check cli.mjs
node --check generate.mjs
node --test tests/*.test.mjs
node cli.mjs --validate fixtures/batch.json
node cli.mjs fixtures/batch.json
```

The green baseline verifies input handling and CLI wiring, not the requested business functionality. The included reproducible scale generator is not a correctness oracle:

```sh
node generate.mjs 100000 > /tmp/casemesh-large.json
node cli.mjs --validate /tmp/casemesh-large.json
# After implementing:
time node cli.mjs /tmp/casemesh-large.json > /tmp/casemesh-results.json
```

Deliver working code, focused tests and a walkthrough of correctness, tradeoffs, complexity and any incomplete work. In scope: offline historical grouping and exact report. Out of scope: matching new cases, modifying evidence, online ingestion, UI, persistence and external support APIs. External dependencies are allowed if setup is reproducible. Partial verified progress is preferable to unverified claims.
