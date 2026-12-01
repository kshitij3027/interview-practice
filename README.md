# LensCart — HARD 60-minute AI-assisted full-stack interview

## Context
A retailer's sales desk prepares baskets from a live catalog. Marketing publishes overlapping promotions and customers ask which offers actually apply before ordering.

## Existing behavior
The working TypeScript HTTP server and browser console list products, filter by name or SKU, let operators change a product's price with catalog-revision protection, and maintain a local basket with a list-price subtotal. Price edits use integer cents, reject inactive or unknown products, and preserve the revision on no-op. State resets at restart. Keep these behaviors, including basket quantities across catalog reloads.

## Customer problem
Staff currently calculate discounts manually. They need an authoritative, reproducible quote that explains why the basket got its price, without combining incompatible offers. A price edit in another tab must not produce a misleading quote; late network responses must not overwrite a newer basket.

## Primary feature request
Build one end-to-end promotion quote workflow. From the existing basket, enter an evaluation date and optional coupon, request a server-calculated quote, and show its line breakdown, applied promotions, order discount and payable total. No quote feature exists yet.

## Supplied data
`fixtures/shop.json` includes product SKU, name, category, active flag and integer `priceCents`; the workspace has a catalog revision and promotion records. Each promotion has a unique ID, `start` and `end` calendar dates, optional `coupon` (uppercase ASCII), and a `kind`:
- `percent`: line offer, category match, integer `bps` (basis points, 10000 = 100%).
- `bundle`: line offer, category match, `buy` and `free` positive integers. Buy 2 get 1 free means one free unit per complete group of 3 units on the same SKU.
- `order`: basket offer, `minCents`, `offCents`, `exclusive` boolean. A non-exclusive order offer can coexist with line offers; an exclusive offer cannot.
Promotion records are trusted, valid configuration; their array order conveys no precedence.

## Acceptance criteria
1. Add `POST /api/quote` with JSON `{revision,date,coupon,items:[{sku,qty}]}`. Revision is a positive integer, date a real `YYYY-MM-DD` date, coupon a string (trim and uppercase; blank allowed), qty an integer 1–99. Combine repeated SKU quantities before calculation, rejecting combined quantity >99. Require at most 100 distinct SKUs and at most 500 input rows. Reject unknown/inactive SKUs, invalid quantities, malformed dates and empty baskets with 400 JSON; validate the entire basket, never silently skip a line. A stale revision returns 409 with current revision and no quote. A quote never mutates catalog or basket state.
2. An offer is eligible on `start <= date < end` and only if it has no coupon or its coupon exactly matches the normalized nonblank input. Category matches are exact. A coupon that unlocks no applied offer is not an error. For each SKU, compute gross = unit price × quantity. Percentage discounts use floor(gross × bps / 10000); bundle discounts use floor(qty / (buy + free)) × free × unit price. Apply at most one line offer per SKU: largest positive discount, ties by lexicographically smallest ID (ASCII). Zero discounts are not applied. Different SKUs cannot pool bundle units.
3. Compare these permitted basket outcomes: (a) line offers alone; (b) those same line offers plus one eligible non-exclusive order offer; (c) one eligible exclusive order offer with no line offers. For (b), the order minimum is tested on the subtotal after line discounts; for (c), on gross. Minimum is inclusive. Order discounts are capped at the subtotal to which they apply. Choose the lowest payable total; ties prefer (a), then (b), then (c), then lexicographically smallest order offer ID within that type. Never combine order offers or discard a line offer just to qualify for a non-exclusive order offer. A zero order discount is not applied. All arithmetic is integer cents.
4. Return `{revision,date,coupon,lines,grossCents,lineDiscountCents,orderOfferId,orderDiscountCents,totalCents}`. Lines are sorted by SKU (ASCII), each `{sku,qty,unitPriceCents,grossCents,lineOfferId,lineDiscountCents,netCents}`. Missing offer IDs are null. Line net excludes order discount; totals must reconcile. Exclusive outcomes must show zero line discounts and null line offer IDs. No promotion data or amounts supplied by the client are authoritative.
5. The browser displays the current quote with per-line amounts and offer IDs, order offer/discount, total, and coupon outcome (applied if any chosen offer requires that code; otherwise not applied for nonblank input). For coupon outcome the API may add `couponApplied` or equivalent. Basket/date/coupon edits invalidate old quotes immediately. While requesting, show progress; failures show a useful message and allow retry. On 409 reload the catalog and preserve quantities, flag unavailable items, invalidate the old quote and require an explicit retry. Never silently present a stale quote as current. Ignore late success/error responses from a previous basket/date/coupon/catalog revision, including overlapping requests for the same inputs.
6. Preserve existing product search, price-edit behavior and list-price basket subtotal. Add focused tests covering meaningful promotion and HTTP cases; explain tradeoffs and any unfinished behavior.

## Constraints
Node.js 22.16+ (native type stripping, no npm install), standard library only for the starter; target 100 distinct SKUs and 5,000 promotions, with quote responses under 300 ms locally. Prices are 0–1,000,000 cents, all IDs ASCII, dates UTC calendar labels, a single currency USD. No external services required. Do not hard-code fixture IDs or dates. You may reorganize the code.

## Out of scope
Payments, taxes, shipping, inventory reservation, creating promotions, customer authentication, historical catalog snapshots, UI polish, persistence across restarts, and distributed locking.

## Setup / run / test
```sh
node --version
node --experimental-strip-types --test tests/*.test.ts
node --experimental-strip-types --check src/catalog.ts
node --experimental-strip-types --check src/http.ts
node --experimental-strip-types --check src/server.ts
node --check public/app.js
node --check public/api.js
node --check public/basket.js
node --experimental-strip-types src/server.ts
```
Open http://127.0.0.1:18763. Run `node tests/smoke.mjs` in another terminal while the server is running. Starter tests cover existing behavior, not the requested feature.

## Interview instruction
You have exactly 60 minutes, AI coding assistants allowed. Inspect the running app and fixture before editing. Implement incrementally, demonstrate the workflow and tests, and reserve the final minutes for a walkthrough of correctness, tradeoffs, and remaining gaps.
