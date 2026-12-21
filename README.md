# ManifestTape — Conveyor journey reconstruction

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

> Our parcel-sortation equipment records every directed movement between scanner stations. A firmware incident preserved the movement totals for individual parcels but lost their chronological ordering. We know each parcel's first and final station from independent receipts. The operations team needs a valid reconstruction, if one exists, and must distinguish the parts of a journey that are guaranteed by the evidence from those that are merely plausible. Stations can be revisited, including repeated movements between the same stations. Our current greedy reconstruction sometimes gets stuck and incorrectly labels a recoverable journey as impossible.

Build ONE journey reconstruction capability. You own the technical approach: deterministic, heuristic, LLM-assisted or hybrid, provided the output contract is satisfied. Use Claude Code, Codex or similar as on the job. Inspect the data, implement incrementally, verify the results and defend your choices within **60 minutes**.

## Supplied data

`fixtures/journeys.json` is an array of independent parcel evidence snapshots. Each has `parcel`, `first`, `last` (station IDs), and `records`, an array of `{id, from, to, count}`. A record says exactly `count` directed movements from `from` to `to` occurred. Records are unordered. Identical documented records with the same ID are delivery retries and count once; conflicting declarations of the same ID invalidate the export. Different IDs are independent contributions even when their station pair is identical. Self-movements are legitimate rescans. Record IDs are local to each snapshot; repeated parcel IDs are independent. Stations need not be separately declared. All IDs are case-sensitive ASCII letters, digits, underscores or hyphens, 1–48 characters. Counts are JSON integers 1..500000, not booleans. All documented fields are required; extra fields are ignored. Empty records are valid. Invalid data rejects the entire export before reporting. The loader validates and deduplicates records.

## Primary request

Implement `reconstruct(journey)` in `manifest.py` (add helpers as needed). It receives a validated snapshot. A possible journey is a station sequence beginning at `first` and ending at `last` in which each adjacent directed station pair occurs exactly as many times as the sum of its evidence counts. Use every movement exactly once, with no invented movements. Two journeys are distinct only if their **station sequences** differ; swapping indistinguishable movements does not create another journey.

Return `{"parcel":"P1","status":"impossible"}` if no possible journey exists. Otherwise return:

- `parcel`: original parcel ID; `status`: `ok`.
- `stations`: lexicographically smallest possible station sequence, using ASCII string order at the first differing station.
- `unique`: true if there is exactly one distinct possible station sequence, false otherwise.
- `forced_prefix`: number of initial stations shared by **every** possible journey, including the first station. Stop at the first position where any valid journeys differ.
- `forced_suffix`: number of final stations shared by **every** possible journey, including the last station. Stop at the first difference when reading backward.

For a unique journey both forced lengths equal the full sequence length. For zero movements, a journey is possible only when first equals last; its sequence is `[first]`, unique is true and both lengths are 1. A forced prefix or suffix is about all possible complete journeys, not just those encountered during a search. Do not mutate the input. Output one result per snapshot, in input order. Example: for first A, last Z and movements A→B and B→Z (one each), return `{"parcel":"P1","status":"ok","stations":["A","B","Z"],"unique":true,"forced_prefix":3,"forced_suffix":3}`.

## Production envelope

Up to 100,000 distinct stations, 300,000 distinct records and 500,000 movements (after retry removal) across a batch. One parcel can contain nearly all movements. Long chains, dense repeated station pairs, loops, disconnected records and misleading local choices are common. Output itself may be large; target 25 seconds for a representative full batch and 1 GiB peak working memory on a commodity machine. Do not assume the number of plausible sequences is small. These are design targets, not input validation rules. Explain expected time and space costs and how you would measure them.

## Run and deliver

From the repository root, with Python 3.11+ and no dependencies:

```sh
python3 -m py_compile manifest.py
python3 -m unittest discover -s tests -v
python3 manifest.py --validate
python3 manifest.py
```

Use `--input PATH` for additional fixtures. The CLI prints one JSON array on success; malformed input exits nonzero with stderr and no stdout. The starter deliberately returns `not_implemented` for reconstruction; the starter tests establish the runnable input/output boundary, not full acceptance. Implement the capability, add meaningful tests, and briefly explain tradeoffs and limitations at the walkthrough. In scope: exact reconstruction and evidence certainty, robustness and scalability. Out of scope: UI, databases, scanner integration, repairing corrupt evidence, probabilistic guesses in place of the required exact results, and deploying a service.
