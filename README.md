# ShelfView — Variant-aware storefront facets

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

## Customer message

> Our marketplace sells products with many purchasable variants. Shoppers filter by attributes such as color, size and material. Today our search sidebar counts variants instead of products and sometimes shows a red XL shirt when only the red S and blue XL variants exist. The counts beside filter options must tell shoppers which products they could actually buy if they changed that filter, while keeping their other selections. Our largest merchant has hundreds of thousands of variants; recomputing the entire catalog for every sidebar is too slow.

Build one facet-reporting capability. Choose and defend your technical approach (deterministic, heuristic, LLM-assisted or hybrid); the observable counts must be exact. Use Claude Code, Codex, ChatGPT or similar tools as on the job. Inspect the fixtures, implement incrementally, verify outputs and explain your design within 60 minutes.

## Supplied data

`fixtures/catalog.json` contains `shops` (declared shop IDs), `facets` (declared attribute names), `products` (objects with `shop`, `id`, `listed` boolean), and `variants` (objects with `shop`, `id`, `product`, `available` boolean, `attrs` object). Product and variant IDs are local to a shop. A variant references a product in that shop. Each attribute has exactly one string value when present; absent attributes are unknown, not wildcard matches. Only listed products with available variants participate. An identical normalized duplicate product or variant declaration is a retry; conflicting declarations reject the whole catalog. All references must exist, including for unavailable variants. Shop/facet declarations are unique. IDs, facet names and attribute values are case-sensitive ASCII letters, digits, `_` or `-`, 1–48 characters. There are 1–8 facets. All documented fields are required; extra fields outside `attrs` are ignored. Undeclared attributes inside `attrs` invalidate the catalog. JSON booleans must be actual booleans.

`fixtures/queries.json` contains independent requests in an array, including invalid entries. Each valid query has `shop`, `filters` (object mapping declared facet names to nonempty arrays of values), `facets` (array of distinct declared facet names to report, possibly empty), and `limit` (integer 1–20, not boolean). Repeated filter values are harmless; unknown but syntactically valid values are legal. Empty filters are legal. All fields are required; extra fields are ignored. Requests are available together, with no catalog mutations.

## Observable contract

Implement `assess(catalog, queries)` in `shelfview.py`, returning a list of results in query order. The starter supplies normalized catalog and queries; see the dataclasses and loaders. You may add helpers or dependencies with documented setup. Do not change the CLI contract.

For a query, a variant qualifies if its shop matches, its product is listed, it is available, and for **every** selected facet it has one of that facet's selected values. All conditions must hold on the same variant. `total` is the number of distinct product IDs with at least one qualifying variant.

For each requested facet F, calculate a separate set of eligible variants using all the same rules but **ignore the entire selection on F**, if present. For each value v of F present on those variants, report the number of distinct products having at least one such variant with F=v. Missing F contributes to no bucket. A product can count once in multiple different buckets, but never twice in one bucket. Return only positive-count buckets, ordered by descending count and then ascending case-sensitive ASCII value; truncate to `limit` independently per facet. Do not force selected values into the output. Return every requested facet (even when its list is empty); omit unrequested facets. A valid empty shop returns zero and empty lists.

Each result is `{"total": 2, "facets": {"color": [{"value":"red","count":2}]}}` (illustrative shape). The CLI prints a JSON array in original request order; invalid request entries are `{"error":"invalid_query"}` and do not affect other requests. Invalid catalog or malformed top-level JSON fails with nonzero exit and stderr before any output. No floating point estimates or approximate counts. No state changes across requests.

## Production envelope

- 600,000 variants, 150,000 products, 2,000 shops, up to 8 facets; one shop can hold 200,000 variants. A facet can have 10,000 distinct values in a shop.
- 3,000 requests per batch, up to 12 values per selected facet (production workload bound, not an input validation restriction). Hot shops and repeated filter selections are common; 85% of requested facet calculations in the typical batch have at most 2,000 eligible variants after the other filters, but broad and zero-result requests also occur.
- Target: 40 seconds for a typical batch after parsing, 1 GiB peak working memory. No guarantee that every adversarial broad batch fits that latency; explain worst-case cost and how to handle it. Do not allocate based on the full Cartesian product of attribute values.

## Run and deliver

From the repository root, no external services or credentials are needed:

```sh
python3 -m py_compile shelfview.py
python3 -m unittest discover -s tests
python3 shelfview.py --validate
python3 shelfview.py
```

The baseline tests verify input handling, not complete business behavior. Valid queries initially return `not_implemented`. Implement the core capability, add focused tests, and briefly document complexity, tradeoffs and remaining gaps. In scope: exact reporting on the supplied snapshot and representative production workload. Out of scope: text search, ranking products, UI, live stock updates, service deployment and external APIs.
