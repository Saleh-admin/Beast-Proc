# Master Program Decision Log

**Started:** 23 July 2026 (R0). One row per business decision; code cites the
decision ID in commit messages where it changes behaviour.

## Decided

| ID | Decision | Ruling | Decided by / date |
|---|---|---|---|
| N1 | Does the Operational-Addendum Estimation spec supersede the master handoff's vendor-priced-cost-sheet reading? | **YES — the newest specification governs.** The addendum captures vendor FACTS; answers derive INTERNAL estimate lines priced from the confidential Event Operational Pricelist. Arkaz SAR 910,465.60 = MDLBEAST internal operational support estimate, never a vendor price list. Vendor prices exist only in Commercial sub-items under RFP parent lines. | User, 2026-07-23 ("you must follow the newest specification") |
| N2 | Command Center pilot timing | Early — phase **R2**, immediately after the R1 financial foundation | User, 2026-07-23 ("proceed as drafted") |
| N3 | Create Procurement Committee + Executive Procurement Committee roles | Yes — config-first role pattern, created in R0 batch 2 | User, 2026-07-23 (as drafted) |
| P-1 | Technical threshold semantics | 70/100 is a policy **floor** — templates may raise, never lower; EVT-LOW (60) reseeds to 70 | User, 2026-07-23 (policy quote) |
| P-2 | Commercial opening precondition | Technical formally concluded + results recorded + qualifying vendors **confirmed by Procurement** (recorded confirmation, ceremony consumes the confirmed set) | User, 2026-07-23 (policy quote) |
| P-3 | Commercial score formula | Σ(score × weight), max 100 — verified already conformant | Policy text, 2026-07-23 |
| P-4 | Emergency eligibility | Corporate PRs eligible on lead-time window; event PRs on the event window; ANY requester may request; wizard menu retired fully | User, 2026-07-23 |
| P-5 | Addendum configurability | Fixed engine + configurable sections/resources/drivers + shipped Cleaning seed (three-layer model) | User, 2026-07-23 |

## Open — owner: business

| ID | Decision | Recommendation | Blocking |
|---|---|---|---|
| D1 | 60/40 final split: config param (seeded 60,40) with deviation audit vs hard constant | Param + deviation audit (config-first) | R7 |
| D3 | Backfill rule for legacy header-only spend classification | Deterministic evidence (catalogue item → pool; else review queue) | R1 migration |
| D4 | FX rate source/date convention for allocations | Odoo company rate at reservation date, stored explicitly | R1 |
| D6 | Named sign-off owners for the release gates (policy owner, Finance, Procurement, Security) + CEO authority band (V2) | — | release |
| D8 | Catering modifier list scope | Controlled modifier list per estimation spec §5.5 | R5 |
| D9 | Is the first production release Cleaning-only end-to-end? | Yes (day-one package), other categories = config exercise | R4 |
| D10 | Clean-install release gate | Accept "production deploys are landscape upgrades" disposition (fresh install blocked by legacy `odoo-infra-staging-v2` modules — documented) OR schedule landscape surgery | release |
| N4 | Event Operational Pricelist: rate approval authority + confidentiality owner | FP&A owns rates, HoP approves, guardian-audited corrections | R5 |
| N5 | Missing referenced docs: `CPO_POLICY_AUTOMATION_ARCHITECTURE_REVIEW_2026-07-23.md`, `UI_EVERY_PAGE_ONE_WEEK_REPORT_2026-07-23.md`, `SPEND_INTAKE_OPERATIONAL_ADDENDUM_EVALUATION_REQUIREMENTS.md` | Deliver into docs/ or formally strike from the source lists | R2 (UI report), R4 (spend-intake) |

## 2026-07-25 — TOTAL_AGREED_CHANGES supersessions (user-confirmed)

`docs/TOTAL_AGREED_CHANGES_2026-07-25.md` §1 explicitly supersedes four
implemented decisions (fit analysis:
`docs/FIT_ANALYSIS_TOTAL_AGREED_CHANGES_2026-07-25.md`):

| ID | Superseded decision | New rule |
|---|---|---|
| S1 | R1 split-funding (one line, N allocations) | ONE exact budget line + ONE reservation per PR line; exact company+GL+dimension-signature+period match; in-context same-GL transfer with auto-created destination |
| S2 | R3.3 matrix `required` column decides addendum applicability | EVENT PRESENCE mandates the addendum; pools resolve CONTENT with a governed default fallback (matrix redesign explicitly NOT a priority workstream) |
| S3 | 2026-07-21 locked "keep DoA stage" ruling | DoA = approval-time authority + standing-delegate resolution; the protected `doa_approval` stage is removed from the normal workflow |
| S4 | Award-path proportional PO allocation | PO content from the frozen awarded package; buyer chooses detailed vs consolidated presentation; strict award=payable=PO reconciliation |

Also ruled in the same update: §12 keeps the shipped four evaluation
modes + a separate decision-method axis; the §9.9 response toggle is
per tender; acceptance #6 clarified to content-resolution semantics.

## R1 rollout note (2026-07-24)

R1 shipped complete with BOTH intake boundaries OFF:
`beast_pr.line_classification_required` and `beast_pr.event_link_required`.
Legacy behaviour is byte-identical until they flip. **The flip is a
deliberate rollout act** — do it when (a) the classification review queue
(unclassified lines the R1.6 backfill could not resolve deterministically)
is worked down, and (b) the L1 domains carry Financial Control (GL +
fallback product). The R11 demo seeds flip them in the demo environment.
Architecture ruling recorded: route execution profiles = the existing
procurement playbook (L1 spec §10); only evaluation_mode was net-new.

## Superseded / resolved by rulings

- D2 (technical threshold) → P-1. D5 (Event Pricelist now vs stub) → N1/R5
  (build now — it is the estimation engine's rate source). D7 (workspaces
  replace vs coexist) → N2/R2 pilot then R10 rollout with legacy disposition.
