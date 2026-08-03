# BEAST PROC Role Guide Pack — Coverage & Evidence Report

**Purpose:** how this guide pack was produced, what each claim rests on, where the system and its documentation disagree, and what could not be verified. **Current-state as of 2026-08-02**, branch `additional-changes`.

## 1. Method and source precedence

The pack was written from a four-part evidence inventory built directly from the repository before any guide was drafted: (1) role groups, ACLs, record rules and SoD mechanisms; (2) lifecycle states, routes, stage gates, budget/financial-dimension behavior; (3) a reconciliation of the governing documents into current-vs-planned facts; (4) the exact UI surface (menus, buttons, portals, notification rules). Writers were required to tag material claims **[Current]**, **[Configuration-dependent]**, **[Planned]** or **[Not evidenced]**, to quote only evidenced UI labels, and to invent no thresholds, screens or names.

Where sources conflicted, precedence followed the mandated order: executable model and server-side controls → security configuration → workflow/configuration data → current-state reconciliation and decision records → procurement policy → future-state prompts. Every resolution that mattered is listed in §6.

**Sources reviewed:** all `addons/beast_proc_*` models, security files, views, seed XML and tests (spot-verified per claim); the 22 available governing docs from the assignment list; `docs/uiux/` walkthrough evidence; `odoo-infra-staging-v2/custom_vendor_portal` (identity chain). **Missing source:** `docs/SPEND_INTAKE_OPERATIONAL_ADDENDUM_EVALUATION_REQUIREMENTS.md` does not exist in the repository — its subject matter was covered from `OPERATIONAL_ADDENDUM_AUTOMATED_ESTIMATION_SPEC.md` and the implementation.

## 2. Visual identity — sampled palette

The published theme derives from `BeastProc-fav.png` (repository root), pixel-sampled with Pillow; nothing was guessed and no red/Odoo-purple substitution was made. Measured WCAG contrast for every text/background pair used is ≥ 4.5:1 (AA, normal text).

| Token | Value | Origin | Use |
|---|---|---|---|
| BEAST purple | `#952DEA` | Dominant flat purple of the wing mark / "PROC" wordmark (most frequent purple pixel) | Brand accents, section rules, cover trim |
| Deep purple | `#6219A6` | Dark end of the sampled wing gradient | Accessible text/border purple (9.5:1 on white), table headers |
| Gradient high | `#972EEC` | Light end of the sampled wing gradient | Cover kicker on near-black |
| Near-black ink | `#141418` | Logo tile ink (sampled tile pixels `#121213–#151517`; matte `#000000` behind) | Headings, body copy, cover background |
| White | `#FFFFFF` | Wordmark/rule | Content cards, text on dark |
| Lavender tint | `#F3EBFC` / border `#D9CCF2` | Derived tint of BEAST purple | Control-note callouts |
| Page / card / border / secondary | `#F7F6FA` / `#FFFFFF` / `#E3DEED` / `#5C5966` | Derived neutrals | Page furniture |
| Success / warning / error | `#1E7A3C` / `#7A5200` (ink on `#FBF3E0`) / `#B3261E` | Derived semantic colors, harmonized, non-brand | Status chips + semantic callouts only |

Status chips carry borders and text labels so meaning survives grayscale printing. White-on-primary-purple measures 5.47:1 and is used only for large/bold cover text; small text on purple always uses the deep purple or white-on-near-black instead. No repository UI token conflicted enough to matter; the workbook generator's existing `#952DEA`/`#5E1D96` accents already harmonize with the logo (noted, not reused as authority).

## 3. Persona coverage

| Persona | System group / authority | Guide | Active stages | Examples | Current-state verified | Known gaps |
|---|---|---|---|---|---|---|
| Requester | `group_role_requester` + own-record rules | [01](01_requester.md) | draft, returned loops, PO completion, observation | 3/3 | Yes | No requester-facing Confirm Completion surface (§7.2) |
| Business Approver & Dept Head (DoA) | `group_role_business_approver`; dept-head derived via matrix; `beast.doa.delegate` | [02](02_business_approver_department_head.md) | submitted, business_review, budget_check (DoA band) | 3/3 | Yes | Group-less dept-head UI experience unverified |
| Budget Approver (FP&A) | `group_role_budget_approver` | [03](03_budget_approver_fpa.md) | budget_check, transfers, closure release | 3/3 | Yes | L2 per-GL rows admin-write-only (§7.8) |
| Procurement Buyer | `group_role_buyer` | [04](04_procurement_buyer.md) | sourcing, awarded (propose/recommend), po_issued (create) | 3/3 | Yes | Deviation self-approval gap (§7.4) |
| Category Manager | `group_role_category_manager` | [05](05_category_manager.md) | draft (item requests), sourcing, bidding | 3/3 | Yes | No seeded SLA on provisional-item review |
| Head of Procurement | `group_role_head_procurement` (implies buyer) | [06](06_head_of_procurement.md) | governance across all stages | 3/3 | Yes | CEO band & E7 committee mandate are policy-only |
| Tender Administrator | `group_role_tender_admin` | [07](07_tender_administrator.md) | tendering, bidding, evaluation (constitute) | 3/3 | Yes | Response-template paradox (§6.4) |
| Bid Opener | `group_role_bid_opener` | [08](08_bid_opener.md) | evaluation (Start Evaluation, ceremonies) | 3/3 | Yes | No dedicated queue (inference) |
| Fast-Track User | `group_role_fasttrack_user` | [09](09_fasttrack_user.md) | emergency chain (8 EPA states) | 3/3 | Yes | M1 hours param unseeded; M2 ratification not modelled |
| Technical Evaluator | `group_role_technical_evaluator` + assignments | [10](10_technical_evaluator.md) | evaluation (technical) | 3/3 | Yes | Moderation variance threshold undocumented |
| Commercial Evaluator | `group_role_commercial_evaluator` + assignments | [11](11_commercial_evaluator.md) | evaluation (post-lock commercial) | 3/3 | Yes | BAFO evaluator choreography unevidenced |
| Committee Member (voting) | `beast.committee.member` row — **no group** | [12](12_committee_member.md) | evaluation (vote) | 3/3 | Yes | Replaced member's prior-score disposal unspecified |
| Committee Chair | `group_role_committee_chair` + chair row | [13](13_committee_chair.md) | evaluation (moderate, endorse, decide) | 3/3 | Yes | Chair-scoring ACL gap (§7.1) |
| Committee Secretary | `group_role_committee_secretary` + row | [14](14_committee_secretary.md) | evaluation (organise, closure pack) | 3/3 | Yes | No standing secretary delegation |
| External Reviewer | `group_role_external_reviewer` + `/reviewer/beast` | [15](15_external_reviewer.md) | evaluation (technical, portal) | 3/3 | Yes | Provisioning is manual (no code found) |
| Award Approver & Procurement Committees | `group_role_award_approver`; `group_role_procurement_committee` / `_executive_...` | [16](16_award_approver_committees.md) | awarded; subcontract bands | 3/3 | Yes | Matrix rows ship inactive (APR-001); no meeting model |
| Legal / Contract Manager | `group_role_legal_contract_manager` | [17](17_legal_contract_manager.md) | contracted; PO-change interplay | 3/3 | Yes | Work-item creation labels unevidenced |
| PO Issuer | `group_role_po_issuer` (implies buyer) | [18](18_po_issuer.md) | po_issued | 3/3 | Yes | No 3-way match; manual stage advance (§7.6) |
| Goods Receiver & Closeout | `group_role_goods_receiver` + `group_role_closeout_approver` | [19](19_goods_receiver_closeout.md) | delivered, closed | 3/3 | Yes | Closure button/authority mismatch (§7.3) |
| Vendor Performance Owner | `group_role_vendor_performance_owner` | [20](20_vendor_performance_owner.md) | delivered, closed, standing | 3/3 | Yes | 5-band ratings/tiers are planned-only |
| Vendor / Supplier Portal User | `base.group_portal` + profile→portal.vendor→user chain | [21](21_vendor_portal_user.md) | bidding, acknowledgements, delivery | 3/3 | Yes | Invitation deep-link token dormant (§7.5) |
| Exception Authority (Overrider) | `group_role_overrider` — Python gate only | [22](22_exception_authority_overrider.md) | exception lane | 3/3 | Yes | Cannot see Override Log menu; ACL breadth (§7.7) |
| Guardian (Compliance) | `group_role_guardian` + `beast.guardian.rule` named users | [23](23_guardian_compliance.md) | oversight lane | 3/3 | Yes | — |
| Auditor | `group_role_auditor` | [24](24_auditor.md) | read-only assurance | 3/3 | Yes | Platform read rides shared `beast_user` ACLs |
| System / Config Administrator | `group_beast_admin` | [25](25_system_administrator.md) | configuration, SOD-07 maker-checker | 3/3 | Yes | Role-assignment scope fields inert |

**Groups without a standalone guide (mapping explained in the [Index](README.md)):** `group_beast_user` (technical baseline), the Procurement Committee pair (covered in guide 16), `group_role_closeout_approver` (guide 19), `group_role_external_reviewer` (guide 15), `group_role_overrider` (guide 22). The role seed file's "22 canonical roles" comment undercounts the 24 declared role groups; all 24 plus the two base groups are accounted for.

## 4. Stage coverage

Full detail lives in the [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md); this is the accountability summary. Evidence sources: seeded workflow data + stage-gate code (evidence file 02), navigation/buttons (04), security (01).

| Lifecycle stage | Accountable role(s) | Supporting role(s) | Guides | Evidence source |
|---|---|---|---|---|
| draft | Requester | Category Manager, Buyer | [01](01_requester.md), [05](05_category_manager.md) | PR model + Buy flow views |
| submitted | Business Approver (stage owner) | Buyer/HoP (advance button) | [02](02_business_approver_department_head.md), [04](04_procurement_buyer.md) | Workflow seed; PR views |
| business_review | Business Approver / Dept Head | Requester (returns) | [02](02_business_approver_department_head.md) | Matrix resolution + approval bridge |
| budget_check (+DoA band) | Budget Approver (FP&A) | Dept Head (band), HoP (deadlock) | [03](03_budget_approver_fpa.md), [02](02_business_approver_department_head.md) | Budget engine + matrix |
| approved (auto) | Buyer (nominal) | — | [04](04_procurement_buyer.md) | `auto_advance` stage seed |
| sourcing | Buyer | CM, HoP, Guardian | [04](04_procurement_buyer.md)–[06](06_head_of_procurement.md) | Sourcing case model + gates |
| tendering | Tender Administrator | Buyer, HoP, Vendor | [07](07_tender_administrator.md) | Tender model + release gate |
| bidding | Tender Administrator | Vendor, CM | [07](07_tender_administrator.md), [21](21_vendor_portal_user.md) | Portal + submission states |
| evaluation | Committee Chair | Bid Opener, evaluators, members, secretary, external reviewer, Tender Admin | [08](08_bid_opener.md), [10](10_technical_evaluator.md)–[15](15_external_reviewer.md) | Evaluation/committee models |
| awarded | Award Approver (matrix) | Buyer, Chair, HoP, Procurement Committees | [16](16_award_approver_committees.md) | Award chain + matrix |
| contracted | Legal / Contract Manager | Buyer, Vendor | [17](17_legal_contract_manager.md) | Contract index + gates |
| po_issued | PO Issuer | Buyer, Vendor, Business Approver/Requester | [18](18_po_issuer.md) | `button_confirm` invariant |
| delivered | Goods Receiver | Buyer, VPO, Vendor | [19](19_goods_receiver_closeout.md), [20](20_vendor_performance_owner.md) | Receipt/NCR models |
| closed | Closeout Approver | Buyer, VPO, FP&A | [19](19_goods_receiver_closeout.md) | Closure model + authority |

Loop states (`returned`, `rejected`, `cancelled`) are owned by the Requester with the refusing approver as trigger — see the matrix. The event chain (BEAST.PR-EVENT) is live database configuration, not a repo seed; its stage roster is explicitly **[Not evidenced]** and readers are pointed at ZWFD01.

## 5. Current-vs-target guardrails applied

The following were treated as **planned/policy-only and never described as live** (proving docs in parentheses): the five-workspace Command Center redesign (88-to-5 design prompt — only the ZHOME tile page exists), Knowledge Center articles, supplier-package headers workstream, M1–M5 emergency gate set beyond what ships (M2 committee ratification not modelled), vendor tiers and 5-band ratings, CEO approval band, E7 >SAR 100k committee mandate + waiver record, vendor auto-suspension, `is_price` flag on seeded C1, P4 and merge-to-staging items (TOTAL_AGREED / POLICY_FIT / KC handoff / live-cycle ledger). Retired/superseded content kept out: survey-based tendering, the standalone `doa_approval` stage, same-GL-only transfer rule (superseded by the governed cross-GL class).

## 6. Material conflicts and resolutions

1. **Combined weights 60/40 vs 70,30 seed.** `beast_proc_evaluation/data/evaluation_data.xml` seeds `beast_evaluation.combined_weights = 70,30` (noupdate), while the frozen policy constant and R7 reseed ledger say 60/40; `noupdate` explains how both can be true (existing DBs keep whatever they hold). Guides state 60/40 as the governed default, note the shipped seed fires the `EVA-WEIGHTS-DEVIATION` guardian audit until aligned, and note released tenders rank by their frozen per-tender snapshot. **Action item:** align the seed or reseed deployments.
2. **"Start Business Review" ownership.** Stage owner group = Business Approver (task + 16h SLA) but the advance button is view-gated to Buyer/HoP/admin. Both facts documented (guides 02/04, matrix).
3. **Award chain "requester acceptance".** The assignment's wording implies a requester/BU acceptance step; none exists. Implemented chain: propose → recommend (Buyer; non-lowest requires justification, THR-001) → endorse (Chair) → matrix approval. Requester is notified (NTF-107) only. Tagged **[Not evidenced]** wherever the policy idea is mentioned.
4. **Response-template paradox.** The template layer is described as retired/frozen in the reconciliation docs, yet a published template remains a hard tender-release precondition and hosts the price-token check. Guides teach both truths (template required; typed cost sheet is the bid vehicle).
5. **Sourcing value bands.** Shipped SOURCING.ROUTES seed (≤100k / ≤500k / ≤2M) diverges from policy bands (100k / 500k / 1M). Guides quote "the configured value band" and flag the divergence.
6. **Addendum terminology.** Canon: the *typed* structured form is the **Operational Addendum** (event requirements vehicle); the formal *tender addendum* is the released-content change path and can only extend the deadline. The glossary carries the canon; guides were checked against it.
7. **Evidence-pack self-corrections during writing:** `po_change.py:241` is a 24-working-hour Legal SLA *task* on coordinated PO cancellation, not an authority gate (guide 17 corrected); receipt/tender/fasttrack statusbars show subsets of their model states (glossaries list full sets); the evaluation one-per-tender constraint claim was internally inconsistent and was not asserted anywhere.

## 7. Product findings surfaced by this documentation pass

These are honest system findings the guides describe as-is; each may deserve a ticket:

1. **Chair scoring ACL gap (confirmed in code).** The chair is a voting role and sees **My Scoring**, but `beast_proc_evaluation/security/ir.model.access.csv:32` grants the chair group read-only on `beast.evaluation.score` — a chair holding only the chair group cannot persist a score. Score create rights exist only for technical/commercial evaluators and external reviewers.
2. **Requester PO-completion mismatch.** Server-side the requester (business owner) is authorized to confirm completion (`po_control.py:1195–1210`), but the button is view-gated to Business Approver/admin and PO menus exclude requesters — no requester-facing path exists.
3. **Closure button/authority mismatch (two independent confirmations).** **Close Procurement File** is visible to Buyer/HoP/admin but the server gate (`closure.approve`) defaults to the Closeout Approver: the authorized role may not see the button; the roles who see it are refused.
4. **Route-deviation self-approval.** `sourcing_case.py:840–914` requires deviation authority to confirm but has no maker/checker separation — the documenter of a deviation can approve it.
5. **Dormant vendor deep-link token.** `beast.vendor.invitation.token` is generated for "invitation e-mails" but no controller consumes it; all portal access is session-authenticated. Guides never present token links as a way in.
6. **`contracted → po_issued → delivered` has no programmatic driver.** PR banner advance in the execution phase is manual; guides teach the PO-control state as operational truth.
7. **Override log ACL breadth.** `beast.override.log` grants create to every internal user; the sanctioned Python gate (`record()`: role + reason, guardian-flagged) is the real control, and model `write()` always raises — but direct RPC `create()` is not ACL-blocked. Hardening candidate.
8. **L2 per-GL dimension rows are admin-write-only** while FP&A owns the content — FP&A routes changes through the administrator.
9. **SOD-03 is declaratory.** The technical-evaluator commercial blackout is enforced by record rules + ACLs; no runtime `check_action('SUB-COMMERCIAL-ACCESS')` call site exists.
10. **All approval-matrix template rows ship inactive** — every approval stage raises APR-001 until a deployment activates rows. Prominently flagged in guides 02/03/16.

## 8. Assumption / unverified register

Claims kept vague or tagged **[Not evidenced]** in the guides: internal committee-member provisioning practice (granting the matching evaluator group); moderation routing of chair-approved corrections; BAFO evaluator-side choreography; disposal of a replaced member's prior scores; moderation variance threshold value; secretary envelope visibility (absent from the full-access rule — described as outside remit); external-reviewer provisioning and moderation surface; chair-delegate UI label (mechanism verified, button not); "D10 declaration" screen label; dedicated Bid-Opener queue (absence inferred); bid submission states `validated`/`rejected` (declared, no writer — "reserved"); PC/EPC convening/minutes (no meeting model); contract work-item creation labels; Juro map read path; vendor self-service user delegation; vendor-facing NCR page; subcontract-declaration portal entry point; NCR close exact gated transition; dimension-override wizard's PR-state availability; role-assignment scope fields (inert); event-chain stage roster; operational-addendum gate location for call-offs; SLAs beyond the seeded 16h business-review value.

## 9. Validation results

- **Structure:** all 25 role guides contain the complete A–J section set in order and exactly three worked examples with the mandated scenario shapes (scripted check, pass). The three shared references (matrix, scenarios, glossary) and index are complete.
- **Consistency:** one inconsistency found and fixed — guides 16–18 initially printed the retired `doa_approval` stage inside the lifecycle strip (asterisked); aligned to the evidenced 14-stage strip. Terminology spot-checks against the glossary canon (operational vs tender addendum, tender vs festival event) pass.
- **Links:** 963 relative links checked; the only dead target during the build was this report itself (written last). Re-checked after completion: all links resolve.
- **`git diff --check`:** clean (no whitespace errors) on the created documentation.
- **Published output:** every Markdown file renders to `published/*.html` via `tools/build_role_guides_html.py` (python-markdown; shared stylesheet `published/assets/beastproc.css`; logo asset copied unmodified). Checks: no external assets (self-contained + local CSS/logo only), tables wrapped in scrollable containers (no horizontal page overflow at narrow widths), `thead` repeats across printed pages, A4 `@page` rules with print-safe margins, headings keep-with-next, link URLs printed after anchors in print CSS, WCAG AA contrast per §2, chips/callouts carry borders + text labels for grayscale. **PDF edition produced** (revision 2026-08-03): all 30 documents exported to A4 PDFs under `pdf/` via headless Chromium (Playwright `page.pdf`, print CSS honored — 396 pages); regenerate after content changes by re-running the export. DOCX remains unproduced (no reliable tooling; not requested).
- **Fictional-content check:** examples are marked fictional; no real person names (escalations are by role), no live tokens/credentials, no supplier-sensitive data.

## 9a. Revision 2026-08-03 — visual layer and plain-language pass

The reader-facing pack (README, matrix, scenarios, glossary, all 25 role guides) was revised for readability on 2026-08-03:

- **Figures:** every role guide's section B carries a per-role "where you act" lifecycle map; section F opens with topic diagrams (routes, envelopes/opening ceremony, budget signature matching, committee structure, approval resolution, corporate-vs-event, vendor journey, delivery-to-closeout, oversight lane). All figures are generated by `tools/make_role_guide_figures.py` from the sampled palette; labels are plain-language and grayscale-safe.
- **Plain language:** technical identifiers were removed from the reader-facing files — model names, XML IDs, seed rule IDs (SOD-nn), notification rule IDs (NTF-1xx), audit event names, parameter keys, file paths, branch names, and the bracketed evidence tags. Caveats are now plain sentences ("your site's settings decide this"); stage names use human labels (Draft, Submitted, Business Review, Budget Check, Approved, Sourcing, Tendering, Bidding, Evaluation, Award, Contract, Purchase Order, Delivery, Closed). Controls and warnings kept their full strength; only their wording changed.
- **What readers still see verbatim:** on-screen refusal codes introduced gently (APR-001, FD-001, BUD-001, TND-001, THR-001, QUO-001, ATT-001, CTR-001, COST-001), literal menu/button captions (including ones that embed codes, e.g. "Submit for DoA Approval"), the five clearance verdict words, portal entry addresses in the vendor/reviewer guides, and — in the Auditor guide only — the Audit Center action codes, because that audience filters by them on screen.
- **Screenshots:** 11 real captures of the running demo system (Playwright against `beast_dev`, individually verified, no fabrication) are embedded in the guides' navigation sections under a "What it looks like" heading; `published/assets/screens/MANIFEST.md` records each capture, the record shown, and the six screens that could not be rendered cleanly and were therefore not shipped.
- **This report intentionally stays technical.** The traceability the guides no longer carry (rule IDs, audit event names, parameter keys, policy clause numbers, branch provenance `additional-changes`, SHA-256 as the sealing algorithm, the BVE-* validation labels, the "22 canonical roles vs 24 declared" seed-comment discrepancy, workflow definition names BEAST.PR / BEAST.PR-EVENT) lives here and in the repository evidence.
- Residual consistency notes accepted as-is: THR-001 is mentioned in some guides and described wordlessly in others (both match the on-screen message); Z-screen codes are kept where they are part of quoted menu labels and omitted elsewhere; the concrete "at least 3" quorum number appears in examples with generic wording in normative text.

## 10. Known documentation gaps

- Screenshots are not included (the assignment forbids fabrication; capture targets exist in `docs/uiux/` for a future pass).
- The event-chain (BEAST.PR-EVENT) guide content is limited to what the repo + decision records prove; a follow-up after inspecting the live workflow definition would let guides 01/02/09 state the event stage bar concretely.
- SLA/escalation columns are sparse because only the business-review 16h SLA is seeded; deployments defining more SLAs should regenerate stage tables.
- The missing source document (§1) and the ten product findings (§7) are the recommended follow-up list for the product team.

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
