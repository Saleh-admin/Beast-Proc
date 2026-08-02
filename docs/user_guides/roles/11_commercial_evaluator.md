# BEAST PROC Role Guide — Commercial Evaluator

## A. Guide identity

- **Role:** Commercial Evaluator — the specialist who scores the commercial merit of qualified bids (price competitiveness, terms, local content, pricing clarity, value-add) after the sealed commercial envelopes are ceremonially opened.
- **System group mapping:** `beast_proc_core.group_role_commercial_evaluator` (implies the baseline `beast_proc_core.group_beast_user`). **[Current]** The group grants the evaluation screens and the right to *create* score records and ranking lines; what you score is driven by **assignment rows** (`beast.evaluation.assignment`) generated from your committee membership.
- **Audience:** business users appointed to commercial evaluation committees (procurement, finance, contract specialists). No system-administration knowledge assumed.
- **Purpose:** when your scoring window opens (and why it stays shut until then), how to score commercial criteria correctly, how price scoring works today, and how the combined ranking is formed.
- **Current-state as of 2026-08-02.** Describes the `additional-changes` branch state. **[Configuration-dependent]** items can be tuned by your administrator; **[Planned]** items are not live.
- **Related roles/aliases:** "commercial committee member", "pricing evaluator". Closely related guides: [Technical Evaluator](10_technical_evaluator.md), [Committee Member (Voting)](12_committee_member.md), [Committee Chair](13_committee_chair.md), [Bid Opener](08_bid_opener.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from the first business need to final closure as **one controlled record**: a requester raises a Purchase Request (PR), the system routes it through business and budget approvals, procurement selects a sourcing route, vendors bid, evaluators and committees judge the bids, an award is approved, a contract and Purchase Order (PO) follow, goods or services are received, and the file is closed. Every decision is taken in-system with a recorded reason, producing a complete, append-only audit trail — nothing decisive happens by email or spreadsheet.

The platform is **configuration-driven**: stages, approval bands (approval matrix and Delegation of Authority — DoA), sourcing routes and evaluation templates are all resolved from governed configuration rather than hard-coded names. Segregation of duties (SoD) runs automatically: requesters never approve their own requests, the tender preparer never opens bids, and commercial data stays sealed until the technical evaluation is locked — the sequencing rule that shapes your whole role.

A typical corporate PR travels this backbone (event-context PRs run a variant workflow, and routes can skip stages) **[Configuration-dependent]**:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as the correction/exit loops. DoA is an approval-time authority resolution, not a separate stage. **[Current]**

Record types you will meet: the **PR** (the business need); the **sourcing case** (procurement's execution record); the **tender** (`beast.tender.event` — the RFQ/RFP/tender exercise; distinct from a business **Event** such as Soundstorm) with sealed **technical** and **commercial envelopes** per bidder; the **evaluation** (assignments, scores, moderation, ranking) — your workplace; then **award**, **contract**, **PO**, **receipt**, **closeout**. Requests carry either **corporate (Business Unit — BU)** or **event** context; event tenders additionally carry an operational addendum whose internally-estimated cost feeds the price comparison.

For you specifically: BEAST PROC enforces the envelope order — administrative, then technical, then a recorded qualification confirmation, and only then commercial, for qualified bidders only. Your scores are independent (you cannot see colleagues' in-progress scores), immutable once saved, and combined with the technical result under a governed weighting to produce the ranking. Working in-system is what makes the commercial outcome defensible to bidders, auditors and management.

## C. Role definition

- **Mission:** score the commercial criteria of every qualified bid independently and with reasons, so a transparent combined ranking can be computed.
- **Authority / decision rights:** the 0–100 score on **your own assigned commercial criteria** for qualified bidders, with a mandatory reason; you may also run **Compute Ranking** on the evaluation. **[Current]** You do not decide qualification (technical side), the opening (Bid Openers), or the award (buyer → chair → DoA chain).
- **Required inputs:** opened commercial envelope content and structured cost sheets of **qualified** bidders; the commercial criteria and weights; where relevant, the Anticipated True Cost figures produced by the internal estimate.
- **Outputs / evidence:** immutable `beast.evaluation.score` rows (score + reason, evidence for extreme scores) and, where you run it, computed ranking lines with a recorded calculation basis. **[Current]**
- **Visibility:** your own assignments and scores; opened commercial content of qualified bidders; ranking lines once technical is locked. Other evaluators' scores become visible only when the evaluation is `completed`/`locked` — this **own-scores-only rule applies to commercial evaluators symmetrically with technical evaluators** (it was added after a live finding that the commercial group initially had no such rule and could read everything its access rights allowed). **[Current]**
- **Restricted info:** non-qualified bidders' commercial envelopes — sealed forever, never opened for anyone **[Current]**; in-progress scores of other members; internal Event Operational Pricelists are not readable by evaluators (you receive the resulting cost figures through the evaluation, not the rate cards). **[Current]**
- **Never do:** score before the commercial opening; attempt to view a non-qualified bidder's prices; overwrite any saved score (yours or others' — the change path is chair-requested moderation resolved by the original evaluator, SOD-04); communicate with bidders directly; approve or rank by email.
- **SoD boundaries:** you cannot be the PR's requester on the committee (excluded at constitution **[Current]**, tied to the SOD-REQ-APPROVE switch **[Configuration-dependent]**); score overwriting is barred (SOD-04); the opening ceremony that unlocks your work is dual-controlled by Bid Openers and barred to the tender preparer (SOD-02) — you have no part in it.
- **Upstream handoff to you:** the chair's **Lock Technical**, the Tender Administrator's **Confirm Qualified**, and the Bid Openers' **Authorize Opening** + **Open Commercial Envelopes** ceremony. Only after all of these does commercial scoring material exist for you. **[Current]**
- **Downstream handoff from you:** completed commercial scores feed **Compute Ranking**; the chair/tender admin then **Complete** and **Lock (Final)** the evaluation; the buyer builds the award recommendation on the locked result.
- **Delegation/backup:** none for scores — they are personal. If you cannot serve or have a conflict of interest, declare it; a conflict-free **alternate** replaces you (append-only membership). **[Current]**

## D. My work and navigation

1. **Task / notification** — stage tasks and in-app notifications under **My Notifications**; personal tasks in **My Role Workspace** (**Claim**/**Complete**). **[Current]**
2. **Menu path** — **BEAST PROC ▸ Evaluation ▸ My Scoring** is your worklist (visible to technical/commercial evaluators, committee chairs and admins). The wider **Evaluation** menu (including **Evaluation Center** and **Committee Reviews**) is visible to evaluation-side roles. **[Current]**
3. **From the evaluation form** — the **My Scoring** button opens the same scoring session; **Compute Ranking** appears on the evaluation for chairs, tender admins and commercial evaluators. **[Current]**
4. **Portal alternative** — `/reviewer/beast` (**My Reviews**) lists any assignments you hold and accepts scores with the same server-side guards. **[Current]**

Finding a record: **Evaluation ▸ Evaluation Center**, filter by tender reference (`TND/…`) or PR reference. Until the opening ceremony has run, there is simply nothing commercial to read — the envelopes are sealed records, not hidden menus. Menu visibility is never authorization: all of the above is enforced by server-side access rights and record rules.

> **Control note:** your scoring window has two locks in front of it — the technical lock and the dual-control commercial opening. Neither can be waived, reordered, nor performed by you. **[Current]**

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| evaluation `in_progress` (pre-lock) | You are a constituted committee member; COI must be declared before any access | **Declare** COI on your member row; wait | COI is personal and mandatory for all members before constitution (protected invariant) | COI declaration (audited) | Committee Chair / Tender Admin | Conflicted member replaced by alternate | — |
| evaluation `in_progress` (post-opening) | Technical locked, qualified set confirmed, commercial envelopes opened by ceremony | Score every assigned commercial criterion × qualified bidder via **My Scoring** | 0–100; mandatory reason; evidence for extreme scores (defaults <20/>95) **[Configuration-dependent]**; own assignments only | Immutable score rows + `EVA-SCORE` audit | You → chair/tender admin | Chair opens moderation → returns to you to resolve | Stage-task SLA on Sun–Thu calendar **[Configuration-dependent]** |
| evaluation `moderation` | Chair requested moderation, or variance triggered it | **Resolve (append revision)** on your own score | Only the original evaluator resolves (SOD-04) | Moderation resolved + revision row | Chair | — | Chair follows up |
| ranking | All commercial scores in | Optionally run **Compute Ranking** (also available to chair/tender admin) | Requires technical locked + commercial opened; calculation basis recorded per line | Ranking lines (60/40 combined) | Chair / Tender Admin (**Complete**, **Lock (Final)**) | Recompute after moderation | — |
| evaluation `completed`/`locked` | Closure | Observe | — | All scores visible to members | Buyer (award chain) | — | — |

**Not applicable to this role:** `draft` through `bidding` on the PR spine (requester, approvers, FP&A, buyer, tender admin, vendors); the technical scoring and technical lock; **Confirm Qualified**; the opening ceremony itself; award, contract, PO, delivery, closeout. Direct and framework routes generate no evaluation at all, so they never reach you.

## F. Step-by-step operating guide

### F.1 Accept appointment and declare COI

1. **Trigger:** you are added to the commercial committee for a tender.
2. **Where:** the committee record (Evaluation ▸ Committee Reviews or via your notification).
3. **Review:** tender scope, bidder list, your independence from every bidder.
4. **Control checks:** constitution is impossible until **all** members declare COI (protected invariant); quorum is at least 3; exactly one chair and one secretary; the PR requester cannot sit on the committee; external members cannot sit on a commercial committee at all. **[Current]**
5. **Action:** press the **Declare** COI button on your own row — the declaration is personal; only you (or an administrator) can make it. **[Current]**
6. **Reason/evidence:** declare any conflict honestly; a conflicted member is deactivated and a conflict-free alternate substituted (append-only membership).
7. **System result:** audited declaration; committee becomes `constituted` when composition rules pass.
8. **Next owner:** Tender Administrator / Chair (**Constitute**).
9. **Done when:** your row shows declared and the committee is `constituted`.

### F.2 Wait for your window to open (know the gates)

1. **Trigger:** evaluation started (Bid Opener presses **Start Evaluation**); assignments are generated for every voting member × non-price criterion of their committee's kind × bidder. **[Current]**
2. **What must happen before you can score commercially:**
   - all technical scoring finishes and the chair sets **Lock Technical**;
   - the Tender Administrator records **Confirm Qualified** — the recorded set of bidders at/above the technical floor (default **70/100**; the high-value seeded template uses 75) **[Configuration-dependent]**;
   - a Bid Opener performs **Authorize Opening**, and a **different** Bid Opener performs **Open Commercial Envelopes** — dual control; neither may be the tender preparer; seals are cryptographically verified; any mismatch aborts the ceremony. **[Current]**
3. **Control checks:** until then, your **My Scoring** worklist has no scoreable commercial content, and ranking lines are hidden. Do not seek pricing through side channels — envelope-access attempts are guardian-audited.
4. **Done when:** the evaluation shows commercial content opened for the qualified bidders and your assignments become actionable.

### F.3 Score commercial criteria

1. **Trigger:** commercial opening completed; your worklist is live.
2. **Where:** **BEAST PROC ▸ Evaluation ▸ My Scoring** (or the evaluation's **My Scoring** button, or `/reviewer/beast`).
3. **Review:** each qualified bidder's opened commercial envelope and structured cost sheet; the commercial criteria. On the standard scorecard: **C1 Price 60 · C2 Terms 10 · C3 Saudization/local content 10 · C4 Pricing clarity 10 · C5 Value-add 10** (weights sum to 100). **[Configuration-dependent]** (seeded Standard Tender Scorecard; the actual template is per tender).
4. **How price is scored today:** the engine can auto-score a criterion flagged as the price criterion, using the price ratio `lowest price / this bidder's price × 100`; when a tender has **no** committee-scored commercial criteria it falls back to price-only scoring. **[Current]** However, the seeded C1 on the standard scorecard is **not** flagged as the price criterion — on the live reference tender C1 was scored manually by the committee, and flagging C1 for auto-scoring is an **open policy ruling**. **[Planned]** Until that ruling lands, expect to score C1 yourself against the Anticipated True Cost comparison (Total Quoted Cost + internally estimated operational cost) rather than assume the system fills it. **[Current]**
5. **Control checks:** own assignments only; own-scores-only visibility until completion (symmetric rule — commercial evaluators see only their own scores until `completed`/`locked`). **[Current]**
6. **Action:** enter score (0–100) + **mandatory reason** per line; save.
7. **Reason/evidence:** reason required on every score (ATT-001 otherwise); extreme scores (defaults <20/>95) need attached evidence. **[Configuration-dependent]**
8. **System result:** create-only score rows (no overwrite path), `EVA-SCORE` audit attribution.
9. **Next owner:** you until your list is finished; then ranking.
10. **Correction:** mistakes go through chair-requested **moderation**, resolved by you with an appended revision — never an edit.
11. **Done when:** every assigned commercial criterion is scored with a reason for every qualified bidder.

### F.4 Compute (or verify) the ranking

1. **Trigger:** all commercial scores in.
2. **Where:** the evaluation form — **Compute Ranking** (available to committee chair, tender admin and commercial evaluators). **[Current]**
3. **Review before pressing:** completeness of scores; the price basis. Price precedence used by the engine: a manual override if recorded → the cost sheet's Anticipated True Cost (fingerprint-verified; tampering raises a guardian alert) → the configured price field. FX conversions are audited, and every ranking line must carry a recorded **calculation basis**. **[Current]**
4. **The combination:** final ranking = technical score and commercial score combined at the governed weighting. Policy fixes this at **60% technical / 40% commercial**, and the tender's weights are snapshot-frozen at release. **[Current]** Be aware of one honest wrinkle: the module's shipped default parameter seeds **70,30**, so on a freshly seeded system a guardian deviation alert (`EVA-WEIGHTS-DEVIATION`) fires at every tender release until the administrator aligns the parameter to the policy value 60,40. **[Configuration-dependent]** The frozen per-tender snapshot is what the ranking actually uses; committee weights never override the final ratio. **[Current]**
5. **System result:** ranking lines per bidder; non-qualified bidders rank 0 and their commercial content remains sealed. **[Current]**
6. **Next owner:** chair/tender admin — **Complete**, then **Lock (Final)**; then the buyer's award proposal.
7. **Done when:** ranking lines exist with calculation bases and the evaluation is completed and locked.

## G. Decision guide

| Situation | Decide | How |
|---|---|---|
| Bid's commercial terms strong / weak on an assigned criterion | Score high / low with reason | Anchor to the opened envelope and cost sheet, not negotiation hopes |
| Pricing is ambiguous (blank cells, "included elsewhere") | Do not treat blank as zero — blank never means zero **[Current]** | Score C4 (pricing clarity) accordingly; route clarification needs to the Tender Administrator |
| Price looks abnormally low/high | Score C1 on the recorded comparison basis; extreme scores need evidence | Raise abnormality to the chair; disqualification is a committee/chair matter |
| You suspect a cost-sheet figure changed after submission | Stop and report | Fingerprints are verified at ranking; tampering triggers a guardian alert — report to the chair/Tender Administrator |
| A saved score is wrong | Chair-requested moderation, resolved by you | Never edit; append a revision |
| Asked to score before the opening ceremony | Refuse | The gates (technical lock → confirm qualified → dual-control opening) cannot be re-ordered |
| Technical vs commercial boundary question | Anything about *how much* and *on what terms* is yours; *what and how well* was closed at technical lock | Do not re-litigate technical merit through commercial scores |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the IT BU (corporate context) runs an RFQ for network switches; three vendors bid; two pass the technical floor. You are on the commercial committee.

**Starting state:** evaluation `in_progress`, technical locked, **Confirm Qualified** recorded (2 bidders), commercial envelopes just opened by the two Bid Openers.

**Your actions:**
1. COI declared earlier at constitution.
2. Open **My Scoring**: assignments for C-criteria × 2 qualified bidders.
3. Score C1 from the price comparison (manually — no auto-score flag on the live scorecard **[Current]**), C2–C5 from the opened terms, each with a reason.
4. Run **Compute Ranking**; check each line has its calculation basis; combined at the tender's frozen weighting.

**BU/event context:** corporate — no operational addendum or event dimensions.
**Route + why:** RFQ per the configured value band. **[Configuration-dependent]**
**Input/output artifacts:** in — opened commercial envelopes, cost data; out — score rows, ranking lines.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Chair | **Lock Technical** | Tender Administrator | `technical_locked` |
| Tender Administrator | **Confirm Qualified** (2 of 3) | Bid Openers | qualified set recorded |
| Bid Opener A / B | **Authorize Opening** / **Open Commercial Envelopes** | You | commercial opened |
| You | C-scores + **Compute Ranking** | Chair | ranking computed |
| Chair / Tender Admin | **Complete** → **Lock (Final)** | Buyer | evaluation `locked` |

**Exception/correction loop:** you scored C2 for the wrong bidder (mixed up tabs). Chair opens moderation; you **Resolve (append revision)** with the corrected judgment; ranking is recomputed.
**Confidentiality & SoD:** the eliminated third bidder's prices were never opened and never will be; your scores were invisible to colleagues until lock.
**Final result:** the top-ranked bidder proceeds to award recommendation.
**Common mistake + recovery:** treating a blank line item as a zero price. Blank is never zero — score pricing clarity down, and flag the ambiguity to the chair; if a score already assumed zero, request moderation.

### Example 2 — Event framework call-off

**Scenario facts:** a Soundstorm event PR mixes a line covered by a catering MSA (executed as a framework call-off) and an uncovered AV-support line that goes RFQ. Only the RFQ package has an evaluation; you serve on its commercial committee.

**Starting state:** call-off package completed without any evaluation (call-offs skip competition, invitations and evaluation only — never budget, DoA, or PO controls **[Current]**); the RFQ package's tender has closed submissions.

**Your actions:**
1. Recognize the call-off package never involves you — coverage validation and ceiling checks replaced competition there.
2. On the RFQ package: after technical lock, qualification confirmation and the opening ceremony, score C1–C5 for the qualified bidders. The event context means bidders also filled an operational addendum; the internally estimated operational cost is included in the **Anticipated True Cost** feeding the price comparison — you see the resulting figures on the evaluation, not the confidential internal rate cards. **[Current]**
3. Compute ranking; hand off to the chair.

**BU/event context:** event — Event dimension, operational addendum, internal estimation involved.
**Route + why:** framework_calloff for covered scope; RFQ for the rest. **[Current]**
**Input/output artifacts:** in — opened envelopes + true-cost figures; out — scores, ranking lines.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off confirmed under coverage | PO Issuer | covered line executed, no evaluation |
| Bid Openers | Dual-control opening (RFQ package) | You | commercial opened |
| You | C-scores + ranking | Chair | ranking computed |
| Chair | **Complete** / **Lock (Final)** | Buyer | evaluation `locked` |

**Exception/correction loop:** one bidder marked several items "separately priced" that duplicate internally estimated scope. You flag the double-count risk to the chair; the clarification runs through the tender's governed Q&A; your C4 score reflects the ambiguity as bid.
**Confidentiality & SoD:** internal rate cards never visible to you; MSA rates not your input; requester not on the committee.
**Final result:** covered line delivered under the MSA; RFQ line awarded on the combined 60/40 ranking (per the tender's frozen weights).
**Common mistake + recovery:** comparing bidders on quoted price alone when operational cost differs. The comparison basis is Anticipated True Cost where present — if you scored on the wrong basis, request moderation and re-score.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a staging and rigging requirement escalates from RFQ to a formal **tender** after re-assessment above the band; five bidders; two committees (technical approving, commercial); three bidders qualify at the raised floor of 75 on the high-value template. **[Configuration-dependent]**

**Starting state:** technical locked; **Confirm Qualified** recorded (3 of 5); dual-control opening executed with seal verification — one submission's hash mismatched at first attempt, the ceremony aborted with a guardian alert, and was re-run after investigation confirmed a stale copy, not tampering.

**Your actions:**
1. COI declared at constitution; one colleague was replaced by an alternate over a conflict.
2. Score C1–C5 × 3 qualified bidders from the opened envelopes and verified cost sheets. C1 is scored manually against the Anticipated True Cost comparison (auto-scored C1 is an open ruling, not live **[Planned]**).
3. A BAFO (best-and-final-offer) round is opened by the buyer after a tie signal — when revised offers land, you re-score the affected commercial criteria on the new figures as directed by the chair.
4. Run **Compute Ranking**; verify FX conversions were audited and each line carries its calculation basis.
5. Observe downstream: committee votes, chair endorsement, award chain; once `locked`, all scores become visible to members.

**BU/event context:** corporate, multi-package, high value.
**Route + why:** tender — value band plus approved deviation from the earlier RFQ recommendation. **[Configuration-dependent]**
**Input/output artifacts:** in — opened envelopes, cost sheets, BAFO responses; out — scores, revision rows, ranking lines.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | **Confirm Qualified** (3 of 5) | Bid Openers | qualified set recorded |
| Bid Opener A / B | Ceremony (seal verified; one abort + re-run, guardian-audited) | You | commercial opened |
| Buyer | **Open BAFO Round** | Vendors → You | revised offers scored |
| You | C-scores + **Compute Ranking** | Chair | ranking (60/40 per frozen snapshot) |
| Committee → Chair | Vote → **Endorse** | Buyer → DoA | award chain begins |

**Exception/correction loop:** the aborted opening above — never worked around; the ceremony either verifies every seal or stops. Your scoring simply waited.
**Confidentiality & SoD:** two eliminated bidders' commercial envelopes sealed forever; preparer ≠ authorizer ≠ opener; your scores immutable; requester excluded.
**Final result:** award recommended to the top combined score; a non-lowest recommendation downstream would require documented justification — visible to you only as context.
**Common mistake + recovery:** re-scoring old offers after a BAFO round against pre-BAFO prices. Score the round the chair designates; if mixed up, moderation + revision rows correct the record transparently.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **My Scoring** shows nothing scoreable | Technical not locked, qualification not confirmed, or opening ceremony not run | Check the evaluation's flags/state; ask the chair or Tender Administrator for status | Chair / Tender Admin / Bid Opener | Never seek prices outside the opened record |
| Cannot see another member's scores | Own-scores-only rule until `completed`/`locked` (symmetric for commercial evaluators) **[Current]** | Wait for completion | — | Independence is the control |
| Save refused — missing reason (ATT-001) | Reason is mandatory on every score | Add the reason | You | — |
| Save refused — evidence required | Extreme score outside the configured bounds (defaults 20/95) **[Configuration-dependent]** | Attach evidence | You | Don't shade the score to dodge evidence |
| Cannot edit a saved score | Scores are create-only; SOD-04 bars overwriting | Chair-requested moderation; you resolve with a revision | You + Chair | Never ask an admin to edit |
| **Compute Ranking** refused | Technical not locked or commercial not opened, or a ranking line lacks a calculation basis | Complete the prerequisites; record the basis | You / Chair | — |
| Guardian alert `EVA-WEIGHTS-DEVIATION` at release | Tender weights differ from 60,40 — including the out-of-the-box seed of 70,30 on a fresh system **[Configuration-dependent]** | Administrator aligns `combined_weights` to the policy 60,40; the tender's frozen snapshot governs the ranking | System Administrator / Head of Procurement | The deviation is flagged, not hidden — never suppress it |
| Guardian alert `SEC-COSTSHEET-TAMPER` at ranking | Cost-sheet fingerprint mismatch | Stop; investigation by Tender Administrator/Guardian | Guardian / Tender Admin | Never rank on unverified figures |
| A non-qualified bidder's prices requested (e.g. by a stakeholder) | Misunderstanding of the sealed-forever rule | Decline and explain: non-qualified commercial envelopes are never opened | You | No exceptions exist |
| C1 expected to auto-fill but didn't | Auto-scored price criterion requires the price flag; seeded C1 is not flagged — open ruling **[Planned]** | Score C1 manually on the recorded comparison basis | You | — |

## J. Checklists and quick reference

**Start of task**
- [ ] COI declared; committee `constituted`
- [ ] Technical locked; **Confirm Qualified** recorded; commercial opening executed
- [ ] My assignments visible in **My Scoring**
- [ ] I know the tender's frozen weights and price basis

**Before saving each score**
- [ ] Qualified bidder, my assignment, opened content only
- [ ] Score 0–100 + written reason
- [ ] Evidence attached for extreme scores **[Configuration-dependent]**
- [ ] Blank prices treated as blank, never zero

**Before/after Compute Ranking**
- [ ] All commercial scores in
- [ ] Price basis correct (override → Anticipated True Cost → configured price field)
- [ ] Every ranking line has a calculation basis; FX audited
- [ ] Non-qualified bidders rank 0, envelopes untouched

**Confidentiality / SoD**
- [ ] No commercial data touched before the ceremony
- [ ] No score overwritten — moderation only (SOD-04)
- [ ] I am not the requester; no undeclared conflict
- [ ] No bidder contact outside governed Q&A

**Status glossary (role-relevant)**
| Status | Meaning |
|---|---|
| `technical_locked` (flag) | Technical judgment frozen — your gate 1 |
| confirmed qualified | Recorded set allowed into commercial — gate 2 |
| commercial opened | Ceremony done — your window is open |
| `moderation` | A score is being revisited via the governed loop |
| `completed` / `locked` | Ranking final; all scores visible to members |
| BAFO round `open`/`closed` | Best-and-final offers in flight / done |

**Escalation contacts (by role):** scoring and moderation → **Committee Chair**; qualification, clarifications, tender content → **Tender Administrator**; opening ceremony status → **Bid Opener**; weights/parameter deviations and tamper alerts → **Guardian** and **Head of Procurement**; access issues → **System Administrator**.

**Links:** [Technical Evaluator](10_technical_evaluator.md) · [Committee Member (Voting)](12_committee_member.md) · [Committee Chair](13_committee_chair.md) · [Bid Opener](08_bid_opener.md) · [Tender Administrator](07_tender_administrator.md) · [Award Approver & Procurement Committees](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
