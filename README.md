# GrantBridge — Restricted grant allocation

**HARD | 60-minute AI-assisted customer interview | Ruby 3.2+**

> Our foundation distributes restricted donor balances to approved community grant requests. Every donor has a different list of eligible requests and a limit on each permitted transfer. Some requests are urgent. Our staff allocate balances in spreadsheet order, leaving money unused even when a different allocation could fund more projects. We need a defensible disbursement plan that uses as much money as possible, favors urgent requests when equally much can be paid, and minimizes processing fees without violating restrictions.

Build ONE allocation capability. Choose and defend your own approach (deterministic, heuristic, LLM-assisted or hybrid); the output must meet the exact contract. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the data, implement incrementally, verify outputs and explain tradeoffs within **60 minutes**.

## Supplied data

`fixtures/programs.json` is an array of independent funding programs. Each has `id`, `funds`, `requests`, and `offers`:

- Fund: `{id, balance}`. Available balance in integer cents.
- Request: `{id, demand, urgent}`. Maximum requested cents; `urgent` is boolean.
- Offer: `{fund, request, cap, fee}`. This fund is permitted to pay up to `cap` cents to this request; each transferred cent incurs `fee` integer fee units (an internal accounting unit, not deducted from balances).

IDs are case-sensitive ASCII letters, digits, underscores or hyphens, length 1–40. Fund and request IDs have separate namespaces within each program. Program IDs are globally unique. Numeric fields are integers in 0..1,000,000,000. Identical duplicate offers are repeated deliveries, not additional capacity. Conflicting offers for the same pair, duplicate fund/request declarations, unknown references and invalid fields are invalid input. The supplied loader rejects these. Zero amounts and zero fees are valid. Arrays may be empty or unordered.

## Goal and acceptance criteria

Produce a JSON array, one result per program in input order, containing `{id, funded, urgent_funded, fee_total, allocations}`. Each allocation is `{fund, request, cents}`. Only positive integer transfers appear, at most one per eligible pair, sorted by `(fund, request)` ascending ASCII order. Never exceed a fund balance, request demand, or offer cap. Funds may be split across requests, and requests may receive multiple funds. No transfers between programs.

The customer's priorities are strict, in this order:

1. Maximize total cents funded, regardless of urgency or fees.
2. Among plans with that total, maximize cents funded to urgent requests (not the number of urgent requests).
3. Among plans satisfying both, minimize total fee units, the sum of `cents * fee` across allocations.

Report the three totals exactly, including zero for empty or infeasible programs. Any plan achieving all three optimal totals is acceptable; no additional fairness or tie-breaking objective applies. Repeated runs on identical input must return identical output. Different input orderings may produce different equally optimal allocations. Do not use floating-point rounding, silently drop funds/requests or assume an approved request must be paid in full. An offer with zero cap cannot transfer money. Partial funding is allowed for all requests.

## Scale and scope

Up to 20 independent programs, each with up to 120 funds, 150 requests and 2,000 offer deliveries. Balances and costs may be large; do not perform work proportional to individual cents. Target under 15 seconds and 256 MiB peak memory on the supplied production-shaped generator (ordinary laptop; exact timings vary). Other valid inputs of the same size should remain practical. All arithmetic must be exact even above 2^53 and signed 64-bit limits. No UI, external API, persistence, or actual payment execution is required.

## Run and verify

Ruby 3.2+; standard library only. `ruby -c grantbridge.rb` and `ruby tests/starter_test.rb` verify the existing starter. `ruby grantbridge.rb --validate fixtures/programs.json` validates the fixture. `ruby grantbridge.rb fixtures/programs.json` invokes the report interface (intentionally not implemented; exits 2). Implement `allocate(program)` and any supporting code, then add meaningful tests and demonstrate the CLI on the fixture.

For scale: `ruby generate.rb > /tmp/grantbridge-large.json`, `ruby grantbridge.rb --validate /tmp/grantbridge-large.json`, then `time ruby grantbridge.rb /tmp/grantbridge-large.json > /tmp/grantbridge-report.json` after implementation.

Deliver runnable code and a short explanation of correctness, runtime/memory, failure modes and any unfinished work. You may change starter internals or use another language if you preserve the CLI/data contract and document the run commands. Prioritize a credible, verified solution over polish.
