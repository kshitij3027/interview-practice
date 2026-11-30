# BinSight — Historical inventory zone audit

**HARD · 60-minute AI-assisted customer interview · Go 1.22+**

## Customer message

> Our warehouses keep a sparse digital floor map. Every stock movement adjusts the unit balance at a floor coordinate. The reconciliation team needs to audit rectangular zones at arbitrary historical cutoffs, not just today's inventory. Source exports arrive unordered and contain retries; some bins temporarily go negative because of reporting errors. Our current per-report replay is too slow, and summing balances alone hides negative bins. Can you give us a trustworthy batch audit tool?

Build ONE historical zone audit capability. Choose and defend your approach (deterministic, heuristic, LLM-assisted or hybrid); the observable requirements remain exact. Use Claude Code, Codex, ChatGPT or other tools as you would on the job. Inspect the supplied data, implement incrementally, verify outputs and explain your design within **60 minutes**. No external services or credentials are required.

## Supplied data and starter

- `fixtures/ledger.json`: complete export with `warehouses` (array of warehouse IDs) and `events` (array of stock adjustments). Each event has `event_id`, `warehouse`, `at`, `x`, `y`, `delta`.
- `fixtures/audits.jsonl`: independent historical questions, one per physical line, including malformed input.
- `main.go`: working input validation, duplicate handling, command line and output assembly. `audit.go`: unfinished `Assess` interface. `main_test.go`: passing foundation tests, not a complete acceptance suite.

IDs are case-sensitive ASCII letters, digits, underscore or hyphen, 1–48 characters. Warehouse declarations must be unique. Coordinates are signed integer floor-map units in [-1000000000,1000000000]; `at` is an integer business timestamp in [0,1000000000000]. `delta` is a nonzero signed integer in [-1000000,1000000]. JSON integers must use integer notation, not fractional or exponent notation, strings, null or booleans. Every event must reference a declared warehouse. Identical normalized repetitions of an event ID are retries and count once; conflicting reuse invalidates the entire catalog. All required fields must be present; extra fields are ignored. Any invalid catalog fails with nonzero exit and stderr before any audit output. Input array order has no business meaning.

## Primary request

Implement `Assess(events []Event, queries []Query) []Answer` in `audit.go`, adding supporting code as needed. The CLI supplies deduplicated events and syntactically valid queries for known warehouses. Neither array is sorted. Return one answer per query in its original order. Preserve the CLI contract.

A valid query looks like:

```json
{"query_id":"q7","warehouse":"OAK","at":25,"x0":-5,"y0":0,"x1":10,"y1":20}
```

All required fields must be present. IDs and times have the same constraints as the catalog. Rectangle bounds are integers in [-1000000000,1000000001], allowing the exclusive upper bound to include the largest valid cell coordinate; `x0 < x1` and `y0 < y1`. Extra fields are ignored. Every query is independent, even if IDs repeat. Each coordinate starts with zero units. At cutoff `at`, its balance equals the sum of all unique adjustments at that warehouse and coordinate with event timestamp **less than or equal to** the cutoff. Adjustments sharing a timestamp are effective together; their input order cannot expose a partial balance. Negative balances are valid and must not be clamped or discarded.

For every cell whose coordinate lies in the half-open rectangle `[x0,x1) × [y0,y1)`, report:

- `net_units`: sum of signed balances in the rectangle.
- `positive_cells`: number of distinct coordinates whose balance is strictly positive.
- `negative_cells`: number of distinct coordinates whose balance is strictly negative.

A coordinate with a zero balance counts in neither count, even if it has a long event history. Equal coordinates in different warehouses are unrelated. Empty rectangles of inventory produce three zeroes. Output exactly one JSON object per physical query line, in input order; no extra stdout diagnostics. For a valid known-warehouse query, output shape is (illustrative):

```json
{"query_id":"q7","status":"ok","net_units":-2,"positive_cells":1,"negative_cells":2}
```

Malformed JSON or invalid query fields produce `{"status":"invalid_query","line":N}` (1-based physical line). A syntactically valid query for an undeclared warehouse produces `{"query_id":"q7","status":"unknown_warehouse"}`. The starter already handles those cases. The baseline returns `not_implemented` for valid known-warehouse queries until you implement the audit.

## Production envelope

Up to 150,000 unique events and 100,000 query lines across up to 100 warehouses. A single warehouse may contain nearly the whole workload, with up to 150,000 distinct coordinates, repeated movements at popular cells, large sparse coordinate gaps, and historical cutoffs in arbitrary order. Rectangles can cover the entire warehouse or only a few cells. Use exact signed integer arithmetic (totals may exceed 32-bit range). Input query lines are at most 64 KiB. Target 12 seconds end-to-end and 512 MiB peak process memory on a typical laptop for a representative full-scale batch; measure a generated workload and discuss worst-case behavior. All queries are available before computation; no live updates during a batch. Avoid materializing the physical floor or a full historical copy for every cutoff.

## Acceptance and scope

Exact totals and sign counts across boundaries, simultaneous events, repeated IDs, negative/zero transitions, duplicate deliveries, isolated warehouses, empty results, and arbitrary ordering. Preserve catalog/query error semantics. Show how you verified correctness and performance; add tests for your implementation. Scope is the batch CLI/library only: no UI, persistent database, authentication, online ingestion, or forecasting. You may refactor or choose another language if you preserve the CLI behavior and give reproducible commands; the provided Go starter requires no packages outside the standard library.

## Start and verify

```sh
go build -o /tmp/binsight-cli .
go test ./...
go vet ./...
go run . fixtures/ledger.json fixtures/audits.jsonl
```

Read the fixtures before coding. The baseline CLI should run and tests should pass; the baseline is not the requested audit implementation. At the end, demonstrate the feature and explain correctness, complexity, tradeoffs, and any gaps.
