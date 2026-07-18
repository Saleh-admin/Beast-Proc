# Spend Pool / Catalogue / PR Hub / Tender-Evaluation Re-engineering — Final Implementation Report

_Completed 2026-07-18. Records actuals against `REENGINEERING_FIT_ASSESSMENT.md`. Delivered in 10 verified batches; the full `beast_proc` suite grew 474 → 495, green at every batch, deployed to beast_dev after each._

## Delivery ledger

| Batch | Commit | Item(s) | Reuse | Extend | Refactor | New | Migration |
|---|---|---|:-:|:-:|:-:|:-:|:-:|
| 1 | `a5451a7` | Spend Pool → hierarchy + route/strategy decoupling (1,2) | ✓ | | ✓ | ✓ | ✓ |
| 2 | `c65eeba` | MDLBEAST taxonomy seed, 15 domains (3) | | | | ✓ | |
| 3 | `9390f6f` | Routing evaluates full context; pool = one input (1,4) | ✓ | ✓ | | ✓ | |
| 4 | `4465f12` | Catalogue-first line entry (5,6) | ✓ | ✓ | | | |
| 5 | `f1f9384` | Financial dimensions: precedence + governed override (7) | ✓ | ✓ | | | |
| 6 | `a776aca` | PR relational access to all objects (8) | ✓ | ✓ | | | |
| 7 | `edb7a37` | Contextual actions replace generic Advance Stage (9) | | | ✓ | | |
| 8 | `12d7d5e` | Tender Workspace + Evaluation launched from it | ✓ | ✓ | | | |
| 9 | `84b03c3` | Vendor flow: approved-only + condition-driven recommend | ✓ | ✓ | | | |
| 10 | `981df3f` | Bespoke drag-drop engagement-survey builder | ✓ | ✓ | | ✓ | |

## Actuals vs. the assessment

- **Spend Pool** — REFACTORED flat value-band model → self-referencing 3-level classification tree (`level` domain/category/subcategory, `_parent_store`, keywords, category manager, UNSPSC ref, catalogue reverse + roll-ups). REMOVED route/strategy fields. Migration `beast_proc_core 14.0.1.0.1` reshaped the transitional LOW/MEDIUM/HIGH anchors on existing DBs.
- **Route decoupling** — the sourcing engine no longer lets the pool pin the route. Route = framework > configured context conditions > urgency > value bands. Strategy (template/committee/docs/min-vendors) moved to the NEW `beast.procurement.playbook` resolver, which treats the pool as one matching input among many.
- **Taxonomy** — NEW idempotent, xmlid-keyed CSV seed (15 domains / 80 categories / 286 subcategories), MDLBEAST-scoped, UNSPSC-referenced. Approved at full depth.
- **Routing full context** — EXTENDED: the engine documents all context (department, event, emergency, classification, category, amount, need-by, financial dimensions) and a NEW configurable `route_condition` rule type (on the existing `SOURCING.ROUTES` engine — no duplicate) can constrain the route.
- **Catalogue-first lines** — REUSED the existing submit-time catalogue-only gate + inline provisional (confirmed default); EXTENDED the draft UX (locked catalogue-derived name/UoM, "Search Catalogue" primary, per-line required date + delivery location).
- **New-item proposal** — REUSED the existing `beast.catalogue.request` approve/merge/reject flow; inline provisional is the default per the 2026-07-16 decision.
- **Financial dimensions** — REUSED the already config-driven registry + four inheritance paths; EXTENDED with documented precedence and a governed override wizard (Overrider role + route/policy permit + reason + append-only override log + guardian audit).
- **PR relational access** — EXTENDED: smart buttons for vendor invitations, bid submissions, clarifications, committees, EPA, ERR (search-based, no duplication). `beast_proc_fasttrack` now depends on `beast_proc_pr`.
- **Contextual actions** — REFACTORED: the generic Advance Stage is replaced by computed, precondition-gated, authorisation-aware named actions with block reasons.
- **Tender/Evaluation split** — REUSED the existing domain separation; EXTENDED with the vendor-facing Tender Workspace dashboard and an Evaluation-Workspace-launched-from-tender action.
- **Vendor flow** — EXTENDED: field-level approved-only selector domain; context-driven recommendation gating. Onboarding reuse + committee auto-prep already existed.
- **Engagement survey builder** — NEW bespoke drag-drop client action + server builder API over Odoo's native survey engine (no duplicate). Built on the proven `web.AbstractAction` client-action architecture (as `beast_proc_workflow_designer`) rather than raw Owl 1.x, for Odoo-14 stability.

## Conceptual boundaries — now enforced

Spend Pool = classification only · Catalogue = selectable goods/services · Route = sourcing engine (`beast.sourcing.case` + `SOURCING.ROUTES`) · Strategy = `beast.procurement.playbook` · Tender template = evaluation/response templates · PR = orchestration hub · Financial dimensions = MoF (`beast.fd.*`). No engine owns another's concern.

## Deferred (documented, not silently dropped)

- Spend-classification roll-ups beyond item/PR counts (active suppliers, framework/contract coverage, historical spend) — belong to the modules owning that data; schedule as a roll-up mini-batch.
- Route-condition matching on catalogue item / template granularity, and category-level recommendation gating — the current condition set covers context/department/category/emergency/amount.
- Engagement-survey builder **visual/UX iteration** and the raw-Owl option — the builder is functional on the proven legacy client-action stack; the drag-drop UX is the natural point for the user's visual review.
