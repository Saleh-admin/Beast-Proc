# Procurement Policy → BEAST PROC: Fit Assessment & Configuration/Development Plan

**Status:** APPROVED — full programme · **Date:** 2026-07-20 · **Source:** `Procurement Policy.docx` (MDLBEAST, eff. 2026)

**Decisions (2026-07-20):** (1) Deliver the **full programme** — Policy Pack (config) + all development gaps (roles/escalation, vendor tiers, M1–M5 gate, subcontracting, 5-band ratings), multi-batch. (2) Critical-failure handling keeps **design D10**: a critical trigger raises a **guardian-flagged blocking alert + a mandatory Head-of-Procurement suspension decision**; the system never auto-suspends. Delivery order per §5.

## How to read this
Every policy requirement is classed as one of:
- **ALIGNED** — the engine exists and already behaves as the policy says. No work.
- **CONFIGURE** — the engine exists; we seed data (a "policy pack") to make it obey the policy. No code.
- **DEVELOP** — a genuine capability gap; needs code.
- **DECISION** — policy conflicts with a deliberate system design choice; you must choose.

**Headline:** BEAST PROC already implements ~80% of this policy's control machinery. The bulk of the work is **configuration** — seeding a *Policy Pack* of preconfigured stages, routes, approval bands, scorecards, committees and thresholds. A short list of genuine **development** gaps remains (vendor tiers, M1–M5 qualification gate, subcontracting, CEO/committee roles, 5-band ratings). The goal you stated — "the system ships with a pack of preconfigured stages that encode these policy flows" — is achievable mostly as config.

---

## 1. The Policy Pack (configuration bundle) — the primary deliverable

A single installable data module (proposed: **`beast_proc_policy_pack`**, or seed XML inside existing modules) that encodes the policy. Contents:

### 1a. Procurement method thresholds (§2.3)
Publish a `SOURCING.ROUTES` config version (`beast.config.version`) matching the policy bands. **Today's seed diverges** (`sourcing_data.xml`: ≤100k→direct, ≤500k→rfq, ≤2M→rfp, >2M→tender). Policy wants:

| Estimated value (SAR, ex-VAT) | Policy method | Pack config (`route_band`) |
|---|---|---|
| < 100,000 | Single/Sole, RFQ/RFP, framework | `direct_low` (deviation opens RFQ/RFP/framework) |
| 100,000–500,000 | RFQ/RFP | `rfq` |
| 500,001–1,000,000 | RFP (detailed scope) | `rfp` |
| > 1,000,000 | RFP (detailed scope) | `rfp` (tender only by deviation) |

Seed `min_qualified_vendors=3` (already default) and `lead_days`. Note the engine recommends **one** method + a governed deviation path — it does not model a value→*allowed-set*; the "more competitive preferred" rule is honoured by making the recommendation the competitive one and requiring justification to go non-competitive.

### 1b. Standard Tender Evaluation Scorecard (§3.4) — high-value config win
Seed a `beast.evaluation.template` "Standard Tender Scorecard" that encodes the policy verbatim (the engine already supports every piece — criteria, weights, `technical_pass_threshold`, `combined_weights`, sealed envelope, committees, ruling vote):
- **Technical criteria T1–T9** with weights 20/20/15/15/5/10/5/5/5 (=100).
- **Commercial criteria C1–C5** with weights 60/10/10/10/10 (=100).
- **Technical pass = 70/100**; **combined = 60% technical / 40% commercial** (policy-fixed → set at template level, locked).
- Two **committee templates** (`beast.committee.template`): "Technical Evaluation Committee" (approving) and "Commercial Evaluation Committee" — sealed-envelope separation already enforced (`technical_locked` → `commercial_opened`).
- Attach via `beast.workflow.route.allowed_template_ids` (shipped in task #38) so the scorecard is the pinned template for tender routes.

### 1c. Approval matrix / DoA bands (§4.2, §4.3, §8.4)
Seed `beast.approval.matrix` rows keyed by `stage_code` + value band:
- **PR spend authority** at `business_review` / `budget_check` / `doa_approval`: 0–100k, 100k–500k, 500k–1M, >1M → department head → Head of Procurement → committee tiers.
- **`route_deviation`** rows (currently unseeded → all deviations fall flat to Head of Procurement): single/sole >100k → Head of Procurement; >1M → CEO/Exec Committee.
- **Award** and **PO amendment** escalation bands.

### 1d. Workflow routes per context/department (§4.2.2)
Seed `beast.workflow.route` rows (context corporate/event × department) → workflow + `allowed_sourcing_routes` + `allowed_template_ids` + `required_doc_types`.

### 1e. Scope-package document types (§4.2.3) — BAU vs Event SOW
Seed `beast.document` doc-type codes for the SOW minimum sections (BAU 9-section; Event adds event details/delivery/resource/safety/logistics/interfaces) and set `route.required_doc_types` so PRs can't submit without the mandated SOW content.

### 1f. Vendor performance KPI templates (§5.4) — config, not code
Seed two `beast.vendor.kpi.template` records (the scorecard engine already reads these):
- **Post-event** criteria E1–E9 (20/20/15/10/10/10/5/5/5).
- **Annual** criteria A1–A8 (20/20/10/10/10/10/10/10).
Triggers already wired (PO closure, serious NCR, quarterly/anniversary crons).

### 1g. Contract trigger thresholds (§5.1)
`beast_contract.formal_triggers` default is already `{"amount_sar":5000000,"duration_months":12}` — **matches the policy's SAR 5M / 12-month triggers**. Confirm + document; multi_event/recurring/framework flags already exist.

### 1h. Exception categories (§8.2) & emergency (§8.3)
- Seed `route_condition` rules that pin non-competitive/direct routes for the exempt categories (artist booking, bank charges, utilities, tax, sponsorship, petty cash, employees, memberships, etc.). *Today none are seeded.*
- Seed Fast Track EPA thresholds (`epa_lead_days`, `epa_critical_categories`) for emergencies (Fast Track engine exists, HoP-approved).

### 1i. Spend taxonomy (§2.2)
Confirm the Direct vs Indirect split and the category examples map onto `beast.spend.pool` classification.

---

## 2. Section-by-section fit

| Policy § | Requirement | System | Class | Action |
|---|---|---|---|---|
| 2.3 | Value-band → method | `beast.sourcing.case` + `SOURCING.ROUTES` config | CONFIGURE | Re-seed bands to 100k/500k/1M (1a) |
| 2.3 | Single vs Sole distinction; Reverse auction; Open/Restricted/Limited tender | 6 route codes only (`ROUTES` enum) | DEVELOP | Add route codes if these must be first-class |
| 2.3 / 8.4 | Deviation: HoP >100k, **CEO >1M** | Deviation path exists; **no CEO role**; `route_deviation` unseeded | DEVELOP + CONFIGURE | Create CEO/committee roles; seed bands |
| 3.1.1 | Vendor pre-qualification / AVL | `portal.vendor` + `beast.vendor.profile.assert_invitable` (QUO-001) | ALIGNED | — |
| 3.1.2 | **Tier 1–4 classification** | `classification` enum ≠ tiers | DEVELOP | Add tier taxonomy + reclassification approvals |
| 3.1.3 | Restricted Vendor List + HoP/committee approval | `restriction` + HoP-gated lift | ALIGNED (partial) | Config approvers; annual review reminder |
| 3.2 | Tendering methods & vendor-selection (≥3 invitees) | Sourcing + invitation QUO-001 gate | ALIGNED / CONFIGURE | `min_qualified_vendors=3` seeded |
| 3.4 | Technical/Commercial scorecards, 70 pass, 60/40 | `beast.evaluation.template` + committees | CONFIGURE | Seed Standard Scorecard (1b) |
| 3.4.4 | Minimum qualification **M1–M5 pass/fail** | Captured as free docs/questions; **no gate**; no Nitaqat, no distinct Zakat | DEVELOP | Structured M1–M5 gate + missing captures |
| 4.2 | PR mandatory, budget-confirmed, dept+value routing | PR hub + routes + matrix + budget_check | ALIGNED / CONFIGURE | Seed routes + matrix (1c/1d) |
| 4.2.3 | SOW minimum sections (BAU/Event) | Scope-package doc types | CONFIGURE | Seed doc types + required_doc_types (1e) |
| 4.3 | PO after PR+AVL+budget; block non-approved vendor; amendment re-approval; closure | `beast.po.control` readiness + gate + `beast.po.change` | ALIGNED | Amendment uses % tolerance not absolute DoA band (minor) |
| 5.1 | Contract-required matrix (5M/12mo/recurring/framework/multi-event) | `beast.contract.index.assess_requirement` | ALIGNED / CONFIGURE | Confirm thresholds (1g) |
| 5.3 | **Subcontracting** disclosure/%-limits/approvals | none | DEVELOP | New subcontracting model |
| 5.4 | Post-event & annual vendor evaluation | `beast.vendor.scorecard` + triggers + improvement plans | ALIGNED / CONFIGURE | Seed E1–E9 / A1–A8 KPI templates (1f) |
| 5.4.2 | Critical-failure → **auto-suspension** | Soft-flag only; suspension needs HoP decision (design D10) | DECISION | Policy wants auto-suspend; system deliberately doesn't |
| 5.4 | 5-band ratings (Exceptional…Unsatisfactory) | numeric score + low/med/high risk | DEVELOP (small) | Add rating bands |
| 6 | Records completeness per engagement | audit + closure pack | ALIGNED | — |
| 7 | GRN / SCC / NCR / acceptance | `beast.receipt`, `beast.nonconformance`, closure | ALIGNED | — |
| 8.2 | Exempt categories | `route_condition` (unseeded) | CONFIGURE | Seed exemption rules (1h) |
| 8.3 | Emergency | `beast.fasttrack` (HoP-approved) | ALIGNED / CONFIGURE | Seed EPA thresholds (1h) |
| 8.4 | Roles: CEO, COO, CFO, Exec Procurement Committee, Procurement Committee | 22 roles; **no CEO/committee groups** | DEVELOP | Create groups + wire to matrix/authority |

---

## 3. Development gaps (prioritized)

1. **CEO + committee role groups** (small, but blocks §2.3/§8.4 escalation tiers). New `res.groups` (CEO, COO, CFO, Procurement Committee, Executive Procurement Committee) + matrix/authority wiring. *Config-first authority (`beast_authority.*`) already supports mapping actions to groups once they exist.*
2. **Vendor tier classification (Tier 1–4)** — add a tier field + reclassification-approval flow (Standard/Preferred→HoP, Strategic→Procurement Committee). Distinct from the existing performance `classification`.
3. **M1–M5 qualification gate** — structured pass/fail checklist on qualification (CR/MISA, Nitaqat/Saudization [missing], VAT **and Zakat** [Zakat missing], COI, anti-bribery), blocking `action_mark_qualified`.
4. **Subcontracting** — new model: disclosure, %-of-contract computation, tiered approval (≤30% HoP / 30–50% Procurement Committee / >50% Exec Committee, hard 50% cap), unauthorized-subcontract breach flag.
5. **5-band performance ratings** — map `rolling_score` to Exceptional/Good/Satisfactory/Underperforming/Unsatisfactory; drive PIN issuance.
6. **(Optional) Sourcing method richness** — single vs sole source, reverse auction, open/restricted/limited tender sub-types, ECI + two-stage tendering. Only if these must be first-class rather than "direct award / tender + deviation".

## 4. Key DECISION (policy vs current design)
**Critical-failure auto-suspension (§5.4.2).** The policy mandates *automatic* vendor suspension on safety-death/data-breach/fraud/total-delivery-failure. BEAST deliberately makes low performance a **soft flag** and requires an explicit Head-of-Procurement suspension decision (design principle D10 — "system never auto-restricts"). These conflict. Options: (a) keep D10, add a *guardian-flagged critical-failure alert* that forces an immediate HoP suspension decision (fast, keeps human authority); (b) implement true auto-suspension for the four critical triggers only (matches policy literally, breaks D10). Recommend (a).

## 5. Recommended delivery sequence
1. **Policy Pack v1 (config only)** — 1b (scorecard) + 1c/1d (matrix + routes) + 1a (bands) + 1g (contract) + 1f (KPI templates) + 1e (SOW doc types). Biggest policy coverage, zero code. Ships as a seed module.
2. **Roles + escalation** — CEO/committee groups + `route_deviation` bands + authority wiring (gap #1).
3. **Vendor gaps** — M1–M5 gate (#3), tiers (#2), 5-band ratings (#5), critical-failure alert per the decision (#4).
4. **Subcontracting** (#4/dev) and **exceptions/emergency seeds** (1h).
5. **Optional** sourcing-method richness (#6) if required.

Each step: build → full suite green → deploy beast_dev → short report.
