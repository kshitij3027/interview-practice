# ReclaimDesk — Archive cleanup impact

**HARD · 60-minute AI-assisted customer interview · Ruby 3.2+**

> We store customer archives on a deduplicated storage platform. Our cleanup dashboard shows the apparent size of each folder, but deleting one folder often frees far less than advertised: copies elsewhere still refer to the same underlying content, and some content has a retention hold. We need a trustworthy report that shows the physical footprint and actual reclaimable capacity for every folder before an operator chooses what to delete. Our current report scans the entire archive separately for each folder, which is too slow for large customers.

Build one cleanup-impact reporting capability. Choose and defend your own technical approach (deterministic, heuristic, LLM-assisted or hybrid); the observable results must be exact. Use Claude Code, Codex, ChatGPT or similar as on the job. Inspect the supplied data, implement incrementally, verify outputs and explain your decisions within **60 minutes**.

## Supplied data

`fixtures/snapshot.json` contains `folders`, `blobs`, and `files` arrays for one customer's complete archive. A folder has `id` and `parent` (null for a root, otherwise a folder ID). Multiple roots are valid; every folder ultimately reaches a root. Folder declarations can appear in any order. A blob has `id`, `bytes` (integer 0..10^12), and `held` (boolean). A file has `id`, `folder`, `blob`. Files are references to immutable physical blobs, not additional physical copies. The same blob can occur in many folders or in multiple distinct files in one folder. A blob can have no file references. All IDs are case-sensitive ASCII letters, digits, underscore or hyphen, 1–48 characters, unique within each record type. Same ID across different types is legal. Repeated identical documented records within a type are delivery retries and count once; conflicting duplicates invalidate the snapshot. Unknown references, cycles, missing or invalid fields invalidate the snapshot. Extra fields are ignored. The starter validates and deduplicates these records; input is not mutated. A hold is a property of a blob, not a folder or file.

## Primary request

Implement `report(snapshot)` in `report.rb`. It receives a validated snapshot with all three arrays deduplicated. For each folder, consider the hypothetical deletion of that folder, all its descendant folders, and all files in those folders. Each hypothetical deletion is independent; no deletion is actually performed, and reclaimable values for different folders must not be added together as if they were a combined deletion.

Return one object per folder, sorted by folder ID in ascending ASCII order, with the following fields:

- `folder`: folder ID.
- `footprint_blobs` and `footprint_bytes`: count and total physical size of **distinct** blobs referenced by at least one file inside the hypothetical deletion, even if also referenced outside or held.
- `reclaimable_blobs` and `reclaimable_bytes`: count and total size of distinct blobs which have at least one file inside the deletion, **all** their file references inside it, and `held=false`.

Illustrative output: `[{"folder":"docs","footprint_blobs":3,"footprint_bytes":120,"reclaimable_blobs":1,"reclaimable_bytes":20}]`. Empty folders still receive a zero-valued row; zero-byte blobs count as blobs. A blob shared across roots cannot be reclaimed by deleting either root alone. Unreferenced blobs contribute to neither metric. Report bytes exactly as integers; do not approximate or truncate. Never mutate the snapshot.

The CLI prints one JSON array to stdout on success. Invalid snapshots fail with nonzero exit, diagnostic stderr and no stdout. `--validate` prints only input counts. The starter prints a `not_implemented` status for a valid snapshot until the capability is built. Preserve validation and CLI behavior; add helpers/files as desired.

## Production envelope

Up to 150,000 folders, 150,000 blobs and 350,000 unique file references in one snapshot. A hierarchy may be 150,000 levels deep. A single blob may have 100,000 references, including copies across roots. Target: finish a maximum-size batch in 20 seconds using 768 MiB peak process memory on an ordinary laptop (including parsing and output; report actual timing/environment). Quadratic work or materializing every folder's complete list of descendant files is not acceptable at this scale. `generate.rb` generates a reproducible large snapshot; it is not a comprehensive correctness benchmark.

## Scope

One offline snapshot, read-only impact report, no actual deletion, no multi-customer aggregation, no storage API, no web UI, no credentials. Standard-library starter; use other tools/languages if you preserve the CLI contract and document setup. The algorithm and architecture are yours to choose. A partial but rigorously verified solution is better than unverified output; be explicit about remaining gaps.

## Run and verify

```bash
ruby -c snapshot.rb && ruby -c report.rb && ruby -c cli.rb && ruby -c generate.rb
ruby tests/test_snapshot.rb
ruby cli.rb --validate fixtures/snapshot.json
ruby cli.rb fixtures/snapshot.json
ruby generate.rb 150000 > /tmp/reclaim-large.json
ruby cli.rb --validate /tmp/reclaim-large.json
# After implementing:
time ruby cli.rb /tmp/reclaim-large.json > /tmp/reclaim-results.json
```

The foundation tests use Minitest (if absent: `gem install minitest`) and check ingestion and CLI behavior, not the full requested capability. Add your own checks during the interview.
