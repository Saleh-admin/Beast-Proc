# Frozen Policy Constants — extracted from Procurement Policy.docx

**Date frozen:** 23 July 2026 (R0 batch 1 of the master implementation plan)
**Source of truth:** `Procurement Policy.docx` (in repo root). Every constant
below was extracted verbatim from the document text; the conformance column
states what the code does TODAY at branch `additional-changes` @ `6116399`.
Where code diverges, the fixing phase is named. Changing any constant is a
policy change, not a configuration tweak.

## 1. Evaluation constants

| # | Constant | Policy value | Code today | Conformance |
|---|---|---|---|---|
| E1 | Technical pass threshold | **70/100 minimum** ("must achieve a minimum technical score of 70 points out of 100 to qualify for Commercial Evaluation… eliminated") | default 70; **EVT-LOW template ships 60** | ✗ VIOLATION — reseed EVT-LOW + add `>= 70` floor validation (R7) |
| E2 | Final score split | **Technical 60% / Commercial 40%** ("Technical Score 60% … Commercial Score 40%") | param default `70,30`; PP-TENDER-STD committee weights coincidentally give 60/40 | ✗ fallback wrong — reseed param `60,40`, demote committee-split (R7) |
| E3 | Technical criteria + weights | T1 Experience 20 · T2 Methodology 20 · T3 Personnel 15 · T4 HSE 15 · T5 Certifications 5 · T6 Quality 10 · T7 Customer service 5 · T8 Sustainability 5 · T9 Capacity 5 (Σ=100) | PP-TENDER-STD seeds exactly these | ✓ verified |
| E4 | Commercial criteria + weights | C1 Price 60 · C2 Terms 10 · C3 Saudization/local content 10 · C4 Pricing clarity 10 · C5 Value-add 10 (Σ=100) | PP-TENDER-STD seeds exactly these | ✓ verified |
| E5 | Commercial score formula | Σ(criterion score × weight), max 100 | `_commercial_score()` computes exactly this | ✓ verified |
| E6 | Envelope order | Administrative pass/fail → Technical (no prices) → **Procurement confirms qualifying vendors** → Commercial (qualified only; others sealed) | technical_locked + dual-control ceremony exist; NO eligibility verdict model; NO recorded confirmation step (qualified set recomputed live) | ✗ partial — eligibility + confirmation records (R7) |
| E7 | Technical Evaluation Committee | mandatory for every tendering process **> SAR 100,000** unless HoP waives by nature/risk/complexity | committees exist; the >100k mandate + waiver record are not enforced | ✗ gap — R7 |

## 2. Value thresholds (all EXCLUSIVE of VAT — policy states this explicitly)

| # | Constant | Policy value | Code today | Conformance |
|---|---|---|---|---|
| V1 | VAT basis | all monetary thresholds ex-VAT | value bands read PR amounts (ex-VAT fields) | ✓ (re-verify in R1 allocations) |
| V2 | Single/Sole sourcing deviation | permitted **> SAR 100,000 only as documented deviation approved by HoP**; **> SAR 1,000,000 additionally requires CEO approval** | route-deviation approval exists (HoP); CEO band NOT modelled | ✗ partial — CEO authority band (R1 routing / D6 owners) |
| V3 | Contract trigger — value | Contract + PO when total engagement **> SAR 5,000,000** | contract requirement matrix exists — verify band in R0 fixtures | ◐ verify |
| V4 | Contract trigger — duration | Contract + PO when duration **> 12 months** or multi-event | as above | ◐ verify |
| V5 | Value-band methods table | `< 100,000`: Single/Sole or Tender (RFQ/RFP) permitted; above: competitive unless approved deviation | SOURCING.ROUTES bands configured | ◐ verify exact boundaries in R0 fixture (Scenario-2-style boundary test exists in R11 plan) |

## 3. Subcontracting constants (engine = R9)

| # | Constant | Policy value | Code today |
|---|---|---|---|
| S1 | ≤ 30% of total contract value | prior written **HoP approval** | not implemented |
| S2 | > 30% and ≤ 50% | **Procurement Committee** approval (may span multiple subcontractors — cumulative) | not implemented |
| S3 | > 50% | outside normal policy — Executive Procurement Committee exception (per engine prompt) | not implemented |
| S4 | Second-tier subcontracting | prohibited | not implemented |
| S5 | Contract assignment | distinct from subcontracting; escalate to HoP immediately | not implemented |

## 4. Emergency constants

| # | Constant | Policy value | Code today | Conformance |
|---|---|---|---|---|
| M1 | Written HoP approval | **within 24 hours** of emergency procurement commencing | 24h deadline stamped; late decision = guardian-flagged breach + exception-register entry (`1f52bdc`) | ✓ (enforced as breach, not block — accepted design) |
| M2 | Committee ratification | **ratified by the Procurement Committee at the earliest available opportunity** | NOT implemented (no Procurement Committee role exists) | ✗ gap — needs N3 roles + ratification step (R7/R9) |

## 5. Roles required by policy but missing in code (decision N3 — approved)

- **Procurement Committee** (S2, M2, high-value routing)
- **Executive Procurement Committee** (S3)

Created in R0 batch 2 via the config-first role pattern; wired into DoA/SoD
in R1/R7/R9.

## 6. Sequencing invariants (non-numeric, frozen)

1. Commercial envelopes/pricelists never open before technical lock **and**
   recorded Procurement confirmation of qualifying vendors (E6).
2. Non-qualified vendors' commercial content stays sealed forever.
3. Dual control on commercial opening (authorizer ≠ executor ≠ preparer).
4. Requester never approves their own request (SoD, V2608 §358).
5. Technical reviewers never see prices, unit costs, commercial totals or
   internal rates (extends to the Event Operational Pricelist — ruling N1).
6. Blank cost ≠ zero cost.
7. Overrides/corrections/late actions require authority + reason + immutable
   audit.
