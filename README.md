# CoatLedger — Coating exposure audit

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

> Our protective-coating line logs rectangular spray footprints in panel-local coordinates. A panel may have bare metal, correctly coated metal, or excess coating where spray passes overlap. The rework team also needs the length of the internal boundary between bare and coated regions to estimate masking labor. Our existing pixel-based tool cannot handle large panels at the precision of the equipment. Can you produce a trustworthy audit from the machine exports?

Build one audit capability. You own the technical strategy: deterministic, heuristic, LLM-assisted or hybrid approaches are welcome if they meet the exact output contract. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the data, implement incrementally, verify and explain your decisions within **60 minutes**.

## Supplied data

`fixtures/panels.json` is an array of independent panel snapshots. Each panel has `id`, `width`, `height`, and `passes`. The panel occupies `[0,width) × [0,height)` in integer micrometer coordinates. Each pass has `id,x0,y0,x1,y1`; the sprayed footprint is `[x0,x1) × [y0,y1)`, clipped to the panel. A pass deposits exactly one layer at each point in its footprint. Rectangles can extend outside the panel, touch without overlapping, coincide, or be completely outside. IDs are case-sensitive ASCII letters, digits, underscore or hyphen, 1–48 characters. Pass IDs are local to a snapshot; repeated panel IDs are independent. Identical pass records with the same ID are delivery retries and count once. Conflicting records with the same ID invalidate that panel, even if both footprints lie outside it. Different IDs represent distinct physical passes even if their rectangles coincide. Pass order is irrelevant.

Width and height are JSON integers 1..10^9. All pass coordinates are integers in [-10^9,10^9], with x0 < x1 and y0 < y1 before clipping. Booleans, floats and strings are not integers. All documented fields are required; extra fields are ignored. The supplied loader validates and deduplicates passes but does not clip them. Empty pass arrays are valid.

## Primary request

Implement `audit(panel)` in `coatledger.py` (add helpers as needed). It receives one validated panel. Return an object with `id`, `status` equal to `ok`, and four nonnegative integers:

- `bare_area`: area inside the panel covered by no pass.
- `single_area`: area covered by exactly one distinct pass.
- `excess_area`: area covered by two or more distinct passes, counted once regardless of layer count.
- `mask_length`: total length of internal boundaries separating a positive-area bare region from a positive-area coated region (one or more layers). Count a shared boundary once, including boundaries of holes. Do not count the physical outer edge of the panel, boundaries between differently coated regions, or isolated point contacts. All areas are in square micrometers, length in micrometers. No rounding or approximation.

For example, a 10 × 8 panel with a single pass from (0,2) to (4,6) has bare_area=64, single_area=16, excess_area=0, mask_length=12 (the left edge lies on the panel boundary). With a second pass at exactly those coordinates under a different ID, single_area becomes 0 and excess_area becomes 16; mask_length stays 12. Areas must sum to width × height. A fully bare or fully coated panel has mask_length=0. Do not mutate input. Output is independent of pass order.

The CLI emits one JSON result per snapshot, in input order, as a JSON array. Invalid entries produce `{"id":null,"status":"invalid_panel"}` (retain the ID if syntactically valid). Invalid JSON or a non-array fails with diagnostic stderr, nonzero exit and no stdout. `--validate` reports input counts only. The baseline returns `not_implemented` for valid panels. Preserve this CLI contract.

## Production envelope

Up to 300 panels per batch, 200,000 distinct pass records total, potentially all on one panel. Coordinates are sparse over billions of units; nearly every rectangle may have different boundaries on both axes. Other exports can have massive overlap, coincident edges, many holes, or huge empty regions. Target 40 seconds for a representative batch after parsing and 1 GiB peak working memory on a modern desktop. Exact results are required even on skewed or adversarial data. Explain worst-case runtime and memory and distinguish measured results from estimates.

## Run and deliver

From the repository root:

```sh
python3 -m py_compile coatledger.py
python3 -m unittest discover -s tests -v
python3 coatledger.py --validate
python3 coatledger.py
```

No external dependencies, credentials or services are required. Deliver working code, focused tests and a walkthrough of correctness, performance, tradeoffs and incomplete work. In scope: the four audit metrics and scale. Out of scope: machine control, material physics, nonrectangular footprints, UI, persistence and scheduling. External dependencies are allowed if reproducible. Starter tests establish ingestion behavior, not the complete customer acceptance suite.
