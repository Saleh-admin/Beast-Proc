# BEAST PROC Role Guide — Commercial Evaluator

## A. Guide identity

- **Role:** Commercial Evaluator — the specialist who scores the commercial merit of qualified bids (price competitiveness, terms, local content, pricing clarity, value-add) after the sealed commercial envelopes are ceremonially opened.
- **System group mapping:** your access role in the system is called **Commercial Evaluator**. An administrator assigns it. The role opens the evaluation screens and lets you record scores and ranking lines. What you actually score comes from your committee membership: the system creates a personal scoring assignment for each bidder and criterion.
- **Audience:** business users appointed to commercial evaluation committees (procurement, finance, contract specialists). No system-administration knowledge assumed.
- **Purpose:** when your scoring window opens (and why it stays shut until then), how to score commercial criteria correctly, how price scoring works today, and how the combined ranking is formed.
- **Current-state as of 2026-08-02.** Where your site's settings decide a behaviour, this guide says so — check with your administrator. Anything not yet available is called out as planned.
- **Related roles/aliases:** "commercial committee member", "pricing evaluator". Closely related guides: [Technical Evaluator](10_technical_evaluator.md), [Committee Member (Voting)](12_committee_member.md), [Committee Chair](13_committee_chair.md), [Bid Opener](08_bid_opener.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from first need to final closure as **one controlled record**. A requester raises a Purchase Request (PR — the formal record of a business need). The system routes it through business and budget approvals. Procurement picks a sourcing route. Vendors bid. Evaluators and committees judge the bids. An award is approved, a contract and Purchase Order (PO) follow, goods or services arrive, and the file closes. Every decision is taken in-system with a recorded reason — nothing decisive happens by email or spreadsheet, and history is never deleted.

The platform is driven by configuration, not fixed names. Your site's settings decide the stages, the approval bands (who may approve at each value — the approval authority), the sourcing routes and the scoring templates. No-conflict rules — the system never lets one person hold both sides of a sensitive step — run automatically: requesters never approve their own requests, the tender preparer never opens bids, and commercial data stays sealed until the technical evaluation is locked. That sequencing rule shapes your whole role.

A typical corporate request travels this path (event requests run a variant, and some routes skip stages — your site's settings decide):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Commercial Evaluator acts across the BEAST PROC journey](published/assets/figures/lifecycle_11.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the correction and exit loops. Approval authority is checked at the moment of approval — it is not a separate stage.

Records you will meet: the **request** (the business need); the **sourcing case** (procurement's execution record); the **tender** (the RFQ/RFP/tender exercise — not a business Event such as Soundstorm) with sealed **technical** and **commercial envelopes** per bidder; the **evaluation** (assignments, scores, moderation, ranking) — your workplace; then the award, contract, purchase order, receipt and closeout. Requests carry either corporate (Business Unit — BU) or event context. Event tenders also carry an operational addendum; the internal cost estimated from it feeds the price comparison.

For you specifically: BEAST PROC enforces the envelope order — administrative, then technical, then a recorded qualification confirmation, and only then commercial, for qualified bidders only. Your scores are independent (you cannot see colleagues' in-progress scores) and permanent once saved. They combine with the technical result under a governed weighting to produce the ranking. Working in-system is what makes the commercial outcome defensible to bidders, auditors and management.

## C. Role definition

- **Mission:** score the commercial criteria of every qualified bid independently and with reasons, so a transparent combined ranking can be computed.
- **Authority / decision rights:** the 0–100 score on **your own assigned commercial criteria** for qualified bidders, with a written reason; you may also run **Compute Ranking** on the evaluation. You do not decide qualification (technical side), the opening (Bid Openers), or the award (buyer → chair → approval-authority chain).
- **Required inputs:** the opened commercial envelope content and structured cost sheets of **qualified** bidders; the commercial criteria and weights; where relevant, the Anticipated True Cost figures produced by the internal estimate.
- **Outputs / evidence:** score records that can never be changed (score + reason, evidence for extreme scores) and, where you run it, ranking lines that each carry a recorded calculation basis.
- **Visibility:** your own assignments and scores; opened commercial content of qualified bidders; ranking lines once technical is locked. Other evaluators' scores become visible only when the evaluation is completed and locked — the same own-scores-only rule that applies to technical evaluators applies to you.
- **Restricted info:** non-qualified bidders' commercial envelopes — sealed forever, never opened for anyone; in-progress scores of other members; the internal event rate cards (you receive the resulting cost figures through the evaluation, not the rate cards themselves).
- **Never do:** score before the commercial opening; try to view a non-qualified bidder's prices; overwrite any saved score, yours or others' — the only change path is a chair-requested moderation settled by the original evaluator; communicate with bidders directly; approve or rank by email.
- **No-conflict boundaries:** you cannot sit on the committee for a request you raised — the system excludes you when the committee is formed; your site's settings control this switch. Score overwriting is barred for everyone. The opening ceremony that unlocks your work needs two different Bid Openers and is barred to the tender preparer — you have no part in it.
- **Upstream handoff to you:** the chair's **Lock Technical**, the Tender Administrator's **Confirm Qualified**, and the Bid Openers' **Authorize Opening** + **Open Commercial Envelopes** ceremony. Only after all of these does commercial scoring material exist for you.
- **Downstream handoff from you:** completed commercial scores feed **Compute Ranking**; the chair or tender admin then presses **Complete** and **Lock (Final)**; the buyer builds the award recommendation on the locked result.
- **Delegation/backup:** none for scores — they are personal. If you cannot serve or have a conflict of interest, declare it; a conflict-free **alternate** replaces you. Membership changes only ever add records — history is never deleted.

## D. My work and navigation

1. **Task / notification** — stage tasks and in-app notifications under **My Notifications**; personal tasks in **My Role Workspace** (**Claim**/**Complete**).
2. **Menu path** — **BEAST PROC ▸ Evaluation ▸ My Scoring** is your worklist (visible to technical and commercial evaluators, committee chairs and admins). The wider **Evaluation** menu (including **Evaluation Center** and **Committee Reviews**) is visible to evaluation-side roles.
3. **From the evaluation form** — the **My Scoring** button opens the same scoring session; **Compute Ranking** appears on the evaluation for chairs, tender admins and commercial evaluators.
4. **Portal alternative** — the reviewer portal at /reviewer/beast (**My Reviews**) lists any assignments you hold and accepts scores with the same protections.

Finding a record: **Evaluation ▸ Evaluation Center**, filter by the tender reference number or the request reference. Until the opening ceremony has run, there is simply nothing commercial to read — the envelopes are sealed records, not hidden menus. Seeing a menu is never permission: the system checks every action on the server.

> **Control note:** your scoring window has two locks in front of it — the technical lock and the dual-control commercial opening. Neither can be waived, reordered, nor performed by you.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Evaluation in progress (before the lock) | You are a committee member; your conflict-of-interest declaration must be in before any access | **Declare** on your member row; wait | The declaration is personal and required from every member before the committee can be formed | Logged declaration | Committee Chair / Tender Admin | A conflicted member is replaced by an alternate | — |
| Evaluation in progress (after the opening) | Technical locked, qualified set confirmed, commercial envelopes opened by ceremony | Score every assigned commercial criterion × qualified bidder via **My Scoring** | Score 0–100; written reason required; evidence for extreme scores (usual bounds: below 20 or above 95 — your site can change them); own assignments only | Permanent score records, logged in the audit trail | You → chair/tender admin | The chair opens a moderation → it returns to you to settle | Tasks carry your site's configured deadline on a Sun–Thu calendar |
| Evaluation — moderation | The chair asked for a moderation, or score differences triggered one | **Resolve (append revision)** on your own score | Only the original evaluator can settle it | Moderation settled + revision record | Chair | — | Chair follows up |
| Ranking | All commercial scores in | Optionally run **Compute Ranking** (also available to the chair and tender admin) | Needs technical locked + commercial opened; a calculation basis is recorded on every line | Ranking lines (60/40 combined) | Chair / Tender Admin (**Complete**, **Lock (Final)**) | Recompute after a moderation | — |
| Evaluation completed / locked | Closure | Observe | — | All scores visible to members | Buyer (award chain) | — | — |

**Not applicable to this role:** Draft through Bidding on the request's journey (requester, approvers, FP&A, buyer, tender admin, vendors); the technical scoring and technical lock; **Confirm Qualified**; the opening ceremony itself; award, contract, purchase order, delivery, closeout. Direct and framework routes create no evaluation at all, so they never reach you.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control](published/assets/figures/fig_envelopes.svg)

*Figure — Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control.*


### F.1 Accept appointment and declare any conflict of interest

1. **Trigger:** you are added to the commercial committee for a tender.
2. **Where:** the committee record (Evaluation ▸ Committee Reviews or via your notification).
3. **Review:** the tender scope, the bidder list, and your independence from every bidder.
4. **Control checks:** the committee cannot be formed until **all** members declare. There must be at least 3 voting members, exactly one chair and one secretary. The request's requester cannot sit on the committee, and external members cannot sit on a commercial committee at all.
5. **Action:** press the **Declare** button on your own row — the declaration is personal; only you (or an administrator) can make it.
6. **Reason/evidence:** declare any conflict honestly; a conflicted member is deactivated and a conflict-free alternate substituted. History is never deleted.
7. **System result:** your declaration is logged; the committee is formed when the composition rules pass.
8. **Next owner:** Tender Administrator / Chair (**Constitute**).
9. **Done when:** your row shows declared and the committee shows constituted.

### F.2 Wait for your window to open (know the gates)

1. **Trigger:** the evaluation starts (the Bid Opener presses **Start Evaluation**); assignments are generated for every voting member × criterion of their committee's kind × bidder.
2. **What must happen before you can score commercially:**
   - all technical scoring finishes and the chair sets **Lock Technical**;
   - the Tender Administrator records **Confirm Qualified** — the recorded set of bidders at or above the technical pass mark (normally 70 out of 100; the high-value standard template uses 75 — your site's settings decide the template);
   - one Bid Opener performs **Authorize Opening**, and a **different** Bid Opener performs **Open Commercial Envelopes** — dual control; neither may be the tender preparer. The system verifies every envelope seal; any mismatch stops the ceremony.
3. **Control checks:** until then, your **My Scoring** worklist has nothing commercial to score, and ranking lines are hidden. Do not seek pricing through side channels — every access attempt is logged and reported to the Guardian.
4. **Done when:** the evaluation shows commercial content opened for the qualified bidders and your assignments become actionable.

### F.3 Score commercial criteria

1. **Trigger:** the commercial opening is complete; your worklist is live.
2. **Where:** **BEAST PROC ▸ Evaluation ▸ My Scoring** (or the evaluation's **My Scoring** button, or the reviewer portal at /reviewer/beast).
3. **Review:** each qualified bidder's opened commercial envelope and structured cost sheet, and the commercial criteria. On the standard scorecard: **C1 Price 60 · C2 Terms 10 · C3 Saudization/local content 10 · C4 Pricing clarity 10 · C5 Value-add 10** (weights sum to 100). The actual template is chosen per tender — check yours.
4. **How price is scored today:** the system *can* score a criterion automatically when it is marked as the price criterion, using the price ratio (lowest price ÷ this bidder's price × 100). When a tender has no committee-scored commercial criteria at all, it falls back to price-only scoring. However, C1 on the standard scorecard is **not** marked for automatic scoring — on the live reference tender the committee scored C1 by hand, and marking C1 for automatic scoring is a policy decision that is still open. It is planned but not decided yet. Until it lands, expect to score C1 yourself against the Anticipated True Cost comparison (the quoted total plus the internally estimated operational cost) — do not assume the system fills it.
5. **Control checks:** own assignments only; you see only your own scores until the evaluation is completed and locked.
6. **Action:** enter the score (0–100) + the **required reason** per line; save.
7. **Reason/evidence:** every score needs a written reason — the system refuses the save without one (the message mentions ATT-001). Extreme scores — usually below 20 or above 95; your site can change the bounds — also need attached evidence.
8. **System result:** scores are saved once and can never be edited; each is logged in the audit trail under your name.
9. **Next owner:** you until your list is finished; then the ranking.
10. **Correction:** mistakes go through a chair-requested **moderation**, settled by you with an added revision — never an edit.
11. **Done when:** every assigned commercial criterion is scored with a reason for every qualified bidder.

### F.4 Compute (or verify) the ranking

1. **Trigger:** all commercial scores are in.
2. **Where:** the evaluation form — **Compute Ranking** (available to the committee chair, the tender admin and commercial evaluators).
3. **Review before pressing:** that scores are complete, and the price basis. The system picks the price in this order: a recorded manual override → the cost sheet's Anticipated True Cost (integrity-checked; tampering raises an alert to the Guardian) → the configured price field. Currency conversions are logged, and every ranking line must carry a recorded **calculation basis**.
4. **The combination:** the final ranking combines the technical and commercial scores at the governed weighting. Policy fixes this at **60% technical / 40% commercial**, and the tender's weights are frozen at release. One honest wrinkle: the software ships with a default of 70/30, so on a freshly installed system the Guardian is alerted to the deviation at every tender release until the administrator sets the value to the policy 60/40. The frozen per-tender snapshot is what the ranking actually uses; committee weights never override the final ratio.
5. **System result:** one ranking line per bidder; non-qualified bidders rank 0 and their commercial content stays sealed.
6. **Next owner:** chair or tender admin — **Complete**, then **Lock (Final)**; then the buyer's award proposal.
7. **Done when:** ranking lines exist with calculation bases and the evaluation is completed and locked.

## G. Decision guide

| Situation | Decide | How |
|---|---|---|
| Bid's commercial terms strong / weak on an assigned criterion | Score high / low with a reason | Anchor to the opened envelope and cost sheet, not negotiation hopes |
| Pricing is ambiguous (blank cells, "included elsewhere") | Do not treat blank as zero — blank never means zero | Score C4 (pricing clarity) accordingly; route clarification needs to the Tender Administrator |
| Price looks abnormally low or high | Score C1 on the recorded comparison basis; extreme scores need evidence | Raise the abnormality with the chair; disqualification is a committee/chair matter |
| You suspect a cost-sheet figure changed after submission | Stop and report | The system checks cost-sheet integrity at ranking and alerts the Guardian to tampering — report to the chair or Tender Administrator |
| A saved score is wrong | Chair-requested moderation, settled by you | Never edit; add a revision |
| Asked to score before the opening ceremony | Refuse | The gates (technical lock → confirm qualified → dual-control opening) cannot be reordered |
| Technical vs commercial boundary question | Anything about *how much* and *on what terms* is yours; *what and how well* was closed at the technical lock | Do not re-argue technical merit through commercial scores |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the IT BU (corporate context) runs an RFQ for network switches; three vendors bid; two pass the technical mark. You are on the commercial committee.

**Starting state:** evaluation in progress, technical locked, **Confirm Qualified** recorded (2 bidders), commercial envelopes just opened by the two Bid Openers.

**Your actions:**
1. Your conflict-of-interest declaration was made earlier, when the committee was formed.
2. Open **My Scoring**: assignments for the commercial criteria × 2 qualified bidders.
3. Score C1 from the price comparison (by hand — automatic price scoring is not switched on for the live scorecard), and C2–C5 from the opened terms, each with a reason.
4. Run **Compute Ranking**; check each line has its calculation basis; the scores combine at the tender's frozen weighting.

**BU/event context:** corporate — no operational addendum or event tags.
**Route + why:** RFQ per the configured value band — your site's settings decide the bands.
**Input/output artifacts:** in — opened commercial envelopes, cost data; out — score records, ranking lines.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Chair | **Lock Technical** | Tender Administrator | technical locked |
| Tender Administrator | **Confirm Qualified** (2 of 3) | Bid Openers | qualified set recorded |
| Bid Opener A / B | **Authorize Opening** / **Open Commercial Envelopes** | You | commercial opened |
| You | Commercial scores + **Compute Ranking** | Chair | ranking computed |
| Chair / Tender Admin | **Complete** → **Lock (Final)** | Buyer | evaluation locked |

**Exception/correction loop:** you scored C2 for the wrong bidder (mixed up tabs). The chair opens a moderation; you press **Resolve (append revision)** with the corrected judgment; the ranking is recomputed.
**Confidentiality & no-conflict rules:** the eliminated third bidder's prices were never opened and never will be; your scores were invisible to colleagues until the lock.
**Final result:** the top-ranked bidder proceeds to award recommendation.
**Common mistake + recovery:** treating a blank line item as a zero price. Blank is never zero — score pricing clarity down and flag the ambiguity to the chair; if a score already assumed zero, ask for a moderation.

### Example 2 — Event framework call-off

**Scenario facts:** a Soundstorm event request mixes a line covered by a catering framework agreement (executed as a call-off — an order under the existing agreement) and an uncovered AV-support line that goes RFQ. Only the RFQ package has an evaluation; you serve on its commercial committee.

**Starting state:** the call-off package completed without any evaluation — call-offs skip competition, invitations and evaluation only, never budget, approval-authority or purchase-order controls. The RFQ package's tender has closed submissions.

**Your actions:**
1. Recognize the call-off package never involves you — coverage checks and ceiling checks replaced competition there.
2. On the RFQ package: after the technical lock, the qualification confirmation and the opening ceremony, score C1–C5 for the qualified bidders. The event context means bidders also filled an operational addendum; the internally estimated operational cost is included in the **Anticipated True Cost** feeding the price comparison — you see the resulting figures on the evaluation, not the confidential internal rate cards.
3. Compute the ranking; hand off to the chair.

**BU/event context:** event — event tag, operational addendum, internal estimation involved.
**Route + why:** framework call-off for the covered scope; RFQ for the rest.
**Input/output artifacts:** in — opened envelopes + true-cost figures; out — scores, ranking lines.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off confirmed under coverage | PO Issuer | covered line executed, no evaluation |
| Bid Openers | Dual-control opening (RFQ package) | You | commercial opened |
| You | Commercial scores + ranking | Chair | ranking computed |
| Chair | **Complete** / **Lock (Final)** | Buyer | evaluation locked |

**Exception/correction loop:** one bidder marked several items "separately priced" that duplicate internally estimated scope. You flag the double-count risk to the chair; the clarification runs through the tender's governed Q&A; your C4 score reflects the ambiguity as bid.
**Confidentiality & no-conflict rules:** internal rate cards never visible to you; the framework's rates not your input; the requester not on the committee.
**Final result:** the covered line delivered under the framework agreement; the RFQ line awarded on the combined 60/40 ranking (per the tender's frozen weights).
**Common mistake + recovery:** comparing bidders on quoted price alone when operational cost differs. The comparison basis is Anticipated True Cost where present — if you scored on the wrong basis, ask for a moderation and re-score.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a staging and rigging requirement escalates from RFQ to a formal **tender** after re-assessment above the value band; five bidders; two committees (technical — approving — and commercial); three bidders qualify at the raised pass mark of 75 on the high-value template (your site's settings decide the template).

**Starting state:** technical locked; **Confirm Qualified** recorded (3 of 5); the dual-control opening ran with seal checks — one submission's seal did not match at the first attempt, the ceremony stopped and the Guardian was alerted, and it was re-run after investigation confirmed a stale copy, not tampering.

**Your actions:**
1. Your conflict-of-interest declaration was made at formation; one colleague was replaced by an alternate over a conflict.
2. Score C1–C5 × 3 qualified bidders from the opened envelopes and verified cost sheets. Score C1 by hand against the Anticipated True Cost comparison — automatic price scoring is a policy decision still open, not live.
3. The buyer opens a best-and-final-offer (BAFO) round after a tie signal — when revised offers land, you re-score the affected commercial criteria on the new figures, as directed by the chair.
4. Run **Compute Ranking**; check that currency conversions were logged and each line carries its calculation basis.
5. Observe downstream: committee votes, chair endorsement, award chain. Once the evaluation is locked, all scores become visible to members.

**BU/event context:** corporate, multi-package, high value.
**Route + why:** tender — value band plus an approved, documented deviation from the earlier RFQ recommendation.
**Input/output artifacts:** in — opened envelopes, cost sheets, best-and-final responses; out — scores, revision records, ranking lines.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | **Confirm Qualified** (3 of 5) | Bid Openers | qualified set recorded |
| Bid Opener A / B | Ceremony (seals verified; one stop + re-run, logged) | You | commercial opened |
| Buyer | **Open BAFO Round** | Vendors → You | revised offers scored |
| You | Commercial scores + **Compute Ranking** | Chair | ranking (60/40 per the frozen snapshot) |
| Committee → Chair | Vote → **Endorse** | Buyer → approval authority | award chain begins |

**Exception/correction loop:** the stopped opening above — never worked around. The ceremony either verifies every seal or stops. Your scoring simply waited.
**Confidentiality & no-conflict rules:** two eliminated bidders' commercial envelopes sealed forever; preparer, authorizer and opener are three different people; your scores permanent; the requester excluded.
**Final result:** award recommended to the top combined score; a non-lowest recommendation downstream would need documented justification — visible to you only as context.
**Common mistake + recovery:** re-scoring old offers against pre-round prices after a best-and-final round. Score the round the chair designates; if mixed up, a moderation and revision records correct the record transparently.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **My Scoring** shows nothing scoreable | Technical not locked, qualification not confirmed, or the opening ceremony has not run | Check the evaluation's status; ask the chair or Tender Administrator | Chair / Tender Admin / Bid Opener | Never seek prices outside the opened record |
| Cannot see another member's scores | You only see your own scores until the evaluation is completed and locked | Wait for completion | — | Independence is the control |
| Save refused — missing reason (the message mentions ATT-001) | A written reason is required on every score | Add the reason | You | — |
| Save refused — evidence required | The score is outside the extreme-score bounds (usually below 20 or above 95 — your site can change them) | Attach evidence | You | Don't shade the score to dodge evidence |
| Cannot edit a saved score | Scores are saved once and never editable | Chair-requested moderation; you settle it with a revision | You + Chair | Never ask an admin to edit |
| **Compute Ranking** refused | Technical not locked or commercial not opened, or a ranking line lacks a calculation basis | Complete the prerequisites; record the basis | You / Chair | — |
| A weights-deviation alert fires at tender release | The tender's weights differ from the policy 60/40 — including the out-of-the-box default of 70/30 on a fresh system | The administrator sets the weighting to the policy 60/40; the tender's frozen snapshot governs the ranking | System Administrator / Head of Procurement | The deviation is flagged, not hidden — never suppress it |
| A cost-sheet tampering alert fires at ranking | A cost sheet failed its integrity check | Stop; the Tender Administrator and Guardian investigate | Guardian / Tender Admin | Never rank on unverified figures |
| A non-qualified bidder's prices are requested (e.g. by a stakeholder) | Misunderstanding of the sealed-forever rule | Decline and explain: non-qualified commercial envelopes are never opened | You | No exceptions exist |
| C1 expected to fill automatically but didn't | Automatic price scoring needs the price mark on the criterion; the standard C1 is not marked — the policy decision is still open | Score C1 by hand on the recorded comparison basis | You | — |

## J. Checklists and quick reference

**Start of task**
- [ ] Conflict-of-interest status declared; committee formed
- [ ] Technical locked; **Confirm Qualified** recorded; commercial opening done
- [ ] My assignments visible in **My Scoring**
- [ ] I know the tender's frozen weights and price basis

**Before saving each score**
- [ ] Qualified bidder, my assignment, opened content only
- [ ] Score 0–100 + written reason
- [ ] Evidence attached for extreme scores (your site sets the bounds)
- [ ] Blank prices treated as blank, never zero

**Before/after Compute Ranking**
- [ ] All commercial scores in
- [ ] Price basis correct (override → Anticipated True Cost → configured price field)
- [ ] Every ranking line has a calculation basis; currency conversions logged
- [ ] Non-qualified bidders rank 0, envelopes untouched

**Confidentiality / no-conflict rules**
- [ ] No commercial data touched before the ceremony
- [ ] No score overwritten — moderation only
- [ ] I am not the requester; no undeclared conflict
- [ ] No bidder contact outside the governed Q&A

**Status glossary (role-relevant)**
| Status | Meaning |
|---|---|
| Technical locked | Technical judgment frozen — your gate 1 |
| Confirmed qualified | The recorded set allowed into commercial — gate 2 |
| Commercial opened | Ceremony done — your window is open |
| Moderation | A score is being revisited via the governed loop |
| Completed / locked | Ranking final; all scores visible to members |
| BAFO round open / closed | Best-and-final offers in flight / done |

**Escalation contacts (by role):** scoring and moderation → **Committee Chair**; qualification, clarifications, tender content → **Tender Administrator**; opening ceremony status → **Bid Opener**; weighting deviations and tamper alerts → **Guardian** and **Head of Procurement**; access issues → **System Administrator**.

**Links:** [Technical Evaluator](10_technical_evaluator.md) · [Committee Member (Voting)](12_committee_member.md) · [Committee Chair](13_committee_chair.md) · [Bid Opener](08_bid_opener.md) · [Tender Administrator](07_tender_administrator.md) · [Award Approver & Procurement Committees](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
