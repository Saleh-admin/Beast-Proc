# Procurement Policy — Process Fit Review (2026-07-21)

Fresh re-review of the implemented process (and the Track-E redesign) against
`Procurement Policy.docx`, by three parallel reviewers (sourcing/tender/eval/award ·
PR/PO/budget/DoA · vendor/contract/receipt/reporting). Supersedes the optimistic
ratings in `docs/PROCUREMENT_POLICY_FIT.md` where noted. Evidence is file:line in the
source reports; this is the consolidated, prioritised view + recommended path.

## Overall

The **control spine is strong** where it matters most: sealed two-envelope separation,
COI-gated committees, dual-control bid opening, non-bypassable AVL gate at invite/PO,
Procurement-sole-issuer, the reservation lifecycle, contract-requirement matrix, and
GRN/Service-Completion-Certificate. The gaps are concentrated in **scoring fidelity,
DoA modelling, executive/committee authorities, and several missing sub-engines
(subcontracting, vendor tiers, M1–M5, notifications)**.

## Top material gaps (cross-area, priority order)

1. **Commercial score is price-only — C2–C5 never scored** (`evaluation.py:1529`). The
   policy commercial scorecard (C1 Price 60%, C2 Terms 10%, C3 Saudization 10%, C4
   Pricing Clarity, C5 Value-Add) is *seeded* but the engine treats price as 100% of
   commercial; C2–C5 contribute zero. **Highest priority — the seeded policy scorecard
   is not honoured.** → **Track E2 must add a commercial-criteria scorer** (mirror
   `_technical_score`), not just wire C1 to true cost.
2. **PR DoA is not Department-Head/delegate based** (§4.2.2). Policy: the requesting
   **Department Head (or standing delegate)** approves the PR, routed by department +
   value. Code uses a company-wide `business_approver` role resolved by amount only; no
   department-head derivation, no standing delegate (only per-decision hand-off), and
   `business_review` + `doa_approval` **duplicate** the BU value-band gate. *(For PO/award
   the value-band matrix IS correct per §4.3.3 — the Department-Head requirement is
   PR-specific.)* Feeds the **parked DoA decision** — the policy supports the "delegate/
   department-head" reading the user raised.
3. **No executive/committee authorities** (§8.4, §2.3, §3.1.3, §5.3.2). No CEO, COO,
   CFO, Procurement Committee, Executive Procurement Committee, or Shared-Services
   Director role groups → the **>SAR 1M deviation → CEO** ceiling, strategic-vendor
   restriction, and 30–50%/>50% subcontracting approvals **cannot route** to the right
   authority. Blocks several other items.
4. **No subcontracting engine** (§5.3) — limits (≤30% HoP / 30–50% Committee / hard 50%
   cap), disclosure pack, unauthorised-subcontract breach flag: all absent.
5. **Compliant scorecard not the default** (§3.4). `PP-TENDER-STD` (60/40, min-70,
   T1–T9/C1–C5) is seeded but **not wired** to any route/playbook; defaults still resolve
   to non-compliant `EVT-MEDIUM/HIGH` (70/30, 3 criteria). Config fix.
6. **M1–M5 minimum-qualification pass/fail gate absent** (§3.4.4) — qualification is a
   weighted-score threshold only; no Nitaqat/Zakat/CoI/anti-bribery documentary gate
   before scoring.
7. **Vendor Tier 1–4 taxonomy absent** (§3.1.2) — current enum is performance-based, not
   the strategic tier framework that tiered restriction/subcontracting approvals need.
8. **Dual-head budget exception missing** (§4.2.2) — "no PR without budget unless **Head
   of Finance AND Head of Procurement** approve" is only single-approver today.
9. **>1M / CEO escalation band absent** (§2.3) — bands stop at 100k/500k; 1M breakpoint
   and CEO tier missing (also affects sourcing thresholds seeded 100k/500k/**2M**).
10. **PO content: VAT-inclusive total broken + payment terms missing** (§4.3.2) — seeded
    PO product strips taxes (`po_data.xml:45`), so inclusive==exclusive; `payment_term_id`
    never set.

## By area — condensed

**Sourcing / Tender / Eval / Award (§3)**
- MET/strong: sealed envelopes + bid-opening SoD, committee COI, clarification fairness,
  no-black-box scoring with frozen 60/40 + min-70, award decoupled from PO, AVL invite gate.
- Gaps: #1 (C2–C5), #5 (default template), #6 (M1–M5); method taxonomy not decomposed
  (no Open/Restricted/Limited/Reverse/ECI/Two-Stage; Single vs Sole merged); threshold
  breakpoints wrong (missing 1M); below-3-invitees bypassable by free-text (no HoP
  approval); **LOI + unsuccessful-vendor notifications absent** (§3.2.5); vendor-COI-at-
  invite + BU endorsement of selection absent; no consolidated bid-opening register.

**PR / PO / Budget / DoA (§4)**
- MET/strong: PR intake validation + version-freeze, mandatory entry (no PO→no work),
  two-stage budget checkpoints, Procurement-sole-issuer, targeted-return, quarterly aging.
- Gaps: #2 (PR DoA), #8 (dual-head budget exception), #9 (>1M/CEO), #10 (PO VAT/payment
  terms); matrix templates ship `active=False` (**no DoA enforced until activated**); SOW
  mandatory only for Events + no section enforcement; single/sole justification not
  captured at PR; PO amendment scope-change has no Procurement sign-off + higher-DoA
  re-approval not tiered (returns to fixed `business_review`); closure doesn't check
  invoices processed; budgets can be lazily auto-created vs pre-loaded by Finance.

**Vendor / Contract / Receipt / Reporting (§5–8)**
- MET/strong: contract-requirement matrix, GRN + Service-Completion-Certificate, reporting
  framework, closure record-completeness enforcement.
- Gaps: #3 (exec/committee roles), #4 (subcontracting), #7 (vendor tiers); critical-
  failure triggers only partly captured (safety/delivery via NCR; **fraud/data-breach/CoC
  have no capture**); no 5-band rating; no PIN/dispute timing (15/10/15-day clocks); no
  annual-eval scheduling or renewal gate; post-event eval has no 30-day SLA / SAR 500k
  mandate; contracting has no mandatory business+legal+finance review trio before signature;
  SCC issuer is Receiver/Buyer not strictly Procurement; no record-completeness KPI report.

## How Track E interacts

- **Closes:** C1 ← true cost (direct+indirect); Lead Time as a criterion; keeps sealed
  envelopes/committee/COI; external reviewers + category-package docs are net-new.
- **Track E MUST be extended** to: (a) **score C2–C5** (commercial-criteria scorer) — else
  gap #1 persists for four criteria; (b) build the **M1–M5 gate** as a real mechanism
  (needs Nitaqat + Zakat captures); (c) on retiring `beast.response.template`, **re-point
  `_commercial_price`/comparison grid** at the new cost sheet (migration test required).
- **Track E does NOT touch:** method taxonomy, threshold breakpoints, below-3 HoP
  approval, CEO escalation, LOI/regret notifications, default-template wiring — these are
  separate config/feature items.

## Recommended path forward (sequenced)

**P0 — correctness/config, low effort, high value (do alongside Track E):**
- Extend **Track E2** with the commercial-criteria scorer (C2–C5) — mandatory to honour
  the policy scorecard.
- Wire `PP-TENDER-STD` as the default (pin on tender route `allowed_template_ids` and/or
  repoint `EVT-MEDIUM/HIGH` `evaluation_template_code`). Config-only.
- Re-seed sourcing/approval bands to **100k / 500k / 1M** breakpoints.
- Fix PO **VAT-inclusive** total (don't strip supplier taxes) + set **payment_term_id**.

**P1 — authorities & DoA (unblocks a cluster):**
- Add **executive/committee role groups** (CEO/COO/CFO/Procurement Committee/Exec
  Committee/Shared-Services Director) + the **>1M → CEO** deviation/approval band.
- Resolve the **PR DoA** design (the parked decision): department-head/delegate-based
  approver derivation + standing DoA delegate; de-duplicate `business_review` vs
  `doa_approval`. *(Confirm with stakeholders — see the parked note.)*
- Dual-head (Finance + Procurement) **budget-exception** object.

**P2 — missing sub-engines (new models):**
- **Subcontracting** engine (§5.3). **Vendor Tier 1–4** taxonomy + tiered approvers.
  **M1–M5** minimum-qualification gate. **Critical-failure trigger** register (all 5).
  **LOI + unsuccessful-vendor** notification sequencing.

**P3 — vendor-performance completeness:**
- 5-band rating + PIN/dispute clocks; annual-eval scheduling + renewal gate; post-event
  30-day SLA + SAR 500k mandate; contracting mandatory review trio; record-completeness
  KPI report; scope-change Procurement sign-off + tiered amendment re-approval; closure
  invoice-processed check.

Note: many of these already appear as planned items in `docs/PROCUREMENT_POLICY_FIT.md`
(#1–#6); this review confirms them at code level and re-prioritises. Config-only fixes
(P0 template/bands, PO tax) are the cheapest wins and should precede the new-model work.
