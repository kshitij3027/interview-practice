# DispatchWindow — Deadline dispatch advisory

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

> Our freight network publishes fixed departures between consolidation hubs. A shipper asks how late they can release a parcel at its origin and still meet a delivery deadline. Connections need handling time; certain hubs offer a limited express-handling exception. Our agents currently work backward through spreadsheets and sometimes recommend a connection that cannot be made, or a route with too many services. We need a reliable batch advisory for many origins sharing a delivery deadline.

Build one advisory capability. Choose your own technical approach (deterministic, heuristic, LLM-assisted or hybrid); results must satisfy the exact contract. Use AI tools as on the job. Inspect the data, implement incrementally, verify and defend your design within **60 minutes**.

## Supplied data

`fixtures/network.json` contains `hubs`, `services`, `requests`. All times are integer minutes on a shared absolute timeline (no time zones). A hub has `id`, `normal` (minimum transfer minutes) and `express` (a smaller minimum, or null if unavailable). A service has `id`, `from`, `to`, `depart`, `arrive`; it runs once, not periodically. Arrival is strictly later than departure. Service IDs are globally unique; identical documented records with the same ID are retries and count once, conflicting duplicates invalidate the batch. Different IDs may represent identical schedules. Services are in arbitrary order. Hubs may be disconnected. Self-services are invalid.

A request has `id`, `origin`, `destination`, `ready`, `deadline`, `max_legs` (1–6), `express_budget` (0 or 1). All requests are independent, even repeated IDs. `ready <= deadline`. All IDs are case-sensitive ASCII letters, digits, underscore or hyphen, 1–48 characters; all times are integers 0..10^12; handling times 0..10^6. Boolean and floating-point numbers are not integers. All fields are required, extra fields ignored. All hub references must exist; repeated hub declarations are invalid. Invalid data rejects the entire batch before any output. The supplied loader handles validation and deduplication.

## Primary request

Implement `advise(batch)` in `dispatch.py`. It receives validated data and returns one result per request in original order. A feasible itinerary starts at the origin, uses at most `max_legs` scheduled services, and first reaches the destination no later than `deadline` (inclusive). Waiting is allowed. Its first departure must be at or after `ready`; there is no handling time at the origin before the first service or at the destination after the final service. Between consecutive services at a hub, the next departure minus previous arrival must be at least the hub's `normal` time. Alternatively, if express is available there, spend one unit of the request's express budget to use its `express` time instead. Express can be used even when normal would suffice, but is counted as used. No more than the allowed budget may be spent. Revisiting intermediate hubs is allowed. Services cannot be partially used or rescheduled. Every request sees the same timetable; no capacity is consumed.

Choose the feasible itinerary by these objectives in order: latest first departure; then fewest legs; then fewest express uses; then smallest first service ID in ASCII order. Return only the summary, not the full itinerary; different downstream routes may yield the same summary. If origin equals destination, return deadline as latest_departure, zero legs, zero express uses, and null first_service (no movement). If no itinerary is feasible, return `{"id":"q1","status":"unreachable"}`. Otherwise return `{"id":"q1","status":"ok","latest_departure":100,"legs":2,"express_used":1,"first_service":"S4"}` (illustrative). Do not mutate input. CLI prints a JSON array; preserve that interface. The starter returns `not_implemented` for valid requests until the capability is built.

## Production envelope

Up to 100,000 hubs, 400,000 distinct services, 150,000 requests per batch. There are at most 8 distinct (destination, deadline) combinations in a batch, but origins, ready times, leg limits and express budgets vary; all requests are available together. A busy hub can have 100,000 arrivals/departures, many at identical minutes. Timetables can have cycles, long gaps, parallel services and disconnected hubs. No assumption of chronological input or unique time values. Target 45 seconds for a representative maximum-size batch after parsing and 1 GiB peak memory on a modern desktop. Discuss worst-case cost and distinguish measurements from estimates. Exact results required; no approximate recommendations or hardcoded fixture answers.

## Run and deliver

```sh
python3 -m py_compile dispatch.py
python3 -m unittest discover -s tests -v
python3 dispatch.py --validate
python3 dispatch.py
```

No external dependencies or credentials. Deliver working code, your own correctness tests, and a concise explanation of design, complexity, tradeoffs and remaining gaps. In scope: offline advisory only. Out of scope: actual bookings, capacity optimization, live traffic, UI, external APIs. Partial verified progress is preferable to unverified claims. Starter tests verify ingestion and basic I/O, not the business capability.
