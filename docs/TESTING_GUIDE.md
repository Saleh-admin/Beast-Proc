# BEAST PROC — Structured Testing Guide

How the platform is wired, how each configuration surface works, and a
scripted test plan: configuration first, then the transaction flows.

- **URL:** http://localhost:8069 — **database:** `beast_dev`
- **Logins that already exist:** `admin` / `admin` (wears Requester, Buyer and
  Head of Procurement hats), `beast_demo_approver` / `Demo!2026`
  (Business + Budget + Award Approver), `beast_demo_approver2` / `Demo!2026`
  (Business Approver).
- Everything below is reachable from the **BEAST PROC** app in the main menu.

---

## Part 1 — The mental model (read this first)

Every transaction (PR, tender, award, contract, PO…) is driven by the same
five configuration layers. If you understand these, every screen makes sense:

| Layer | Configured at | What it decides |
|---|---|---|
| **Workflow** (`ZWF01`) | Configuration ▸ Workflows | The ordered stages a document passes through, who owns each stage, which stages are approvals, which are PROTECTED (can never be skipped), and each stage's SLA hours |
| **Approval Matrix / DoA** (`ZAPR01`) | Configuration ▸ Approval Matrix | WHO must approve at an approval stage — by value band (SAR), context (corporate/event), category, risk; and HOW (single / sequential / parallel / quorum) |
| **SoD rules** (`ZSOD01`) | Configuration ▸ Segregation of Duties | Hard conflicts that are always blocked (approve your own PR, open your own bid, etc.) — 8 rules seeded |
| **Notifications & SLA** (`ZSLA01`) | Configuration ▸ SLA & Notifications | Which event fires which notification to whom (21 rules seeded, NTF-101…121); SLA reminders/escalations run through `beast.task` |
| **Roles** (`ZUSR01`) | Configuration ▸ Role Assignments | Which of the 22 canonical roles a user holds (effective-dated; syncs Odoo groups) |

The engine behind it: when a document is submitted, a **workflow instance**
starts and moves the record stage by stage. At each `is_approval` stage the
**approvals bridge** resolves the matrix and opens an approval ticket —
role-pool tickets must be **Claimed** before Approve appears. Every action
writes an **audit event** (Audit Center, `ZAUD01`). Every stage owner gets a
**task** with an SLA (My Role Workspace).

---

## Part 2 — Configuration: what each surface does & how to test it

Work through these top-to-bottom as `admin`. Items marked **SEEDED** already
have data on a fresh DB; items marked **YOU CREATE** must exist before the
flow tests.

### 2.1 Role Assignments (ZUSR01) — YOU CREATE
Configuration ▸ Role Assignments. Assign each role to a user with optional
effective dates; saving syncs the Odoo security group.

**Test:** create one user per persona (Settings ▸ Users, then assign roles
here) so SoD tests are realistic. Recommended minimum set:

| Login suggestion | Roles |
|---|---|
| `req.user` | Requester |
| (exists) `beast_demo_approver` | Business / Budget / Award Approver |
| (exists) `beast_demo_approver2` | Business Approver (second pool member) |
| `buyer.user` | Procurement Buyer |
| `head.user` | Head of Procurement |
| `tender.admin` | Tender Administrator, Bid Opener |
| `tech.eval` | Technical Evaluator |
| `comm.eval` | Commercial Evaluator |
| `chair.user` | Committee Chairperson |
| `legal.user` | Legal / Contract Manager |
| `po.issuer` | PO Issuer |
| `receiver.user` | Goods Receiver |
| `guardian1`, `guardian2` | BEAST PROC Guardian |
| `ft.user` | Emergency Fast Track User |
| `closeout.user` | Closeout Approver |
| `vpo.user` | Vendor Performance Owner |
| `audit.user` | Auditor |

**Expected:** removing an assignment (or letting it expire) removes the group;
the user loses the corresponding menus/buttons.

### 2.2 Workflows (ZWF01) — SEEDED
Configuration ▸ Workflows. The PR lifecycle `BEAST.PR` ships with 14 stages
(submitted → business_review → budget_check → doa_approval → approved →
sourcing → tendering → evaluation → awarded → contracted → po_issued →
delivered → closed).

**Test:** open `BEAST.PR`, check each stage's `owner group`, `is_approval`,
`SLA hours`, `protected` flags. Change an SLA (e.g. business_review to 2h)
and verify a newly submitted PR's stage task carries the new deadline.
**Do not** reorder stages mid-test — definitions apply to new instances.

### 2.3 Approval Matrix (ZAPR01) — SEEDED + demo rows
14 template rows across business_review / budget_check / doa_approval /
awarded, banded low/mid/high. The demo seeder added: business_review
100k–500k → Business Approver **role pool** (single), ≥500k → **sequential
named** approver1 then approver2.

**Test matrix behaviour with three PRs:**
- PR ~150k SAR → business_review opens ONE pool ticket; both demo approvers
  see **Claim**; after one claims, only they see **Approve** (this is the
  Playwright-validated behaviour).
- PR ~600k SAR → sequential: approver1 must approve first, then approver2's
  ticket opens.
- Edit a band (e.g. lower a threshold) and confirm the next PR resolves
  differently. Use the **alternate approver** fields (alt user + date range)
  to test vacation coverage.

### 2.4 Policy & Thresholds / Configuration Versions (ZCFG01 / ZPOL01) — SEEDED
Config rules live inside **versions** with a maker/checker lifecycle:
draft → validated → simulated → under_review → approved → published →
superseded. Published rules are immutable — change = new version.

**Test:** open the seeded sourcing routes version; try editing a published
rule (must refuse). Create a new version, change a value band, walk it
through validate → simulate → submit review → approve → publish. Try
publishing a version you authored yourself with the same user (SOD-08 blocks
config maker publishing own). Use **Compare to Previous** (rule diff
ADDED/REMOVED/CHANGED) and **Export Package** (JSON + checksum → controlled
document).

### 2.5 Configuration Simulator — read-only
Configuration ▸ Configuration Simulator (T-code ZSIM01, admin only). Enter a
hypothetical transaction (model, amount, context, department) and it shows:
resolved stages/owners, matrix outcome + actual approver users, FD
dimensions/rules, SoD pairs, notification rules, T-code access — without
creating anything. **Test:** simulate the same amounts as 2.3 and confirm the
preview matches what the real PRs then do. Each run writes a CONFIG-SIMULATE
audit event.

### 2.6 Segregation of Duties (ZSOD01) — SEEDED
8 rules (SOD-01…08). You don't configure much here; you **verify** them in
the flow tests: self-approval (SOD-01), clearing your own budget (SOD-02),
opening your own bid (SOD-03), technical evaluator seeing commercial
envelope (SOD-04), buyer sole-award (SOD-06), FT user as sole guardian
(SOD-07), config maker publishing own version (SOD-08).

### 2.7 SLA & Notifications (ZSLA01) — SEEDED
21 rules. Each has: trigger code (e.g. `WF-ENTER:business_review`), channel
(in-app/email/both), recipient mode (stage owner / requester / role /
approvers), template. **Test:** submit a PR and check **My Notifications**
for the requester and the stage owner; deactivate a rule and confirm the
notification stops. SLA reminder/escalation parameters:
`beast_core.sla_reminder_hours` (4) and `beast_core.sla_escalation_hours`
(8); the SLA clock uses the company's **BEAST SLA Calendar** (Settings ▸
Companies — set a Sun–Thu calendar to test working-hours math).

### 2.8 Financial Dimensions — MoF (ZMOF01) — SEEDED
Configuration ▸ Financial Dimensions. 10 dimensions (L1 Cost Center … L10
Sub-Event). Each has a **source mode**: `odoo` (native analytic), `fd_master`
or `crosswalk` (external code → analytic account mapping with COST-001
fallback on unknown codes). Rule layers: L1/L3 custom rules, L2 = standard
GL analytic defaults. **Test:** the **Simulate** action with a sample PR
line; switch a dimension to crosswalk mode, add a mapping, and confirm
resolution; feed an unknown external code → expect the COST-001 error and
the **Request Config Fix** action (admin task + FD-CONFIG-FIX audit).

### 2.9 Budget (ZBUD01 + Budget menu) — YOU CREATE the period
Two halves:
- **Configuration ▸ ZBUD01** (`beast.budget.version`): fiscal-year budget
  version with **lines** (the funds). States draft → active. Opening a
  period is a configuration event. **You must create an active version with
  lines covering your test department/dimensions before PRs can clear
  budget.** (The demo seeder created some.)
- **Budget menu**: availability view, fund reservations (ZFUND01), the
  Clear Budget wizard, external confirmations.

Key parameters (Settings ▸ Technical ▸ System Parameters):
`beast_budget.mode` = `external` (default: FP&A confirms against an external
source; set to `odoo` to test native checking), `beast_budget.external_evidence_required`,
`beast_budget.reservation_validity_days`. **Test:** PR within budget →
verdict banner green + reservation created; PR exceeding available → blocked
with the color-coded availability shown; clear budget as FP&A (not as the
requester — SOD-02).

### 2.10 Guardian Rules — YOU CREATE
Fast Track & Oversight ▸ Guardian Rules. Each rule: 1–3 named Guardian-role
users, scope note, **ack_mode** (`any` one / designated `lead` / `all`),
optional lead guardian, per-rule **ack SLA hours** (overrides the global
4h `beast_fasttrack.guardian_ack_sla_hours`). **Test:** create one rule with
guardian1+guardian2; try ack_mode `lead` without picking a lead (refused),
pick an outsider as lead (refused), pick guardian1 (accepted). Constraint:
max 3 guardians.

### 2.11 Other config surfaces (spot-check)
- **T-Code Registry** — 40 codes; access checks audit refusals (BP-SEC-001).
- **Error Codes** — 12 seeded; every refusal you'll see references one.
- **Juro Status Map** (Contracts menu, admin) — 8 rows mapping Juro states.
- **Budget Validation Policy** — 9 seeded rows.
- **Vendor KPI Templates** (Vendors menu) — publish → locked on first use.
- **Smart question sets** — resolved by category/context/company at PR
  submit for catalogue items that mandate a questionnaire.
- **Semantic datasets / Report catalogue** (Reporting) — 34 definitions,
  15 datasets; every execution is logged (Report Execution Log, auditor).

### 2.12 Parameter cheat-sheet (Settings ▸ Technical ▸ System Parameters)
| Key | Default | Effect |
|---|---|---|
| `beast_evaluation.tech_pass_threshold` | 70 | Technical pass mark |
| `beast_evaluation.combined_weights` | 70,30 | Tech/commercial weighting |
| `beast_evaluation.variance_tolerance` | 25 | Auto-flag score outliers at tech lock |
| `beast_evaluation.vote_attachment_required` | False | Committee vote evidence mandate |
| `beast_vendor.low_score_threshold` | 60 | Auto-opens improvement plan |
| `beast_vendor.extreme_low / extreme_high` | 20 / 95 | Extreme scores need evidence |
| `beast_contract.formal_triggers` | 5M SAR / 12 months | Formal contract mandate |
| `beast_contract.notice_days` | 90 | Notice-window Legal task |
| `beast_po.amendment_tolerance_pct` | 10 | PO change materiality |
| `beast_delivery.aging_days` | 90 | Closure aging |
| `beast_fasttrack.approval_sla_hours` | 8 | FT approval SLA |
| `beast_pr.allow_free_lines` | False | Non-catalogue PR lines |

---

## Part 3 — Scenario A: the happy-path end-to-end flow

Run this once, slowly, switching users as indicated. Watch three things at
every step: the **journey rail / next-action banner** on the record, the new
row in **Audit Center**, and the tasks/notifications for the next owner.

**A1. Create the PR** — as `req.user` (Requester), Purchase Requests ▸
Create PR (ZPR01). Pick catalogue items (Catalogue Workbench has seeded
items), amount ~150,000 SAR, corporate context, fill the mandated financial
dimensions. Expected: checklist panel + DoA preview render on the form.

**A2. Submit** — Submit button. Expected: state `submitted` → auto-advance
to `business_review`; a version snapshot is taken (append-only PR versions);
banner explains intake; requester gets NTF confirmation.

**A3. Business review (pool claim)** — as `beast_demo_approver` AND
`beast_demo_approver2`: both see **Claim** on the approval ticket (My Role
Workspace or the PR's Approvals). One claims → only they see
**Approve/Refuse**; the other lost the ticket. Approve.

**A4. Budget check** — as FP&A (`beast_demo_approver` holds Budget
Approver). Budget verdict pops up with color-coded availability. Clear
budget (external mode: record the external confirmation; attach evidence if
the mandate parameter is on). Expected: fund reservation created (ZFUND01),
state advances to `doa_approval`.

**A5. DoA approval** — matrix-resolved approver(s) approve. At 150k this is
the single pool rule; at ≥500k it would be sequential.

**A6. Sourcing** — as `buyer.user`. PR state `sourcing`; open the Sourcing
Case: intake → **Assess Route** (the seeded config rules band by value:
direct_low / rfq / rfp / tender) → Confirm Route → Complete Strategy. For
this scenario force the **tender** route (or use a high-value PR).
Enforced: the PR cannot leave Sourcing until the strategy is APPROVED;
approving a competitive strategy **auto-creates the draft tender event**
on the case and opens the Tender Administrator's task.

**A7. Tender** — as `tender.admin`, Tendering ▸ Tender Monitor (ZTND01).
Open the auto-created tender event (or create one from the case).
Enforced: on rfq/rfp/tender routes the PR cannot leave Tendering until
this tender's submissions are CLOSED and sealed, and cannot leave
Evaluation until the evaluation completes AND the committee closes —
trying to advance early shows the TND-001 refusal naming what's missing.
Before release you must: attach the
tender pack document (mandate), invite ≥ the minimum vendor count (Invite
wizard — dedupes by email/VAT and auto-starts provisional onboarding for
new vendors), set technical threshold/weights. Approve Release → **Release**
(thresholds and weights freeze into the release hash). Then: vendors submit
bids (ZBID01 — submit → validate → **seal**; the seal is a hash), Close
Submissions → Start Evaluation.

**A8. Evaluation** — Evaluation Center (ZEVAL01):
1. As `tech.eval`: technical scoring per criterion → chair locks technical
   (**Lock Technical**). Outlier scores beyond the 25% variance tolerance
   are auto-flagged for moderation.
2. **Dual control:** one user **Authorize Opening**, a DIFFERENT user
   **Open Commercial** (same user = refused). Each bid's seal is re-verified
   at opening — a mismatch aborts with SUB-SEAL-MISMATCH.
3. Compute Ranking (70/30 combined, FX-converted prices if bids are in
   other currencies) — the commercial comparison grid renders.
4. Committee (Committees menu): constitute, members vote (attach evidence if
   the mandate is on; conditions/return votes spawn evidence-blocked buyer
   tasks), chair endorses. Complete → Lock. Distribute the **closure pack**
   (recipients logged: sent / first access / acknowledgement).

**A9. Award** — Award Center (ZAWD01) as `buyer.user` then approvers:
Propose (or **Propose Lowest**) → Recommend (refused while committee
follow-up tasks are open) → Endorse (chair) → Submit for Approval →
matrix approval. Awarding anyone but the lowest bidder gets a guardian
flag on the audit trail.

**A10. Contract** — Contract Register (ZCTR01) as `legal.user`. Operating
mode `juro` by default (simulation on, so **Simulate Juro Signature**
works); to test the external path set mode `external` and use **Confirm
External Signature** (needs reference + signed copy, legal-entity match).
Reviewer sign-offs (finance/tax/HSE/infosec) gate signature. Signed →
Active. Coverage validation feeds the PO gate.

**A11. PO** — PO Readiness & Issuance (ZPO01) as `po.issuer`:
**Run Readiness** → 10 checklist rows (AWARD, GATE, BUDGET, VENDOR,
DIMENSIONS, PRICE, DATES, TAX, CAPEX, NO_BLOCKERS) must all pass →
Create PO → **Issue** (only the PO Issuer role can — protected invariant;
there is NO approval cycle on the PO itself) → vendor **Acknowledge**
(accept with mobilization date; clarify/reject spawns a buyer task).

**A12. Delivery & closure** — as `receiver.user`: Delivery Tracking
(ZDEL01) activate the plan; Goods Receipt (ZGRN01) submit receipt →
**Certify** (updates PO open balances; capex lines demand asset
references). Business owner **Confirm Completion**, then as
`closeout.user`: Procurement Closure — checklist (invoices per policy, no
open tasks, no open changes, scorecard if mandated) → **Close** (only the
Closeout Approver role; record archives; vendor scorecard + VPO task spawn).

**A13. Verify the trail** — as `audit.user`: Audit Center shows the whole
story; ZHOME Command Center KPIs moved (committed spend, open POs, SLA
compliance); Reporting Center runs (each run appears in the Execution Log).

---

## Part 4 — Scenario B–J: control & exception tests

Each of these validates a control. Run after (or interleaved with) Scenario A.

**B. Targeted return & resubmission.** At any approval, **Refuse** with
flagged lines + instruction. Expected: PR parks in state `returned` (not
bounced to draft), the requester sees exactly which lines and why, corrects,
resubmits → the SAME workflow instance resumes at the stage it left, and
the approval re-resolves against the corrected amounts (raise a line above
500k on resubmit → the sequential rule kicks in).

**C. SoD violations.** Try to approve your own PR (SOD-01), clear budget on
your own PR (SOD-02), open a bid you prepared (SOD-03), score commercial as
the technical evaluator (SOD-04). All must refuse with the SOD error code
and land in the audit trail.

**D. Budget block.** PR exceeding available funds → blocked with
availability shown. Then top up the budget line (or use Clear Budget with
an override where allowed) and proceed.

**E. Fast Track + Guardian oversight.** As `ft.user`, Fast Track &
Oversight ▸ Emergency Fast Track: create against the in-flight PR
(justification, declaration, evidence document, target stage, expiry).
1. **Simulate Route** first — read-only preview marks each stage
   done/SKIPPED/TARGET and shows **PROTECTED — engine refuses** if the jump
   crosses a protected stage.
2. Submit → Head approves (self-approval refused). On approval the
   **original route snapshot** freezes onto the record and one alert per
   guardian fans out (per-rule ack SLA).
3. Acknowledge as guardians and watch `guardian_ack_satisfied` per the
   rule's ack_mode: `any` = first ack; `all` = both; `lead` = only the
   lead's ack counts.
4. **Execute Skip** — refused across protected stages, works otherwise.
   An exception-register entry auto-opens; fill its structured fields
   (category / root cause / remediation / target date) at review. Let one
   FT expire → post-use review state.

**F. PO change control.** PO Change Control menu: raise a change, **Assess**
→ it classifies (administrative / material / fundamental / cancellation)
across 6 impact domains (budget, contract, award, sourcing, DoA, vendor
qualification). Execute: material → PR return + contract amendment;
fundamental → spawns a new PR copy; cancellation → releases reservations,
Legal task, control cancelled.

**G. No-award / re-award.** On an award: **No Award** (Head role + reason,
guardian-flagged), then **Re-award** the same tender — the one-live-award
constraint permits it because the first is in `no_award`.

**H. Non-conformance.** Reject a receipt → NCR: vendor responds → correction
→ re-inspection → accept/escalate/close.

**I. Vendor performance.** Score a vendor below 60 → improvement plan
auto-opens; activate needs dated actions + vendor acknowledgement; review
outcomes (resolved restores classification only with no open actions;
escalate = guardian audit + Head task, never auto-restricts). Extreme
scores (<20 / >95) demand evidence. Only VPO can change classification.

**J. Master data & access requests.** Master Data Requests: duplicate-check
→ business → FP&A → publish. Access Requests: grant/revoke drives who may
raise PRs against a department/cost center — a non-listed requester's PR
submit is refused.

---

## Part 5 — Suggested order (test days)

1. **Day 1 — Configuration:** Part 2 top-to-bottom (roles → workflows →
   matrix → config versions → simulator → budget period → guardian rule).
   Exit criterion: the Config Simulator's preview matches your intent for
   150k / 600k corporate PRs.
2. **Day 2 — Happy path:** Scenario A end-to-end with user switching.
3. **Day 3 — Controls:** Scenarios B, C, D (returns, SoD, budget).
4. **Day 4 — Oversight & exceptions:** E, F, G (fast track, PO change,
   no-award).
5. **Day 5 — Periphery:** H, I, J + reporting/dashboard/audit review.

Log anything odd with: what user, what T-code/screen, what you clicked, the
error code shown (every refusal carries one, e.g. APR-001, COST-001,
SOD-xx, BP-SEC-001) — the code pinpoints the control that fired.
