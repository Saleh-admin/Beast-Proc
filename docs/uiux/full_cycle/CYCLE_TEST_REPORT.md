# BEAST PROC — Playwright full-cycle test report (Track E)

**Date:** 2026-07-22
**Target:** `beast_dev` @ :8069 with the SoundStorm Cleaning demo (Batch E7)
**Harness:** `tools/ui_full_cycle.py` (Playwright + JSON-RPC)

## What was exercised

The cost-sheet-era procurement cycle, focused on the redesigned surfaces:

| Area | How | Result |
|---|---|---|
| A — Backend form views (PR, addendum, tender, evaluation, category package, invitation, score) | server-side view compile (RPC `fields_view_get`) | ✅ all compile |
| B — **Cost-sheet bid (E3)** | real browser: invited vendor logs in, opens the cost sheet, fills addendum questions + priced lines, submits | ✅ renders, submits 8 lines, totals recompute (Quoted → Anticipated True Cost = 24,000) |
| C — **Reviewer portal (E5b)** | real browser: external reviewer opens `/reviewer/beast`, opens the evaluation, records a per-criterion score | ✅ renders + scores (after fixes below) |
| D — Emergency PR wizard (Track F) | view compile (RPC) | ✅ compiles, 1 action |

Final: **14/14 steps pass, 0 residual findings** (no console errors, uncaught JS, HTTP 500s, or render failures).

## Bugs the test caught — and fixed

All three were in the new external-reviewer portal (E5b) and were **found only by driving the real browser flow** (the unit tests exercise the model layer, not the portal rendering / request identity):

1. **Reviewer portal returned HTTP 500** — the routes were declared `website=False`, but `portal.portal_layout` needs website context (`'NoneType' object has no attribute 'image_url'`).
   **Fix:** `website=True` on all three `/reviewer/beast…` routes (matching the vendor portal).

2. **Scoring page showed an access error** — *"You are not allowed to access 'BEAST PROC Vendor Profile'"*. The template traversed `invitation → vendor_profile_id → partner_id` to show the bidder name, but external reviewers have **no `beast.vendor.profile` ACL** (by design — least exposure).
   **Fix:** the controller resolves the bidder label under `sudo()` and passes a plain string; the template no longer traverses the model. Least-exposure ACLs are unchanged.

3. **Score submit persisted the score but reported an access error** — `beast.evaluation.score.create()`'s audit reason read `invitation_id.vendor_profile_id.partner_id.name` as the acting reviewer → `AccessError` (the row committed, but the request redirected with an error banner).
   **Fix:** that read is now `invitation_id.sudo()…` — the bidder name is only a log-string detail; the reviewer still needs no vendor-profile access.

## Flows / observations that did not make sense (non-blocking)

- **The Windows single-worker dev server resets `/web` (back-office client) connections** under headless automation — the backend form pages came back blank with `ERR_CONNECTION_RESET`. This is an **environment limitation, not a product defect**: the same views compile cleanly server-side (Area A) and load in a normal interactive session. Backend rendering is therefore validated via `fields_view_get` here rather than by driving the heavy web client.
- The website layout injects a cookie-consent **"Confirm"** submit button; automation must target form buttons by label, not `button[type=submit]` (harness note, not a product issue).

## Not covered here (covered elsewhere)

- The full multi-role **stage walk** (PR → business review → budget → DoA → sourcing route → award → PO → delivery → closure) via back-office UI clicks is not driven here — the back-office web client is not reliably automatable on this single-worker Windows dev server. That state-machine behaviour is covered by the automated `beast_test` suite (≈610 tests) and by `tools/ui_flow_validation.py` (S1–S6 PR-hub journeys).
- Committee constitution / moderation / award confirmation UI.

## Reproduce

```
# dev server on :8069 with the SoundStorm demo loaded, then:
venv\Scripts\python.exe tools\ui_full_cycle.py
# -> docs/uiux/full_cycle/FINDINGS.md + screenshots (A_*, B_*, C_*)
```
