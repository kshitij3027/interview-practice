# VeilRoom — HARD 60-minute AI-assisted full-stack interview

## Context
A legal operations team reviews support transcripts before sharing them with external auditors. Three scanners identify sensitive passages, but their offsets use different conventions. Analysts review each finding against the original transcript.

## Existing behavior
The Go HTTP service and browser console let staff switch workspaces, search documents, inspect original text and findings, and change a finding's review decision. Changes require the current document revision; no-op edits retain that revision. Document IDs are local to a workspace; cross-workspace documents return 404. State resets on server restart. Preserve all existing behaviors.

## Customer problem
Analysts currently redact text by hand. Scanner offsets can disagree, overlap or point into a Unicode character; silently masking the wrong range could expose confidential data. A reviewed export must not be based on decisions that have changed in another tab.

## Primary feature request
Build one end-to-end safe transcript release workflow: from the selected document, request a redaction preview, inspect the sanitized text or blocking findings, and download exactly the reviewed safe transcript. This capability does not exist yet.

## Supplied data
`fixtures/workspaces.json` contains synthetic transcripts, document revisions and scanner findings. Each finding has a stable ID, decision (`pending`, `accepted`, `dismissed`), unit (`byte`, `scalar`, `utf16`), start/end offsets, and `anchor` (the exact original substring the scanner claims to have found). All offsets are zero-based half-open ranges into the original unchanged text. `byte` means UTF-8 bytes; `scalar` means Unicode code points (not grapheme clusters); `utf16` means UTF-16 code units. A transcript may contain combining marks, emoji, CRLF, literal replacement markers and repeated strings. Finding array order is not meaningful. The scanner metadata is untrusted. IDs are ASCII; documents contain valid Unicode.

## Acceptance criteria
1. Add GET `/api/preview?workspace=...&id=...`. Return `{id,revision,ready,blockers,redactions,text}`. It is read-only and workspace-scoped like the existing detail endpoint. `blockers` is an array of `{findingId,reason}` sorted by ASCII finding ID. Pending findings always block (`pending`), even if overlapping an accepted finding; dismissed findings are ignored entirely, even with invalid offsets. An accepted finding blocks with `invalid_range` if the unit is unknown, offsets are negative, start >= end, either endpoint is out of bounds or either endpoint splits a UTF-8 sequence or UTF-16 surrogate pair. Otherwise, if the exact original substring differs from anchor, block with `anchor_mismatch`. Do not normalize, trim, case-fold or search elsewhere for the anchor. A range error takes precedence over an anchor error. Combining marks may be selected separately. If any blocker exists, `ready=false`, `text=null`, `redactions=[]`; never return partially sanitized text from this endpoint.
2. If there are no blockers, `ready=true`. Convert all accepted ranges to equivalent original UTF-8 byte ranges. Combine overlapping ranges transitively into one redaction; adjacent non-overlapping ranges remain separate. Each redaction is `{start,end,findingIds}` (byte offsets into the original text, IDs sorted ASCII and unique). Sort by start. Replace each combined range with exactly `[REDACTED]` once. Preserve every other byte, including whitespace, CRLF, combining marks and literal occurrences of the marker. With no accepted findings, return the unchanged original text and an empty redaction array. Do not mutate findings, raw text or revision. The preview response must not contain original anchors or raw snippets in metadata or errors.
3. Add GET `/api/release?workspace=...&id=...&revision=...`. Require a positive decimal integer revision, otherwise 400. For a visible document, stale revision returns JSON 409 with current revision and no transcript. At the matching revision, recompute safe output; if blocked, return JSON 409 with blocker IDs/reasons and no transcript. On success return `text/plain; charset=utf-8`, attachment filename `<document-id>.txt`, and body exactly equal to the preview text at that revision (no appended newline, BOM or JSON quoting). The revision check and output must use a consistent document snapshot, including during concurrent decision edits. Neither endpoint changes state. Unknown or cross-workspace documents return 404 without revealing details.
4. Browser: add a preview/release panel to the existing document detail. Display ready status, blocker IDs/reasons or the exact sanitized text and redaction count. Download only after a ready preview for the currently selected document and revision; download from the server release endpoint, not from the displayed original or a local replacement. Handle conflicts or network failures without downloading an error body; refresh authoritative detail on conflict, require a new preview, and show an actionable error. Selection changes and successful decision edits invalidate previous previews. A delayed preview/release response must not update or download for a different document/workspace or a superseded preview. Preserve existing decision editing and search. Use text rendering, not raw HTML, for transcript content.
5. Add focused tests for offset conversions, blocker behavior, overlapping ranges and stale release. Demonstrate at least one mixed-unit fixture in the UI. Preserve the current tests.

## Constraints
Go 1.22+ and modern browser, no new service or API key. Up to 2 MiB UTF-8 per transcript and 10,000 findings; aim for a preview under 1 second on a normal laptop. Avoid repeated full-text scanning/copying for every finding or repeated mutations of the transcript. Inputs can be adversarial but valid Unicode; offsets are JSON integers in the existing model. The feature trusts analyst decisions, not scanner claims. A dismissed finding is intentionally not masked unless covered by an accepted range.

## Out of scope
New scanner integration, automatic PII detection, manual range creation, authentication, persistent releases, real customer data and production compliance certification. No need to redesign existing UI.

## Setup/run/test
From repository root, no dependencies to install:

```sh
go build -o /tmp/veilroom .
go vet ./...
go test ./...
node --check web/api.mjs
node --check web/app.mjs
go run .
```
Open http://127.0.0.1:8080. To simulate a concurrent change, use a second tab. `go test` includes HTTP integration tests against a fresh fixture-backed server. Node is only needed for the optional JS syntax checks.

## 60-minute AI-assisted interview
Use Claude Code, Codex, ChatGPT or another assistant freely. Inspect the app and fixture first; implement the single workflow across domain, API and browser. Prioritize safe, demonstrable behavior, verify incrementally and add tests. At the end explain the data semantics, performance, concurrency decisions, what you verified and any unfinished work. The starter is green; the new feature is not implemented.
