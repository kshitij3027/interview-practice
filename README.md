# MarketLens — Procurement price benchmark

**HARD | 60-minute AI-assisted customer interview | C++17 starter**

> Our procurement team buys industrial parts in lots of wildly different sizes. A supplier may correct a purchase after posting it, including the market, part number or accounting minute. Buyers want a robust price benchmark for a market and part over any review period, together with the total price adjustment needed to bring the historical purchases to that benchmark. Our spreadsheet averages lot prices equally and scans the entire export for each review. It misrepresents large orders and cannot handle our biggest customers.

Build ONE benchmark reporting capability. Choose and defend your own technical approach (deterministic, heuristic, LLM-assisted or hybrid); the observable results must be exact. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the data, implement incrementally, verify outputs and explain tradeoffs within **60 minutes**.

## Supplied data

`fixtures/batch.txt` is a complete customer export, one whitespace-separated record per line. Blank lines are ignored. No header. Records can be interleaved and out of order:

- `P id revision market sku minute units price status`: full purchase-lot revision. Price is integer cents per unit, not total lot cost. Status is `settled`, `pending` or `void`. A lot ID is global within the export, even if market or SKU changes. Each revision replaces the entire prior record; the highest revision wins regardless of arrival order. Only the winning revision can contribute, and only if settled. Pending or void winners exclude the lot completely, including from earlier review windows. A higher settled revision can reactivate a lot. The query is based on the final corrected snapshot, not the state at the moment the query row appeared.
- `Q id market sku start end`: independent review of purchases in exactly that market and SKU, with effective minutes in `[start,end)`. Query IDs may repeat; preserve the input order of queries. Unknown market/SKU pairs are valid and have no purchases.

IDs, market and SKU use case-sensitive ASCII letters, digits, underscore or hyphen, 1–48 characters. Revision is 1..10^9, minute/start/end 0..10^12, units 1..10^6, price 0..10^7; all integers, start < end. All fields are required even for void/pending. Identical documented records for the same lot ID and revision are delivery retries; conflicting records with the same ID and revision reject the entire export even when that revision is obsolete. The supplied loader validates these rules and removes identical retries but does NOT select winning revisions. Invalid input fails with stderr, nonzero exit, and no stdout. Preserve that behavior.

## Primary request

Implement `report(const Batch&)` in `benchmark.hpp`, or restructure the code as desired while preserving the CLI. For each query, include only eligible winning lots. Compute:

- `lot_count`: number of distinct eligible lots, not number of deliveries or units.
- `units`: total quantity purchased.
- `benchmark`: smallest observed unit price at which cumulative quantity at or below that price is at least half the total quantity (for odd totals, round the half up). In particular, when exactly half the units are at or below a price, choose that lower price, not an average or the next price.
- `adjustment`: sum over eligible lots of `units * abs(price - benchmark)` in cents, not the signed net adjustment. All results must be exact integers.

Output one line per query, with six tab-separated fields in this order: `id status lot_count units benchmark adjustment`. Use status `ok` for nonempty results and `empty` for no eligible lots; an empty result has `0 0 NA 0` in its last four fields. No header. Example: two lots of 2 units at 10 cents and 2 units at 20 cents yield `q1\tok\t2\t4\t10\t20` (the escapes represent actual tabs). Empty query lists produce no output. Do not mutate input. The starter emits `not_implemented` until the capability is built.

## Production envelope

Up to 200,000 raw purchase deliveries and 150,000 queries. One market/SKU may contain nearly all purchases and queries. Timestamps can be sparse, repeated and unordered; many lots can have equal prices. Queries may span most of the history, have disjoint or nested windows, or differ by a single minute. The complete export is available before reporting. All specified sums fit signed 64-bit integers (total units <= 2e11, total extended value <= 2e18). Aim for 8 seconds after parsing and 512 MiB peak process memory on a modern laptop; explain measured versus estimated costs. Expanding individual units or scanning all lots per query is not viable. No approximation or fixture-specific answers.

## Run and deliver

```sh
c++ -std=c++17 -O2 -Wall -Wextra -pedantic main.cpp -o marketlens
python3 -m unittest discover -s tests -v
./marketlens fixtures/batch.txt --validate
./marketlens fixtures/batch.txt
python3 generate.py > /tmp/marketlens-large.txt
./marketlens /tmp/marketlens-large.txt --validate
```

The starter tests verify ingestion only and remain green after implementation. Add focused tests for report behavior. Once implemented, run `time ./marketlens /tmp/marketlens-large.txt > /tmp/marketlens-results.txt` and explain correctness, complexity, memory, and any unfinished work. The generator is reproducible but not a comprehensive test suite. C++17 compiler and Python 3.8+ for tests/generation are the only requirements. In scope: offline reporting, exact semantics and verification. Out of scope: UI, live feeds, currency conversion, external services, authentication and persistent storage. You have 60 minutes; prioritize a credible working solution and a defensible walkthrough over polish.
