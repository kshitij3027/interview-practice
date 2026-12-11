# NoticeGrid — Recall notice evidence audit

**HARD · 60-minute AI-assisted customer interview · Python 3.11+**

> Our compliance team screens supplier notices for regulated phrases. We already have tokenized notices and a customer-specific phrase catalog. Today we search each notice separately for every phrase, and our reports miss overlapping occurrences or inflate the number of affected notices. We need a trustworthy evidence summary for every rule, including rules that never match, before our analysts prioritize investigations.

Build ONE evidence reporting capability. Choose your own technical strategy (deterministic, heuristic, LLM-assisted or hybrid); the required counts and evidence must be exact. Use AI tools as you would on the job. Inspect the data, implement incrementally, verify results and defend your design within **60 minutes**.

## Supplied data

`fixtures/batch.json` is a complete export with `tenants` (unique customer IDs), `rules` (objects with `tenant`, `id`, `phrase`, a nonempty array of tokens), and `notices` (objects with `tenant`, `id`, `tokens`, possibly empty). Rule and notice IDs are local to a tenant and occupy separate ID spaces. All IDs are case-sensitive ASCII letters, digits, hyphen or underscore, 1–48 characters. Each token is a nonempty Unicode string of at most 128 code points with no whitespace. The upstream tokenization is authoritative; do not split or join tokens. The supplied loader normalizes tokens using NFC, then casefold, then NFC again. Punctuation and accents remain significant. Rule phrases contain 1–256 tokens. Extra fields are ignored. Identical normalized duplicates of a rule or notice ID are retries and count once; conflicting duplicates or undeclared tenant references reject the whole export. Different rule IDs may describe identical phrases. The first appearance of a notice determines its position in the original export. Empty tenants and notices are valid.

`noticegrid.py` validates and normalizes the data, provides `assess(batch)` and a CLI. The baseline reports `not_implemented`; the starter tests cover ingestion, not the full business capability.

## Primary request

Implement `assess(batch)` using the validated input and add helpers as needed. Produce one result per distinct rule, sorted by tenant then rule ID in ascending ASCII order. A rule matches a notice in its own tenant when its entire normalized phrase equals a contiguous sequence of normalized notice tokens. Count every starting position that matches, including overlapping matches. Never match across notice boundaries. A notice contributes at most once to the distinct notice count for a rule, no matter how many occurrences it contains. Rules with identical phrases but different IDs get separate results.

Return an array of objects shaped like:

```json
[{"tenant":"WEST","id":"R1","occurrences":3,"notice_count":2,"first":{"notice_id":"N9","start":4}}]
```

`first` is the earliest matching notice by original export order (not by ID), then the smallest zero-based starting token index in that notice. If there is no match, both counts are zero and `first` is null. Do not return all matching spans. Do not mutate the supplied batch. The CLI prints a JSON array after successful validation; malformed input fails with stderr and nonzero exit before any stdout. Preserve that CLI behavior. `--validate` prints only normalized input counts.

## Production envelope

120,000 rules, 500,000 total phrase tokens, 60,000 notices and 2 million total notice tokens across 500 tenants. A single tenant can contain most of the data. Short phrases may be suffixes of many longer phrases; thousands of rules may share identical text and a notice may repeat a phrase thousands of times. Match occurrences can greatly outnumber input tokens or output rows. Target 30 seconds for a representative batch after parsing and 1.5 GiB peak memory on a modern desktop. Explain worst-case cost, including repetitive inputs. No approximate counts, sampling, hardcoded fixtures or cross-tenant matches. Performance targets are design goals, not a guarantee for every machine.

## Run and deliver

From the repository root:

```sh
python3 -m py_compile noticegrid.py
python3 -m unittest discover -s tests -v
python3 noticegrid.py --validate
python3 noticegrid.py
```

No external dependencies, services or credentials are required. Deliver working code, focused tests, and a walkthrough of correctness, complexity, tradeoffs and any incomplete work. In scope: exact batch phrase evidence, distinct notice counts, earliest witness and scale. Out of scope: OCR, semantic paraphrase detection, tokenization, UI, persistence and regulatory decisions. External dependencies are allowed if setup is reproducible.
