# CureLine — Oven batch scheduling

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

## Customer message

> Our coating plant receives an ordered list of jobs for each oven shift. Several parts can cure together, but the oven has a weight limit and incompatible coating recipes cannot share a run. A run lasts as long as its slowest part, plus preparation time. Our operators currently fill the oven until the next job no longer fits. That policy can increase total oven occupancy and delay the next shift. Can you produce an optimal, explainable run schedule without changing the promised job order?

Build one scheduling capability. You own the technical strategy: deterministic, heuristic, LLM-assisted or hybrid approaches are welcome if they satisfy the exact contract. Use AI as on the job; inspect the supplied data, implement incrementally, verify and explain your choices within 60 minutes. No network, credentials or dependencies are needed.

## Data and starter

`fixtures/shifts.json` is a JSON array of independent shift snapshots. Each shift has `shift_id`, `capacity` (kg), `recipes` (mapping from recipe ID to preparation minutes), and an ordered `jobs` array. Jobs have `job_id`, `recipe`, `weight` (kg), `minutes` (minimum cure duration), and `new_run` (boolean). A true `new_run` means this job must be the first job in a run, due to a required cleaning boundary. It does not add extra time beyond preparation. Recipe identifiers and job identifiers are local to the shift; job IDs must be unique within a shift. Repeated shift IDs are allowed and each snapshot is independent. IDs are ASCII letters, digits, underscore or hyphen, 1–48 characters, case-sensitive. Capacity and weight are integers 1..10^9; minutes 1..10^9; preparation 0..10^9. Booleans, floats and strings are not integers. Unknown recipe, missing field, invalid range or repeated job ID invalidates that shift. Extra fields are ignored. An overweight job is well-formed but cannot be scheduled. Empty shifts and unused recipes are valid.

`cli.py` validates snapshots and handles JSON I/O; `planner.py` contains `plan(shift)`, the unfinished scheduling capability. `tests/` verifies the starter boundary behavior; it is not the acceptance suite. `generate.py` generates a reproducible large snapshot.

## Primary request

Implement `plan(shift)` in `planner.py` (add helpers/files as needed). The input has already passed validation. Every job must appear exactly once, in original order, in a nonempty run. A run is a contiguous slice of jobs, has exactly one recipe, has total weight at most capacity, and cannot include a job with `new_run=true` except at its first position. Its duration in minutes is the recipe's preparation time plus the maximum cure duration of its jobs. Runs occur sequentially on one oven. The total shift duration is the sum of run durations; choose the smallest possible total duration, not simply the fewest runs.

Tie-breaking: among minimum-duration schedules choose the fewest runs. If still tied, compare their lists of run start indices from last run to first, preferring the smaller index at the first difference. Indices are zero-based. This produces a unique schedule. Do not reorder jobs by weight, recipe or duration.

Return exactly `{"shift_id":"S1","status":"ok","total_minutes":19,"runs":[{"start":0,"end":2,"minutes":9},{"start":2,"end":4,"minutes":10}]}` (illustrative only). Run ends are exclusive; runs are in chronological order, with no gaps. An empty shift returns zero and an empty runs array. If any job exceeds capacity, return `{"shift_id":"S1","status":"impossible","reason":"overweight","job_id":"J1"}` for the first such job in input order. No partial schedule.

The CLI emits one JSON result per array element in input order. Invalid shifts emit `{"shift_id":null,"status":"invalid_shift"}` (a syntactically valid shift ID is retained if present); a malformed top-level document or non-array fails with nonzero exit and stderr before stdout. Preserve this behavior. The starter returns `not_implemented` for valid shifts until you implement the capability.

## Scale and acceptance

Up to 120,000 jobs in a single shift, 200,000 total jobs across a file, up to 1,000 recipes per shift. Capacity can allow almost every job to fit; long stretches of the same recipe and equal durations are common. Weight and duration totals may exceed 32-bit integers. Target under 12 seconds for one 120,000-job shift on a typical laptop and under 512 MiB peak memory including I/O. The generator is representative, not a complete performance test. Exact results are required for every valid input, including near-capacity boundaries, cleaning boundaries, equal optima, monotone and alternating cure durations, zero preparation, and independent shifts. Explain the complexity and verify against small cases with independently checked answers.

## Run and verify

From repository root:

```bash
python3 -m compileall -q cli.py planner.py generate.py tests
python3 -m unittest discover -s tests -v
python3 cli.py fixtures/shifts.json
python3 generate.py 120000 > /tmp/cureline-large.json
python3 cli.py /tmp/cureline-large.json > /tmp/cureline-results.jsonl
```

The last two commands are optional scale verification after implementation. Deliver working code, tests for your approach, and a short walkthrough of correctness, performance and tradeoffs. No UI, physical oven modeling, job reordering, parallel ovens, external APIs or deployment needed. Prioritize correct scheduling, then scale and tie-breaking; communicate limitations explicitly.
