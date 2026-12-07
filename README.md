# CueBridge — Caption review reconciliation

**HARD · 60-minute AI-assisted customer interview · Node.js 20+**

> Our accessibility team reviews subtitle cues before publishing a video. A vendor sometimes re-exports the captions with new IDs, inserts or removes cues and shifts timings. We want to carry forward review links only when a defensible correspondence exists. Matching by ID loses work; matching each cue to its nearest identical text can assign two reviews to one cue or scramble their order. Can you reconcile the two exports without reordering dialogue?

Build one reconciliation capability. Choose your own technical strategy (deterministic, heuristic, LLM-assisted or hybrid); the output requirements are exact. Use AI tools as on the job. Inspect the fixture, implement incrementally, verify and explain your decisions within **60 minutes**.

## Data

`fixtures/exports.json` contains an array of independent asset records, each with `asset_id`, `tolerance_ms`, `previous` and `current`. Each cue has `id`, `start_ms`, `text`. Arrays are in playback order with nondecreasing start times; equal timestamps retain array order. IDs are unique within each export, but may recur in the other export or another asset. Repeated asset IDs are independent. Text is Unicode, up to 256 UTF-16 code units. Empty text and whitespace-only placeholder cues are legal. The starter supplies `label(text)`, which applies NFC, JavaScript lowercase, collapses ASCII space/tab/CR/LF runs to a single space and trims ASCII spaces; punctuation remains significant. IDs use ASCII letters, digits, underscore and hyphen, 1–48 characters. Times are integers 0..10^12 ms; tolerance is an integer 0..60000 ms. Extra fields are ignored. Invalid asset entries are reported separately by the CLI. Invalid top-level JSON or a non-array fails before any output.

## Primary request

Implement `reconcile(asset)` in `reconcile.mjs` (add helpers/files as needed). Input is validated. A review link is eligible only if both cue labels are nonempty and equal and the absolute start-time difference is **at most** `tolerance_ms`. Do not infer correspondence from IDs. A cue can participate in at most one link. Links must preserve playback order strictly in both arrays, even for cues with equal timestamps.

Select the links by these objectives, in strict order:

1. Maximize the number of links.
2. Among maximum-size results, minimize the sum of absolute start-time differences in milliseconds.
3. If still tied, compare the lists of pairs of zero-based array indices from last link to first. At the first differing pair prefer the smaller previous index, then smaller current index. This uniquely identifies a result.

Return `{"asset_id":"A","status":"ok","matched":1,"drift_ms":80,"links":[{"previous_id":"p1","current_id":"c7"}],"unmatched_previous":[],"unmatched_current":[]}` (illustrative shape). Links are in playback order; both unmatched ID arrays contain every unused cue in its original array order, including placeholders. Empty exports are valid and yield zero links and zero drift. Never mutate input. No review is actually transferred by this tool.

The CLI emits a JSON array with one result per asset in input order. Invalid entries emit `{"asset_id":null,"status":"invalid_asset"}` (retain a syntactically valid asset ID if available). Preserve the CLI behavior. The starter returns `not_implemented` for valid assets.

## Production envelope

Up to 150,000 cues per export, 300,000 cues total across one batch. The customer guarantees at most 400,000 eligible cue pairs per asset and 700,000 in the batch; this is a workload bound, not an input validation rule. Identical short phrases can repeat tens of thousands of times across a long recording, while time tolerance is generally small. Many cues share timestamps; long stretches can have no eligible match. The output can be large. Target 12 seconds for a representative batch after parsing and 512 MiB peak working memory on a modern laptop; discuss worst-case behavior. Exact results are required; do not rely on unique text or timestamps, and do not hardcode the fixture.

## Run and deliver

```sh
node --check catalog.mjs && node --check reconcile.mjs && node --check cli.mjs && node --check generate.mjs
node --test tests/*.test.mjs
node cli.mjs fixtures/exports.json
node generate.mjs 150000 > /tmp/cuebridge-large.json
node cli.mjs /tmp/cuebridge-large.json > /tmp/cuebridge-result.json
```

No npm install or credentials needed. The last two commands are optional scale verification after implementation. Baseline tests cover ingestion and normalization, not complete reconciliation. Deliver working code, targeted tests, and a walkthrough of correctness, complexity, tradeoffs and gaps. In scope: batch review-link reconciliation, exact ordering, tie-breaking and scale. Out of scope: audio processing, semantic paraphrase detection, UI, persistence, live editing and actually transferring reviews. External dependencies are allowed if setup remains reproducible.
