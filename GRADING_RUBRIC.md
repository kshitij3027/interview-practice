# POST-PRACTICE ONLY — FieldFolio grading rubric (100 points)

Grade the working result and walkthrough, not the quantity of generated code. Do not award duplicate credit for the same behavior. Within a category award full points for verified complete behavior, roughly half for meaningful partial behavior, zero for absent or unsafe behavior.

| Category | Points | Criteria |
| --- | ---: | --- |
| Functional correctness | 18 | One usable sync workflow (5); complete ordered per-row and per-field outcomes with correct revisions and pre-change values (7); partial success within a record and across records (6). |
| Backend/domain semantics | 20 | Correct comparison precedence for all four field outcomes (8); full immutable snapshots, once-per-row revision and omitted-field preservation (6); strict patch/base validation and error precedence (6). |
| Edge cases and safety | 24 | Site-scoped immutable replay including changed-payload rejection and strict type equality (8); serialization with concurrent duplicate requests and online edits (6); whole-envelope rejection with no writes or consumed key (4); null, zero, empty text, converged and stale no-op behavior, inaccessible records (6). |
| Frontend behavior | 14 | Usable JSON input and readable conflict triples (4); pending/transport failure/409 retry behavior and input retention (4); site-scoped response handling (3); refresh without destroying dirty online edits or changing their base revision (3). |
| Integration/API | 9 | Exact HTTP status/body contracts (4); authoritative server, preserved existing endpoints and client/server agreement (5). |
| Testing | 9 | Focused field decision and row validation tests (4); replay, concurrency, isolation and regression tests (4); meaningful fixture assertion (1). |
| Code quality | 4 | Clear separation of validation, business rules, storage and HTTP; bounded work, no needless architecture. |
| Verification/debugging | 2 | Runs baseline and new tests, demonstrates at least one adverse flow, explains remaining gaps. |
| **Total** | **100** | |

Caps: a polished happy path with no meaningful stale/conflict, replay or validation handling is capped at 60. Last-writer-wins or unsafe cross-site writes are capped at 55. A backend-only implementation cannot receive frontend/integration points it did not demonstrate. A correct backend with a minimal usable UI and reliable tests can score strongly; styling is not required.

90–100: excellent; 75–89: strong; 60–74: partial; below 60: major correctness gaps. Ask the candidate to explain tradeoffs and verify claims against actual code and tests.
