# Spend Pool / Catalogue / PR Hub / Tender & Evaluation — Fit-to-Existing-Infrastructure Assessment

_Prepared 2026-07-18. Governance gate per the program's Mandatory Fit-to-Existing-Infrastructure Assessment (Reuse → Extend → Refactor → Replace → Defer). Refactor/Replace items are documented here **before** implementation; the taxonomy is delivered for approval **before** seeding (see `SPEND_TAXONOMY_PROPOSAL.md`)._

This assessment is grounded in a full read of the live code. Key evidence is cited as `file:line`.

---

## Conceptual boundaries (the target the whole re-engineering serves)

| Concern | Owner model | Must NOT own |
|---|---|---|
| Spend classification & analysis | `beast.spend.pool` (to become hierarchical) | routes, tender templates, committee config |
| Selectable goods/services | `beast.catalogue.item` | — |
| Process orchestration (route) | `beast.sourcing.case` (recommend/select) + `beast.workflow.route` (workflow path) | — |
| Tender execution config | `beast.evaluation.template` + `beast.response.template` | — |
| Operational hub | `beast.proc.request` (PR) | detailed records of every sub-flow |
| Accounting/budget allocation | `beast.fd.dimension` / `beast.fd.rule` (MoF) | — |

The single largest violation today: **the Spend Pool owns the route** (`beast.spend.pool.default_route` + `route_is_mandatory` pins the sourcing route at `sourcing_case.py:439-448`), and also owns tender-execution config (`evaluation_template_code`, `response_template_code`, `committee_required`, `required_doc_types`). Severing this is the spine of the work.

---

## Item 1 — Spend Pool must not determine the route

**Verdict: REFACTOR (decouple) + REFACTOR (routing engine).**

- **Today:** `beast.spend.pool.default_route` is a `Selection` (`beast_spend_pool.py:65-73`); when `route_is_mandatory` the sourcing engine *pins* it over urgency/value bands (`sourcing_case.py:439-448`); a non-mandatory route is logged as advisory (`:450-456`).
- **Reuse:** the sourcing engine's recommend/select/deviation machinery (`recommended_route`, `selected_route`, `recommendation_basis`, `route_deviation` — `sourcing_case.py:122-146`) is exactly the right home for routing and stays.
- **Refactor:** remove `default_route`, `route_is_mandatory`, `evaluation_template_code`, `response_template_code`, `committee_required`, `min_qualified_vendors`, `required_doc_types`, `approval_scope_tag` from the Spend Pool. Move their intent into a **routing-condition model** that the engine evaluates as *one input among many* (Item 4). The Spend Pool becomes a pure classification node.
- **Data migration:** the three seeded band-pools (LOW/MEDIUM/HIGH, `beast_spend_pool_data.xml`) currently double as the amount-band engine. Their band/route/template semantics migrate into **routing conditions** (Item 4); the pools themselves are replaced by the taxonomy (Item 2). Tests `test_spend_pool.py` and `test_sourcing.py:472-507` (route-pin/advisory/min-vendor) will be rewritten against the new routing model.
- **Requested-vs-technical gap:** none in intent. Nuance: the amount band is genuinely a routing signal — it moves *out* of the pool and *into* the routing engine's condition set, not away entirely.

## Item 2 — Re-engineer Spend Pool as a hierarchy

**Verdict: REFACTOR (flat → self-referencing 3-level tree).**

- **Today:** flat band model, `_order = 'sequence, value_to, id'`, no `parent_id`/`child_ids` (`beast_spend_pool.py`).
- **Refactor:** add `parent_id` (Many2one self) + `child_ids` (One2many self) + `level` Selection `domain`/`category`/`subcategory`, `complete_name` (computed parent path), `category_manager_id` (`res.users`/`hr.employee`), `active`, `keyword_ids` (reuse the synonym pattern from catalogue), `external_code` (UNSPSC reference), `unspsc_segment`. Constrain: level = parent.level + 1; subcategory is the only level catalogue items bind to.
- **Reuse:** the keyword/synonym search pattern already proven on `beast.catalogue.synonym` (`beast_catalogue_item.py:421-440`) is copied for pool keywords.
- **Data migration:** existing `spend_pool_id` FKs on PR/catalogue/catalogue.request point at LOW/MEDIUM/HIGH. Migration maps them to a transitional "Unclassified" subcategory node (or nulls them — see decision D2) so no FK breaks; nothing is silently mis-classified.

## Item 3 — Generate the initial taxonomy

**Verdict: NEW DATA (idempotent seed), gated on approval.** Delivered in `SPEND_TAXONOMY_PROPOSAL.md`. Seeded via XML data (`noupdate` for structure, updatable for labels) or an idempotent `ir.model.data`-keyed import. No thousands of unusable rows — MDLBEAST-scoped (14 domains / ~65 categories / ~250 subcategories).

## Item 4 — Spend Pool ↔ Catalogue relationship & routing-as-input

**Verdict: EXTEND (add reverse relations + roll-ups) + NEW (routing-condition model).**

- **Reuse:** the one existing link `catalogue_item.suggested_spend_pool_id` (`beast_catalogue_item.py:54-58`) is retained but **renamed/re-pointed** to the *primary lowest-level* node and made the authoritative classification.
- **Extend:** add `catalogue_item_ids` (One2many reverse) on the subcategory node; add secondary-tag Many2many for non-authoritative classification; add computed roll-ups: `item_count`, `historical_spend`, `active_supplier_count`, `framework_coverage_count`, `contract_coverage_count`, `pr_count` (all search/read-group based — no data duplication).
- **New:** a `beast.routing.condition` (or extend `beast.workflow.route`) evaluating the full context set — spend pool, catalogue item, category, amount, department, event, need-by, existing agreement/framework, supplier status, emergency, financial dimensions. Spend pool is *one weighted condition*, never the owner. Reuses the existing closest-match scoring pattern from `beast.workflow.route.resolve_for` (`workflow_route.py:64-81`) and the sourcing engine's framework-coverage precedence.

## Item 5 — Catalogue-only PR lines

**Verdict: EXTEND (tighten draft UX) — enforcement already exists.**

- **Reuse:** submission is *already* catalogue-gated by default (`beast_pr.allow_free_lines='False'` → hard error at `beast_pr.py:1201-1218`); `_onchange_catalogue_item_id` (`:1534-1549`) already inherits name/uom/gl/dimensions; the `Find / Add Item` wizard already exists (`catalogue_search_wizard.py`).
- **Extend:** make catalogue selection the *primary draft interaction* — lead with "Search Catalogue", capture only transaction-specific info (qty, need-date, delivery location, spec, event, justification) per line; demote/guard free typing in the editable grid so a blank line can't be the default path. Add the missing per-line `need_date`/`delivery_location` (today `need_date` is header-only; delivery is downstream in `beast_proc_delivery`) — decision D4.
- **Gap:** the target interaction (wizard-first) differs from today's inline-grid-first; this is a view/UX refactor, not new domain logic.

## Item 6 — Catalogue item not found → proposal/merge/reject

**Verdict: REUSE (exists) + REFACTOR (reconcile two policies).**

- **Reuse:** the full flow exists — `beast.catalogue.request` (`beast_catalogue_request.py`) with `action_review`/`action_approve`/`action_merge`/`action_reject`, FP&A financial-mapping + budget-exception states, synonym retention on merge (`:373-425`), and auto-linkback to waiting PR lines (`_link_pr_lines_and_notify:309-371`). This already matches the spec's "Approve / Merge / Return / Reject + retain wording as alias/synonym/keyword."
- **Refactor:** today **two** policies answer "can't find it": the gated request (`beast.catalogue.request`, blocks submission) and the inline provisional auto-create (`create_provisional`, publishes immediately, `beast_catalogue_item.py:213-260`). The spec describes the *gated proposal* path. Decision D3: which is the default, and is the inline provisional retained for one-time/low-value only.

## Item 7 — Financial dimensions auto-populate

**Verdict: REUSE (already built) + EXTEND (override governance + documented precedence).**

- **Reuse:** dimensions are *already* config-driven — no `AA1/AA2` literals exist anywhere; labels come from `beast.fd.dimension` via `fields_view_get` relabelling (`beast_pr.py:325-363`); four derivation paths already run (header→line `:296-316`, catalogue→line `:1534-1549`, rule-engine→header `:814-833`, authoritative submit-time resolution `:1254-1289`).
- **Extend:** (a) publish the **precedence** explicitly — current effective order is *explicit line value > header value > catalogue default > MoF rule default*, enforced/frozen at submit into `dimension_rules_snapshot`; (b) add **governed override**: a derived dimension is overridable only when role+route permit, with a recorded reason + audit — reuse the existing `beast.override.log` / `beast_override()` pattern (built in the automation program).
- **Gap:** minimal. Mostly formalising and gating what already exists.

## Item 8 — Everything accessible from the PR

**Verdict: EXTEND (add smart buttons/relations for the currently-hidden objects).**

- **Reuse:** PR already exposes line_ids, sourcing_case_id, tender_event_ids, evaluation_ids, award_ids, contract_ids, po_control_ids, delivery_plan_ids, scope_package_id, approvals, budget, documents, audit, event (full inventory in the inspection). 5 smart buttons exist (`beast_pr_views.xml:49-70`).
- **Extend — the gap:** committees, surveys/evaluations detail, envelopes (bid submissions), clarifications, vendor invitations, rankings, scores, award recommendation, **EPA**, **ERR**, receipts, non-conformances, closure are reachable only *transitively*. Add PR-level computed relations + smart buttons (count-based, search-driven — **no data duplication**, per the spec) so each is one click from the PR. PR stays a concise overview that links *into* the specialised workspaces (Item: Tender/Evaluation workspaces).

## Item 9 — Replace generic Advance Stage with contextual actions

**Verdict: REFACTOR (retire the generic button; drive transitions from business actions).**

- **Today:** a generic `Advance Stage` header button gated by `can_advance` over a hardcoded `ADVANCEABLE_STAGES=('submitted','tendering','evaluation','approved')` (`beast_pr.py:409-435`, view `:12-17`); statusbar is display-only; a text-only "Next: …" hint exists (`:514-555`). Contextual buttons already exist for some transitions (Submit, Approve/Refuse, sourcing-tab assess/confirm/complete).
- **Refactor:** remove the user-facing generic advance; replace with a computed **next-action** driver that renders the correct business action per state (Submit Business Need, Run Assessment, Confirm Strategy, Search Catalogue, Request New Item, Create Scope Package, Launch Tender, Open Tender Workspace, Invite Suppliers, Start Evaluation, Review Stats, Submit Award Rec, Approve Award, Generate PO, Request Emergency, Review EPA, Close). Each validates preconditions, opens the right form/wizard/workspace, transitions only on success, is group-gated, and explains *why* it's blocked (reuse the existing `next_action_hint` compute as the backbone; the engine stays the sole state mutator — directive 6).
- **Migration:** internal workflow stages remain; only the *user-facing* advance affordance changes. Keep an admin-only manual advance as an escape hatch (audited).

## Tender Workspace vs Evaluation Workspace

**Verdict: EXTEND (domain logic already separated; build the two workspace surfaces + navigation).**

- **Reuse:** responsibility is *already* split — tender owns invitations/envelopes/submissions/clarifications/addenda/RFQ-health (`beast_proc_tender`); evaluation owns committees/COI/quorum/scoring/technical-lock/commercial-opening/ranking/recommendation + the Command Centre `dashboard_html` (`beast_proc_evaluation`). The tender→evaluation transition (auto-advance on close-submissions + Bid-Opener `action_start`) already exists (`tender/workflow_ext.py:178-198`, `evaluation.py:304-366`).
- **Extend:** (a) build a **Tender Workspace** form — vendor-centric operational dashboard (invited/accepted/onboarding/engagement-complete/outstanding + committee-survey issuance + progress); (b) launch the **Evaluation Workspace** *from* the tender once vendors have responded (a button on the tender workspace, replacing the parallel-tab mental model); (c) reconcile the two vendor-approval concepts (`portal.vendor.state=='approved'` for surveys vs `qualification_status=='qualified'` for invitations — decision D5).

## Vendor flow (recommendation / approved-only / onboarding / engagement)

**Verdict: REUSE + EXTEND (selector domain) + NEW (engagement survey builder).**

- **Reuse:** config-gated requester recommendation exists (`vendor_recommend_wizard.py`, param `beast_vendor.allow_requester_recommendation`); "not found → onboarding" already creates `portal.vendor(state='new')`; `beast.vendor.engagement` persistent storage exists; QUO-001 gate enforces qualified+unrestricted at invitation create/write.
- **Extend:** (a) restrict the vendor **selector UI** to approved/qualified vendors (add the missing domain — today the dropdown shows all and relies on a save-time raise); (b) make recommendation gating condition-driven (context/dept/category/template/route) rather than a single global flag.
- **NEW — the one genuinely net-new build:** the **configurable visual engagement-survey builder** (vendor-facing, project-specific). No visual/drag-drop builder exists today; surveys are native `survey.survey` picked in backend lists. This targets the *engagement* survey specifically (sections, conditional questions, attachments, rating/yes-no/multiple-choice/text, required, reusable templates). Committee surveys stay internal and auto-prepared. Decision D6: build on Odoo `survey.survey` (extend its editor) vs a bespoke Owl builder writing `survey.question` records.

---

## Consolidated verdict

| Area | Reuse | Extend | Refactor | Replace | New | Migration |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 Route decoupling | ✓ | | ✓ | | | ✓ |
| 2 Pool hierarchy | | | ✓ | | | ✓ |
| 3 Taxonomy seed | | | | | ✓ | |
| 4 Pool↔catalogue + routing input | ✓ | ✓ | | | ✓ | |
| 5 Catalogue-only lines | ✓ | ✓ | | | | |
| 6 New-item proposal | ✓ | | ✓ | | | |
| 7 Financial dimensions | ✓ | ✓ | | | | |
| 8 PR relational access | ✓ | ✓ | | | | |
| 9 Contextual actions | | | ✓ | | | |
| Tender/Eval workspaces | ✓ | ✓ | | | | |
| Vendor flow + survey builder | ✓ | ✓ | | | ✓ | |

**Net:** the majority is Reuse/Extend. Only Spend Pool (hierarchy + route decoupling) and the user-facing stage-advance affordance are true Refactors; the engagement-survey builder and the routing-condition model are the only substantial New builds. No wholesale Replace anywhere. The final implementation report (per governance) will record actuals against this table.
