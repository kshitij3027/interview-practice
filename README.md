# Switchboard — notification policy inspector

## Context
A logistics SaaS provider configures customer shipment notifications at workspace, regional and account levels. Support operators need to see which policy actually applies without accidentally changing other customers.

## Existing behavior
The console lists workspaces and accounts, searches accounts by name/ID and edits account notes with revision protection. Notes are scoped to a workspace; no-op saves do not increment the account revision. The API also exposes the raw policy configuration. State resets when the server restarts. Preserve these behaviors.

## Customer problem
Support staff currently inspect raw configuration manually. Historical overrides may be invalid, explicit null is meaningful, and compliance locks can make overrides ineffective. Editing an account should not overwrite an unrelated override or silently apply changes to a stale policy.

## Primary feature request
Add an effective notification policy inspector and account override editor to the existing browser console. Operators can see the effective value and origin for every setting, change or remove selected account overrides, and safely recover from competing edits.

## Supplied data
`fixtures/workspaces.json` contains workspace-local account IDs, regions and policy dictionaries. `defaults` defines all four settings, `locked` is a list of settings enforced at workspace level, `regions` contains sparse regional dictionaries, and each account has a sparse `overrides` dictionary, region, note and revision. `policyRevision` tracks policy edits across a workspace. Dictionaries can contain historical invalid values; defaults and lock names are always valid. Supported settings: `enabled` (boolean), `delayMinutes` (integer 0–1440), `channel` (exactly `email` or `sms`), `destination` (null or a nonempty string of at most 120 characters after trimming, with no leading/trailing whitespace). Null destination means suppress custom destination; absent means inherit. No cross-field restrictions. Unknown stored keys must be preserved but ignored by the inspector.

## Acceptance criteria
1. Add GET `/api/policy?workspace=...&id=...`. Unknown workspace/account returns 404. Return `{id,policyRevision,settings}` where settings is an array in ASCII key order, each `{key,value,source,locked,overridePresent,overrideValue,warnings}`. `source` is `workspace`, `region` or `account`; absent account override has `overridePresent:false,overrideValue:null`. Explicit null is present. `warnings` lists `invalid_region`, `invalid_account`, `locked_region`, `locked_account` in that order when applicable. For each known key, start at workspace default; if unlocked, choose valid regional then valid account values (invalid values are ignored independently). A locked key always uses workspace value, even if lower values are valid or equal. Each present lower value on a locked key triggers its lock warning; invalid values also trigger their invalid warning. No normalization of stored values; equality to the inherited value does not change source. Read-only.
2. Add PATCH `/api/policy?workspace=...&id=...` with `{policyRevision,changes:[{key,op,value?}]}`. Require positive integer revision and 1–4 changes, distinct supported keys. `op` is `set` (required valid value, including null where allowed) or `reset` (value must be absent). Reject malformed/invalid batch with 400; unknown account/workspace 404. Validate entire batch before mutation. A stale policy revision returns 409 with current policyRevision, even for a no-op. Setting a locked key returns 409 with no changes; resetting a locked key is permitted to clean historical overrides. Reset deletes only that key. Setting an equal existing value or resetting an absent key is a no-op; a newly explicit value equal to inherited value is a change. Preserve unmentioned overrides including unknown keys. Increment workspace policyRevision once per changed batch, not per key; return the same shape as GET with new authoritative values. Do not change account note or note revision. Note saves do not affect policyRevision. Requests are processed in one server process; never allow partial changes. Retrying after lost success with old revision yields conflict, not a duplicate edit.
3. Browser: select an account and show all effective values, sources, warnings, lock status and current explicit overrides (distinguish absent, null, false and zero). Allow staging changes per key and reset, then save explicitly as one batch. Locked keys cannot be set, but can be reset. Retain untouched overrides, show validation errors and retain drafts on failure. On 409 or uncertain network outcome fetch current policy, visibly mark the draft as needing review, preserve intended changes and require explicit reconfirmation before saving against the new revision. Do not silently retry stale intent. Account/workspace switches clear the draft; late responses from a superseded account or request must not overwrite another account's inspector or draft. Keep note edits/search working. Render untrusted text safely.
4. Add focused tests for inheritance, locks, invalid historical data, atomic patch and stale/no-op handling; demonstrate UI and explain remaining gaps.

## Constraints
Node 20+, modern browser, no packages, one process with in-memory storage. Up to 20,000 accounts and 200 regions per workspace. Aim for sub-200 ms policy requests locally; no full workspace scans per setting. No hard-coded fixture IDs or values. ASCII IDs and keys. Existing data is synthetic.

## Out of scope
Authentication, actual notification delivery, editing regional/default policy, persistent storage, distributed concurrency, visual polish.

## Setup / run / test
```sh
node --test tests/*.test.mjs
node --check web/app.mjs
node --check web/api.mjs
node src/server.mjs
```
Open http://127.0.0.1:8080. Use two tabs to simulate competing policy edits. No installation needed.

## 60-minute AI-assisted interview
AI assistants are permitted. Inspect the running app and data before coding, implement incrementally across the stack, verify outputs and failure cases, and leave time to explain tradeoffs and incomplete work.
