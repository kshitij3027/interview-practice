# PulsePack — Telemetry export planning

**HARD | 60-minute AI-assisted customer interview | Python 3.11+**

> Our industrial monitoring gateways upload ordered readings in compressed packets. A packet must be decodable using a single calibration epoch and must satisfy the compressor's size and signal-spread limits. The carrier charges a different setup fee depending on the first reading of each packet. Our current planner fills packets until they are full, but sometimes strands a short final packet or pays much more than necessary. We need the cheapest valid export plan, plus a measure of how many equally cheap alternatives exist, so operators can assess flexibility.

Build ONE packet-planning capability. Choose and defend your own approach (deterministic, heuristic, LLM-assisted or hybrid); the outputs must meet the exact contract. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the data, implement incrementally, verify outputs and explain tradeoffs within **60 minutes**.

## Supplied data

`fixtures/exports.json` is an array of independent exports, each with `id`, `min_samples`, `max_samples`, `max_bytes`, `max_spread`, and `readings` (an array of `{seq,epoch,value,bytes,fee}`). `seq` is a device sequence number, not a timestamp. Sequence numbers may be sparse; sort by ascending seq to determine reading order. A retry has the same seq and identical documented fields; count it once. Conflicting records with the same seq reject the entire input, even if the conflicting reading would be unusable. Sequence numbers and IDs are local to the export; repeated export IDs are independent. Epoch is an opaque calibration identifier; an epoch may recur after a different one. All documented fields are required; extra fields are ignored.

IDs and epochs are case-sensitive ASCII letters, digits, underscores or hyphens, 1–48 characters. All numeric fields are JSON integers (not booleans/floats). Sequence numbers are 0..10^12, value -10^9..10^9, bytes 1..10^9, fee 0..10^9, max_bytes 1..10^12, max_spread 0..2*10^9, and 1 <= min_samples <= max_samples <= 300000. Empty readings are legal. The loader validates, deduplicates and orders readings, but makes no planning decisions. Invalid input fails with a diagnostic on stderr, nonzero exit and no stdout.

## Primary request

Implement `plan(export)` in `pulsepack.py` (add helpers as needed). Split the complete ordered reading list into nonempty contiguous packets. Every reading must belong to exactly one packet, in order, with no skips, duplication or reordering. A packet is legal only when all of these hold:

- Its number of readings is between min_samples and max_samples, inclusive.
- Its total bytes is at most max_bytes.
- Its largest value minus smallest value is at most max_spread.
- All of its readings have exactly the same epoch.

A packet costs the fee of its first reading, irrespective of length. Minimize the sum of these fees over the whole export. No other costs or preferences apply. In particular, do not prefer fewer packets if costs tie.

If no complete legal plan exists, return `{"id":"x","status":"impossible"}`. Otherwise return `{"id":"x","status":"ok","cost":12,"ways":2,"ends":[30,80]}` with:

- `cost`: minimum total fee, an exact integer.
- `ways`: number of distinct minimum-cost plans modulo 1000000007. Plans differ if their packet boundaries differ. A zero residue is not evidence of impossibility.
- `ends`: the lexicographically smallest list of packet-ending sequence numbers among all minimum-cost plans (compare at first differing number; a proper prefix sorts first). Include the final reading's seq. Do not return array indices.

Example: sequence numbers 10, 20, 30 with fees 5, 0, 0, all in the same epoch, all sizes/spreads feasible, min_samples=1, max_samples=2. Minimum cost is 5, with three optimal plans; `ends` is [10,20,30]. An empty export has cost 0, ways 1, ends []. A single oversized reading can make the entire export impossible. A recurring epoch does not permit packets to skip across intervening readings. Do not mutate input. Return one result per export in original order as a JSON array. The starter returns `not_implemented` for valid exports; preserve CLI behavior and `--validate` counts.

## Production envelope

Up to 300,000 unique readings and 600,000 raw deliveries across a batch of up to 500 exports; one export can contain nearly all readings. Maximum packet size can be as large as the export. Fees can be zero, equal, highly variable or adversarially arranged. Long uniform epochs and long runs of identical values are common; tight limits can also make only short packets legal. The number of legal or optimal plans can be enormous. Target 15 seconds after parsing and 512 MiB peak process memory on a modern laptop for a representative full batch. Explain worst-case runtime and memory and distinguish estimates from measurements. No approximate counts or fixture-specific outputs.

## Run and deliver

From repository root, with Python 3.11+ and no dependencies:

```sh
python3 -m py_compile pulsepack.py
python3 -m unittest discover -s tests -v
python3 pulsepack.py --validate
python3 pulsepack.py
```

Deliver working code, targeted correctness tests, and a concise explanation of approach, complexity and gaps. In scope: offline export planning. Out of scope: actual compression, network calls, carrier integration, streaming ingestion, UI and persistence. The starter tests check ingestion and basic CLI behavior, not the full capability. Partial verified progress is preferable to unverified claims.
