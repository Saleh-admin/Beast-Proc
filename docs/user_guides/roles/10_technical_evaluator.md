# BEAST PROC Role Guide — Technical Evaluator

## A. Guide identity

- **Role:** Technical Evaluator — a subject-matter expert who independently scores the technical merit of vendor bids in a tender or RFQ/RFP evaluation.
- **System group mapping:** `beast_proc_core.group_role_technical_evaluator` (implies the baseline `beast_proc_core.group_beast_user`). **[Current]** Holding the group gives you the evaluation screens and the right to *create* score records; what you actually score is driven by **assignment rows** (`beast.evaluation.assignment`) generated from your committee membership — the group alone assigns you nothing.
- **Audience:** business users appointed to technical evaluation committees (engineering, operations, HSE, event production, IT and similar specialists). No system-administration knowledge assumed.
- **Purpose:** how technical evaluation work reaches you, how to score correctly, what you may and may not see, and how corrections work.
- **Current-state as of 2026-08-02.** Describes the `additional-changes` branch state of BEAST PROC. Behavior marked **[Configuration-dependent]** can be tuned by your administrator; **[Planned]** items are not live.
- **Related roles/aliases:** "technical committee member", "technical reviewer", "SME evaluator". Closely related guides: [Committee Member (Voting)](12_committee_member.md), [Committee Chair](13_committee_chair.md), [Commercial Evaluator](11_commercial_evaluator.md), [External Reviewer](15_external_reviewer.md) (external specialists who score through a separate portal).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from the first business need to final closure as **one controlled record**: a requester raises a Purchase Request (PR), the system routes it through business and budget approvals, procurement selects a sourcing route, vendors bid, evaluators and committees judge the bids, an award is approved, a contract and Purchase Order (PO) follow, goods or services are received, and the file is closed. Nothing important happens by email or in side spreadsheets — every decision is taken in the system, with the reason recorded, so the audit trail is complete and disputes can be settled from the record.

The platform is **configuration-driven**. Which stages a request passes through, who approves at each value band (the approval matrix and Delegation of Authority — DoA), which sourcing route applies, and which evaluation template governs scoring are all resolved from governed configuration — not hard-coded names. Segregation of duties (SoD) rules run automatically: a requester can never approve their own request, a tender preparer can never open bids, and — the rule that defines your role — a technical evaluator can never see commercial data before the technical evaluation is locked.

A typical corporate PR travels this backbone (event-context PRs run a variant workflow, and routes can skip stages) **[Configuration-dependent]**:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as the correction/exit loops. DoA approval is no longer a separate stage — authority is resolved at approval time inside the approval stages. **[Current]**

Know the record types you will meet: the **PR** is the requester's need; a **sourcing case** is procurement's execution record; a **tender** (`beast.tender.event` — the RFQ/RFP/tender exercise, not to be confused with a business **Event** like Soundstorm) collects sealed vendor bids in separate **technical** and **commercial envelopes**; the **evaluation** is where you work — assignments, scores, moderation, ranking; the **award**, **contract**, **PO**, **receipt** and **closeout** follow downstream. Requests are either **corporate (Business Unit — BU)** context or **event** context; event PRs additionally carry an operational addendum and event dimensions, but your scoring duties are the same in both.

For you specifically: BEAST PROC exists to make technical judgment **independent, sealed and immutable**. You score alone (you cannot see colleagues' scores while scoring), you never see prices, and once a score is saved it can only be revised through a governed moderation loop that comes back to you. Acting in-system is not bureaucracy — it is what makes your professional judgment defensible when a losing vendor challenges the result.

## C. Role definition

- **Mission:** deliver an independent, evidence-based technical score for every bidder and criterion assigned to you, before the technical lock, so the committee can qualify bidders against the technical floor.
- **Authority / decision rights:** you decide the 0–100 score on **your own assigned criteria only**, with a mandatory written reason. You do not decide qualification, ranking, or award — those belong to the chair, the ceremony and the award chain.
- **Required inputs:** the tender's scope documents, the bidders' **technical envelope** content, the criteria definitions and weights on the evaluation, and (where flagged) supporting evidence for extreme scores.
- **Outputs / evidence:** immutable `beast.evaluation.score` rows (score + reason + evidence where required), and moderation revision rows when the chair asks you to revisit a score. Every score writes an `EVA-SCORE` audit event attributed to you. **[Current]**
- **Visibility:** your own assignments; tender technical and administrative envelope content; the evaluation record; your own scores. Other evaluators' scores become visible to you only once the evaluation reaches `completed`/`locked`. **[Current]**
- **Restricted info — you can NOT see:**
  - **Commercial envelope content.** A server-side record rule shows technical evaluators only bid-submission rows whose envelope is *not* commercial. **[Current]**
  - **Ranking lines** (they carry prices) until the evaluation's technical lock is set. **[Current]**
  - **Internal rates** — the Event Operational Pricelists are deliberately given no access rights at all for evaluators: "vendors and technical evaluators cannot read internal rates at all". **[Current]**
- **Never do:** attempt to view commercial content (attempts are guardian-audited as `SEC-ENVELOPE-ATTEMPT`); score criteria or bidders not assigned to you (blocked server-side); edit or overwrite any saved score (yours or anyone's — blocked); discuss scores with other evaluators before the lock; approve anything by email or ask an administrator to "fix" a score directly.
- **SoD boundaries:** the seeded rule **SOD-03** declares that a technical evaluator must not access commercial data before lock. In practice the commercial blackout is **enforced by record rules and access rights** (the SOD-03 rule itself is declaratory — no separate runtime check fires on it), so the control holds even if the rule text is edited. **[Current]** Score overwriting is barred by **SOD-04**: nobody — including the chair — may overwrite another member's score; the only change path is moderation resolved by the *original* evaluator. **[Current]** If you are also the PR's requester you are excluded from the committee at constitution. **[Current]** **[Configuration-dependent]** (tied to the SOD-REQ-APPROVE switch).
- **Upstream handoff to you:** the Tender Administrator prepares the tender; the Bid Opener starts the evaluation (**Start Evaluation**), which auto-generates your assignments. **Downstream handoff from you:** once every technical assignment is scored and variance moderation is clean, the Committee Chair locks technical (**Lock Technical**); qualification confirmation and the commercial opening ceremony follow without you.
- **Delegation/backup:** there is no score delegation — scores are personal. If you cannot serve, declare it (or a conflict of interest) so the constituting officer replaces you with an **alternate member**; membership changes are append-only (your row is deactivated, never deleted). **[Current]**

## D. My work and navigation

How work reaches you:

1. **Task / notification** — when the evaluation stage opens, stage tasks go to the owning group and you receive in-app notifications under **My Notifications**; your tasks appear in **My Role Workspace** with **Claim**/**Complete** buttons. **[Current]**
2. **Menu path** — **BEAST PROC ▸ Evaluation ▸ My Scoring** is your primary worklist: it opens a scoring session listing your open assignments. The **Evaluation** menu (including **Evaluation Center**) is visible to technical evaluators, commercial evaluators, chairs, secretaries, tender admins, bid openers, Head of Procurement, guardians and admins. **[Current]**
3. **From the evaluation form** — the **My Scoring** button on the evaluation record opens the same session.
4. **Portal alternative** — if you have assignments, the reviewer portal at `/reviewer/beast` (**My Reviews**) also lists them and lets you score with the same server-side guards; it is designed for external reviewers but accepts any assigned evaluator. **[Current]**

Finding a record: open **Evaluation ▸ Evaluation Center** and filter by the tender reference (`TND/…`) or the PR reference. You will only see score rows that are yours until the evaluation completes. Remember: seeing a menu is not authorization — everything above is backed by server-side access rights and record rules.

> **Control note:** there is no menu literally named "My Work" — the Command Center (ZHOME) tile labeled **My Work** opens the My Role Workspace (ZMYW01). **[Current]**

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `evaluation` (PR) / evaluation `in_progress` | Bid Opener started the evaluation; assignments auto-generated for every voting member × technical criterion × bidder | Score every assigned criterion for every bidder via **My Scoring** | Read technical envelope + scope docs; 0–100; mandatory reason; evidence for extreme scores (defaults: below 20 / above 95) **[Configuration-dependent]** | Immutable score rows + `EVA-SCORE` audit | Committee Chair (**Lock Technical**) | Chair opens **moderation** — returns the score question to you; you resolve with a revision row | Stage tasks carry the configured SLA on a Sun–Thu calendar **[Configuration-dependent]** |
| evaluation `moderation` | Variance between evaluators triggered auto-moderation, or the chair requested it on your score | **Resolve (append revision)** on the moderation record — restate or revise your own score with reasons | Only you (the original evaluator) can resolve your moderation (SOD-04) | Moderation record resolved + revision score row | Chair re-attempts **Lock Technical** | n/a | Chair follows up; escalate to chair if evidence is missing |
| evaluation `completed`/`locked` | Read-only closure | None — observe | — | Other members' scores now visible to you | Award chain (buyer/chair) | — | — |

**Not applicable to this role:** `draft` through `sourcing` (requester/approver/FP&A/buyer stages), `tendering`/`bidding` (Tender Administrator and vendors), qualification confirmation (Tender Administrator), commercial opening (Bid Openers), ranking computation, `awarded` onwards (award, contract, PO, delivery, closeout). You have no action in any of them; you may be shown PR context fields on assigned tenders only.

## F. Step-by-step operating guide

### F.1 Accept your appointment and declare COI

1. **Trigger:** you are added as a member of a technical committee for a tender.
2. **Where:** the committee record (Evaluation ▸ Committee Reviews, or via the notification/task).
3. **Review:** the tender scope, your listed role, and whether you have any conflict of interest (financial, personal, or professional ties to any bidder).
4. **Control checks:** the committee cannot be constituted until **all** members declare COI — this is a protected invariant. **[Current]**
5. **Action:** press the **Declare** COI button on your own member row; the declaration is personal — only you (or an administrator) can declare for your row, and the checkbox is read-only otherwise. **[Current]**
6. **Reason/evidence:** if you *have* a conflict, say so honestly — a conflicted member is replaced by a declared conflict-free alternate and your row is deactivated (append-only membership). **[Current]**
7. **System result:** COI declaration is audited; constitution proceeds when quorum (at least 3 voting-capable members), exactly one chair and one secretary, and all declarations are in place. **[Current]**
8. **Next owner:** Tender Administrator / Committee Chair (**Constitute**).
9. **Correction:** discovered a conflict later? Tell the chair immediately — do not keep scoring.
10. **Done when:** your COI row shows declared and the committee state is `constituted`.

### F.2 Score your assignments

1. **Trigger:** the Bid Opener presses **Start Evaluation**; the system generates one assignment per voting member × non-price criterion of the committee's kind × bidder, and your **My Scoring** worklist fills. **[Current]**
2. **Where:** **BEAST PROC ▸ Evaluation ▸ My Scoring** (or the **My Scoring** button on the evaluation, or `/reviewer/beast`).
3. **Review before scoring:** the criterion definition and weight; the bidder's technical envelope response; the scope-package documents. On a standard tender the technical criteria are **T1 Experience 20 · T2 Methodology 20 · T3 Personnel 15 · T4 HSE 15 · T5 Certifications 5 · T6 Quality 10 · T7 Customer service 5 · T8 Sustainability 5 · T9 Capacity 5** (weights sum to 100). **[Configuration-dependent]** (seeded Standard Tender Scorecard; the actual template is chosen per tender).
4. **Control checks:** you can only enter scores for your own assignments — the server rejects anything else; you cannot see other evaluators' scores while the evaluation is in progress (own-scores-only record rule). **[Current]**
5. **Action:** enter the score (0–100) and the **mandatory reason** for each line; save.
6. **Reason/comment/evidence:** the reason is required on every score (the save is refused without it — error ATT-001); disqualifying or extreme scores (defaults: below 20 or above 95) additionally require attached evidence. **[Current]** **[Configuration-dependent]** (bounds are configurable).
7. **System result:** each score is **created once and never editable** — there is no update path; an `EVA-SCORE` audit event attributes it to you. Your assignment shows as scored.
8. **Next owner:** you, until all your assignments are done; then the Committee Chair.
9. **Correction/refusal:** made a mistake? You cannot edit the score. Ask the **chair to open moderation** on that score; the moderation comes back to you and you resolve it with a revision (F.3). If you believe a criterion is wrong or a bid is non-compliant, raise it to the chair — do not "score around" it.
10. **Done when:** every assignment in your worklist is scored with reasons, and no evidence request is outstanding.

### F.3 Resolve a moderation on your score

1. **Trigger:** variance between evaluators exceeded the moderation threshold at lock time, or the chair requested moderation on one of your scores. The evaluation moves to `moderation`.
2. **Where:** the moderation record (linked from the evaluation and your notifications).
3. **Review:** the chair's moderation reason and the score in question.
4. **Control checks:** **only you** — the original evaluator — can resolve it (SOD-04); the chair can request, never rewrite. **[Current]**
5. **Action:** press **Resolve (append revision)**; either confirm your original score or enter a revised one, with a reason.
6. **System result:** a *revision row* is appended — the original score remains in the record untouched; the audit trail shows the full history.
7. **Next owner:** Committee Chair (retry **Lock Technical**).
8. **Correction:** if you disagree with the moderation request, resolve it by restating your score with a strengthened reason.
9. **Done when:** the moderation record is resolved and the evaluation leaves `moderation`.

### F.4 After the technical lock (observe only)

1. **Trigger:** the chair presses **Lock Technical** — possible only when every technical assignment for every bidder is scored and moderation is clean. **[Current]**
2. **What happens without you:** the technical score per bidder is computed as the sum over criteria of (mean of evaluator scores × criterion weight); bidders at or above the **technical pass threshold — default 70/100** qualify; bidders below are eliminated and **their commercial envelopes are never opened**. **[Current]** (Seeded templates: EVT-LOW/EVT-MEDIUM floor 70, EVT-HIGH 75; templates may raise the floor above 70, never lower it. **[Configuration-dependent]**)
3. **Then:** the Tender Administrator records **Confirm Qualified**; two different Bid Openers run the dual-control commercial opening; ranking is computed at 60/40 technical/commercial weighting. Only after the evaluation reaches `completed`/`locked` do you gain read access to other members' scores and the ranking lines. **[Current]**
4. **Done when:** the evaluation is `locked`; your file of duties is closed.

## G. Decision guide

Decisions that are actually yours:

| Situation | Decide | How |
|---|---|---|
| Bid meets the criterion well / partially / poorly | Score high / mid / low, 0–100 | Score + mandatory reason; anchor to the envelope content, not reputation |
| Bid is technically non-compliant on an assigned criterion | Score low (evidence required below the extreme-score bound) | Attach the evidence; flag to the chair — formal disqualification is a committee/chair matter, not a solo evaluator call |
| You cannot judge (missing information in the bid) | Do not guess | Raise to the chair; clarifications to vendors go through the Tender Administrator's governed Q&A — never contact a vendor directly |
| You realize a saved score is wrong | Request moderation via the chair | Never attempt to edit; resolve the moderation yourself when it returns |
| You discover a conflict of interest mid-evaluation | Stop scoring, declare it | Chair/constituting officer replaces you with an alternate |
| Commercial information reaches you accidentally (e.g. a price pasted into a technical response) | Stop, report to the chair/Tender Administrator | Published templates block price tokens in technical fields, but human error happens **[Current]**; do not use the information in your score |

**Technical vs commercial boundary:** everything about *what and how well* is yours; everything about *how much* is the commercial side, which opens only after your work is locked. If a judgment requires a price, it is not a technical criterion — escalate.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Facilities BU (corporate context) raises PR "Office access-control upgrade"; the sourcing engine recommends the **RFQ** route at the configured value band **[Configuration-dependent]**; three qualified vendors are invited. RFQ routes carry a pass/fail evaluation floor by policy, and the deployment uses the low-value template (floor 70). You are appointed to the small technical committee.

**Starting state:** PR in `evaluation`; tender submissions closed; evaluation `not_started`; committee `draft`.

**Your actions:**
1. Declare COI on your member row (no conflicts).
2. After the Bid Opener presses **Start Evaluation**, open **My Scoring** — 3 bidders × your assigned criteria appear.
3. Score each bidder against each assigned criterion from the technical envelope, entering a reason each time.
4. One bidder's installation methodology is missing a required certification — you score T5 low and attach the evidence page reference.
5. All assignments scored; you mark your tasks complete.

**BU/event context:** corporate — no event dimensions or operational addendum involved.
**Route + why:** RFQ — value band under the RFP threshold, no framework coverage. **[Configuration-dependent]**
**Input/output artifacts:** in — technical envelopes, criteria; out — your score rows with reasons + one evidence attachment.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Bid Opener | **Start Evaluation** — assignments generated | You (+ other evaluators) | evaluation `in_progress` |
| You | Scores + reasons on all assignments | Committee Chair | your assignments complete |
| Chair | **Lock Technical** (variance clean) | Tender Administrator | `technical_locked` |
| Tender Administrator | **Confirm Qualified** (2 of 3 pass the 70 floor) | Bid Openers | qualified set recorded |

**Exception/correction loop:** your T5 score of 15 sits far from a colleague's 65 — auto-moderation opens at lock time; you **Resolve (append revision)**, restating 15 with the certification evidence; the colleague revises theirs; lock proceeds.
**Confidentiality & SoD:** at no point did you see the third envelope (commercial); the eliminated bidder's prices are never opened at all.
**Final result:** two qualified bidders proceed to commercial; award follows downstream.
**Common mistake + recovery:** scoring all three bidders in one sitting from memory of a site visit rather than the envelopes. Recovery: request moderation on the affected scores via the chair and re-resolve them against the recorded bid content.

### Example 2 — Event framework call-off

**Scenario facts:** an event PR for Soundstorm site cleaning has two lines: line 1 is covered by an active cleaning framework (MSA), line 2 (specialist waste handling) is not. The system splits execution into packages: the covered line becomes a **framework call-off**, the uncovered line goes competitive (RFQ). You are appointed only for the competitive package's evaluation.

**Starting state:** PR in `sourcing` splitting into two packages; call-off package requires **no evaluation at all** — call-offs skip competition, invitations and evaluation (never budget, approvals or PO controls). **[Current]**

**Your actions:**
1. Note that the call-off package never reaches you — there is no committee and no scoring for it. Do not ask for access to its pricing; the framework's rates are contract data, not your input.
2. For the RFQ package: declare COI, wait for **Start Evaluation**, then score your assignments exactly as in Example 1.
3. Event context extras you will notice: the vendors' responses reference the event operational addendum; the internal cost estimate built from it is **not visible to you** — the Event Operational Pricelist is blocked for evaluators. **[Current]**

**BU/event context:** event — the PR carries the Event dimension and a mandatory operational addendum; your scoring duties are unchanged.
**Route + why:** framework_calloff for covered scope (valid coverage line), RFQ for the remainder. **[Current]**
**Input/output artifacts:** in — technical envelopes for the RFQ package; out — score rows.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Confirms call-off under coverage | PO Issuer (downstream) | call-off package completed, no evaluation |
| Bid Opener | **Start Evaluation** on the RFQ package's tender | You | evaluation `in_progress` |
| You | Scores + reasons | Chair | assignments complete |
| Chair | **Lock Technical** | Tender Administrator → Bid Openers | qualification + opening proceed |

**Exception/correction loop:** a vendor's technical response contains a day-rate figure pasted into a methodology field. You stop, report it to the Tender Administrator, and score the criterion from the remaining compliant content; the incident is handled on the tender side.
**Confidentiality & SoD:** you never saw the framework rates, the internal estimate, or any commercial envelope.
**Final result:** the covered line is delivered under the MSA; the RFQ line is awarded competitively.
**Common mistake + recovery:** assuming the call-off package "skipped controls". It skipped *competition only* — if asked, point colleagues to the coverage validation and PO controls rather than re-running an evaluation that is not required.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a multi-package staging and rigging requirement initially assessed as RFQ is re-assessed above the RFP band after scope consolidation; the buyer confirms the **tender** route with a documented deviation basis. High value means committees, sealed envelopes and the full award chain. You are a voting member of the technical committee (weights T1–T9; floor 75 on the high-value template **[Configuration-dependent]**).

**Starting state:** tender released; bidding closed; submissions sealed; evaluation `not_started`; two committees exist (technical — approving, and commercial).

**Your actions:**
1. Declare COI. One colleague declares a conflict (their former employer is bidding) — the alternate replaces them before constitution; the original row stays visible as deactivated.
2. After **Start Evaluation**, work through a large worklist: 5 bidders × your assigned T-criteria. Use the scope package documents plus each technical envelope; never the commercial envelope, which the system hides from you.
3. Score with reasons; attach evidence for one extreme score.
4. Resolve one auto-moderation (variance on T2 Methodology).
5. After **Lock Technical**: three bidders ≥ 75 qualify. You observe the rest read-only: **Confirm Qualified** (Tender Administrator), **Authorize Opening** + **Open Commercial Envelopes** (two different Bid Openers — dual control, and neither may be the tender preparer), ranking at 60/40, committee voting, chair endorsement, award chain.
6. Once the evaluation is `locked`, you can see all members' scores and the ranking — useful for the closure record, not for reopening debate.

**BU/event context:** corporate, multi-package.
**Route + why:** tender — value band + strategy; the earlier RFQ recommendation was superseded by an approved deviation. **[Configuration-dependent]**
**Input/output artifacts:** in — scope package, technical envelopes; out — score rows, moderation revision, audit trail.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Release (content hash frozen) | Vendors | tender `released` |
| Bid Opener | **Start Evaluation** | You + committee | evaluation `in_progress` |
| You | Scores, evidence, moderation revision | Chair | technical complete |
| Chair | **Lock Technical** | Tender Administrator | `technical_locked` |
| Tender Administrator | **Confirm Qualified** (3 of 5) | Bid Openers | qualified set recorded |
| Bid Opener A / Bid Opener B | **Authorize Opening** / **Open Commercial Envelopes** | Commercial committee | commercial opened; non-qualified envelopes sealed forever |
| Committee → Chair → DoA | Vote → **Endorse** → award approval | Legal / PO Issuer | PR `awarded` → `contracted` |

**Exception/correction loop:** after lock, you spot an arithmetic worry in your own head about a score you gave. The chair uses **Reopen Technical (Approved Correction)** — only possible because opening had *not yet* been authorized — moderation returns the score to you, you resolve it, and lock is re-applied. Once opening is authorized/executed, technical can never be reopened. **[Current]**
**Confidentiality & SoD:** sealed envelopes; preparer ≠ authorizer ≠ opener; eliminated bidders' prices sealed forever; your scores immutable; requester excluded from the committee.
**Final result:** award to the best combined score; a non-lowest-price award would require documented justification downstream — not your concern as a technical scorer.
**Common mistake + recovery:** trying to "leave room" in technical scores because you suspect a bidder is expensive. Prices are unknowable to you by design; score technical merit only. If it happened, ask the chair for moderation and re-score on merit.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **My Scoring** is empty though you expect work | Evaluation not started yet, or you are not a voting member of the committee | Check the committee membership row and evaluation state; ask the Tender Administrator/chair | Tender Admin / Chair | Do not score via any side channel |
| Save refused: reason missing (ATT-001) | Score submitted without a written reason | Add the reason and save again | You | Reasons are mandatory — no empty placeholders |
| Save refused: evidence required | Score below/above the extreme-score bounds (defaults 20/95) **[Configuration-dependent]** | Attach the evidence document, then save | You | Do not nudge the score inside the bounds to avoid evidence |
| Cannot edit a saved score | By design — scores are create-only (no overwrite; SOD-04) | Ask the chair to open moderation; resolve it yourself with a revision | You + Chair | Never ask an administrator to edit the row |
| Cannot see a bid's commercial section / ranking lines | Commercial blackout: record rules hide commercial envelopes from technical evaluators, and ranking lines are hidden until technical lock | Nothing to fix — working as designed; access attempts are guardian-audited (`SEC-ENVELOPE-ATTEMPT`) | — | Never borrow another user's session to look |
| Cannot see colleagues' scores | Own-scores-only rule until the evaluation is `completed`/`locked` | Wait for completion | — | Independent scoring is the control |
| **Lock Technical** fails for the chair | An assignment (possibly yours) unscored, or moderation open | Finish your worklist / resolve your moderation | You / Chair | — |
| Cannot open Event Pricelists or internal estimates | Evaluators have no access to internal rates at all | Not needed for technical scoring | — | — |
| Conflict of interest emerges mid-evaluation | New information | Declare immediately; alternate substitution; your prior scores are handled by the chair via moderation/governance | You → Chair | Never quietly continue |
| Error THR-001 on committee actions | Quorum/composition problem (e.g. fewer than 3 members) | Constituting officer fixes membership | Tender Admin / Chair | Quorum is a hard floor |

## J. Checklists and quick reference

**Start of task**
- [ ] COI declared on my member row (personal action)
- [ ] Committee `constituted`; evaluation `in_progress`
- [ ] I can open **My Scoring** and see my assignments
- [ ] Scope package and criteria read

**Before saving each score**
- [ ] Score reflects the technical envelope content, 0–100
- [ ] Written reason entered (mandatory)
- [ ] Evidence attached if the score is extreme (defaults <20 / >95) **[Configuration-dependent]**
- [ ] I am scoring my own assignment only

**Handoff (to the chair)**
- [ ] Every assignment scored
- [ ] All my moderations resolved with revision rows
- [ ] Issues (non-compliance, accidental price exposure) reported to the chair/Tender Administrator

**Confidentiality / SoD**
- [ ] I have not seen, sought, or used commercial/price data (enforced by record rules and ACLs; SOD-03 declares it)
- [ ] I have not discussed in-progress scores with other evaluators
- [ ] I am not the requester of this PR
- [ ] No score of mine was changed except through moderation I resolved (SOD-04)

**Status glossary (role-relevant)**
| Status | Meaning |
|---|---|
| evaluation `not_started` | Assignments not yet generated |
| `in_progress` | Scoring window open — your work |
| `moderation` | A score is being revisited — resolve yours if asked |
| `technical_locked` (flag) | Technical judgment frozen; blackout on ranking ends for post-lock steps |
| `completed` / `locked` | Evaluation finished; all scores visible to members |
| tender `submission_closed` / `evaluation` | Bids sealed / evaluation running |

**Escalation contacts (by role):** scoring/assignment issues → **Committee Chair**; tender content, qualification, clarifications → **Tender Administrator**; opening ceremony → **Bid Opener**; governance exceptions or suspected confidentiality breach → **Head of Procurement** and the **Guardian**; access problems → **System Administrator** (never for score edits).

**Links:** [Committee Member (Voting)](12_committee_member.md) · [Commercial Evaluator](11_commercial_evaluator.md) · [Committee Chair](13_committee_chair.md) · [Committee Secretary](14_committee_secretary.md) · [External Reviewer](15_external_reviewer.md) · [Bid Opener](08_bid_opener.md) · [Tender Administrator](07_tender_administrator.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
