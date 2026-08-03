# BEAST PROC Role Guide — Committee Chair

## A. Guide identity

- **Role:** Committee Chairperson — you lead an evaluation committee for a tender or RFP (request for proposal). You protect the independence of scoring, close the committee's decision, and endorse or return the award recommendation.
- **Your access role in the system is called Committee Chair.** An administrator assigns it. It includes standard system access.
- **Second key:** the access role alone does not make you chair of anything. You chair a specific evaluation because the committee's member list names you as its Chair. The access role gives you the screens; the member listing gives you the seat.
- **Audience:** internal staff appointed to chair evaluation committees (typically senior technical or business leads).
- **Current-state as of 2026-08-02.** This guide describes the newest version of the system, which may not be live on your site yet — check with your administrator.
- **Related roles:** [Committee Member (Voting)](12_committee_member.md), [Committee Secretary](14_committee_secretary.md), [Technical Evaluator](10_technical_evaluator.md), [Commercial Evaluator](11_commercial_evaluator.md), [Tender Administrator](07_tender_administrator.md), [Bid Opener](08_bid_opener.md), [External Reviewer](15_external_reviewer.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs the whole purchasing journey as **one controlled record**. A business need enters as a purchase request (PR). That same record is then routed, approved, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed. Every step is recorded, and every decision belongs to a named person acting in a defined role.

Nothing in the flow is tied to individual people. **Your site's settings decide the path:**

- A workflow moves the request through stages.
- An approval matrix decides who must approve at each value band.
- Approval authority — who is allowed to approve at this value — is worked out at the moment of approval, not as a separate stage.
- No-conflict rules — the system never lets one person hold both sides of a sensitive step — block risky combinations. For example, a requester approving their own request, or a chair rewriting an evaluator's score.
- Tasks with deadlines land in each role's worklist. Documents and audit entries build up on the record. Notifications tell each role when the ball is in their court.

The records you will meet: the **request** (the need), the **sourcing case** (the buyer's decision on how to buy), the **tender** (the sealed competitive exercise, with a reference starting TND), the **evaluation** and its **committees** (your territory), the **award**, the **contract**, the **purchase order (PO)**, **receipts**, and the **closeout**. Requests are either **corporate** (business unit spend) or **event** context (tied to a festival such as SoundStorm, with event-specific finance codes and an Operational Addendum).

The typical corporate request journey:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Committee Chair acts across the BEAST PROC journey](published/assets/figures/lifecycle_13.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the governed exits. Event requests can follow a different stage set — your site's settings decide this.

As Committee Chair you own the heart of the Evaluation stage. The system assigns evaluation-stage tasks to your role, so they arrive in your worklist. Your job is to make the competition credible: enough members present, conflicts of interest declared before anyone touches bid content, scores entered independently and never overwritten, the wall between technical and commercial envelopes respected, and the committee's verdict recorded with reasons. Work in the system, not around it — the system's own record is what the no-conflict rules, the Guardian oversight team, and any later audit rely on. A decision made by e-mail or in a meeting, and back-filled later, is not a decision at all.

## C. Role definition

**Mission.** Lead the evaluation committee from set-up to closure so that the tender outcome is defensible: independent scores, moderated differences, a full vote, a reasoned verdict, and an endorsed (or returned) award recommendation.

**Authority / decision rights** (the system enforces all of these — they are not just visible buttons):

- Constitute the committee (shared with the Tender Administrator).
- Lock the technical phase. Reopen it only as an approved correction — impossible once commercial opening has been authorized or done; the oversight log records it.
- Request **moderation** of a score — the only lawful path to change a score.
- Compute the ranking; **Complete** and **Lock (Final)** the evaluation.
- Close committee voting; **Approve Outcome** or **Reject Outcome** (a reason is required when you decide against the computed result).
- **Endorse & Close** the committee; endorse or return the buyer's award recommendation; submit the award for approval.
- Delegate chair authority to another active committee member (see delegation below).

**Required inputs:** a constituted committee (enough members, conflicts of interest declared), the sealed bids, the evaluation criteria and weights frozen at tender release, evaluator scores with reasons, and the ranking basis.

**Outputs / evidence:** the committee decision with its reason, permanent votes, moderation records and how they were resolved, your endorsement, the frozen closure pack (with the Secretary), and the audit entries the system writes for each of these steps.

**Visibility.** You can see both technical and commercial envelope content — unlike technical evaluators, who the system limits to non-commercial envelopes. If you also hold another role, the no-conflict rules flag the combination rather than hiding data from you.

**Restricted information you must still respect:** the commercial content of bidders who did not qualify stays sealed forever. Internal event price lists are hidden from vendors and technical evaluators. Do not pass either to people who may not see them.

> **No-conflict rule: the chair NEVER writes scores.** This is not etiquette — the system enforces it twice. A no-conflict rule stops anyone overwriting another member's score, and the chair has **no permission to change score entries at all**. Only the assigned evaluator can create a score. The only change path is a moderation you request, which **the original evaluator** resolves by adding a revision.

**Never do:** score on behalf of a member; edit, delete or "fix" a score; open commercial envelopes (that is the Bid Opener's dual-control ceremony); put the requester on the committee; seat an external reviewer on a commercial committee; decide by e-mail or verbally and back-fill the record.

**Upstream, work reaches you from:** the Tender Administrator (tender content, Confirm Qualified) and the Bid Opener (Start Evaluation, envelope opening). **Downstream from you:** the Buyer (whose award recommendation you endorse or return) and the Award Approver, who approves the award at the Award stage.

**Delegation.** A committee has a **Chair Delegate** setting. Only the actual chair may delegate. The delegate must be an active member of that committee. The delegate then acts with the chair's access for outcome decisions and endorsement. Every delegation is logged. We could not confirm a dedicated button for this on the committee form — if you do not see one, ask the System Administrator rather than sharing your login.

## D. My work and navigation

How work reaches you:

1. **Tasks** — when a request enters the Evaluation stage, the system creates a task for the chair pool with a deadline. Open **BEAST PROC → My Role Workspace** and use **Claim** / **Complete**.
2. **Menus** — **BEAST PROC → Evaluation** gives you **My Scoring**, **Evaluation Center**, and **Committee Reviews**.
3. **Notifications** — **BEAST PROC → My Notifications**. Whether you also get e-mails depends on your site's settings.
4. **Award endorsement** — **BEAST PROC → Award → Award Center**. The award form's **Endorse** and **Return to Buyer** buttons are limited to your role. If the Award menu is not visible, open the award from the evaluation or the request — menu visibility is only presentation; the buttons and the system's own checks are the real control.
5. **Command Center** — the landing dashboard with **My Open Tasks** and **Waiting for My Approval** counters.

Finding a record: open **Open Evaluation Workspace** on a tender (once submissions are closed or later), or follow the evaluation link on the request (visible to evaluation roles). Filter Committee Reviews by committee status (Draft / Constituted / Closed).


### What it looks like

![The evaluation workspace — scoring progress, moderation and the ranking controls](published/assets/screens/evaluation_workspace.png)

*Screenshot — The evaluation workspace — scoring progress, moderation and the ranking controls.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Tendering / Bidding | Watching only — the committee can be prepared | None required; review the draft committee with the Tender Administrator | Criteria and weights sensible before release (they freeze at release) | — | Tender Administrator | — | — |
| Evaluation | You own this stage; committee work happens here | Constitute, oversee scoring, moderate, lock technical, (after opening) compute ranking, complete, lock; close voting; decide the outcome; **Endorse & Close** | At least 3 voting members; every member's conflict of interest declared before access; requester not a member; no externals on commercial committees; all scores in with reasons; score differences moderated | Committee decision + votes + moderation records + the lock entry; closure pack (with Secretary) | Buyer (award recommendation), then you again (endorse) | **Reject Outcome** (with reason) — a rejected verdict blocks the award and stops the request leaving Evaluation | Task deadline per your site's workflow settings |
| Evaluation (award step) | The Buyer recommends the award | **Endorse** or **Return to Buyer** (note required); optionally **Submit for Approval** | Evaluation locked; committee closed; verdict not rejected; a non-lowest recommendation carries written justification; no open evidence tasks | Endorsed award | Award Approver (request moves to Award) | **Return to Buyer** → award goes back to draft | — |
| Award | Watching — approvers decide | None (approvers act) | — | — | Award Approver / Legal | A refusal returns per the approval matrix | — |

**Not applicable to this role:** Draft, Submitted, Business Review, Budget Check, Approved, Sourcing, Contract, Purchase Order, Delivery, Closed — you have no required action there. Direct and framework routes skip Tendering, Bidding and Evaluation entirely, so no committee work exists on them.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Committee structure: conflict-cleared, quorum of at least 3, one chair, a non-voting secretary](published/assets/figures/fig_committee.svg)

*Figure — Committee structure: conflict-cleared, at least 3 voting members, one chair, a non-voting secretary.*

![Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control](published/assets/figures/fig_envelopes.svg)

*Figure — Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control.*


### F1. Constitute the committee

1. **Trigger:** a competitive tender needs its evaluation committee. The evaluation record was created automatically when the sourcing strategy completed.
2. **Where:** BEAST PROC → Evaluation → **Committee Reviews** → open the committee (or from the Evaluation Center).
3. **Review:** membership loaded from the governed committee template (your site's settings define it); exactly one chair and one secretary; members correctly marked internal or external.
4. **Control checks — the system enforces all of these when you constitute:**
   - **At least 3 voting members.** The system blocks constitution otherwise.
   - **Conflict of interest declared by every member before access** — a protected rule. Each member declares their own status; you cannot declare for them. Conflicted members must be replaced by declared conflict-free alternates. Membership changes only add history — the old entry is deactivated, never deleted.
   - **The requester cannot sit on the committee.** Blocked at constitution. Your site's settings control this switch; it is on by default.
   - **External reviewers are blocked from any commercial committee.** This is company policy, enforced by the system.
5. **Action:** click **Constitute** (available to the Tender Administrator and the Committee Chair).
6. **System result:** committee status becomes Constituted; the audit trail is updated.
7. **Next owner:** the Bid Opener clicks **Start Evaluation** on the tender. Scoring assignments generate automatically: every voting member × each non-price criterion of their committee's kind × each bidder.
8. **Correction path:** if a check fails, the message names the reason and who can fix it. Fix the membership and retry — never work around it by editing records directly.
9. **Done when:** the committee shows Constituted and every member's conflict declaration is on record.

### F2. Oversee independent scoring (and score your own assignments)

1. **Trigger:** the evaluation is in progress and assignments exist.
2. **Where:** **My Scoring** (Evaluation menu or the evaluation form button) for your own assigned criteria. The chair is a voting role and scores like any voting member.
3. **Control checks:** scores run 0–100 and a reason is required. Very low or very high scores (the usual bounds are 20 and 95 — your site can change them) require evidence. Only the assigned evaluator can create a score, and a score cannot be changed once created. Until the evaluation is completed or locked, each evaluator sees **only their own scores** — sealed independent scoring, for technical and commercial evaluators alike.
4. **Your oversight:** watch completeness — the technical lock needs every technical assignment scored for every bidder. Chase people through tasks and notifications, never by entering scores yourself.
5. **Done when:** all technical assignments are scored with reasons.

### F3. Moderate a score

1. **Trigger:** you believe a score is out of line, or the automatic variance check flags a wide spread.
2. **Where:** the evaluation's moderation records (you can create one; the Evaluation Center shows them).
3. **Action:** raise the moderation request and describe the concern. **You never write the corrected score.**
4. **Resolution:** **only the original evaluator** resolves it, by adding a revision. The original score is never edited.
5. **System result:** the evaluation flips between "in progress" and "moderation" automatically as requests open and resolve.
6. **Done when:** the evaluator has resolved the moderation and the spread is acceptable.

### F4. Lock technical; reopen only as an approved correction

1. **Trigger:** all technical scoring is complete and moderation is clean.
2. **Where:** evaluation form → **Lock Technical** (chair or Tender Administrator).
3. **System result:** the technical phase locks and assignments freeze. Ranking lines (which carry prices) stay hidden from technical evaluators until this lock.
4. **Reopen:** **Reopen Technical (Approved Correction)** — chair only, and **impossible** once commercial opening has been authorized or done. The oversight log records every reopen.
5. **Done when:** the technical lock is set and the Tender Administrator can record **Confirm Qualified**. Qualification uses the technical pass mark of 70 out of 100 (the frozen default). A bidder below the mark is eliminated, and their commercial envelope is never opened.

### F5. After the opening ceremony: ranking, complete, lock

1. **Trigger:** the Bid Opener has run the dual-control opening — **Authorize Opening**, then **Open Commercial Envelopes**, done by two different Bid Openers, and the person who released the tender is barred. You take no part in opening.
2. **Where:** evaluation form → **Compute Ranking** (chair, Tender Administrator or Commercial Evaluator).
3. **Control checks:** ranking needs technical locked plus commercial opened. The combined ranking uses the tender's frozen weights — the policy default is 60% technical / 40% commercial. Note: some installations start out set to 70/30, and the system raises a deviation alert at release until an administrator sets 60/40. Check with your administrator.
4. **Action:** **Complete**, then **Lock (Final)** (chair or Tender Administrator). The system records the lock and feeds the award.
5. **Done when:** the evaluation shows Locked.

### F6. Close voting and decide the committee outcome

1. **Trigger:** members have recorded votes — one permanent vote per member, reason required. The options are: approve, approve with conditions, return, reject, or abstain due to conflict. Conditions and returns create **evidence tasks** that block the award recommendation until they are done.
2. **Where:** committee form → **Close Voting**. It requires that everyone has voted and that the non-abstaining votes still make up at least the minimum of 3.
3. **Decide:** **Approve Outcome** or **Reject Outcome** (chair or delegate). A reason is **required when your decision goes against the computed pass/fail result**.
4. **Ruling-vote awareness:** when several weighted committees exist, the highest-weight approving committee rules — its decision becomes the verdict. Lower-weight decisions are advisory, and score-only committees never rule. A rejected verdict blocks the award and stops the request leaving Evaluation.
5. **Action:** **Endorse & Close** — after voting is closed; the committee status becomes Closed.
6. **Done when:** the committee is Closed with a recorded decision and reason.

### F7. Endorse (or return) the award recommendation

1. **Trigger:** the Buyer clicked **Recommend** on the award; you are notified and tasked.
2. **Where:** the award record (Award Center or from the evaluation).
3. **Review:** lines are within the qualified set; a non-lowest recommendation carries written justification (an exception alert also goes to oversight); allocations are complete; budget and finance-code checks pass; no open evidence tasks from the committee. The system checks all of this too — your review is the human counterpart.
4. **Action:** **Endorse**, or **Return to Buyer** with a required note (the award goes back to draft). The system also verifies that you really are in the chair set for this tender's committee.
5. **Then:** **Submit for Approval** (buyer or chair) moves the request into the Award approval stage, and the approval matrix decides who approves. The requester is barred from endorsing or submitting — a no-conflict rule. Note: on a fresh installation, the award-stage approval rows start switched off. If nobody activates them, the approval stage stops and shows a message (it mentions APR-001) that means no approver is configured yet — an administrator must fix that.
6. **Done when:** the award is Endorsed (or returned with your note) and, if you submitted, the request sits in Award awaiting the approver.

### F8. Closure pack (with the Secretary)

1. **Trigger:** committee work is finished and a distributable record is needed.
2. **Where:** the committee's closure pack — **Generate**, **Freeze**, **Open Pack Document**, **Distribute** (Committee Secretary or Chair). Only a **frozen** pack can be distributed. Each recipient gets a logged notification and confirms receipt. The system logs both the freeze and the distribution.
3. **Caveat:** the pack compiles the committee's own history. The envelope-opening events for each bid live in the tender and evaluation audit trail, not in the pack — point auditors to the Audit Center for the opening chain.
4. **Done when:** the pack is frozen and distributed to the named recipients.

## G. Decision guide

**Committee outcome decision:**

| Situation | Decision | Notes |
|---|---|---|
| Computed result passes, committee agrees | **Approve Outcome** | A reason is optional but good practice |
| Computed result passes, committee disagrees | **Reject Outcome** + reason | The system requires the reason when you go against the computation |
| Real concerns the vendor or process can fix | Members vote "return" or "approve with conditions" | This creates evidence tasks that block the award recommendation until closed |
| A member has a conflict | The member abstains due to conflict | Voting can only close if the non-abstaining votes still reach the minimum |

**Moderation vs acceptance:**

| Signal | Do |
|---|---|
| Scores spread within tolerance, reasons sound | Accept — independence is the point |
| An outlier score with weak or missing reasoning | Request moderation; the original evaluator resolves it with a revision |
| An evaluator refuses to engage with moderation | Escalate to the Head of Procurement or Guardian via a task — never edit the score |

**Endorse vs return (award):**

| Finding | Decision |
|---|---|
| Recommendation matches the ranking, all checks green | **Endorse** |
| Non-lowest bidder recommended, with solid written justification | **Endorse** (an exception alert notifies oversight) |
| Thin justification, wrong allocations, open committee tasks | **Return to Buyer** with a specific note |
| The verdict was rejected | Neither — the system blocks recommendation and submission; resolve the verdict first |

**Technical vs commercial boundary:** anything priced belongs to the commercial envelope and to the world after the technical lock. Before the lock and the recorded qualification, no price reaches technical evaluators — the system enforces it; your job is not to leak it in committee discussion.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the IT business unit requests 40 laptop docking stations. Corporate context, value inside the RFQ (request for quotation) band. The playbook configured for this band requires a committee — low-value playbooks often don't, so this example assumes the medium band. Your site's settings decide.
**Starting state:** the request is in Evaluation; RFQ submissions are closed; the evaluation was created automatically; the committee template names you as chair.

**Chair actions:**
1. Open **Committee Reviews**, verify 3 voting members + 1 secretary, chase two outstanding conflict declarations, click **Constitute**.
2. Score your own two assigned criteria in **My Scoring**, with reasons.
3. On the RFQ route the evaluation strength is pass/fail — the committee records compliant / non-compliant conclusions per the template. Click **Lock Technical** when complete.
4. After the Bid Opener's ceremony: **Compute Ranking**, **Complete**, **Lock (Final)**.
5. **Close Voting**, **Approve Outcome**, **Endorse & Close**.
6. The Buyer recommends the lowest compliant bidder; you **Endorse**.

**Route + why:** the value band pointed to RFQ under your site's configured routing rules.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Admin | Tender released, bids sealed | Bid Opener | tender: submissions closed |
| Chair | Constitute (members, conflicts declared) | Bid Opener | committee: Constituted |
| Bid Opener | Start Evaluation → ceremony | Chair | commercial opened |
| Chair | Lock, rank, complete, lock; outcome approved; Endorse & Close | Buyer | evaluation Locked, committee Closed |
| Buyer | Recommend | Chair | award: Recommended |
| Chair | Endorse | Award Approver | award: Endorsed, request → Award |

**Exception loop:** one member scored a bidder 15/100 without evidence — the system refused the entry (evidence is required below the bound); the member re-entered it with the inspection report attached.
**Confidentiality & no-conflict:** you saw both envelopes, but discussed prices only after opening; you wrote no scores but your own.
**Final result:** award endorsed; the request advanced to Award.
**Common mistake + recovery:** the chair "fixes" a typo in someone's score — impossible, the system gives the chair no way to write scores; the correct path is a moderation request that the evaluator resolves.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm site cleaning is mostly covered by an active framework agreement (MSA). One request line (specialist waste handling) falls outside coverage and spawns an RFQ package with a committee.
**Starting state:** the call-off package completes with **no committee involvement** — a framework call-off skips competition, invitations, evaluation and award recommendation only; it never skips budget, approval authority, PO controls or the audit trail. Your work exists solely on the out-of-coverage RFQ package.

**Chair actions:**
1. Constitute the RFQ package's committee (3 voting members). The requester from Event Ops asked to sit in — the system blocks that at constitution; you seat their declared alternate.
2. Verify the event's Operational Addendum answers are in the scope documents. Internal event price list rates are confidential — never shown to technical evaluators or vendors.
3. Run F2–F6 as usual; **Endorse & Close**; endorse the buyer's recommendation.

**BU/event context:** event context makes the event finance code and the Operational Addendum mandatory on the request. The committee sees operational facts, not internal rates.
**Route + why:** framework coverage sends covered lines to call-off (coverage takes precedence); the uncovered line follows its value-band route.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off confirmed under coverage | PO Issuer | call-off confirmed |
| Buyer | RFQ package strategy complete | Tender Admin | tender: draft |
| Chair | Constitute; alternate seated for conflicted member | Bid Opener | committee: Constituted |
| Chair | Outcome approved; Endorse & Close; award endorsed | Award Approver | request → Award |

**Exception loop:** the requester-membership block at constitution — resolved by seating the alternate, with the change kept in history.
**Confidentiality & no-conflict:** requester exclusion enforced; the event price list stayed internal.
**Final result:** a call-off PO for the covered lines; an endorsed RFQ award for the rest — one request, with each package tracked separately.
**Common mistake + recovery:** assuming the call-off also needs a committee verdict — it does not; never constitute committees for non-competitive packages.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** stage rigging services, first scoped as an RFQ, are re-assessed above the RFP band and confirmed as an RFP with the route change documented. Multi-package request; sealed technical and commercial envelopes; three committees: Technical (weight 2, approving), Safety (weight 1, approving), Commercial (score-only).
**Starting state:** tender released with frozen criteria (nine technical, five commercial, each set totalling 100), a frozen technical pass mark and a frozen weights snapshot; bids sealed at close.

**Chair actions:**
1. Constitute all committees. One proposed technical member is an **external reviewer** — fine on the Technical committee, but the same person proposed for the Commercial committee is **blocked at constitution** (externals never sit on commercial committees).
2. Oversee technical scoring (27 score entries land, with reasons). Two outliers → moderation requests; both resolved by their original evaluators through added revisions.
3. **Lock Technical.** The Tender Administrator records **Confirm Qualified** — one bidder below the 70 pass mark is eliminated; their commercial envelope stays sealed forever.
4. Bid Openers run the dual-control ceremony (the authorizer, the opener and the tender releaser are three different people). You watch only.
5. **Compute Ranking** (60/40 per the tender's frozen weights), **Complete**, **Lock (Final)**.
6. Voting: the Safety committee votes "approve with conditions" (certification evidence) → an evidence task; Technical approves. The **ruling vote** is the Technical committee (highest-weight approving); its approval becomes the verdict.
7. The Buyer recommends bidder #2 (not the lowest) with a written whole-life-cost justification — the system requires the justification and raises the non-lowest exception alert. You check the safety evidence task is closed (it blocks the recommendation until done), then **Endorse** and **Submit for Approval**.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Route change documented + approved | Tender Admin | case approved → RFP tender |
| Chair | Committees constituted; external blocked from Commercial | Bid Opener | Constituted ×3 |
| Chair | Technical locked; moderation resolved | Tender Admin | technical locked |
| Tender Admin | Confirm Qualified (70 pass mark) | Bid Opener | qualified list recorded |
| Bid Opener ×2 | Authorize + Open (dual control) | Chair | commercial opened |
| Chair | Rank, complete, lock; ruling verdict approved; Endorse | Award Approver | award Endorsed, request → Award |

**Exception loop:** the conditions vote → a blocking evidence task → closed before the recommendation.
**Confidentiality & no-conflict:** the eliminated bidder's prices were never opened; the chair wrote no scores; the opening was watched, not performed.
**Final result:** the award is approved; the request moves to Contract; Legal takes over.
**Common mistake + recovery:** trying to reopen the technical phase after opening was authorized, to "adjust" a score — the system refuses; the lawful path was the earlier moderation, and after the lock the finding belongs in the committee's reasoned decision.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Constitute** blocked with a too-few-members message | Fewer than 3 active voting members | Add members or activate alternates, retry | Chair + Tender Admin | Never proceed with too few members |
| Constitute blocked: a conflict declaration is missing | A member has not declared | Each member declares their own status — the system checks identity | Each member | Never declare on someone's behalf |
| Constitute blocked: requester on committee | The requester is listed as a member | Replace with an alternate | Chair | Do not ask an admin to switch this rule off |
| Constitute blocked: external on commercial committee | An external member on a commercial-type committee | Move the external to the technical committee only | Chair | Company policy |
| Cannot edit a score / no button | By design — the chair cannot write scores | Moderation request; the original evaluator resolves | Chair → evaluator | Never edit through admin access |
| **Lock Technical** refuses | Unscored assignments or open moderation | Chase completeness; resolve moderation | Chair | — |
| **Reopen Technical** refuses | Opening already authorized or done | No reopen exists past that point; record concerns in the committee decision | Chair | Do not attempt to force the status |
| Opening blocked: qualified-list mismatch flagged by oversight | The confirmed qualified list no longer matches what the ceremony expects | The Tender Admin re-verifies Confirm Qualified; the ceremony reruns cleanly | Tender Admin + Bid Opener | Never open outside the ceremony |
| Request stuck in Evaluation | Evaluation not completed/locked, committee not closed, or verdict rejected | Finish F5/F6. A rejected verdict is a real outcome — the way forward is a no-award or retender decision by the Head of Procurement, not forcing the stage | Chair / Head of Procurement | The stage gate |
| Award **Recommend/Endorse** blocked by open tasks | Conditions or return votes created evidence tasks | Complete the tasks with evidence | Task owner | Evidence tasks never close themselves |
| Approval stage shows the no-approver message (APR-001) after submit | Award-band approval rows not activated | The System Administrator or Head of Procurement activates them | Admin | Never approve outside the matrix |
| Weights-deviation alert at release | The configured combined weights differ from 60/40 (some installations start at 70/30) | An administrator aligns the settings to the policy 60/40 | Admin | Weights are policy, not preference |

## J. Checklists and quick reference

**Start of task (constitution):**
- [ ] Committee loaded from the governed template; exactly one chair, one secretary
- [ ] At least 3 voting members; alternates identified
- [ ] Every member's conflict of interest declared; conflicted members replaced (history kept)
- [ ] The requester is not on the committee
- [ ] No external reviewer on any commercial committee

**Before Lock (Final):**
- [ ] All assignments scored, reasons present
- [ ] Moderations resolved by their original evaluators
- [ ] Technical locked before any commercial visibility; Confirm Qualified recorded
- [ ] Ranking computed with a stated calculation basis

**Before Endorse (award):**
- [ ] Evaluation Locked; committee Closed; ruling verdict not rejected
- [ ] Any non-lowest recommendation justified in writing
- [ ] No open evidence tasks from the committee
- [ ] Budget and finance-code checks green (the system enforces them; verify no red flags)

**Handoff:**
- [ ] Endorsement or return note recorded in the system (never by e-mail)
- [ ] Closure pack generated, frozen, distributed (with the Secretary)
- [ ] Next owner named: Buyer (return) or Award Approver (submit)

**Confidentiality / no-conflict:**
- [ ] I wrote no scores except my own assignments
- [ ] No commercial data reached technical evaluators before the lock
- [ ] Non-qualified bidders' commercial envelopes untouched
- [ ] Any delegation done through the Chair Delegate setting, logged

**Status glossary (role-relevant):** committee: Draft / Constituted / Closed · evaluation: Not started / In progress / Moderation / Completed / Locked · tender: Released / Submissions closed / Evaluation / Awarded · award: Draft / Recommended / Endorsed / Approved / No award / Cancelled · request: Evaluation → Award → Contract.

**Escalation (by role):** scoring impasse → Head of Procurement; suspected envelope breach → Guardian (flagged events alert oversight automatically); configuration faults (weights, approval rows) → System Administrator; award questions → Procurement Buyer / Award Approver.

**Links:** [Committee Member](12_committee_member.md) · [Committee Secretary](14_committee_secretary.md) · [Technical Evaluator](10_technical_evaluator.md) · [Commercial Evaluator](11_commercial_evaluator.md) · [Bid Opener](08_bid_opener.md) · [Tender Administrator](07_tender_administrator.md) · [External Reviewer](15_external_reviewer.md) · [Award Approver](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
