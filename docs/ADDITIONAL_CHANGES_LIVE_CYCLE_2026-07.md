# BEAST PROC — Additional Changes: Live Full-Cycle Testing Era (2026-07-26 → 2026-07-29)

This file is the complete ledger of the changes produced by the **live
full-cycle testing loop**: the user drove a real tender
(PR/26/00307 → TND/2026/00024 → evaluation → ceremony) plus requester and
Finance flows on `beast_dev`; every friction point became a fix or feature,
each with tests, deployed and re-verified live before moving on.

It continues `docs/PR_DESCRIPTION.md` (the earlier config→award era of this
same branch). Validation method throughout: **green-by-diff** on `beast_test`
(the dump carries a fixed pre-existing drift baseline — see
`docs/RELEASE_GATE_EVIDENCE.md`; a change is regression-free when the failing
set is identical to the baseline and the new tests pass).

---

## A. Vendor portal — tender participation

| Commit | Change |
|---|---|
| `70f0b3a` | **Typed cost-sheet routing** — `/costsheet` rendered EMPTY for typed (schema-v2) operational addenda (it reads flat `question_ids`); it now redirects to the typed section navigator. HttpCase regression test. |
| `570209d` | **Submit-bid page 500** — the envelope loop used `t-as="env"`, shadowing the QWeb Environment; `web.frontend_layout` then crashed on `env['ir.ui.view']` (`KeyError`). Loop variable renamed; whole codebase swept for other `t-as="env"`; render test added. |
| `61d2a1d` | **Vendor withdrawal** — an acknowledged vendor had no way out. Invitation page gained *Withdraw / Decline Participation* (mandatory reason); declining withdraws every live bid envelope (`SUB-WITHDRAW` each — a withdrawn bid never seals/opens) and is refused after close. 3 tests. |
| `3bf5f4c` | **Required-actions dashboard + pricing page** — `/vendor/beast/invitations` opens with a per-tender "Required actions" card (acknowledge, addenda, typed addendum with completion %, price RFP lines, submit sealed bid). First-ever portal surface for the sealed RFP parent lines. |
| `676ff06` | **Vendor catalogue workbook** — the web pricing grid retired for a validated Excel round-trip: export one worksheet per spend pool (sealed requested lines + proposal rows; dropdowns/number checks generated from LIVE product config; sealed cells locked) — import is all-or-nothing with row-addressed errors; answers upsert sub-item cost lines; proposals become structured `beast.catalogue.request` records (proposed item type / UoM / context / pool / reference price — copied onto the item at validation). |
| `665120d` | **Cart identity on requested lines** — each sealed line shows the requester's cart identity: the governed catalogue item (code + name) or "(free text — provisional)", in the workbook and on the status page. |
| `af8751b` | **Workbook hardening** — cross-tender imports name BOTH tenders instead of "unknown key P:1"; the §9.9 catalogue-response gate became satisfiable: a complete import auto-confirms, an explicit portal Confirm button exists, and the pending state surfaces as a required action (previously `action_confirm_catalogue_response` had NO caller anywhere — the close gate was a dead end). |

## B. Estimation engine

| Commit | Change |
|---|---|
| `8c4d7c8` | **SS24 Arkaz rate-card seed** (`tools/seed_estimation_pricelist.py`, idempotent) — 70-resource internal catalogue (catering, crew, transport, onsite, plant, storage, shipping, HSE), 8 quantity drivers wired to the OA-STD question names, and an approved confidential pricelist per standard-addendum event. Range items tiered within the sheet's bands; fillers marked for FP&A validation. |
| `975c37e` | **Auto-estimate on response submission** — submitting a typed addendum response `get_or_create`s the internal estimate and runs the first derivation pass (savepoint-guarded; a failure logs and never blocks the vendor). |

## C. Committees, evaluation & sealed scoring

| Commit | Change |
|---|---|
| `e1ccdfe` | **COI declare buttons** — `action_declare_coi` (personal, `COM-COI`-audited) had no UI caller and members hold read-only ACLs; the secretary ticking the raw checkbox bypassed the guard + audit. Members tree now carries *Declare — No Conflict* / *Declare Conflict* row buttons; the COI booleans are view-readonly. |
| `ff444e7` | **Auto-generated assignments** — an evaluation started with zero assignments was invisible to every reviewer (visibility is assignment-scoped). Start now composes the default: every VOTING member of each committee × every criterion of that committee's kind × all bidders; `is_price` criteria skipped; any manual assignment suppresses auto. |
| `2e8eef3` | **My Scoring worklist** — reviewers no longer hand-add score rows: Evaluation → My Scoring pre-builds one line per pending assignment × bidder; type score + mandatory reason and Record. Scores create as the ACTING user so every guard (own-assignment, reason, evidence mandate, immutability) applies. |
| `abbbd29` | **My Scoring on the evaluation + reviewer context** — header button opens the worklist scoped to that evaluation; new first tab *Requested Scope (PR)*: PR link, scope statement, event, sealed requested lines. |
| `4e4e1a9` | **Readonly-payload fix** — the web client strips model-readonly fields on save, so the dialog posted lines without their assignment. Keys stay invisible but writable; tampering remains harmless (APR-001 own-assignment guard is the control). |
| `efa7fd0` | **Command Centre** — per-reviewer SVG completion donuts grouped by committee, a Scored-% column on the committees table, and a Refresh button (the non-stored dashboard doesn't self-refresh after the scoring dialog). |
| `3176eed` | **Sealed-scoring symmetry (user-caught)** — commercial evaluators had NO record rule on scores (a group without a rule reads everything its ACL allows) and could read all technical scores mid-scoring. Mirror rule added: own scores only until completed/locked. Live-verified: 19 visible rows → 0. |
| `544a07f` | **Standing-committee loader** — a *Standing Committee* picker on draft committee reviews loads members/head/type/quorum in one pick (COI stays per-review by design). Also fixed the tender workspace crash when `portal_state`'s selection is a callable. |
| `40b54c3` | **Start hand-off** — the tender-side Start Evaluation hook advances the tender to `evaluation`; the evaluation's own Start then refused with a misleading "close the window" error. Start now accepts `submission_closed` OR `evaluation` (Bid Opener gate asserted either way). |

## D. Roles, menus & access (live-caught gaps)

| Commit | Change |
|---|---|
| `704ba94` | **Bid Opener nav gating** — the role held read/write ACL on evaluations and owns the Start/Authorize/Open buttons, but the gated Evaluation menus omitted it: permission with no path. |
| `9b9b63e` | **Moderation-record ACL** — the evaluation form embeds the moderation list; a bid opener opening the form hit an AccessError. Read-only row added. |

## E. Requester experience & financial dimensions

| Commit | Change |
|---|---|
| `59379a0` | **Unclassified items add to cart** — `.id` on a `False` spend pool crashed Add to Cart for items without a suggested classification; the pool now stays empty and checkout derives/demands it. |
| `027f3de` | **Review step redesign** — the checkout's review page renders one structured `preview_html` (request-summary + supplier-recap cards with claim badges, a real lines table with source badges/classification/coding/totals, what-happens-next bullets) instead of pipe-separated text blobs. Legacy preview fields kept for API/tests. |
| `ee02b67` | **Approval chain stays visible** — the DoA chain preview vanished at submit; it now lives through the whole approval flow as a live tracker (spawned stages render real approvers with ✓/⏳/· marks; future stages show matrix-resolved approvers tagged *upcoming*), retiring after approval. |
| `7ae7eec` | **Defaults re-apply on refresh** — derivation was fill-empty only, so edited GL Account Defaults never reached existing lines. `refresh_defaults` mode: a level still equal to the OLD snapshot default is derived state and follows the new default (`FD-DEFAULT-REFRESH` audited); user-set values are never silently changed. Budget clearance *Refresh Rows* re-derives first. |
| `55be62a` | **Requester submit AccessError** — `_gl_default_record` ran `account_get` under sudo but accumulated candidates on the plain env (recordset union keeps the LEFT operand's env), silently stripping sudo; a pure requester then hit the `account.analytic.default` accounting ACL. Sudo accumulator + regression test as a bare requester. |

## F. Branding

| Commit | Change |
|---|---|
| `780ab0b` | **BEAST PROC logo** (`BeastProc-fav.png`, violet winged-B) as: home-menu root tile, Apps icon for all 21 `beast_proc_*` modules, and browser favicon (companies on dev). |

## Non-code artifacts of this era (not commits)

- **Presentation deck** — `BEAST-PROC-Journey.html` (self-contained; also
  published as a private artifact). The journey narrative + key concepts
  (spend pools, GL-first coding, sealed envelopes, 70-floor / 60-40 math).
- **Reconciliation worked example** on `beast_dev` — PO `P00023` with one
  compliant and one dimension-drifted posted vendor bill; the Dimension
  Reconciliation wizard returns exactly 1 divergence (level 2), audited
  `FD-RECONCILE` + guardian-flagged. Reproduce: BEAST → Reporting →
  Dimension Reconciliation (Finance) → PO `P00023` → Run.
- **Demo users seeded on beast_dev**: `bid_opener1` / `bid_opener2`
  (`Demo!2026`, Bid Opener role) — the dual-control ceremony pair.
- **Estimation data feed** on all standard-addendum events (see `8c4d7c8`).

## Open policy questions surfaced by live testing (need a ruling, not code)

1. **D02 (Artist, Talent & Content) carries `evaluation_mode = passfail`** —
   deliberate policy or seed leftover? It blocks tender-route release for
   artist-booking lines (correctly, per the floor rule). Options: set to
   `inherit`, or accept that artist booking takes evidence-based direct routes.
2. **C1 Price Competitiveness on the live tender lacks `is_price`** — the
   committee scored it manually (self-consistent), but policy-standard is
   auto-scoring from normalized cost. Tick the flag on the Standard Scorecard
   template's C1.
3. **Vendor workbook proposals enter catalogue governance at IMPORT time**
   (Category-Manager task per proposed item). If they should queue only after
   bid close, it is a small switch.
4. **Typed-response submission does not hard-block on unanswered RFP lines**
   (the legacy cost-sheet path does; typed surfaces it as a required action).
   Decide whether to enforce.

## Standing directive (2026-07-29): policy data ships AS CODE

All policy data — spend domains/pools, approval-matrix templates, routes and
playbooks, evaluation/committee templates, the standard operational addendum,
category packages, estimation resources and quantity drivers — must be
**auto-seeded by module install/upgrade** (localization-style), never left as
hand-built database state. Staging must come up correct from
`-i beast_proc_*` alone. Current status and the remaining gaps are audited in
`docs/CLAUDE_FULL_CYCLE_HANDOFF.md` §2 (the seeding matrix).
