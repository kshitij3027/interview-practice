# PerfAtlas — Deployment profile review

**HARD | 60-minute AI-assisted customer interview | Python 3.11+**

> Our platform team benchmarks alternative deployment configurations for the same customer workload. Engineers want to flag configurations that can be replaced by another configuration that is no worse in latency, memory and compute cost, and better in at least one. They also want to know how many alternatives exist and how much measured traffic those alternatives already serve. Today our dashboard compares every pair, times out on large workloads and sometimes recommends a configuration with identical metrics as an improvement.

Build ONE review capability. Choose and defend your own technical approach (deterministic, heuristic, LLM-assisted or hybrid); outputs must satisfy the exact contract. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the data, implement incrementally, verify outputs and explain tradeoffs within **60 minutes**.

## Supplied data

`fixtures/profiles.json` contains an array of full profile revisions:
- `id`: global configuration ID; `workload`: comparable benchmark workload ID.
- `revision`: increasing revision number per ID, not arrival order.
- `latency`: p95 latency in microseconds; `memory`: peak MiB; `cost`: compute microdollars per standardized request.
- `traffic`: measured daily requests served by this configuration. It is a reporting weight, NOT an optimization metric.
- `status`: active or retired.

All documented fields are required; extra fields are ignored. IDs/workload names are case-sensitive ASCII letters, digits, underscore or hyphen (1–40 characters). Numeric fields are integers 0..10^12 inclusive (not booleans). Records arrive unordered. An identical documented revision is a delivery retry. Two conflicting records for the same (id, revision) reject the whole input, even when stale. Only the highest revision per ID contributes; a revision can change workloads or reactivate a retired profile. A retired winner contributes nothing. The supplied loader handles this contract; inspect it before relying on it.

## Goal and deliverable

Implement `review(profiles)` in `perfatlas.py`, or replace its internals with a design of your choice while retaining the CLI. The function receives the active final profiles. Return a JSON array, one object per active profile, ordered by ascending ID (ASCII lexical order). Each object has exactly:
- `id`: the reviewed profile ID.
- `count`: number of distinct active alternatives in its same workload whose latency, memory AND cost are each <= the reviewed profile's corresponding metric and at least one is strictly smaller.
- `traffic`: sum of the daily traffic of those alternatives, each counted once.
- `witness`: lexicographically smallest qualifying alternative ID, or null if none.

For example, in a workload with P=(10,20,30), Q=(10,20,29), R=(10,20,30), with Q serving 17 requests, P and R each have count 1, traffic 17 and witness Q; Q has count 0, traffic 0 and witness null. Equal measurements do not make two profiles interchangeable improvements. An empty export produces [].

Acceptance criteria: all three metric comparisons must hold simultaneously. Ties in some dimensions are allowed, but ties in all three exclude the alternative, including self. Distinct qualifying profiles with identical metrics each contribute separately. Zero-traffic alternatives still count and can be witnesses. No cross-workload comparison, no stale revisions, no double-counting retries. All sums exact integers, no floating point approximation. Results must not depend on delivery order. The CLI must print only the result JSON to stdout; invalid input exits 2 with diagnostic on stderr.

## Production design constraints

Up to 200,000 raw revisions, 100,000 active profiles, 2,000 workloads; one workload may contain all active profiles. Metric values can be sparse across 0..10^12 and may be heavily tied. Total traffic may exceed 32-bit range. Target: 35 seconds for a representative maximum-size batch and 1 GiB peak process memory on a typical laptop, including input and output. No requirement to enumerate individual alternatives in the output. A small fixture is not evidence of production feasibility. Explain complexity and any unmeasured assumptions; exact output is required regardless of strategy.

## Setup and verification

From repository root, Python 3.11+; no dependencies required:
```sh
python3 -m py_compile perfatlas.py
python3 -m unittest discover -s tests -v
python3 perfatlas.py --validate
python3 perfatlas.py
```

The first three commands check a runnable baseline. The final command deliberately emits a not_implemented status until you implement review. Pass a custom input path as the positional argument. Add focused tests of the review behavior; the starter tests cover input loading only.

In scope: exact batch reporting, suitable data handling, verification, and explaining design tradeoffs. Out of scope: collecting benchmark measurements, web UI, distributed infrastructure, live deployment and external credentials. External libraries/services are optional; document setup if used. During the walkthrough explain why your approach scales, what you verified and where it may fail.
