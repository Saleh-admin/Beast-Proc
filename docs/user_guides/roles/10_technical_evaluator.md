# BEAST PROC Role Guide — Technical Evaluator

## A. Guide identity

- **Role:** Technical Evaluator — a subject-matter expert who independently scores the technical merit of vendor bids in a tender or quotation exercise.
- **System group mapping:** your access role in the system is called **Technical Evaluator**. An administrator assigns it. The role opens the evaluation screens and lets you record scores. What you actually score comes from your committee membership: the system creates a personal scoring assignment for each bidder and criterion. The role alone gives you no work.
- **Audience:** business users appointed to technical evaluation committees (engineering, operations, HSE, event production, IT and similar specialists). No system-administration knowledge assumed.
- **Purpose:** how technical evaluation work reaches you, how to score correctly, what you may and may not see, and how corrections work.
- **Current-state as of 2026-08-02.** Where your site's settings decide a behaviour, this guide says so — check with your administrator. Anything not yet available is called out as planned.
- **Related roles/aliases:** "technical committee member", "technical reviewer", "SME evaluator". Closely related guides: [Committee Member (Voting)](12_committee_member.md), [Committee Chair](13_committee_chair.md), [Commercial Evaluator](11_commercial_evaluator.md), [External Reviewer](15_external_reviewer.md) (external specialists who score through a separate portal).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from first need to final closure as **one controlled record**. A requester raises a Purchase Request (PR — the formal record of a business need). The system routes it through business and budget approvals. Procurement picks a sourcing route. Vendors bid. Evaluators and committees judge the bids. An award is approved, a contract and Purchase Order (PO) follow, goods or services arrive, and the file closes. Nothing important happens by email or in side spreadsheets — every decision is taken in the system with the reason recorded, so disputes can be settled from the record.

The platform is driven by configuration, not fixed names. Your site's settings decide which stages a request passes through, who can approve at each value (the approval authority), which sourcing route applies, and which scoring template governs the evaluation. No-conflict rules — the system never lets one person hold both sides of a sensitive step — run automatically: a requester can never approve their own request, a tender preparer can never open bids, and — the rule that defines your role — a technical evaluator can never see commercial data before the technical evaluation is locked.

A typical corporate request travels this path (event requests run a variant, and some routes skip stages — your site's settings decide):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Technical Evaluator acts across the BEAST PROC journey](published/assets/figures/lifecycle_10.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the correction and exit loops. Approval authority is checked at the moment of approval, inside the approval stages — it is not a separate stage.

Know the records you will meet. The **request** is the requester's need. A **sourcing case** is procurement's execution record. A **tender** (the RFQ/RFP/tender exercise — not a business Event like Soundstorm) collects sealed vendor bids in separate **technical** and **commercial envelopes**. The **evaluation** is where you work: assignments, scores, moderation, ranking. The award, contract, purchase order, receipt and closeout follow downstream. Requests are either corporate (Business Unit — BU) or event context; event requests also carry an operational addendum and event tags, but your scoring duties are the same in both.

For you specifically: BEAST PROC exists to make technical judgment **independent, sealed and permanent**. You score alone — you cannot see colleagues' scores while scoring. You never see prices. Once a score is saved, the only way to revise it is a governed moderation loop that comes back to you. Acting in-system is not bureaucracy — it is what makes your judgment defensible when a losing vendor challenges the result.

## C. Role definition

- **Mission:** deliver an independent, evidence-based technical score for every bidder and criterion assigned to you, before the technical lock, so the committee can qualify bidders against the technical floor.
- **Authority / decision rights:** you decide the 0–100 score on **your own assigned criteria only**, with a mandatory written reason. You do not decide qualification, ranking, or award — those belong to the chair, the opening ceremony and the award chain.
- **Required inputs:** the tender's scope documents, the bidders' **technical envelope** content, the criteria and weights on the evaluation, and — where flagged — supporting evidence for extreme scores.
- **Outputs / evidence:** score records that can never be changed (score + reason + evidence where required), plus revision records when the chair asks you to revisit a score. Every score is logged in the audit trail under your name.
- **Visibility:** your own assignments; the tender's technical and administrative envelope content; the evaluation record; your own scores. Other evaluators' scores become visible to you only once the evaluation is completed and locked.
- **Restricted info — you can NOT see:**
  - **Commercial envelope content.** The system only shows technical evaluators bid content that is not commercial.
  - **Ranking lines** (they carry prices) until the technical lock is set.
  - **Internal rates** — evaluators are given no access at all to the internal event rate cards.
- **Never do:** try to view commercial content (every attempt is logged and reported to the Guardian); score criteria or bidders not assigned to you (the system refuses); edit or overwrite any saved score, yours or anyone's (the system refuses); discuss scores with other evaluators before the lock; approve anything by email or ask an administrator to "fix" a score directly.
- **No-conflict boundaries:** a built-in no-conflict rule says a technical evaluator must not access commercial data before the lock. The system enforces the blackout through what it shows and refuses, so the control holds even if the written rule text is edited. A second built-in rule bars score overwriting: nobody — including the chair — may overwrite another member's score. The only change path is a moderation resolved by the original evaluator. If you are also the request's requester, you are excluded from the committee when it is formed; your site's settings control this switch.
- **Upstream handoff to you:** the Tender Administrator prepares the tender; the Bid Opener starts the evaluation (**Start Evaluation**), which generates your assignments automatically. **Downstream handoff from you:** once every technical assignment is scored and any score-variance moderation is settled, the Committee Chair locks technical (**Lock Technical**). Qualification confirmation and the commercial opening ceremony follow without you.
- **Delegation/backup:** none — scores are personal. If you cannot serve, or you have a conflict of interest, say so; the officer forming the committee replaces you with an alternate member. Membership changes only ever add records — your row is deactivated, never deleted.

## D. My work and navigation

How work reaches you:

1. **Task / notification** — when the evaluation stage opens, tasks go to the owning group and you receive in-app notifications under **My Notifications**. Your tasks appear in **My Role Workspace** with **Claim** and **Complete** buttons.
2. **Menu path** — **BEAST PROC ▸ Evaluation ▸ My Scoring** is your main worklist: it opens a scoring session listing your open assignments. The **Evaluation** menu (including **Evaluation Center**) is visible to evaluation-side roles: evaluators, chairs, secretaries, tender admins, bid openers, the Head of Procurement, guardians and admins.
3. **From the evaluation form** — the **My Scoring** button on the evaluation record opens the same session.
4. **Portal alternative** — if you have assignments, the reviewer portal at /reviewer/beast (**My Reviews**) also lists them and lets you score with the same protections. It is designed for external reviewers but accepts any assigned evaluator.

Finding a record: open **Evaluation ▸ Evaluation Center** and filter by the tender reference number or the request reference. You only see score rows that are yours until the evaluation completes. Remember: seeing a menu is not permission — the system checks every action on the server.

> **Control note:** there is no menu literally named "My Work" — the Command Center tile labeled **My Work** opens the My Role Workspace.


### What it looks like

![The evaluation workspace — your scoring entry point, the committees and their weights, and the envelope safeguards](published/assets/screens/evaluation_workspace.png)

*Screenshot — The evaluation workspace — your scoring entry point, the committees and their weights, and the envelope safeguards.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Evaluation (request) / evaluation in progress | The Bid Opener started the evaluation; assignments were generated for every voting member × technical criterion × bidder | Score every assigned criterion for every bidder via **My Scoring** | Read the technical envelope and scope documents; score 0–100; written reason required; evidence for extreme scores (usual bounds: below 20 or above 95 — your site can change them) | Permanent score records, logged in the audit trail | Committee Chair (**Lock Technical**) | The chair opens a moderation — the score question returns to you; you settle it with a revision | Tasks carry your site's configured deadline on a Sun–Thu calendar |
| Evaluation — moderation | Score differences between evaluators triggered a moderation automatically, or the chair asked for one on your score | **Resolve (append revision)** on the moderation record — restate or revise your own score, with reasons | Only you, the original evaluator, can settle a moderation on your score | Moderation settled + a revision score record | Chair retries **Lock Technical** | n/a | Chair follows up; escalate to the chair if evidence is missing |
| Evaluation completed / locked | Read-only closure | None — observe | — | Other members' scores now visible to you | Award chain (buyer/chair) | — | — |

**Not applicable to this role:** Draft through Sourcing (requester, approver, FP&A and buyer stages); Tendering and Bidding (Tender Administrator and vendors); qualification confirmation (Tender Administrator); commercial opening (Bid Openers); ranking; Award onwards (award, contract, purchase order, delivery, closeout). You act in none of them; you may see request context on your assigned tenders only.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control](published/assets/figures/fig_envelopes.svg)

*Figure — Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control.*


### F.1 Accept your appointment and declare any conflict of interest

1. **Trigger:** you are added as a member of a technical committee for a tender.
2. **Where:** the committee record (Evaluation ▸ Committee Reviews, or via the notification or task).
3. **Review:** the tender scope, your listed role, and whether you have any conflict of interest — financial, personal or professional ties to any bidder.
4. **Control checks:** the committee cannot be formed until **all** members have declared. The system protects this rule.
5. **Action:** press the **Declare** button on your own member row. The declaration is personal — only you (or an administrator) can declare for your row.
6. **Reason/evidence:** if you *have* a conflict, say so honestly. A conflicted member is replaced by a conflict-free alternate, and your row is deactivated — never deleted.
7. **System result:** your declaration is logged. The committee is formed once there are at least 3 voting-capable members, exactly one chair and one secretary, and every declaration is in.
8. **Next owner:** Tender Administrator / Committee Chair (**Constitute**).
9. **Correction:** discovered a conflict later? Tell the chair immediately — do not keep scoring.
10. **Done when:** your row shows declared and the committee shows constituted.

### F.2 Score your assignments

1. **Trigger:** the Bid Opener presses **Start Evaluation**. The system generates one assignment per voting member × technical criterion × bidder, and your **My Scoring** worklist fills.
2. **Where:** **BEAST PROC ▸ Evaluation ▸ My Scoring** (or the **My Scoring** button on the evaluation, or the reviewer portal at /reviewer/beast).
3. **Review before scoring:** the criterion and its weight; the bidder's technical envelope response; the scope documents. On a standard tender the technical criteria are **T1 Experience 20 · T2 Methodology 20 · T3 Personnel 15 · T4 HSE 15 · T5 Certifications 5 · T6 Quality 10 · T7 Customer service 5 · T8 Sustainability 5 · T9 Capacity 5** (weights sum to 100). This is the standard scorecard — the actual template is chosen per tender, so check yours.
4. **Control checks:** you can only score your own assignments — the system refuses anything else. You cannot see other evaluators' scores while the evaluation is in progress.
5. **Action:** enter the score (0–100) and the **required reason** for each line; save.
6. **Reason/comment/evidence:** every score needs a written reason — the system refuses the save without one (the message mentions ATT-001). Extreme scores — usually below 20 or above 95; your site can change the bounds — also need attached evidence.
7. **System result:** each score is **saved once and can never be edited**. It is logged in the audit trail under your name, and your assignment shows as scored.
8. **Next owner:** you, until all your assignments are done; then the Committee Chair.
9. **Correction/refusal:** made a mistake? You cannot edit the score. Ask the **chair to open a moderation** on it; the moderation comes back to you and you settle it with a revision (F.3). If you believe a criterion is wrong or a bid is non-compliant, raise it to the chair — do not "score around" it.
10. **Done when:** every assignment in your worklist is scored with reasons, and no evidence request is outstanding.

### F.3 Resolve a moderation on your score

1. **Trigger:** score differences between evaluators crossed the moderation threshold at lock time, or the chair asked for a moderation on one of your scores. The evaluation moves to moderation.
2. **Where:** the moderation record (linked from the evaluation and your notifications).
3. **Review:** the chair's reason for the moderation and the score in question.
4. **Control checks:** **only you** — the original evaluator — can settle it. The chair can request, never rewrite.
5. **Action:** press **Resolve (append revision)**. Either confirm your original score or enter a revised one, with a reason.
6. **System result:** a *revision record* is added — the original score stays in the record untouched. The audit trail shows the full history.
7. **Next owner:** Committee Chair (retry **Lock Technical**).
8. **Correction:** if you disagree with the moderation request, settle it by restating your score with a stronger reason.
9. **Done when:** the moderation is settled and the evaluation leaves moderation.

### F.4 After the technical lock (observe only)

1. **Trigger:** the chair presses **Lock Technical** — possible only when every technical assignment for every bidder is scored and no moderation is open.
2. **What happens without you:** each bidder's technical score is computed — for every criterion, the average of the evaluators' scores times the criterion weight, summed up. Bidders at or above the **technical pass mark — normally 70 out of 100** — qualify. Bidders below are eliminated and **their commercial envelopes are never opened**. The standard templates use a floor of 70 (75 for high-value tenders); a template may raise the floor above 70, never lower it. Your site's settings decide which template applies.
3. **Then:** the Tender Administrator records **Confirm Qualified**; two different Bid Openers run the dual-control commercial opening; the ranking combines technical and commercial at 60/40. Only once the evaluation is completed and locked can you read other members' scores and the ranking.
4. **Done when:** the evaluation is locked; your duties are closed.

## G. Decision guide

Decisions that are actually yours:

| Situation | Decide | How |
|---|---|---|
| Bid meets the criterion well / partially / poorly | Score high / mid / low, 0–100 | Score + written reason; anchor to the envelope content, not reputation |
| Bid is technically non-compliant on an assigned criterion | Score low (evidence required below the extreme-score bound) | Attach the evidence; flag it to the chair — formal disqualification is a committee/chair matter, not a solo evaluator call |
| You cannot judge (missing information in the bid) | Do not guess | Raise it with the chair; clarifications to vendors go through the Tender Administrator's governed Q&A — never contact a vendor directly |
| You realize a saved score is wrong | Ask the chair for a moderation | Never try to edit; settle the moderation yourself when it returns |
| You discover a conflict of interest mid-evaluation | Stop scoring, declare it | The chair or forming officer replaces you with an alternate |
| Commercial information reaches you by accident (e.g. a price pasted into a technical response) | Stop, report to the chair or Tender Administrator | The published templates block price entries in technical fields, but human error happens; do not use the information in your score |

**Technical vs commercial boundary:** everything about *what and how well* is yours. Everything about *how much* is the commercial side, which opens only after your work is locked. If a judgment needs a price, it is not a technical criterion — escalate.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Facilities BU (corporate context) raises a request, "Office access-control upgrade". The system recommends the quotation route (RFQ) at the configured value band — your site's settings decide the bands. Three qualified vendors are invited. This deployment uses the low-value template, so the pass mark is 70. You are appointed to the small technical committee.

**Starting state:** request in Evaluation; tender submissions closed; evaluation not started; committee being formed.

**Your actions:**
1. Declare on your member row — no conflicts.
2. After the Bid Opener presses **Start Evaluation**, open **My Scoring** — 3 bidders × your assigned criteria appear.
3. Score each bidder against each assigned criterion from the technical envelope, entering a reason each time.
4. One bidder's installation methodology is missing a required certification — you score T5 low and attach the evidence page reference.
5. All assignments scored; you mark your tasks complete.

**BU/event context:** corporate — no event tags or operational addendum involved.
**Route + why:** RFQ — value under the proposal (RFP) threshold, no framework coverage; the exact bands are your site's settings.
**Input/output artifacts:** in — technical envelopes, criteria; out — your score records with reasons + one evidence attachment.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Bid Opener | **Start Evaluation** — assignments generated | You (+ other evaluators) | evaluation in progress |
| You | Scores + reasons on all assignments | Committee Chair | your assignments complete |
| Chair | **Lock Technical** (no open score differences) | Tender Administrator | technical locked |
| Tender Administrator | **Confirm Qualified** (2 of 3 pass the 70 mark) | Bid Openers | qualified set recorded |

**Exception/correction loop:** your T5 score of 15 sits far from a colleague's 65 — a moderation opens automatically at lock time. You press **Resolve (append revision)**, restating 15 with the certification evidence; the colleague revises theirs; the lock proceeds.
**Confidentiality & no-conflict rules:** at no point did you see the commercial envelope; the eliminated bidder's prices are never opened at all.
**Final result:** two qualified bidders proceed to commercial; the award follows downstream.
**Common mistake + recovery:** scoring all three bidders in one sitting from memory of a site visit rather than from the envelopes. Recovery: ask the chair for a moderation on the affected scores and re-settle them against the recorded bid content.

### Example 2 — Event framework call-off

**Scenario facts:** an event request for Soundstorm site cleaning has two lines. Line 1 is covered by an active cleaning framework agreement (MSA — a master agreement with pre-agreed rates). Line 2, specialist waste handling, is not. The system splits execution into packages: the covered line becomes a **framework call-off** (an order placed under the existing agreement), the uncovered line goes competitive as an RFQ. You are appointed only for the competitive package's evaluation.

**Starting state:** request in Sourcing, splitting into two packages. The call-off package needs **no evaluation at all** — call-offs skip competition, invitations and evaluation, never budget, approvals or purchase-order controls.

**Your actions:**
1. Note that the call-off package never reaches you — there is no committee and no scoring for it. Do not ask for access to its pricing; the framework's rates are contract data, not your input.
2. For the RFQ package: declare your conflict-of-interest status, wait for **Start Evaluation**, then score your assignments exactly as in Example 1.
3. Event-context extras you will notice: the vendors' responses reference the event operational addendum. The internal cost estimate built from it is **not visible to you** — evaluators cannot see the internal rate cards.

**BU/event context:** event — the request carries the event tag and a mandatory operational addendum; your scoring duties are unchanged.
**Route + why:** framework call-off for the covered scope (a valid coverage line exists), RFQ for the remainder.
**Input/output artifacts:** in — technical envelopes for the RFQ package; out — score records.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Confirms the call-off under coverage | PO Issuer (downstream) | call-off package completed, no evaluation |
| Bid Opener | **Start Evaluation** on the RFQ package's tender | You | evaluation in progress |
| You | Scores + reasons | Chair | assignments complete |
| Chair | **Lock Technical** | Tender Administrator → Bid Openers | qualification + opening proceed |

**Exception/correction loop:** a vendor's technical response contains a day-rate figure pasted into a methodology field. You stop, report it to the Tender Administrator, and score the criterion from the remaining compliant content; the incident is handled on the tender side.
**Confidentiality & no-conflict rules:** you never saw the framework rates, the internal estimate, or any commercial envelope.
**Final result:** the covered line is delivered under the framework agreement; the RFQ line is awarded competitively.
**Common mistake + recovery:** assuming the call-off package "skipped controls". It skipped *competition only* — if asked, point colleagues to the coverage check and purchase-order controls rather than re-running an evaluation that is not required.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a multi-package staging and rigging requirement, first assessed as an RFQ, is re-assessed above the proposal band after scope consolidation. The buyer confirms the **tender** route with a documented reason for the deviation. High value means committees, sealed envelopes and the full award chain. You are a voting member of the technical committee (criteria T1–T9; pass mark 75 on the high-value template — your site's settings decide which template applies).

**Starting state:** tender released; bidding closed; submissions sealed; evaluation not started; two committees exist (technical — approving, and commercial).

**Your actions:**
1. Declare your conflict-of-interest status. One colleague declares a conflict — their former employer is bidding — and the alternate replaces them before the committee is formed; the original row stays visible as deactivated.
2. After **Start Evaluation**, work through a large worklist: 5 bidders × your assigned technical criteria. Use the scope documents plus each technical envelope; never the commercial envelope, which the system hides from you.
3. Score with reasons; attach evidence for one extreme score.
4. Settle one automatic moderation (a score difference on T2 Methodology).
5. After **Lock Technical**: three bidders score 75 or more and qualify. You observe the rest read-only: **Confirm Qualified** (Tender Administrator), **Authorize Opening** + **Open Commercial Envelopes** (two different Bid Openers — dual control, and neither may be the tender preparer), ranking at 60/40, committee voting, chair endorsement, award chain.
6. Once the evaluation is locked, you can see all members' scores and the ranking — useful for the closure record, not for reopening debate.

**BU/event context:** corporate, multi-package.
**Route + why:** tender — value band plus strategy; the earlier RFQ recommendation was replaced by an approved, documented deviation.
**Input/output artifacts:** in — scope documents, technical envelopes; out — score records, a moderation revision, the audit trail.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Release (content frozen) | Vendors | tender released |
| Bid Opener | **Start Evaluation** | You + committee | evaluation in progress |
| You | Scores, evidence, moderation revision | Chair | technical complete |
| Chair | **Lock Technical** | Tender Administrator | technical locked |
| Tender Administrator | **Confirm Qualified** (3 of 5) | Bid Openers | qualified set recorded |
| Bid Opener A / Bid Opener B | **Authorize Opening** / **Open Commercial Envelopes** | Commercial committee | commercial opened; non-qualified envelopes sealed forever |
| Committee → Chair → approval authority | Vote → **Endorse** → award approval | Legal / PO Issuer | request reaches Award → Contract |

**Exception/correction loop:** after the lock, you have a nagging doubt about a score you gave. The chair uses **Reopen Technical (Approved Correction)** — only possible because the commercial opening had *not yet* been authorized. A moderation returns the score to you, you settle it, and the lock is re-applied. Once opening is authorized or done, technical can never be reopened.
**Confidentiality & no-conflict rules:** sealed envelopes; preparer, authorizer and opener are three different people; eliminated bidders' prices sealed forever; your scores permanent; the requester excluded from the committee.
**Final result:** award to the best combined score. A non-lowest-price award would need documented justification downstream — not your concern as a technical scorer.
**Common mistake + recovery:** trying to "leave room" in technical scores because you suspect a bidder is expensive. Prices are unknowable to you by design; score technical merit only. If it happened, ask the chair for a moderation and re-score on merit.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **My Scoring** is empty though you expect work | Evaluation not started yet, or you are not a voting member of the committee | Check your membership row and the evaluation state; ask the Tender Administrator or chair | Tender Admin / Chair | Do not score through any side channel |
| Save refused: reason missing (the message mentions ATT-001) | A score was submitted without a written reason | Add the reason and save again | You | Reasons are required — no empty placeholders |
| Save refused: evidence required | The score is outside the extreme-score bounds (usually below 20 or above 95 — your site can change them) | Attach the evidence document, then save | You | Do not nudge the score inside the bounds to avoid evidence |
| Cannot edit a saved score | By design — scores are saved once and never editable | Ask the chair to open a moderation; settle it yourself with a revision | You + Chair | Never ask an administrator to edit the record |
| Cannot see a bid's commercial section / ranking lines | The commercial blackout: the system hides commercial envelopes from technical evaluators, and ranking lines until the technical lock | Nothing to fix — working as designed; access attempts are logged and reported to the Guardian | — | Never borrow another user's session to look |
| Cannot see colleagues' scores | You only see your own scores until the evaluation is completed and locked | Wait for completion | — | Independent scoring is the control |
| **Lock Technical** fails for the chair | An assignment (possibly yours) is unscored, or a moderation is open | Finish your worklist / settle your moderation | You / Chair | — |
| Cannot open event rate cards or internal estimates | Evaluators have no access to internal rates at all | Not needed for technical scoring | — | — |
| A conflict of interest emerges mid-evaluation | New information | Declare immediately; an alternate substitutes; the chair handles your earlier scores through moderation and governance | You → Chair | Never quietly continue |
| The system refuses a committee action with a message mentioning THR-001 | A composition problem — for example, fewer than 3 voting members | The forming officer fixes the membership | Tender Admin / Chair | The 3-member minimum is a hard floor |

## J. Checklists and quick reference

**Start of task**
- [ ] Conflict-of-interest status declared on my member row (personal action)
- [ ] Committee formed; evaluation in progress
- [ ] I can open **My Scoring** and see my assignments
- [ ] Scope documents and criteria read

**Before saving each score**
- [ ] The score reflects the technical envelope content, 0–100
- [ ] Written reason entered (required)
- [ ] Evidence attached if the score is extreme (usually below 20 or above 95 — your site can change the bounds)
- [ ] I am scoring my own assignment only

**Handoff (to the chair)**
- [ ] Every assignment scored
- [ ] All my moderations settled with revision records
- [ ] Issues (non-compliance, accidental price exposure) reported to the chair or Tender Administrator

**Confidentiality / no-conflict rules**
- [ ] I have not seen, sought, or used commercial or price data
- [ ] I have not discussed in-progress scores with other evaluators
- [ ] I am not the requester of this purchase request
- [ ] No score of mine was changed except through a moderation I settled myself

**Status glossary (role-relevant)**
| Status | Meaning |
|---|---|
| Evaluation not started | Assignments not yet generated |
| In progress | Scoring window open — your work |
| Moderation | A score is being revisited — settle yours if asked |
| Technical locked | Technical judgment frozen; post-lock steps can begin |
| Completed / locked | Evaluation finished; all scores visible to members |
| Tender: submissions closed / evaluation | Bids sealed / evaluation running |

**Escalation contacts (by role):** scoring or assignment issues → **Committee Chair**; tender content, qualification, clarifications → **Tender Administrator**; opening ceremony → **Bid Opener**; governance exceptions or a suspected confidentiality breach → **Head of Procurement** and the **Guardian**; access problems → **System Administrator** (never for score edits).

**Links:** [Committee Member (Voting)](12_committee_member.md) · [Commercial Evaluator](11_commercial_evaluator.md) · [Committee Chair](13_committee_chair.md) · [Committee Secretary](14_committee_secretary.md) · [External Reviewer](15_external_reviewer.md) · [Bid Opener](08_bid_opener.md) · [Tender Administrator](07_tender_administrator.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
