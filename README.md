# FlowTrace — Workflow recurrence investigation

**HARD | 60-minute AI-assisted customer interview | Python 3.11+**

> Our enterprise workflow platform records normalized action codes from independent customer executions. After a regression, analysts want to identify the longest recurring uninterrupted behavior shared by enough executions to justify investigating it. The behavior is not known in advance. Our current tool guesses short patterns and counts repeated occurrences in the same execution as independent evidence. It misses long patterns and raises false alarms. We need a reliable report with evidence links back to the original event positions.

Build one recurrence reporting capability. You own the technical approach (deterministic, heuristic, LLM-assisted or hybrid); the observable results must be exact. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the data, implement incrementally, verify outputs and defend tradeoffs within **60 minutes**.

## Supplied data

`fixtures/investigations.json` is an array of independent investigations, each with `id`, `minimum_runs` and `runs`. A run has `id` and `events`, each event containing `seq` and `action`. `seq` is the original execution position (0..10^12), not a timestamp. Events arrive out of order. Sort by increasing seq; gaps in seq are normal and do not themselves interrupt a behavior. An action is a normalized code or JSON null. Null means the action was redacted; no reported occurrence may contain or cross it. Do not infer the missing action. Codes and IDs are case-sensitive ASCII letters, digits, underscore or hyphen, 1–48 characters. Minimum_runs is an integer 2..25000; all numeric fields are JSON integers, not booleans. Run IDs must be unique within an investigation; investigation IDs may repeat and are independent. Empty runs and investigations are legal. All documented fields are required, extra fields ignored. Identical action at the same seq in one run is a delivery retry; conflicting actions at that seq invalidate the entire file, even for a redacted event. The supplied loader validates, deduplicates and orders events, but makes no reporting decisions. Preserve all-or-nothing validation with nonzero exit, stderr and no stdout on invalid input.

## Primary request

Implement `report(investigation)` in `flowtrace.py`; add helpers as needed. A behavior is a nonempty ordered list of action codes that occurs consecutively in a run's ordered events without crossing a redaction. Repetitions and overlaps are allowed; each distinct run contributes at most one unit of support for a particular behavior, irrespective of the number of occurrences. Support is the number of distinct runs containing the behavior anywhere. Find a behavior with support at least `minimum_runs` that has the greatest number of actions. Among equally long qualifying behaviors, choose the lexicographically smallest list of action codes (compare individual codes using ASCII string order, not concatenated strings). Support above the threshold is NOT an additional tie-break. Report every supporting run, not just enough to meet the threshold, and the earliest occurrence in each, using the original seq of its first event. Evidence rows are sorted by run ID using ASCII order.

Return `{"id":"x","status":"none"}` if no nonempty behavior qualifies (including when minimum_runs exceeds the run count). Otherwise return `{"id":"x","status":"ok","actions":["OPEN","SAVE"],"support":2,"evidence":[{"run":"a","start_seq":10},{"run":"b","start_seq":4}]}` with precisely those fields. `support` equals the evidence length. Do not mutate the supplied investigation. Return one result per investigation, in input order. No approximate, truncated or invented evidence. A behavior may start or end inside a longer uninterrupted run. Do not join codes across runs or redactions.

## Production envelope

Across a batch: up to 25,000 runs, 240,000 distinct events (including redactions), 480,000 raw event deliveries, 30,000 distinct action codes, 500 investigations; any single investigation can contain the entire event budget. One run can contain all but a few events. Codes can be highly repetitive, and thousands of runs can share the same long behavior. Positions are sparse. Target peak working memory 768 MiB and representative batch time 30 seconds on a modern single CPU core, excluding process startup. These are engineering targets, not a promise about the supplied tiny fixture; discuss and test scalability. Output size is bounded by the input event budget. No network calls or external credentials are needed.

## Deliverable and verification

Python 3.11+, standard library starter. From the repository root:

```sh
python3 -m py_compile flowtrace.py
python3 -m unittest discover -s tests -v
python3 flowtrace.py --validate
python3 flowtrace.py
```

Optionally pass a JSON path as the first positional argument. The CLI writes a JSON array to stdout. Initially the report returns a `not_implemented` marker per investigation; baseline tests validate the scaffold, not correctness of that marker. Replace the marker, add your own behavioral and scale tests, and demonstrate the fixture results. In scope: the report and local verification, including exact tie-breaking and evidence. Out of scope: UI, live collection, event normalization, external service deployment, or guessing redacted events. Explain your assumptions, complexity, and what you would improve with more time.
