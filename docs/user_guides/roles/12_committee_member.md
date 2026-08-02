# BEAST PROC Role Guide — Committee Member (Voting)

## A. Guide identity

- **Role:** Committee Member (Voting) — a person appointed to an evaluation committee for a specific tender, who declares independence, scores assigned criteria, and casts one formal, immutable vote on the committee's outcome.
- **System group mapping:** **none — this persona has no dedicated `res.groups` security group.** **[Current]** Membership is a data record: a `beast.committee.member` row with `role = voting` on a specific committee (member roles are chair, secretary, voting, observer; chair + voting are the voting-capable roles). What you can do flows from that row — vote eligibility and scoring assignments key on your user matching the member row, not on any group. In practice you will also hold internal role groups (typically [Technical Evaluator](10_technical_evaluator.md) `group_role_technical_evaluator` or [Commercial Evaluator](11_commercial_evaluator.md) `group_role_commercial_evaluator`) so the evaluation screens are visible to you; external members instead work through the reviewer portal. **[Current]**
- **Audience:** anyone appointed as a voting member of a tender evaluation committee — internal specialists and external experts alike.
- **Purpose:** what committee membership means, the conflict-of-interest (COI) gate, how scoring and voting work, and how the committee's decision governs the outcome.
- **Current-state as of 2026-08-02.** Describes the `additional-changes` branch state. **[Configuration-dependent]** items can be tuned by your administrator; **[Planned]** items are not live.
- **Related roles/aliases:** "evaluation committee member", "voting member", "panel member". Related guides: [Committee Chair](13_committee_chair.md), [Committee Secretary](14_committee_secretary.md), [Technical Evaluator](10_technical_evaluator.md), [Commercial Evaluator](11_commercial_evaluator.md), [External Reviewer](15_external_reviewer.md). Note: the **Procurement Committee** and **Executive Procurement Committee** (subcontracting authorities) are different bodies with their own guide — [Award Approver & Procurement Committees](16_award_approver_committees.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from the first business need to final closure as **one controlled record**: a requester raises a Purchase Request (PR), the system routes it through business and budget approvals, procurement selects a sourcing route, vendors bid in sealed envelopes, evaluation committees judge the bids, an award is approved under the Delegation of Authority (DoA), a contract and Purchase Order (PO) follow, deliveries are received, and the file is closed. Every decision is taken in-system with a recorded reason; the audit trail is append-only, so committee work is permanently reconstructable.

The platform is **configuration-driven**: workflow stages, approval bands (the approval matrix), sourcing routes, evaluation templates and committee composition templates all come from governed configuration, not hard-coded names. Segregation of duties (SoD) runs automatically — the rules that touch you most: the PR's requester can never sit on the committee, nobody may overwrite another member's score, and commercial data stays sealed until the technical evaluation is locked and qualification is confirmed.

A typical corporate PR travels this backbone (event-context PRs run a variant workflow; routes can skip stages) **[Configuration-dependent]**:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as correction/exit loops. DoA is resolved at approval time, not a separate stage. **[Current]**

Records you will meet: the **PR** (the need), the **tender** (`beast.tender.event` — the sourcing exercise; distinct from a business **Event** such as Soundstorm), the **evaluation** (assignments, scores, ranking), and — your home — the **committee** (`beast.committee`): its members, COI declarations, votes and decision. A tender can carry **multiple weighted committees** (for example a technical committee and a commercial committee); the committee's **weight** and **approving** flag determine whose decision rules. Requests are **corporate (Business Unit — BU)** or **event** context; event tenders add an operational addendum and event dimensions, but committee mechanics are identical.

For you specifically: BEAST PROC turns committee service from meetings-and-minutes into governed records — a personal COI declaration before you see anything, independent sealed scoring, one immutable vote with a mandatory reason, and quorum arithmetic the system enforces. That is what protects you personally when an outcome is challenged: the record shows you were independent, informed and on the record.

## C. Role definition

- **Mission:** bring independent expert judgment to the evaluation — declare independence, score what you are assigned, vote once with reasons, and stand behind the committee's recorded outcome.
- **Authority / decision rights:** your COI declaration; your scores on assigned criteria; **one vote** on the committee's outcome, chosen from: `approve`, `approve with conditions`, `return`, `reject`, `abstain (conflict)` — each with a mandatory reason. **[Current]** You do not decide the award itself; the committee's verdict feeds the award chain.
- **Required inputs:** tender scope and criteria; sealed-envelope content appropriate to your committee's kind (technical members see technical envelopes; commercial members see opened commercial envelopes of qualified bidders); the evaluation results at voting time.
- **Outputs / evidence:** audited COI declaration; immutable score rows; one immutable vote record with reason; conditions/return votes additionally spawn **evidence-required tasks** that block the award recommendation until satisfied. **[Current]**
- **Visibility:** your committee and its records; your own assignments and scores (others' scores only after the evaluation completes); ranking after technical lock. What you can *read* in the backend depends on the internal role groups you hold — the member row itself grants voting/scoring identity, not screen access. **[Current]**
- **Restricted info:** commercial content before the opening ceremony (for technical-kind members: always, until the evaluation completes); non-qualified bidders' commercial envelopes (sealed forever); internal rate cards (Event Operational Pricelists — no evaluator access). **[Current]**
- **Never do:** access records before declaring COI; vote twice or try to change a cast vote (immutable); overwrite anyone's score (SOD-04 — moderation resolved by the original evaluator is the only change path); contact bidders directly; lobby other members to change recorded votes; sit on a committee for a PR you requested.
- **SoD boundaries:** **the requester is excluded** — constitution is blocked if the PR requester is an active member **[Current]** (tied to the SOD-REQ-APPROVE switch **[Configuration-dependent]**); **external members are barred from any commercial committee** **[Current]**; score overwriting barred (SOD-04); if your conflict emerges, your path is `abstain (conflict)` or replacement — never quiet participation.
- **Membership mechanics (what makes you a member):**
  - A `beast.committee.member` row with your user, role `voting`, and a **member kind**: `internal` (an employee with backend access) or `external` (an outside expert who works through the `/reviewer/beast` portal and never joins commercial committees). **[Current]**
  - Composition can be loaded from a governed **committee template** (or a Standing Committee picker that loads members, head and quorum in one pick — COI still declared per review). **[Current]** **[Configuration-dependent]**
  - **COI declaration is personal and mandatory before access** — a protected invariant: the committee cannot be constituted until every member has declared, and only you (or an administrator) can declare on your row; the identity guard, not menu visibility, is the control. **[Current]**
  - **Conflicted members are replaced by declared alternates** and the original row is deactivated — membership is **append-only**; history is never deleted. **[Current]**
  - **Quorum is at least 3** voting-capable members (hard THR-001 error below that), with exactly one chair and one secretary (the secretary is non-voting). **[Current]**
- **Upstream handoff to you:** appointment by the constituting officer (Tender Administrator or Chair); assignments generated when the Bid Opener starts the evaluation. **Downstream handoff from you:** your vote; when all have voted and non-abstaining votes still meet quorum, the chair closes voting and endorses; the committee's decision becomes the tender's **engagement verdict** through the ruling-vote mechanism (below).
- **The ruling vote (whose committee decides):** when a tender has multiple committees, the **highest-weight approving committee** is the ruling committee, and *its* decision (approved/rejected) is the engagement verdict — always in force, not just for ties. Lower-weight approving committees are advisory; heavier committees that are score-only (not flagged approving) never rule. A `rejected` verdict blocks the award recommendation and the PR's exit from evaluation. **[Current]**
- **Delegation/backup:** votes and scores are personal — no delegation. Unavailability or conflict → alternate substitution by the constituting officer (append-only). The chair's endorsement step has its own delegate mechanics — see the [Committee Chair](13_committee_chair.md) guide.

## D. My work and navigation

How work reaches you depends on your member kind:

**Internal members** (holding evaluator/chair role groups):
1. **Notifications and tasks** — appointment and stage tasks appear under **My Notifications** and **My Role Workspace** (**Claim**/**Complete**). **[Current]**
2. **Committee screens** — **BEAST PROC ▸ Evaluation ▸ Committee Reviews** shows committees; the committee form carries your member row with the COI **Declare** button and the votes list. The Evaluation menu is visible to evaluator/chair/secretary/tender-admin/bid-opener roles — a voting member holding **none** of those groups will not see these menus, even though the member row is valid; appointments for internal members should therefore come with the matching evaluator role group. **[Current]**
3. **Scoring** — **Evaluation ▸ My Scoring** (voting members are auto-assigned every non-price criterion of their committee's kind × bidder when evaluation starts). **[Current]**

**External members** (`member_kind = external`):
4. **Reviewer portal** — log in and open `/reviewer/beast` (**My Reviews**): your assigned evaluations, scope-document titles, and a scoring screen. Least-exposure by design: bidder identity but no commercial cost data, document titles but not served files; scores are recorded as you, with the same guards as the backend. **[Current]** External members are never placed on commercial committees. **[Current]**

Finding a record: from the notification link, or Committee Reviews filtered by the tender reference (`TND/…`). Remember: menu visibility is not authorization — voting and scoring rights are enforced server-side against your member row and assignments.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| committee `draft` | You are appointed | **Declare** COI on your own member row | Personal declaration; committee cannot constitute until ALL members declare (protected invariant) | Audited COI declaration | Constituting officer (**Constitute**) | Conflicted → replaced by alternate; row deactivated (append-only) | Constitution blocks until done |
| committee `constituted` / evaluation `in_progress` | Assignments auto-generated for voting members | Score assigned criteria (see the evaluator guides) | Own assignments only; reasons mandatory; scores immutable | Score rows | Chair (technical lock) / ranking | Moderation resolved by the original evaluator (SOD-04) | Stage-task SLA **[Configuration-dependent]** |
| voting open | Scoring/ranking done; the committee must take its decision | Cast your **one** vote: approve / approve with conditions / return / reject / abstain (conflict), with a mandatory reason | One vote per member, immutable; conditions/returns spawn evidence-required tasks | Vote record + reason (+ blocking tasks if conditional) | Chair (**Close Voting** — requires all voted AND non-abstain ≥ quorum) | A `return` vote sends the matter back with your stated conditions | Chair chases missing votes |
| endorsement / decision | Chair endorses and records the committee decision | Observe; answer follow-ups on your conditions | Chair-only **Endorse & Close**, **Approve Outcome** / **Reject Outcome** (reason mandatory when against the computed result) | Committee `closed`; decision recorded | Buyer/award chain — governed by the **ruling committee's** verdict | `rejected` verdict blocks award and the PR's evaluation exit | — |

**Not applicable to this role:** everything on the PR spine outside evaluation (intake, approvals, budget, sourcing, tendering/bidding mechanics, award approval, contract, PO, delivery, closeout); **Confirm Qualified** (Tender Administrator); the commercial opening ceremony (Bid Openers); closure packs (Secretary/Chair). Direct and framework routes create no evaluation and therefore no committee.

## F. Step-by-step operating guide

### F.1 Declare your conflict-of-interest status (before anything else)

1. **Trigger:** you are added to a committee (directly, from a template, or via the Standing Committee picker — COI is still per review). **[Current]**
2. **Where:** your member row on the committee form (internal), or as directed for external members.
3. **Review:** every listed bidder against your financial, personal and professional ties.
4. **Control checks:** the declaration is **personal** — only your own user (or an administrator) can declare on your row; the constitution of the committee is blocked until all members have declared. This is a protected invariant, not a formality. **[Current]**
5. **Action:** press **Declare** on your row (the declaration checkbox is read-only except through the button). **[Current]**
6. **Reason/evidence:** a genuine conflict means saying so — you will be **replaced by a declared conflict-free alternate**; your row is deactivated, never deleted (append-only membership). **[Current]**
7. **System result:** audited declaration; when composition passes (quorum ≥ 3, one chair, one secretary, all COI in, requester absent, no externals on a commercial committee) the officer can **Constitute**. **[Current]**
8. **Next owner:** constituting officer (Tender Administrator / Chair).
9. **Correction:** conflict discovered later → tell the chair at once; abstain from further scoring; your vote option `abstain (conflict)` exists for exactly this.
10. **Done when:** your declaration is recorded and the committee shows `constituted`.

### F.2 Score your assignments (voting members are scorers)

1. **Trigger:** the Bid Opener starts the evaluation; the system generates one assignment per **voting member × non-price criterion of your committee's kind × bidder**. **[Current]**
2. **Where:** **Evaluation ▸ My Scoring** (internal) or `/reviewer/beast` (external).
3. **Action:** score 0–100 with a mandatory reason per assignment; evidence for extreme scores. Scores are create-only and immutable; corrections go through chair-requested moderation that returns to you. Full detail: [Technical Evaluator](10_technical_evaluator.md) §F / [Commercial Evaluator](11_commercial_evaluator.md) §F.
4. **Control checks:** technical-kind members never see commercial envelopes; commercial-kind scoring opens only after technical lock, recorded qualification and the dual-control opening ceremony. **[Current]**
5. **Done when:** all your assignments are scored and any moderation on your scores is resolved.

### F.3 Cast your vote

1. **Trigger:** scoring is complete (and for commercial matters, ranking computed); the chair calls the vote.
2. **Where:** the committee form's votes area (internal members).
3. **Review before voting:** the evaluation results your committee is deciding on — technical qualification against the floor, or the combined ranking — plus any compliance flags raised during scoring.
4. **Control checks:** **one vote per member, immutable once cast**; the reason is mandatory. **[Current]**
5. **Action:** choose exactly one: **approve** · **approve with conditions** · **return** · **reject** · **abstain (conflict)** — and write your reason.
6. **Reason/comment/evidence:** if you vote *approve with conditions* or *return*, the system spawns **evidence-required tasks** carrying your conditions; these tasks **block the award recommendation** until satisfied — so state conditions precisely and verifiably. **[Current]**
7. **System result:** immutable vote record; the chair can **Close Voting** only when everyone has voted and the non-abstaining count still meets quorum. **[Current]**
8. **Next owner:** Committee Chair (**Close Voting**, then **Endorse & Close**; the decision itself is recorded via **Approve Outcome** / **Reject Outcome**, with a mandatory reason when it goes against the computed result). **[Current]**
9. **Correction/refusal:** a cast vote cannot be edited. If facts change materially before closure, raise it with the chair — the governed paths are the chair's return/endorse mechanics, not vote editing.
10. **Done when:** your vote is recorded; voting closes; the committee is endorsed and `closed`.

### F.4 Understand what your committee's decision does (ruling vote)

1. **Multiple committees:** a tender may carry several weighted committees. The **ruling committee** is the highest-weight committee flagged as *approving* (ties resolve to the lead committee, then the oldest); its decision — approved or rejected — becomes the tender's **engagement verdict**. This is always in force, not only for ties. **[Current]**
2. **Consequences:** a `rejected` verdict blocks the buyer's award recommendation and blocks the PR from leaving the evaluation stage; lower-weight approving committees are advisory; a heavier score-only committee never rules. **[Current]**
3. **Your part:** your vote moves your committee's decision; whether your committee rules depends on its configured weight and approving flag. **[Configuration-dependent]**
4. **Done when:** the verdict is recorded and the award chain proceeds (or the return/reject loop runs).

## G. Decision guide

| Situation | Vote / act | Notes |
|---|---|---|
| Evaluation is sound; outcome supported by scores | **approve** | Reason still mandatory |
| Sound, but something specific must be fixed or evidenced first | **approve with conditions** | Conditions become evidence-required tasks that block the award until done — write them verifiably |
| Process or content defect that needs rework before a decision | **return** | Same blocking-task mechanism; state exactly what must change |
| Outcome not supportable (non-compliance, integrity concern) | **reject** | If yours is the ruling committee, this blocks award and the PR's evaluation exit |
| You have (or discover) a conflict | **abstain (conflict)** — or seek replacement before voting | Quorum must still hold among non-abstaining votes; if it can't, the officer substitutes an alternate |
| Asked to vote against the computed pass/fail outcome | The committee may — but the chair must record a mandatory reason when the decision contradicts the computation **[Current]** | Your own vote reason should address the divergence |
| Pressure to change a recorded vote | Refuse | Votes are immutable; escalate pressure to the Guardian / Head of Procurement |
| Recommend vs override boundary | The committee recommends/verdicts; overriding a recommendation downstream is the award chain's governed, justified act — never the committee's edit | See [Award Approver & Procurement Committees](16_award_approver_committees.md) |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Marketing BU (corporate) runs an RFQ for exhibition-stand fabrication; one committee (technical-kind, approving, quorum 3: chair, secretary, you + two other voting members); three bidders.

**Starting state:** committee `draft`; you are appointed as a voting member.

**Your actions:**
1. **Declare** COI on your row — no conflicts. Constitution proceeds once all five rows are declared.
2. After **Start Evaluation**, score your assigned criteria × 3 bidders in **My Scoring**, reasons on every score.
3. Two bidders pass the 70 technical floor **[Configuration-dependent]**; ranking follows after the commercial steps.
4. The chair calls the vote: you vote **approve** with your reason ("scores consistent, both qualified bids compliant").
5. Chair closes voting (all voted, non-abstain ≥ 3) and endorses; the committee decision `approved` becomes the engagement verdict — this is the only approving committee, so it rules.

**BU/event context:** corporate; no event controls.
**Route + why:** RFQ per the configured value band. **[Configuration-dependent]**
**Input/output artifacts:** in — envelopes, criteria; out — COI declaration, scores, one vote.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Appointment + **Constitute** (all COI in) | Committee | `constituted` |
| You (+ members) | Scores with reasons | Chair | technical complete → locked |
| You | Vote **approve** + reason | Chair | vote recorded (immutable) |
| Chair | **Close Voting** → **Endorse & Close** | Buyer/award chain | committee `closed`, verdict `approved` |

**Exception/correction loop:** one member forgets to vote; **Close Voting** is refused until every member has voted — the chair chases; no workaround exists.
**Confidentiality & SoD:** requester not on the committee; scores sealed until completion; your vote immutable.
**Final result:** award recommendation proceeds on the ranking.
**Common mistake + recovery:** voting "approve" with an empty or token reason. The reason is mandatory and audited; if your recorded reason was inadequate, give the chair a written supplement for the committee record — the vote itself stays as cast.

### Example 2 — Event framework call-off

**Scenario facts:** a Soundstorm event PR: security services largely covered by an MSA (framework call-off — no evaluation, no committee), plus an uncovered crowd-analytics line that goes RFQ with a committee. You are a voting member for that committee only.

**Starting state:** call-off package executing without you; RFQ package's tender closed; committee `draft`.

**Your actions:**
1. Understand the split: call-offs skip competition, invitation and evaluation only — business approval, budget, DoA, vendor eligibility, PO authority and audit all still ran. No committee exists for the covered line, and that is correct. **[Current]**
2. Declare COI. One appointed member declares a conflict (their spouse works for a bidder) — the officer substitutes the declared alternate; the conflicted row remains visible, deactivated.
3. Score your assignments for the RFQ package (event context: bidders also completed the operational addendum; internal rates stay confidential).
4. Vote **approve with conditions**: you require the winning bidder's data-protection certificate to be evidenced before award. The system spawns an evidence-required task that blocks the award recommendation until satisfied. **[Current]**
5. The buyer attaches the certificate; the task closes; award proceeds.

**BU/event context:** event — Event dimension + operational addendum on the competitive package.
**Route + why:** framework_calloff (covered) + RFQ (uncovered). **[Current]**
**Input/output artifacts:** in — envelopes, addendum-derived estimates (figures, not rate cards); out — COI, scores, conditional vote + blocking task.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Constituting officer | Alternate substitution (append-only) | Committee | composition valid |
| You | Vote **approve with conditions** + reason | Chair + Buyer | evidence-required task created |
| Buyer | Evidence attached, task done | Award chain | recommendation unblocked |
| Chair | **Endorse & Close** | Award chain | committee `closed`, verdict `approved` |

**Exception/correction loop:** the alternate substitution above — handled entirely through governed replacement, never by editing the conflicted member's row.
**Confidentiality & SoD:** conflicted member never accessed the records (COI gate precedes access); requester excluded; internal rates hidden.
**Final result:** covered scope delivered under the MSA; competitive line awarded once your condition was evidenced.
**Common mistake + recovery:** writing a vague condition ("vendor should prove compliance"). Vague conditions create unresolvable blocking tasks. Recovery: give the chair a precise restatement for the task's evidence requirement; next time, write conditions as verifiable artifacts.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a high-value staging/rigging requirement escalated to a formal **tender**; five bidders; **two committees** — Technical (approving, weight 60) and Commercial (approving, weight 40) **[Configuration-dependent]**; you are a voting member of the Technical committee. Sealed envelopes, dual-control opening, full award chain.

**Starting state:** both committees `draft`; tender `submission_closed`.

**Your actions:**
1. Declare COI; all members of both committees declare; both constitute (each with quorum ≥ 3, one chair, one secretary; the PR requester was auto-blocked from appointment; the external acoustics expert sits on the Technical committee only — externals are barred from commercial committees). **[Current]**
2. Score your technical assignments across 5 bidders; resolve one moderation on your T2 score.
3. Technical lock → three bidders qualify at the template floor; **Confirm Qualified**; dual-control opening; commercial committee scores; ranking computes at the tender's frozen weighting.
4. Your committee votes on the technical outcome: you vote **approve**. The Commercial committee votes **approve** as well.
5. Ruling vote: the Technical committee is the highest-weight approving committee, so **its** decision is the engagement verdict — had it rejected, the award and the PR's evaluation exit would be blocked regardless of the commercial vote. **[Current]**
6. Chairs endorse; committees close; the buyer recommends the top-ranked bidder; chair endorsement and DoA approval follow downstream.

**BU/event context:** corporate, multi-package, high value.
**Route + why:** tender — value band + approved deviation. **[Configuration-dependent]**
**Input/output artifacts:** in — scope package, envelopes, ranking; out — COI, scores, moderation revision, one vote.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Officer | Constitute ×2 (all COI, quorum, no requester, external on technical only) | Committees | `constituted` |
| You | Technical scores + moderation revision | Chair | technical locked |
| Tender Administrator / Bid Openers | **Confirm Qualified** → dual-control opening | Commercial committee | commercial opened |
| Both committees | Votes + reasons | Chairs | decisions recorded |
| System (ruling vote) | Highest-weight approving committee's decision = engagement verdict | Award chain | verdict `approved` |
| Buyer → Chair → DoA | Recommend → **Endorse** → approve | Legal / PO Issuer | PR `awarded` → `contracted` |

**Exception/correction loop:** midway, a bidder's parent company acquires your employer's key supplier — a new potential conflict. You inform the chair, stop scoring, and are replaced by the alternate for the remainder; your existing scores are handled through the chair's governed moderation/correction path, and your vote is cast by the alternate, not you.
**Confidentiality & SoD:** two eliminated bidders' commercial envelopes sealed forever; requester excluded; preparer ≠ authorizer ≠ opener at the ceremony; votes and scores immutable.
**Final result:** award to the top combined score, endorsed and DoA-approved; the committee record — COI, scores, votes, reasons — forms the defensible evidence base.
**Common mistake + recovery:** assuming the "biggest" committee automatically decides. Weight rules only among *approving* committees — a heavier score-only committee never rules. If a verdict surprises you, check the weights and approving flags with the chair rather than disputing the outcome informally.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Cannot see the committee/evaluation menus | The member row grants identity, not screens: internal members also need an evaluator/chair role group for the Evaluation menus | Ask the System Administrator to grant the matching role group (governed role assignment, audited) | System Administrator | Never share another user's login |
| Cannot act before constitution | COI declarations incomplete — access is COI-gated (protected invariant) | Declare yours; the officer chases the rest | All members / Officer | No pre-COI peeking |
| Constitution refused (THR-001) | Quorum < 3, missing chair/secretary, requester among members, or an external on a commercial committee | Officer fixes composition (alternates, appointments) | Constituting officer | Quorum and exclusions are hard rules |
| **Declare** fails on a colleague's row | Declarations are personal — only the member (or admin) declares their own row | Each member declares for themselves | Each member | Never declare for someone else |
| Cast vote needs changing | Votes are immutable by design | Raise material new facts with the chair; governed paths are the chair's return/endorse mechanics | Chair | No vote editing, ever |
| **Close Voting** refused | Not everyone has voted, or non-abstaining votes dropped below quorum | Chase missing votes; if abstentions broke quorum, the officer substitutes alternates | Chair / Officer | — |
| Award blocked after your conditional vote | Your evidence-required task is open — working as designed | Verify the evidence when produced; the task closes and the award unblocks | Buyer (evidence) + task owner | Do not waive conditions informally |
| Verdict `rejected` and the PR is stuck in evaluation | The ruling committee rejected — the block is intentional | The return/reject loop runs (re-evaluation, retender or closure) under the chair/Head of Procurement | Chair / Head of Procurement | Never advance around a rejected verdict |
| You can suddenly see others' scores | Evaluation reached `completed`/`locked` — normal | — | — | — |
| External member cannot open backend screens | External members work through `/reviewer/beast` only | Use the portal; report access faults to the Tender Administrator | Tender Admin / Sysadmin | Externals never get commercial access |

## J. Checklists and quick reference

**Start of task (appointment)**
- [ ] I am not the requester of this PR
- [ ] COI honestly assessed and **declared on my own row**
- [ ] Committee `constituted` (quorum ≥ 3, one chair, one secretary)
- [ ] I can reach my worklist (My Scoring / reviewer portal)

**Before casting my vote**
- [ ] All my assignments scored; my moderations resolved
- [ ] I reviewed the results my committee is deciding on
- [ ] My vote is one of: approve / approve with conditions / return / reject / abstain (conflict)
- [ ] My reason is written and specific; conditions (if any) are verifiable artifacts

**Handoff**
- [ ] Vote recorded; chair can close voting
- [ ] My conditional-vote tasks have clear evidence requirements
- [ ] Any late conflict or integrity concern reported to the chair

**Confidentiality / SoD**
- [ ] No access before COI declaration
- [ ] No commercial data seen before the ceremony (technical-kind members: none at all until completion)
- [ ] No score overwritten; no vote changed
- [ ] No bidder contact outside the governed Q&A

**Status glossary (role-relevant)**
| Status | Meaning |
|---|---|
| committee `draft` | Members being appointed; COI collection running |
| `constituted` | Composition valid; work may begin |
| voting → closed voting | All votes in; non-abstain ≥ quorum |
| `closed` | Chair endorsed; decision final |
| decision `approved`/`rejected` | The committee's recorded outcome |
| engagement verdict | The ruling (highest-weight approving) committee's decision — governs award/PR exit |

**Escalation contacts (by role):** committee process, voting, moderation → **Committee Chair**; appointments, composition, alternates → **Tender Administrator** (constituting officer); records and closure packs → **Committee Secretary**; integrity concerns, pressure on members, confidentiality breaches → **Guardian** and **Head of Procurement**; screen access → **System Administrator**.

**Links:** [Committee Chair](13_committee_chair.md) · [Committee Secretary](14_committee_secretary.md) · [Technical Evaluator](10_technical_evaluator.md) · [Commercial Evaluator](11_commercial_evaluator.md) · [External Reviewer](15_external_reviewer.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [Award Approver & Procurement Committees](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
