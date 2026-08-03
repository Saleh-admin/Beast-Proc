# BEAST PROC Role Guide — Committee Member (Voting)

## A. Guide identity

- **Role:** Committee Member (Voting) — a person appointed to an evaluation committee for a specific tender, who declares independence, scores assigned criteria, and casts one formal, permanent vote on the committee's outcome.
- **System group mapping:** **none — this role has no access role of its own in the system.** Membership is a record: you are listed as a member of a specific committee with the role "voting" (member roles are chair, secretary, voting and observer; chair and voting members can vote). Everything you can do flows from that membership record — voting rights and scoring assignments are matched to you personally, not to any access role. In practice you will also hold an access role (typically [Technical Evaluator](10_technical_evaluator.md) or [Commercial Evaluator](11_commercial_evaluator.md)) so the evaluation screens are visible to you; external members work through the reviewer portal instead.
- **Audience:** anyone appointed as a voting member of a tender evaluation committee — internal specialists and external experts alike.
- **Purpose:** what committee membership means, the conflict-of-interest gate, how scoring and voting work, and how the committee's decision governs the outcome.
- **Current-state as of 2026-08-02.** Where your site's settings decide a behaviour, this guide says so — check with your administrator. Anything not yet available is called out as planned.
- **Related roles/aliases:** "evaluation committee member", "voting member", "panel member". Related guides: [Committee Chair](13_committee_chair.md), [Committee Secretary](14_committee_secretary.md), [Technical Evaluator](10_technical_evaluator.md), [Commercial Evaluator](11_commercial_evaluator.md), [External Reviewer](15_external_reviewer.md). Note: the **Procurement Committee** and **Executive Procurement Committee** (subcontracting authorities) are different bodies with their own guide — [Award Approver & Procurement Committees](16_award_approver_committees.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from first need to final closure as **one controlled record**. A requester raises a Purchase Request (PR — the formal record of a business need). The system routes it through business and budget approvals. Procurement picks a sourcing route. Vendors bid in sealed envelopes. Evaluation committees judge the bids. An award is approved by the right approval authority (the people allowed to approve at that value), a contract and Purchase Order (PO) follow, deliveries arrive, and the file closes. Every decision is taken in-system with a recorded reason, and history is never deleted — committee work stays permanently reconstructable.

The platform is driven by configuration, not fixed names. Your site's settings decide the workflow stages, the approval bands, the sourcing routes, the scoring templates and the committee composition templates. No-conflict rules — the system never lets one person hold both sides of a sensitive step — run automatically. The ones that touch you most: the request's requester can never sit on the committee, nobody may overwrite another member's score, and commercial data stays sealed until the technical evaluation is locked and qualification is confirmed.

A typical corporate request travels this path (event requests run a variant; some routes skip stages — your site's settings decide):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Committee Member acts across the BEAST PROC journey](published/assets/figures/lifecycle_12.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the correction and exit loops. Approval authority is checked at the moment of approval — it is not a separate stage.

Records you will meet: the **request** (the need), the **tender** (the sourcing exercise — not a business Event such as Soundstorm), the **evaluation** (assignments, scores, ranking), and — your home — the **committee**: its members, conflict-of-interest declarations, votes and decision. A tender can carry **multiple weighted committees** (for example a technical committee and a commercial committee); the committee's **weight** and **approving** flag decide whose decision rules. Requests are corporate (Business Unit — BU) or event context; event tenders add an operational addendum and event tags, but committee mechanics are identical.

For you specifically: BEAST PROC turns committee service from meetings-and-minutes into governed records — a personal conflict-of-interest declaration before you see anything, independent sealed scoring, one permanent vote with a required reason, and a member count the system enforces. That is what protects you personally when an outcome is challenged: the record shows you were independent, informed and on the record.

## C. Role definition

- **Mission:** bring independent expert judgment to the evaluation — declare independence, score what you are assigned, vote once with reasons, and stand behind the committee's recorded outcome.
- **Authority / decision rights:** your conflict-of-interest declaration; your scores on assigned criteria; **one vote** on the committee's outcome, chosen from: approve, approve with conditions, return, reject, abstain (conflict) — each with a required reason. You do not decide the award itself; the committee's verdict feeds the award chain.
- **Required inputs:** the tender scope and criteria; the sealed-envelope content that matches your committee's kind (technical members see technical envelopes; commercial members see the opened commercial envelopes of qualified bidders); the evaluation results at voting time.
- **Outputs / evidence:** a logged conflict-of-interest declaration; permanent score records; one permanent vote record with a reason. A vote with conditions, or a return vote, also creates **evidence tasks** that block the award recommendation until they are satisfied.
- **Visibility:** your committee and its records; your own assignments and scores (others' scores only after the evaluation completes); the ranking after the technical lock. What you can *read* in the system depends on the access roles you hold — the membership record gives you your voting and scoring identity, not screen access.
- **Restricted info:** commercial content before the opening ceremony (for technical-kind members: never, until the evaluation completes); non-qualified bidders' commercial envelopes (sealed forever); the internal event rate cards (no evaluator access).
- **Never do:** access records before declaring your conflict-of-interest status; vote twice or try to change a cast vote (votes are permanent); overwrite anyone's score (the only change path is a moderation settled by the original evaluator); contact bidders directly; lobby other members to change recorded votes; sit on a committee for a request you raised.
- **No-conflict boundaries:** **the requester is excluded** — the committee cannot be formed while the request's requester is an active member (your site's settings control this switch). **External members are barred from any commercial committee.** Score overwriting is barred for everyone. If a conflict emerges for you, your path is abstain (conflict) or replacement — never quiet participation.
- **Membership mechanics (what makes you a member):**
  - A membership record with your user, the role "voting", and a **member kind**: internal (an employee with system access) or external (an outside expert who works through the reviewer portal and never joins commercial committees).
  - Composition can be loaded from a governed **committee template**, or from a Standing Committee picker that loads members, head and minimum count in one pick — the conflict-of-interest declaration is still made per review. Your site's settings decide what is available.
  - **The conflict-of-interest declaration is personal and required before access.** The system protects this rule: the committee cannot be formed until every member has declared, and only you (or an administrator) can declare on your row. Your identity — not menu visibility — is the control.
  - **Conflicted members are replaced by declared alternates** and the original row is deactivated — membership records are only ever added; history is never deleted.
  - **At least 3 voting-capable members are required** (the system refuses below that, with a message mentioning THR-001), with exactly one chair and one secretary (the secretary does not vote).
- **Upstream handoff to you:** appointment by the forming officer (Tender Administrator or Chair); assignments are generated when the Bid Opener starts the evaluation. **Downstream handoff from you:** your vote. When everyone has voted and the non-abstaining votes still meet the minimum count, the chair closes voting and endorses; the committee's decision becomes the tender's **engagement verdict** through the ruling-vote mechanism (below).
- **The ruling vote (whose committee decides):** when a tender has multiple committees, the **highest-weight approving committee** is the ruling committee, and *its* decision (approved or rejected) is the engagement verdict — always, not just for ties. Lower-weight approving committees are advisory. A heavier committee that only scores (not flagged as approving) never rules. A rejected verdict blocks the award recommendation and blocks the request from leaving Evaluation.
- **Delegation/backup:** votes and scores are personal — no delegation. If you are unavailable or conflicted, the forming officer substitutes an alternate (history preserved). The chair's endorsement step has its own delegate mechanics — see the [Committee Chair](13_committee_chair.md) guide.

## D. My work and navigation

How work reaches you depends on your member kind:

**Internal members** (holding an evaluator or chair access role):
1. **Notifications and tasks** — appointment and stage tasks appear under **My Notifications** and **My Role Workspace** (**Claim**/**Complete**).
2. **Committee screens** — **BEAST PROC ▸ Evaluation ▸ Committee Reviews** shows committees; the committee form carries your member row with the **Declare** button and the votes list. The Evaluation menu is visible to evaluator, chair, secretary, tender-admin and bid-opener roles. A voting member holding **none** of those roles will not see these menus, even though the membership is valid — so appointments for internal members should come with the matching evaluator access role.
3. **Scoring** — **Evaluation ▸ My Scoring**. When the evaluation starts, voting members are automatically assigned every criterion of their committee's kind × bidder.

**External members:**
4. **Reviewer portal** — log in and open /reviewer/beast (**My Reviews**): your assigned evaluations, scope-document titles, and a scoring screen. It deliberately shows as little as possible: bidder identity but no commercial cost data, document titles but not the files themselves. Scores are recorded as you, with the same protections as the internal screens. External members are never placed on commercial committees.

Finding a record: from the notification link, or Committee Reviews filtered by the tender reference number. Remember: seeing a menu is not permission — voting and scoring rights are checked on the server against your membership and assignments.


### What it looks like

![A committee — members, conflict declarations, votes and the decision](published/assets/screens/committee_form.png)

*Screenshot — A committee — members, conflict declarations, votes and the decision.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Committee being formed | You are appointed | **Declare** your conflict-of-interest status on your own member row | Personal declaration; the committee cannot be formed until ALL members declare (a protected rule) | Logged declaration | Forming officer (**Constitute**) | Conflicted → replaced by an alternate; your row deactivated, never deleted | Formation blocks until done |
| Committee formed / evaluation in progress | Assignments are generated automatically for voting members | Score your assigned criteria (see the evaluator guides) | Own assignments only; reasons required; scores permanent | Score records | Chair (technical lock) / ranking | A moderation, settled by the original evaluator | Task deadlines per your site's settings |
| Voting open | Scoring and ranking done; the committee must take its decision | Cast your **one** vote: approve / approve with conditions / return / reject / abstain (conflict), with a required reason | One vote per member, permanent; conditions and returns create evidence tasks | Vote record + reason (+ blocking tasks if conditional) | Chair (**Close Voting** — needs everyone voted AND enough non-abstaining votes) | A return vote sends the matter back with your stated conditions | Chair chases missing votes |
| Endorsement / decision | The chair endorses and records the committee decision | Observe; answer follow-ups on your conditions | Chair-only **Endorse & Close**, **Approve Outcome** / **Reject Outcome** (a reason is required when the decision goes against the computed result) | Committee closed; decision recorded | Buyer/award chain — governed by the **ruling committee's** verdict | A rejected verdict blocks the award and the request's exit from Evaluation | — |

**Not applicable to this role:** everything on the request's journey outside Evaluation (intake, approvals, budget, sourcing, tendering and bidding mechanics, award approval, contract, purchase order, delivery, closeout); **Confirm Qualified** (Tender Administrator); the commercial opening ceremony (Bid Openers); closure packs (Secretary/Chair). Direct and framework routes create no evaluation and therefore no committee.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Committee structure: conflict-cleared, quorum of at least 3, one chair, a non-voting secretary](published/assets/figures/fig_committee.svg)

*Figure — Committee structure: conflict-cleared, at least 3 voting members, one chair, a non-voting secretary.*


### F.1 Declare your conflict-of-interest status (before anything else)

1. **Trigger:** you are added to a committee (directly, from a template, or via the Standing Committee picker — the declaration is still made per review).
2. **Where:** your member row on the committee form (internal), or as directed for external members.
3. **Review:** every listed bidder against your financial, personal and professional ties.
4. **Control checks:** the declaration is **personal** — only your own user (or an administrator) can declare on your row. The committee cannot be formed until all members have declared. The system protects this rule; it is not a formality.
5. **Action:** press **Declare** on your row (the declaration box can only be set through the button).
6. **Reason/evidence:** a genuine conflict means saying so — you will be **replaced by a declared conflict-free alternate**; your row is deactivated, never deleted.
7. **System result:** your declaration is logged. When the composition passes — at least 3 voting members, one chair, one secretary, all declarations in, the requester absent, no externals on a commercial committee — the officer can press **Constitute**.
8. **Next owner:** the forming officer (Tender Administrator / Chair).
9. **Correction:** conflict discovered later → tell the chair at once and stop scoring; the vote option abstain (conflict) exists for exactly this.
10. **Done when:** your declaration is recorded and the committee shows constituted.

### F.2 Score your assignments (voting members are scorers)

1. **Trigger:** the Bid Opener starts the evaluation; the system generates one assignment per **voting member × criterion of your committee's kind × bidder**.
2. **Where:** **Evaluation ▸ My Scoring** (internal) or the reviewer portal at /reviewer/beast (external).
3. **Action:** score 0–100 with a required reason per assignment; attach evidence for extreme scores. Scores are saved once and can never be edited; corrections go through a chair-requested moderation that returns to you. Full detail: [Technical Evaluator](10_technical_evaluator.md) §F / [Commercial Evaluator](11_commercial_evaluator.md) §F.
4. **Control checks:** technical-kind members never see commercial envelopes; commercial-kind scoring opens only after the technical lock, the recorded qualification and the dual-control opening ceremony.
5. **Done when:** all your assignments are scored and any moderation on your scores is settled.

### F.3 Cast your vote

1. **Trigger:** scoring is complete (and for commercial matters, the ranking is computed); the chair calls the vote.
2. **Where:** the committee form's votes area (internal members).
3. **Review before voting:** the evaluation results your committee is deciding on — technical qualification against the pass mark, or the combined ranking — plus any compliance flags raised during scoring.
4. **Control checks:** **one vote per member, permanent once cast**; the reason is required.
5. **Action:** choose exactly one — **approve** · **approve with conditions** · **return** · **reject** · **abstain (conflict)** — and write your reason.
6. **Reason/comment/evidence:** if you vote *approve with conditions* or *return*, the system creates **evidence tasks** carrying your conditions. These tasks **block the award recommendation** until satisfied — so state conditions precisely and verifiably.
7. **System result:** a permanent vote record. The chair can press **Close Voting** only when everyone has voted and the non-abstaining count still meets the minimum.
8. **Next owner:** the Committee Chair (**Close Voting**, then **Endorse & Close**; the decision itself is recorded via **Approve Outcome** / **Reject Outcome**, with a required reason when it goes against the computed result).
9. **Correction/refusal:** a cast vote cannot be edited. If facts change materially before closure, raise it with the chair — the governed paths are the chair's return and endorse mechanics, not vote editing.
10. **Done when:** your vote is recorded; voting closes; the committee is endorsed and closed.

### F.4 Understand what your committee's decision does (ruling vote)

1. **Multiple committees:** a tender may carry several weighted committees. The **ruling committee** is the highest-weight committee flagged as *approving* (ties go to the lead committee, then the oldest). Its decision — approved or rejected — becomes the tender's **engagement verdict**. This is always in force, not only for ties.
2. **Consequences:** a rejected verdict blocks the buyer's award recommendation and blocks the request from leaving Evaluation. Lower-weight approving committees are advisory. A heavier committee that only scores never rules.
3. **Your part:** your vote moves your committee's decision; whether your committee rules depends on its configured weight and approving flag — your site's settings decide those.
4. **Done when:** the verdict is recorded and the award chain proceeds (or the return/reject loop runs).

## G. Decision guide

| Situation | Vote / act | Notes |
|---|---|---|
| Evaluation is sound; the outcome is supported by the scores | **approve** | A reason is still required |
| Sound, but something specific must be fixed or evidenced first | **approve with conditions** | Conditions become evidence tasks that block the award until done — write them verifiably |
| A process or content defect needs rework before a decision | **return** | Same blocking-task mechanism; state exactly what must change |
| The outcome is not supportable (non-compliance, integrity concern) | **reject** | If yours is the ruling committee, this blocks the award and the request's exit from Evaluation |
| You have (or discover) a conflict | **abstain (conflict)** — or seek replacement before voting | The minimum count must still hold among non-abstaining votes; if it can't, the officer substitutes an alternate |
| Asked to vote against the computed pass/fail outcome | The committee may — but the chair must record a reason when the decision contradicts the computation | Your own vote reason should address the divergence |
| Pressure to change a recorded vote | Refuse | Votes are permanent; escalate pressure to the Guardian or the Head of Procurement |
| Recommend vs override boundary | The committee recommends and gives its verdict; overriding a recommendation downstream is the award chain's governed, justified act — never the committee's edit | See [Award Approver & Procurement Committees](16_award_approver_committees.md) |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Marketing BU (corporate) runs an RFQ (request for quotation) for exhibition-stand fabrication. One committee — technical-kind, approving, five people: a chair, a secretary, you and two other voting members. Three bidders.

**Starting state:** committee being formed; you are appointed as a voting member.

**Your actions:**
1. Press **Declare** on your row — no conflicts. Formation proceeds once all five rows are declared.
2. After **Start Evaluation**, score your assigned criteria × 3 bidders in **My Scoring**, with a reason on every score.
3. Two bidders pass the technical mark of 70 (your site's settings decide the mark); the ranking follows after the commercial steps.
4. The chair calls the vote: you vote **approve** with your reason ("scores consistent, both qualified bids compliant").
5. The chair closes voting (everyone voted, at least 3 non-abstaining) and endorses. The committee's approved decision becomes the engagement verdict — this is the only approving committee, so it rules.

**BU/event context:** corporate; no event controls.
**Route + why:** RFQ per the configured value band — your site's settings decide the bands.
**Input/output artifacts:** in — envelopes, criteria; out — a declaration, scores, one vote.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Appointment + **Constitute** (all declarations in) | Committee | formed |
| You (+ members) | Scores with reasons | Chair | technical complete → locked |
| You | Vote **approve** + reason | Chair | vote recorded (permanent) |
| Chair | **Close Voting** → **Endorse & Close** | Buyer/award chain | committee closed, verdict approved |

**Exception/correction loop:** one member forgets to vote; **Close Voting** is refused until every member has voted — the chair chases; no workaround exists.
**Confidentiality & no-conflict rules:** the requester not on the committee; scores sealed until completion; your vote permanent.
**Final result:** the award recommendation proceeds on the ranking.
**Common mistake + recovery:** voting "approve" with an empty or token reason. The reason is required and audited; if your recorded reason was inadequate, give the chair a written supplement for the committee record — the vote itself stays as cast.

### Example 2 — Event framework call-off

**Scenario facts:** a Soundstorm event request: security services largely covered by a framework agreement (a call-off — an order under the existing agreement — with no evaluation and no committee), plus an uncovered crowd-analytics line that goes RFQ with a committee. You are a voting member for that committee only.

**Starting state:** the call-off package executing without you; the RFQ package's tender closed; committee being formed.

**Your actions:**
1. Understand the split: call-offs skip competition, invitation and evaluation only — business approval, budget, approval authority, vendor eligibility, purchase-order controls and audit all still ran. No committee exists for the covered line, and that is correct.
2. Declare your conflict-of-interest status. One appointed member declares a conflict (their spouse works for a bidder) — the officer substitutes the declared alternate; the conflicted row remains visible, deactivated.
3. Score your assignments for the RFQ package (event context: bidders also completed the operational addendum; internal rates stay confidential).
4. Vote **approve with conditions**: you require the winning bidder's data-protection certificate to be evidenced before award. The system creates an evidence task that blocks the award recommendation until it is satisfied.
5. The buyer attaches the certificate; the task closes; the award proceeds.

**BU/event context:** event — event tag + operational addendum on the competitive package.
**Route + why:** framework call-off (covered) + RFQ (uncovered).
**Input/output artifacts:** in — envelopes, addendum-based estimates (figures, not rate cards); out — a declaration, scores, a conditional vote + blocking task.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Forming officer | Alternate substitution (history preserved) | Committee | composition valid |
| You | Vote **approve with conditions** + reason | Chair + Buyer | evidence task created |
| Buyer | Evidence attached, task done | Award chain | recommendation unblocked |
| Chair | **Endorse & Close** | Award chain | committee closed, verdict approved |

**Exception/correction loop:** the alternate substitution above — handled entirely through governed replacement, never by editing the conflicted member's row.
**Confidentiality & no-conflict rules:** the conflicted member never accessed the records (the declaration gate comes before access); the requester excluded; internal rates hidden.
**Final result:** the covered scope delivered under the framework agreement; the competitive line awarded once your condition was evidenced.
**Common mistake + recovery:** writing a vague condition ("vendor should prove compliance"). Vague conditions create unresolvable blocking tasks. Recovery: give the chair a precise restatement for the task's evidence requirement; next time, write conditions as verifiable artifacts.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a high-value staging and rigging requirement escalated to a formal **tender**; five bidders; **two committees** — Technical (approving, weight 60) and Commercial (approving, weight 40); the weights are your site's settings. You are a voting member of the Technical committee. Sealed envelopes, dual-control opening, the full award chain.

**Starting state:** both committees being formed; tender submissions closed.

**Your actions:**
1. Declare your conflict-of-interest status; all members of both committees declare; both are formed (each with at least 3 voting members, one chair, one secretary; the request's requester was automatically blocked from appointment; the external acoustics expert sits on the Technical committee only — externals are barred from commercial committees).
2. Score your technical assignments across 5 bidders; settle one moderation on your T2 score.
3. Technical lock → three bidders qualify at the template's pass mark; **Confirm Qualified**; dual-control opening; the commercial committee scores; the ranking computes at the tender's frozen weighting.
4. Your committee votes on the technical outcome: you vote **approve**. The Commercial committee votes **approve** as well.
5. Ruling vote: the Technical committee is the highest-weight approving committee, so **its** decision is the engagement verdict — had it rejected, the award and the request's exit from Evaluation would be blocked regardless of the commercial vote.
6. The chairs endorse; the committees close; the buyer recommends the top-ranked bidder; chair endorsement and approval-authority sign-off follow downstream.

**BU/event context:** corporate, multi-package, high value.
**Route + why:** tender — value band + an approved, documented deviation.
**Input/output artifacts:** in — scope documents, envelopes, ranking; out — a declaration, scores, a moderation revision, one vote.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Officer | Form both committees (all declarations, member minimum, no requester, external on technical only) | Committees | formed |
| You | Technical scores + moderation revision | Chair | technical locked |
| Tender Administrator / Bid Openers | **Confirm Qualified** → dual-control opening | Commercial committee | commercial opened |
| Both committees | Votes + reasons | Chairs | decisions recorded |
| System (ruling vote) | The highest-weight approving committee's decision = engagement verdict | Award chain | verdict approved |
| Buyer → Chair → approval authority | Recommend → **Endorse** → approve | Legal / PO Issuer | request reaches Award → Contract |

**Exception/correction loop:** midway, a bidder's parent company acquires your employer's key supplier — a new potential conflict. You inform the chair, stop scoring, and are replaced by the alternate for the remainder. Your existing scores are handled through the chair's governed moderation and correction path, and the vote is cast by the alternate, not you.
**Confidentiality & no-conflict rules:** two eliminated bidders' commercial envelopes sealed forever; the requester excluded; preparer, authorizer and opener are three different people at the ceremony; votes and scores permanent.
**Final result:** award to the top combined score, endorsed and approved at the right authority. The committee record — declarations, scores, votes, reasons — forms the defensible evidence base.
**Common mistake + recovery:** assuming the "biggest" committee automatically decides. Weight only counts among *approving* committees — a heavier committee that only scores never rules. If a verdict surprises you, check the weights and approving flags with the chair rather than disputing the outcome informally.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Cannot see the committee or evaluation menus | The membership record gives identity, not screens: internal members also need an evaluator or chair access role for the Evaluation menus | Ask the System Administrator to grant the matching access role (governed and logged) | System Administrator | Never share another user's login |
| Cannot act before the committee is formed | Declarations incomplete — access is gated on the conflict-of-interest declarations (a protected rule) | Declare yours; the officer chases the rest | All members / Officer | No peeking before declaring |
| Formation refused (the message mentions THR-001) | Fewer than 3 voting members, a missing chair or secretary, the requester among the members, or an external on a commercial committee | The officer fixes the composition (alternates, appointments) | Forming officer | The member minimum and exclusions are hard rules |
| **Declare** fails on a colleague's row | Declarations are personal — only the member (or an admin) declares their own row | Each member declares for themselves | Each member | Never declare for someone else |
| A cast vote needs changing | Votes are permanent by design | Raise material new facts with the chair; the governed paths are the chair's return and endorse mechanics | Chair | No vote editing, ever |
| **Close Voting** refused | Not everyone has voted, or non-abstaining votes fell below the minimum | Chase missing votes; if abstentions broke the minimum, the officer substitutes alternates | Chair / Officer | — |
| Award blocked after your conditional vote | Your evidence task is open — working as designed | Verify the evidence when produced; the task closes and the award unblocks | Buyer (evidence) + task owner | Do not waive conditions informally |
| Verdict rejected and the request is stuck in Evaluation | The ruling committee rejected — the block is intentional | The return/reject loop runs (re-evaluation, retender or closure) under the chair and Head of Procurement | Chair / Head of Procurement | Never advance around a rejected verdict |
| You can suddenly see others' scores | The evaluation reached completed/locked — normal | — | — | — |
| An external member cannot open the internal screens | External members work through the reviewer portal at /reviewer/beast only | Use the portal; report access faults to the Tender Administrator | Tender Admin / Sysadmin | Externals never get commercial access |

## J. Checklists and quick reference

**Start of task (appointment)**
- [ ] I am not the requester of this purchase request
- [ ] My conflict-of-interest status is honestly assessed and **declared on my own row**
- [ ] Committee formed (at least 3 voting members, one chair, one secretary)
- [ ] I can reach my worklist (My Scoring / reviewer portal)

**Before casting my vote**
- [ ] All my assignments scored; my moderations settled
- [ ] I reviewed the results my committee is deciding on
- [ ] My vote is one of: approve / approve with conditions / return / reject / abstain (conflict)
- [ ] My reason is written and specific; conditions (if any) are verifiable artifacts

**Handoff**
- [ ] Vote recorded; the chair can close voting
- [ ] My conditional-vote tasks have clear evidence requirements
- [ ] Any late conflict or integrity concern reported to the chair

**Confidentiality / no-conflict rules**
- [ ] No access before my declaration
- [ ] No commercial data seen before the ceremony (technical-kind members: none at all until completion)
- [ ] No score overwritten; no vote changed
- [ ] No bidder contact outside the governed Q&A

**Status glossary (role-relevant)**
| Status | Meaning |
|---|---|
| Committee being formed | Members being appointed; declarations being collected |
| Formed (constituted) | Composition valid; work may begin |
| Voting → voting closed | All votes in; enough non-abstaining votes |
| Closed | Chair endorsed; decision final |
| Decision approved / rejected | The committee's recorded outcome |
| Engagement verdict | The ruling (highest-weight approving) committee's decision — governs the award and the request's exit |

**Escalation contacts (by role):** committee process, voting, moderation → **Committee Chair**; appointments, composition, alternates → **Tender Administrator** (forming officer); records and closure packs → **Committee Secretary**; integrity concerns, pressure on members, confidentiality breaches → **Guardian** and **Head of Procurement**; screen access → **System Administrator**.

**Links:** [Committee Chair](13_committee_chair.md) · [Committee Secretary](14_committee_secretary.md) · [Technical Evaluator](10_technical_evaluator.md) · [Commercial Evaluator](11_commercial_evaluator.md) · [External Reviewer](15_external_reviewer.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [Award Approver & Procurement Committees](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
