# Tendering / Bidding / Evaluation Redesign (cost-sheet model)

**Status:** PLAN for confirmation — nothing implemented yet. Source of truth for the
target model: `SS24_Cleaning_Category_Cheat Sheet_2024_v2 (3).xlsx` (parsed to
scratchpad `cheat_sheet_model.md`). Prepared 2026-07-21 after stakeholder discussion.

## Context / why

The tender→bid→evaluate flow is being reshaped around MDLBEAST's real
**Category-Package Cheat Sheet** operating model:
- vendors bid on a **structured cost sheet** (line items grouped by *spend
  classification*) plus a set of **qualitative questions** — **not surveys**;
- vendors build the catalogue as they bid (**vendor-fed items**, category-manager
  approved/merged via the keyword finder);
- the winner is decided on **Anticipated True Cost** = quoted cost **+** HOD-computed
  **operational/indirect cost** (travel, accommodation, plant, …), so a cheaper quote
  can lose once its indirect costs are added;
- evaluation reverts to the policy model: **kind → committee (internal *and* external
  reviewers who can see the PR's key fields + scope packages) → weight + section**,
  weight editable per parameter.

The good news from the code review: most classification/catalogue/scoring machinery
already exists and is reused; the genuinely new parts are the **cost sheet**, the
**operational-cost calculator**, **external reviewers**, and the **category package**.

## Terminology / attachment points (RECOMMENDED — confirm)

Two different "events" exist in the code; the plan uses both:
- **`beast.event`** (core) = the *festival* (SoundStorm 2025): name, venue, dates,
  Event analytic dimension. **Festival essentials live here, filled once.**
- **`beast.tender.event`** (tender) = the *RFP* (Cleaning): already the record that
  carries the bid-structure M2o `template_id → beast.response.template` and the
  evaluation criteria. **The operational addendum + cost sheet + category package
  attach at the RFP level here**, pulling festival essentials from `beast.event`.

So "the existing M2o on the event we repurpose" = **`beast.tender.event.template_id`**
(response-template → operational addendum). `beast.event` has no template M2o (only
`analytic_account_id`), so the festival side is a display/pull, not a repurpose.

---

## A. BUILD (new models/fields)

1. **`beast.operational.addendum`** (new; mirrors the `beast.response.template` pattern
   — reusable, versioned, published/frozen). Replaces the response template as the
   thing `beast.tender.event` points to. Holds:
   - the **question set** (o2m `beast.operational.addendum.question`: label, help,
     type text/number/selection, mandatory, section) — the sheet's SCORING
     CATEGORIES (Point of Origin, Shipping/Customs, Insurance, H&S, Sustainability…);
   - the **spend-classification structure** (o2m `beast.addendum.classification`: each
     row → **M2o `beast.spend.pool`** [reuse the taxonomy] + a template list of
     expected cost line items, e.g. Manager/Supervisor/Cleaner/Consumables/Bins);
   - a **M2o `beast.category.package`** (required documents, see A4);
   - `category_package_code`, `rfp_title`, `category_description` (the sheet header).
2. **Cost line (single structure, from Sheet 2 — CORRECTED 2026-07-21).** One line
   model everywhere: `beast.cost.line` = **Item Detail** (optional `catalogue_item_id`),
   **Qty Needed**, **Duration in Days** (1 if N/A), **Item Cost per Day/Unit (SAR)**,
   **Overall Cost = Qty × Duration × Unit** (computed, confirmed formula `D*E*F`),
   Costing Notes, Scope Notes. Lines are grouped:
   - **Direct/quoted cost** lines grouped by **spend classification** (the vendor's
     quote) → **Total Quoted Cost (SAR)** (FX-converted, reuse the existing helper);
   - **Operational/indirect** lines grouped by cost category (Labor / Travel /
     Accommodation / Local Transport / Catering / Onsite Ops / Plant & Heavy Equipment /
     Other) → **Total Operational Cost** (the indirect estimate).
   *(Sheet 1 "COMPLETE THIS FORM" is a SUMMARY/comparison bid page — questions + a
   per-classification quick breakdown + the rollups — not the line model.)*
3. **Operational-cost variables (event/policy level, Sheet 2).**
   `beast.ops.cost.catalog.line` = the preset **rate variables** (Item + group + **unit
   cost per day/unit** + scope notes), reusable across suppliers; seeded from the sheet
   (Flight R1 9379 · R2 5628 · R3 3376 · Hotel 850 · Radio 21.44 · Buggy 250 · Boom/
   Forklift/Crane · Catering 45.5 · …). Per supplier, the operational `beast.cost.line`
   set carries **Qty + Duration** against those rates → Overall per line → Total
   Operational Cost (entered by procurement/HOD; event may seed baseline qty/duration,
   per-supplier overrides capture the indirect-cost differences that decide the winner).
4. **`beast.category.package`** (new; the "required documents" set): `name`, `code`,
   scope (**context** corporate/event **OR** `department_id`), and o2m of required
   `beast.document` **doc_type** rows (reuse `beast.document` doc types). Resolved onto
   the addendum/RFP by context/department (mirror the playbook `resolve_for` closest-
   match). Replaces the hard-coded PR `SUBMISSION_DOC_SLOTS` and the playbook's
   comma-separated `required_doc_types` Char.
5. **External reviewer support** (evaluation gap): add an **external** flavour to
   committee membership — a `member_kind` (internal/external) on
   `beast.committee.member` + `beast.committee.template.member`, and a **reviewer
   portal** (auth='user', a new external-reviewer group + record rules) exposing the
   read-only **PR key fields + scope package documents** to that reviewer's committees,
   plus their scoring screen. (Reuses `beast.scope.package` as the doc source.)

## B. ADJUST (existing models)

- **`beast.tender.event`**: `template_id` → **`operational_addendum_id`** (M2o →
  `beast.operational.addendum`); keep frozen-at-release + hash behaviour; keep
  `beast.tender.criterion` (kind/section/weight) unchanged.
- **`beast.bid.submission`**: the bid becomes **questions (answers_json) + cost groups**
  instead of the response-template `field_ids`; keep envelopes (technical answers +
  commercial cost sheet), sealing, versioning, SHA-256, late logic. `_validate_payload`
  validates against the addendum question set + classification cost lines.
- **`beast.ranking.line`**: add **`operational_cost`** (sum of the operational
  `beast.cost.line` set) and **`anticipated_true_cost` = quoted total + operational_cost**.
  **D3 RESOLVED (2026-07-21):** true cost is NOT a winner-replacement — it feeds the
  **C1 Price Competitiveness** criterion's score (the existing `normalized_price` hook:
  `lowest_true_cost / this_true_cost × 100`, `price_notes` basis). **Lead Time** becomes
  its own weighted criterion (scored from the bid's delivery lead time). The **technical
  criteria (T1–T9) are scored via the committee survey**. Everything combines through the
  existing criterion `kind/section/weight` engine + the **Technical 60% / Commercial 40%**
  combined weighting (policy §3.4.3). Highest Combined Final Score wins, subject to the
  **min-70 technical** threshold and the **M1–M5 Pass/Fail** minimum-qualification gates.
- **`beast.catalogue.item` / `beast.catalogue.request`**: reuse as-is for vendor-fed
  items — a bid cost line can point at an existing item or call **`create_provisional`**
  (item_class=provisional) which already routes a **category-manager task**; CM
  approve/merge via **`action_merge`** + the keyword finder (`_name_search`,
  `add_synonym`). No new catalogue model needed.
- **Evaluation criterion**: `kind`/`section`/`weight` already exist and stay; weight
  editable per parameter already supported. No change beyond wiring the committee to the
  criteria (no surveys).

## C. REMOVE (from tendering)

- `beast.response.template` + `beast.response.template.field` as the bid driver
  (superseded by the operational addendum). *(Keep the model briefly for migration, then
  retire — decision D5.)*
- **All survey touchpoints in the tender path**: `response_template.survey_id`;
  `tender_event._engagement_survey_lines` / `action_distribute_engagement` + the
  workspace survey tile; the portal engagement pages
  (`_tender_engagement_lines`, `beast_tender_engagement*`, `portal_beast_engagement`,
  invitation-detail "Engagement Surveys" link); the `survey` manifest dependency in
  `beast_proc_tender`.
- **NOT the committee-survey scoring.** REVISED 2026-07-21: the committee survey IS the
  **technical evaluation instrument** (scores criteria T1–T9), so it stays. Only the
  *vendor-facing engagement/bid* survey usage is removed (above). D4 resolved: keep
  committee surveys for technical scoring; drop only the vendor-bid/engagement survey.
  *(The earlier audit's "two scoring engines" concern is resolved by role separation:
  survey = technical criteria; cost lines → true cost = the C1 price criterion.)*

## D. Bidding page redesign (vendor portal)

Replace `portal_beast_submit` (flat per-envelope template fields) with a three-part
cheat-sheet form:
1. **Questions** section (from the addendum question set).
2. **Cost sheet**: one card per **spend classification**; each shows the expected line
   items with **Man Count / Hourly Rate / Day Rate** inputs; a **"Declined to bid"**
   toggle per group; an **"Add item"** control that searches the catalogue (keyword
   finder) and lets the vendor **pick existing or create new** (provisional → CM).
   Live per-group subtotal + overall Total Quoted Cost.
3. **Documents**: the category-package required docs to upload.
Sealing/version/late/audit unchanged. HOD's operational-cost calculator is an
**internal** screen on the ranking (not vendor-facing).

## E. Config & reuse (no rebuild)

- **Spend classification** = reuse `beast.spend.pool` tree + `category_manager_id`
  routing + keyword tree (do **not** put transactional cost data in the pool). The
  workbook's **`Department Code`** sheet is the master taxonomy (A → A.2 → A.2.1 …, e.g.
  `E.2.4 Hotels & Accommodations`) → seed/reconcile `beast.spend.pool` from it; the
  cheat-sheet "Category Package (Department code)" (e.g. `I.2.4`) is a node reference.
- **Completed example** = the workbook's **`Cheat Sheet Example`** sheet — the reference
  for the E7 seeded demo record.
- **Vendor-fed catalogue + CM merge** = reuse `beast.catalogue.item.create_provisional`,
  `beast.catalogue.request.action_merge`, synonyms + `_name_search`.
- **Documents** = reuse `beast.scope.package` + `beast.document`; category package is
  the configured required-doc-type set.
- **FX / currency conversion** = reuse the existing evaluation FX helper (`EVA-FX-CONVERT`).
- **Committee / COI / quorum / ruling vote** = reuse committee.py as-is (+ external member).

---

## Policy scorecard — seed evaluation criteria (Procurement Policy §3.4)

Seed via the Policy Pack as the default evaluation-template criteria (all weights
configurable per tender; proposed by the Technical Evaluation Committee with the BU).

**Technical (kind=technical, section per criterion; max 100; MIN 70 to qualify) —
scored via the committee survey:**
T1 Relevant Experience & Track Record 20% · T2 Technical Approach & Methodology 20% ·
T3 Staff Expertise & Key Personnel 15% · T4 Safety Record & HSE 15% ·
T5 Certification & Process Assurance · T6 Quality of Goods & Services ·
T7 Customer Service & Client Management · T8 Sustainability & ESG 5% ·
T9 Scalability & Operational Capacity 5% (T5–T7 share the remaining 20%).

**Commercial (kind=commercial; max 100):**
C1 Price Competitiveness 60% ← **Anticipated True Cost** (direct+indirect, whole-life) ·
C2 Commercial Terms & Conditions 10% · C3 Saudization & Local Content 10% ·
C4 Pricing Clarity & Breakdown · C5 Value-Added & Strategic Partnership.
**+ Lead Time** as an added weighted commercial criterion (user requirement).

**Combined Final Score:** Technical **60%** / Commercial **40%**; highest wins subject to
thresholds.

**Minimum Qualification (Pass/Fail gates, before scoring):** M1 Commercial Registration ·
M2 Saudization/Nitaqat · M3 VAT & Zakat · M4 Conflict-of-Interest Declaration ·
M5 Anti-Bribery & Code of Conduct. (These already align with the vendor-tier / M1–M5
work noted in the Policy Pack program.)

## Worked example — SoundStorm 2025 · Cleaning (I.2.4)

**Festival (`beast.event`)**: SoundStorm 2025 · Banban, Riyadh · Pre-pro 22 Nov–03 Dec ·
Live 11–13 Dec · Load-out 14–22 Dec 2025.
**RFP (`beast.tender.event`)** "Cleaning", operational addendum with:
- Questions: Point of Origin, Shipping & Customs, Crew (flight/accom/visa/catering),
  Insurance, H&S, Sustainability, Pros/Cons.
- Spend classifications (→ spend.pool nodes): 01 BOH, 02 VIB & Artist Village,
  03 FOH & F&B, 04 Stages & Greenspaces, 05 Restrooms & Medical, 06 Entrances/Lots/Roads;
  each with line items Manager, Supervisor, Male/Female Cleaner, Medical, Consumables,
  Bins-240L, Bins-120L (+ VIP cleaners in 02).
- Category package: the cleaning required-document set.

**Bids** (3 invited vendors): Zahrani, WeClean966, Arkaz Al Saudi. Each fills questions +
per-classification cost lines. Example from the sheet: WeClean966's classification 02 =
**740,633 SAR**; some vendors mark classifications "Declined to bid". Vendor adds any
missing item (e.g. "VIP Cleaner – Female") → provisional catalogue item → CM merges into
the standard item via keyword finder.

**Operational cost (HOD, per vendor)**: using event rate variables — e.g. Zahrani is
overseas → 20 × Visa, N × Flight R3 (3,376), Hotel Rooms (850/day × days), Buggies
(250/day), etc. → **Operational Cost**. WeClean966 is local → far lower operational cost.

**Anticipated True Cost** = Total Quoted Cost + Operational Cost. If Zahrani quotes lower
but needs heavy travel/accommodation, WeClean966 can win on true cost. Committee scores
the qualitative kinds (weight/section) in parallel; the ranking shows both the weighted
score and the true cost, and records a transparent basis.

*(On confirmation I will seed exactly this as a completed demo record on `beast_dev`
— festival, RFP+addendum, 3 vendor bids with the sheet's numbers, the ops-cost lines,
and the resulting true-cost ranking — so you can click through it.)*

---

## Open decisions to confirm (blocking the build)

- **D1 — Attachment point.** Operational addendum + cost sheet + category package attach
  at the **RFP** (`beast.tender.event`, repurposing `template_id`), pulling festival
  essentials from `beast.event`. Confirm (vs attaching to `beast.event`).
- **D2 — External reviewers.** Model external committee members via a **reviewer portal**
  (portal login + record rules exposing PR key fields + scope-package docs). Confirm the
  approach (portal vs internal logins) and what exactly external reviewers may see.
- **D3 — Winner rule. RESOLVED:** multi-criteria weighted (policy §3.4). True Cost →
  C1 Price criterion; Lead Time → its own weighted criterion; technical (T1–T9) →
  committee survey; Combined = Technical 60% / Commercial 40%; min-70 technical + M1–M5
  pass/fail gates.
- **D4 — Committee surveys. RESOLVED:** keep — the survey is the technical scorer. Only
  the vendor-bid/engagement survey path is removed.
- **D5 — Response template.** Retire `beast.response.template` after migrating to the
  addendum, or keep it available as an alternate bid structure?
- **D6 — Ops-cost rate catalog home.** Festival-level (`beast.event`, reused across its
  RFPs) or addendum-level? (Sheet rates look festival/policy-wide.)

## Sequencing (once decisions land) — each batch = green suite + one commit
1. **E1** models: operational addendum + spend-classification + cost sheet (+ migrate
   `template_id`).
2. **E2** operational-cost calculator + true-cost ranking hook.
3. **E3** bidding page redesign + vendor-fed catalogue wiring.
4. **E4** category package (required docs) + resolution.
5. **E5** external reviewers + reviewer portal (PR fields + scope packages).
6. **E6** remove surveys from tendering (+ committee-survey per D4).
7. **E7** seed the SoundStorm Cleaning completed demo record.

Validation: full-suite DIFF (`-u beast_proc_core`) per batch — change failures ⊆ clean
baseline (the ~45 nondeterministic demo-drift set), new tests green.
