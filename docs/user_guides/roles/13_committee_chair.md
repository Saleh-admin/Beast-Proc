# BEAST PROC Role Guide — Committee Chair

## A. Guide identity

- **Role:** Committee Chairperson — the person who leads an evaluation committee for a tender or RFP, safeguards the independence of scoring, closes the committee's decision, and endorses (or returns) the award recommendation.
- **System group:** `beast_proc_core.group_role_committee_chair` (implies `beast_proc_core.group_beast_user`). **[Current]**
- **Second mechanism:** the group alone does not make you chair of anything. Chairing a specific evaluation comes from a **committee member row** (`beast.committee.member`) with role *Chair* on that committee. The group gives you the screens and permissions; the member row gives you the seat. **[Current]**
- **Audience:** internal staff appointed to chair evaluation committees (typically senior technical or business leads).
- **Current-state as of 2026-08-02.** Describes the `additional-changes` branch state; not yet merged to main/staging. **[Current]**
- **Related roles:** [Committee Member (Voting)](12_committee_member.md), [Committee Secretary](14_committee_secretary.md), [Technical Evaluator](10_technical_evaluator.md), [Commercial Evaluator](11_commercial_evaluator.md), [Tender Administrator](07_tender_administrator.md), [Bid Opener](08_bid_opener.md), [External Reviewer](15_external_reviewer.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs the entire purchasing lifecycle as **one controlled record**: a business need enters as a Purchase Request (PR), and that same record is routed, approved, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed — with every step audited and every decision attributable to a named person acting in a defined role.

Nothing in the flow is hard-coded to individuals. **Configuration decides the path**: a workflow engine moves the PR through stages; an Approval Matrix decides who must approve at each value band; Delegation of Authority (DoA) is resolved at approval time (it is *not* a workflow stage); Segregation-of-Duties (SoD) rules block conflicting combinations (for example, a requester approving their own request, or a chair rewriting an evaluator's score); tasks with SLAs land in role worklists; documents and audit events accumulate on the record; and notifications tell each role when the ball is in their court.

The key record types you will meet: the **PR** (the requester's need), the **sourcing case** (the buyer's decision on how to buy), the **tender** (`TND/…`, the sealed competitive exercise, when the route is RFQ/RFP/Tender), the **evaluation** and its **committees** (your territory), the **award**, the **contract**, the **purchase order (PO)**, **receipts**, and the **closeout**. Requests are either **corporate** (Business Unit (BU) spend) or **event** context (tied to a festival such as SoundStorm, with event-specific financial dimensions and an Operational Addendum).

The typical corporate PR journey:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` loops as governed exits. Event-context PRs can run a different configured stage set. **[Configuration-dependent]**

As Committee Chair you own the heart of the `evaluation` stage. The system seeds that stage with your role group as owner, so evaluation-stage tasks arrive in your worklist. **[Current]** Your remit is to make competition credible: quorum met, conflicts of interest declared before anyone touches bid content, scores entered independently and never overwritten, the technical/commercial envelope wall respected, and the committee's verdict recorded with reasons. Acting in-system matters because the audit trail — not e-mail — is what the SoD engine, the Guardian oversight layer, and any later audit rely on. Approving or deciding outside the system is not a decision at all.

## C. Role definition

**Mission.** Lead the evaluation committee from constitution to closure so that the tender outcome is defensible: independent scores, moderated variances, a quorate vote, a reasoned verdict, and an endorsed (or returned) award recommendation.

**Authority / decision rights** (all server-enforced, not just menu visibility):

- Constitute the committee (shared with the Tender Administrator). **[Current]**
- Lock the technical phase; reopen it as an approved correction (impossible once commercial opening is authorized/opened — guardian-audited). **[Current]**
- Request **moderation** of a score — the only lawful path to change a score. **[Current]**
- Compute ranking; **Complete** and **Lock (Final)** the evaluation. **[Current]**
- Close committee voting; **Approve Outcome** / **Reject Outcome** (reason mandatory when deciding against the computed result). **[Current]**
- **Endorse & Close** the committee; endorse or return the buyer's award recommendation; submit the award for DoA approval. **[Current]**
- Delegate chair authority to another active committee member (see delegation below). **[Current]**

**Required inputs:** a constituted committee (quorum, COI declared), the sealed bid submissions, the evaluation template criteria and weights frozen at tender release, evaluator scores with reasons, and the ranking basis.

**Outputs / evidence:** committee decision with reason, immutable votes, moderation records and their resolutions, endorsement, the frozen closure pack (with the Secretary), and the audit events the system writes for each of these (e.g. `EVA-LOCK`, `COM-DELEGATE`).

**Visibility.** Your role group is included in the bid-submission **full-access record rule**, so you can see both technical and commercial envelope rows — unlike technical evaluators, who are server-side restricted to non-commercial envelopes. Dual-role users are flagged by SoD separately rather than blinded. **[Current]**

**Restricted info you must still respect:** commercial content of **non-qualified** bidders stays sealed forever; internal Event Operational Pricelists are hidden from vendors and technical evaluators — do not relay either to evaluators who may not see them.

> **SoD:** **The chair NEVER writes scores (SOD-04).** This is not etiquette — it is enforced twice: the SoD rule blocks evaluator/chair overwriting another member's score, and the access-control layer gives the chair **no write permission on score rows at all**. Scores are create-only by the assigned evaluator; the only change path is a chair-requested moderation that **the original evaluator** resolves by appending a revision. **[Current]**

**Never-do:** score on behalf of a member; edit, delete or "fix" a score; open commercial envelopes (that is the Bid Opener's dual-control ceremony); constitute a committee that includes the PR requester; seat an external reviewer on a commercial committee; decide by e-mail or verbally and back-fill the record.

**Upstream handoff to you:** the Tender Administrator (tender content, Confirm Qualified) and the Bid Opener (Start Evaluation, envelope opening). **Downstream from you:** the Buyer (award recommendation you endorse or return) and the Award Approver via the DoA approval at the `awarded` stage.

**Delegation.** A committee carries a **Chair Delegate** field (`delegate_member_id`): only the *actual* chair may delegate, the delegate must be an active member of that committee, and the delegate then acts with the chair's level of access for outcome approval/rejection and endorsement. Every delegation is audited (`COM-DELEGATE`). **[Current]** A dedicated button label for this on the committee form is **[Not evidenced]** — if you do not see one, ask the System Administrator rather than sharing credentials.

## D. My work and navigation

How work reaches you:

1. **Tasks** — the `evaluation` workflow stage is seeded with your role group as owner, so entering that stage creates a task for the chair pool with an SLA. Open **BEAST PROC → My Role Workspace** and use **Claim** / **Complete**. **[Current]**
2. **Menus** — **BEAST PROC → Evaluation** gives you **My Scoring**, **Evaluation Center**, and **Committee Reviews** (your group is in the effective menu gating for all three). **[Current]**
3. **Notifications** — **BEAST PROC → My Notifications** (in-app notification rules; e-mail delivery is configuration). **[Configuration-dependent]**
4. **Award endorsement** — **BEAST PROC → Award → Award Center (ZAWD01)**; menu gating includes chair-adjacent roles, and the award form's **Endorse** / **Return to Buyer** buttons are gated to your group. If the Award menu is not visible to you, open the award from the evaluation/PR record — menu visibility is presentation only; the buttons and server checks are the real control. **[Current]**
5. **Command Center (ZHOME)** — the landing dashboard with **My Open Tasks** and **Waiting for My Approval** counters. **[Current]**

Finding a record: evaluations and committees are reachable from the tender (**Open Evaluation Workspace** on a tender in submission-closed/evaluation/awarded states) or from the PR's evaluation link (a server-gated field visible to evaluation roles). Filter Committee Reviews by committee state (`draft / constituted / closed`).

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| tendering / bidding | Observation only — committee can be prepared | None mandatory; review draft committee composition with the Tender Administrator | Template criteria/weights sane before release (frozen at release) | — | Tender Administrator | — | — |
| evaluation | Stage owner; committee work happens here | Constitute, oversee scoring, moderate, lock technical, (after opening) compute ranking, complete, lock; close voting; decide outcome; **Endorse & Close** | Quorum ≥3; COI declared by all before access; requester not a member; no externals on commercial committees; all scores in with reasons; variance moderation clean | Committee decision + votes + moderation records + `EVA-LOCK`; closure pack (with Secretary) | Buyer (award recommendation) then me again (endorse) | **Reject Outcome** (reason) — a rejected verdict blocks award recommendation and blocks the PR leaving evaluation | Stage task SLA per workflow seed **[Configuration-dependent]** |
| evaluation (award chain) | Buyer recommends the award | **Endorse** or **Return to Buyer** (note mandatory); optionally **Submit for DoA Approval** | Evaluation locked; committee closed; verdict not rejected; non-lowest recommendation carries documented justification; no open evidence-required committee tasks | Endorsed award | Award Approver via DoA approval (PR → `awarded`) | **Return to Buyer** → award back to draft | — |
| awarded | Observation — DoA approval of the award | None (approvers act) | — | — | Award Approver / Legal | Approval refusal returns per matrix | — |

**Not applicable to this role:** draft, submitted, business_review, budget_check, approved, sourcing, contracted, po_issued, delivered, closed — you have no required action in these stages. Direct and framework routes skip tendering/bidding/evaluation entirely, so no committee work exists there.

## F. Step-by-step operating guide

### F1. Constitute the committee

1. **Trigger:** a competitive tender needs its evaluation committee; the evaluation record was auto-created when the sourcing strategy completed. **[Current]**
2. **Where:** BEAST PROC → Evaluation → **Committee Reviews** → open the committee (or from the Evaluation Center).
3. **Review:** membership loaded from the governed committee template **[Configuration-dependent]**; exactly one chair and one secretary; member kinds (internal/external) correct.
4. **Control checks — all server-enforced at constitution:**
   - Quorum **≥ 3** voting members (hard block, THR-001). **[Current]**
   - **COI declared by every member before access** — a protected invariant. Each member declares their *own* COI (identity-guarded; you cannot declare for them). Conflicted members must be replaced by declared conflict-free alternates; membership changes are append-only (the old row is deactivated, never deleted). **[Current]**
   - **The PR requester cannot sit on the committee** (blocked at constitution; keyed to the same requester-SoD switch as approvals). **[Configuration-dependent]** — on by default.
   - **External reviewers are blocked from any COMMERCIAL committee** (policy §3.3.3; the check matches "commercial" in the committee type). **[Current]**
5. **Action:** click **Constitute** (available to Tender Administrator and Committee Chair).
6. **System result:** committee state `constituted`; audit trail updated.
7. **Next owner:** Bid Opener clicks **Start Evaluation** on the tender; assignments auto-generate (every voting member × each non-price criterion of their committee's kind × each bidder). **[Current]**
8. **Correction path:** a failed check names the reason and owner (BEAST error format). Fix membership and retry — never bypass by editing records directly.
9. **Done when:** committee shows `constituted` and every member's COI is on record.

### F2. Oversee independent scoring (and score your own assignments)

1. **Trigger:** evaluation `in_progress`; assignments exist.
2. **Where:** **My Scoring** (Evaluation menu or the evaluation form button) for your own assigned criteria — the chair is a voting role and scores like any voting member. **[Current]**
3. **Control checks:** scores are 0–100, a reason is mandatory, and disqualifying/extreme scores (default bounds 20/95 **[Configuration-dependent]**) require evidence. Only the assigned evaluator can create a score; scores are immutable once created. Evaluators see **only their own scores** until the evaluation is completed/locked (sealed independent scoring — applies to technical and commercial evaluators alike). **[Current]**
4. **Your oversight:** watch completeness (technical lock requires every technical assignment × bidder scored) — chase via tasks/notifications, never by entering scores yourself.
5. **Done when:** all technical assignments are scored with reasons.

### F3. Moderate a score (SOD-04 path)

1. **Trigger:** you believe a score is anomalous, or the automatic variance moderation flags a spread.
2. **Where:** the evaluation's moderation records (chair can create a moderation record; the Evaluation Center surfaces them).
3. **Action:** raise the moderation request describing the concern. **You never write the corrected score.**
4. **Resolution:** **only the original evaluator** resolves it — **Resolve (append revision)** appends a revision row; the original score row is never edited. **[Current]**
5. **System result:** evaluation flips `in_progress ↔ moderation` automatically on open/resolve. **[Current]**
6. **Done when:** the moderation record is resolved by its evaluator and variance is clean.

### F4. Lock technical; reopen only as approved correction

1. **Trigger:** all technical scoring complete, moderation clean.
2. **Where:** evaluation form → **Lock Technical** (chair or Tender Administrator).
3. **System result:** `technical_locked` set; assignments freeze; ranking lines (which carry prices) remain hidden from technical evaluators until this lock. **[Current]**
4. **Reopen:** **Reopen Technical (Approved Correction)** — chair only, **impossible** once commercial opening is authorized or opened; guardian-audited. **[Current]**
5. **Done when:** technical lock is set and the Tender Administrator can record **Confirm Qualified** (the ≥ 70/100 technical floor decides qualification — the frozen default; below the floor a bidder is eliminated and their commercial envelope is never opened). **[Current]**

### F5. After the opening ceremony: ranking, complete, lock

1. **Trigger:** the Bid Opener has run the dual-control opening (**Authorize Opening** then **Open Commercial Envelopes**, two different Bid Openers; the tender releaser is barred — SOD-02). You take no part in opening. **[Current]**
2. **Where:** evaluation form → **Compute Ranking** (chair, Tender Administrator or Commercial Evaluator).
3. **Control checks:** ranking requires technical locked + commercial opened; combined ranking uses the tender's frozen weights (policy default 60% technical / 40% commercial). Note: the shipped parameter seeds 70,30, so a governance deviation alert fires on release until an administrator reseeds/configures 60,40. **[Configuration-dependent]**
4. **Action:** **Complete**, then **Lock (Final)** (chair or Tender Administrator) — writes `EVA-LOCK` and feeds the award. **[Current]**
5. **Done when:** evaluation state is `locked`.

### F6. Close voting and decide the committee outcome

1. **Trigger:** members have recorded votes — one immutable vote per member with a mandatory reason; decisions are `approve / approve_conditions / return / reject / abstain_conflict`. Conditions/returns spawn **evidence-required tasks** that later block the award recommendation until done. **[Current]**
2. **Where:** committee form → **Close Voting** (requires: everyone voted, and non-abstaining votes still meet quorum). **[Current]**
3. **Decide:** **Approve Outcome** / **Reject Outcome** (chair or delegate) — a reason is **mandatory when your decision goes against the computed pass/fail outcome**. **[Current]**
4. **Ruling-vote awareness:** when several weighted committees exist, the **highest-weight approving committee** rules — its decision becomes the evaluation's engagement verdict; lower-weight decisions are advisory; score-only committees never rule. A `rejected` verdict blocks the award and blocks the PR leaving the evaluation stage. **[Current]**
5. **Action:** **Endorse & Close** — after voting closed; committee state → `closed`.
6. **Done when:** committee is `closed` with a recorded decision and reason.

### F7. Endorse (or return) the award recommendation

1. **Trigger:** the Buyer used **Recommend** on the award (`draft → recommended`); you are notified/tasked.
2. **Where:** the award record (Award Center or from the evaluation).
3. **Review:** lines within the qualified set; non-lowest recommendation carries a documented justification (an exception notification also alerts oversight); allocations complete; budget and dimension signatures valid; no open evidence-required committee tasks. These are server gates — your review is the human counterpart. **[Current]**
4. **Action:** **Endorse** (`recommended → endorsed`) or **Return to Buyer** (mandatory note; award returns to draft). The system additionally verifies you are in the chair set for this tender's committee. **[Current]**
5. **Then:** **Submit for DoA Approval** (buyer or chair) moves the PR into the `awarded` approval stage; the matrix resolves the Award Approver. The requester is barred from endorsing/submitting (SoD). **[Current]** Note: award-stage approval matrix rows ship inactive — a deployment must activate them or the approval stage blocks with APR-001. **[Configuration-dependent]**
6. **Done when:** award is `endorsed` (or returned with your note) and, if you submitted, the PR sits in `awarded` awaiting the approver.

### F8. Closure pack (with the Secretary)

1. **Trigger:** committee work concluded; a distributable record is needed.
2. **Where:** the committee's closure pack — **Generate**, **Freeze**, **Open Pack Document**, **Distribute** (Committee Secretary or Chair). Only a **frozen** pack can be distributed; recipients get a logged notification and acknowledge receipt. Audits: `COM-PACK-FREEZE`, `COM-PACK-DISTRIBUTE`. **[Current]**
3. **Caveat:** the pack compiles committee-model audit history; per-submission envelope-opening events live in the tender/evaluation audit trail, not in the pack. Auditors should be pointed at the Audit Center for the opening chain. **[Current]**
4. **Done when:** pack frozen and distributed to the named recipients.

## G. Decision guide

**Committee outcome decision:**

| Situation | Decision | Notes |
|---|---|---|
| Computed result passes, committee agrees | **Approve Outcome** | Reason optional but good practice |
| Computed result passes, committee disagrees | **Reject Outcome** + mandatory reason | Reason is server-enforced when deciding against the computation **[Current]** |
| Material concerns fixable by the vendor/process | Members vote `return` / `approve_conditions` | Spawns evidence-required tasks that block award recommendation until closed **[Current]** |
| Member has a conflict | Member votes `abstain_conflict` | Voting still needs non-abstain ≥ quorum to close **[Current]** |

**Moderation vs acceptance:**

| Signal | Do |
|---|---|
| Score spread within tolerance, reasons sound | Accept — independence is the point |
| Outlier score, weak/absent rationale | Request moderation; original evaluator resolves by revision |
| Evaluator refuses to engage with moderation | Escalate to Head of Procurement / Guardian via task — never edit the score |

**Endorse vs return (award):**

| Finding | Decision |
|---|---|
| Recommendation matches ranking, gates green | **Endorse** |
| Non-lowest recommended with solid documented justification | **Endorse** (exception alert notifies oversight) **[Current]** |
| Justification thin, allocations wrong, open committee tasks | **Return to Buyer** with a specific note |
| Engagement verdict rejected | Neither — the system blocks recommendation/submission; resolve the verdict question first **[Current]** |

**Technical vs commercial boundary:** anything priced belongs to the commercial envelope and the post-lock world. Before technical lock + recorded qualification confirmation, no price reaches technical evaluators — the record rules enforce it; your job is not to leak it in committee discussion.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the IT BU requests 40 laptop docking stations, corporate context, value inside the RFQ band. The configured playbook for this band mandates a committee. **[Configuration-dependent]** — low-value playbooks ship without a committee; this example assumes the medium band.
**Starting state:** PR in `evaluation`; tender (RFQ) submissions closed; evaluation auto-created; you are named chair on the committee template load.

**Chair actions:**
1. Open **Committee Reviews**, verify 3 voting members + 1 secretary, chase two outstanding COI declarations, click **Constitute**.
2. Score your own two assigned criteria in **My Scoring** with reasons.
3. RFQ route floor is pass/fail evaluation strength **[Current]** — the committee records compliant/non-compliant conclusions per the template; click **Lock Technical** when complete.
4. After the Bid Opener's ceremony, **Compute Ranking**, **Complete**, **Lock (Final)**.
5. **Close Voting**, **Approve Outcome**, **Endorse & Close**.
6. Buyer recommends lowest compliant; you **Endorse**.

**Route + why:** value band → `rfq` per published SOURCING.ROUTES config. **[Configuration-dependent]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Admin | Tender released, bids sealed | Bid Opener | tender `submission_closed` |
| Chair | Constitute (quorum, COI) | Bid Opener | committee `constituted` |
| Bid Opener | Start Evaluation → ceremony | Chair | commercial opened |
| Chair | Lock/rank/complete/lock; outcome approved; Endorse & Close | Buyer | evaluation `locked`, committee `closed` |
| Buyer | Recommend | Chair | award `recommended` |
| Chair | Endorse | Award Approver (DoA) | award `endorsed`, PR → `awarded` |

**Exception loop:** one member scored a bidder 15/100 without evidence — the score was blocked at entry (evidence required below the bound); the member re-entered with the inspection report attached.
**Confidentiality & SoD:** you saw both envelopes (full-access rule) but discussed prices only after opening; you wrote no scores but your own.
**Final result:** award endorsed, PR advanced to `awarded`.
**Common mistake + recovery:** chair "fixes" a typo in someone's score — impossible (no write ACL); correct path is a moderation request the evaluator resolves.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm site cleaning is largely covered by an active MSA; one PR line (specialist waste handling) falls outside coverage and spawns an RFQ execution package with a committee.
**Starting state:** the call-off package completes with **no committee involvement** — a framework call-off skips competition, invitations, evaluation and award recommendation only (never budget, DoA, PO authority or audit). **[Current]** Your work exists solely on the out-of-coverage RFQ package.

**Chair actions:**
1. Constitute the RFQ package's committee (quorum 3; the PR requester from Event Ops asked to sit in — blocked at constitution; you seat their declared alternate).
2. Verify the event's Operational Addendum answers are in the scope documents; internal event pricelist rates are confidential — never shown to technical evaluators or vendors. **[Current]**
3. Run F2–F6 as usual; **Endorse & Close**; endorse the buyer's recommendation.

**BU/event context:** event context makes the Event financial dimension and the Operational Addendum mandatory on the PR; the committee sees operational facts, not internal rates.
**Route + why:** MSA coverage → `framework_calloff` for covered lines (precedence rule a); uncovered line → value-band route. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off confirmed under coverage | PO Issuer | call-off `confirmed` |
| Buyer | RFQ package strategy complete | Tender Admin | tender `draft` |
| Chair | Constitute; alternate seated for conflicted member | Bid Opener | committee `constituted` |
| Chair | Outcome approved; Endorse & Close; award endorsed | Award Approver | PR → `awarded` |

**Exception loop:** requester-membership block at constitution (SoD) — resolved by seating the alternate, audited append-only.
**Confidentiality & SoD:** requester exclusion enforced; event pricelist stayed internal.
**Final result:** call-off PO for covered lines; endorsed RFQ award for the rest — one PR, per-package lineage.
**Common mistake + recovery:** assuming the call-off also needs a committee verdict — it does not; do not constitute committees for non-competitive packages.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** stage rigging services, initially scoped as an RFQ, re-assessed above the RFP band and confirmed as an RFP with route deviation documented; multi-package PR; sealed technical + commercial envelopes; three committees configured: Technical (weight 2, approving), Safety (weight 1, approving), Commercial (score-only).
**Starting state:** tender released with frozen criteria (T1–T9 technical, C1–C5 commercial, Σ100 each), frozen technical floor and combined weights snapshot; bids sealed at close.

**Chair actions:**
1. Constitute all committees. One proposed technical member is an **external reviewer** — acceptable on the Technical committee, but the same person proposed for the Commercial committee is **blocked at constitution** (externals never sit on commercial committees). **[Current]**
2. Oversee technical scoring (27 score rows land with reasons); two outlier scores → moderation requests; both resolved by their original evaluators via appended revisions.
3. **Lock Technical.** Tender Administrator records **Confirm Qualified** — one bidder below the 70 floor is eliminated; their commercial envelope is sealed forever. **[Current]**
4. Bid Openers run the dual-control ceremony (authorizer ≠ executor ≠ tender releaser). You observe only.
5. **Compute Ranking** (60/40 per the tender's frozen weights), **Complete**, **Lock (Final)**.
6. Voting: Safety committee votes `approve_conditions` (certification evidence) → an evidence-required task; Technical approves. The **ruling vote** is the Technical committee (highest-weight approving); its `approved` decision is the engagement verdict. **[Current]**
7. Buyer recommends bidder #2 (non-lowest) with a documented lifecycle-cost justification — the system requires the justification and raises the non-lowest exception notification. You verify the safety evidence task is closed (it blocks recommendation until done), then **Endorse** and **Submit for DoA Approval**.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Route deviation documented + approved | Tender Admin | case `strategy_approval` → RFP tender |
| Chair | Committees constituted; external blocked from Commercial | Bid Opener | `constituted` ×3 |
| Chair | Technical locked; moderation resolved | Tender Admin | `technical_locked` |
| Tender Admin | Confirm Qualified (70 floor) | Bid Opener | qualified set recorded |
| Bid Opener ×2 | Authorize + Open (dual control) | Chair | commercial opened |
| Chair | Rank/complete/lock; ruling verdict approved; Endorse | Award Approver | award `endorsed`, PR → `awarded` |

**Exception loop:** conditions vote → blocking evidence task → closed before recommendation.
**Confidentiality & SoD:** eliminated bidder's prices never opened; chair wrote no scores; opening dual-control observed, not performed.
**Final result:** DoA approves; PR → `contracted`; Legal takes over.
**Common mistake + recovery:** trying to reopen technical after opening was authorized to "adjust" a score — blocked; the lawful path was the earlier moderation, and after lock the finding belongs in the committee's reasoned decision.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Constitute** blocked, quorum error (THR-001) | Fewer than 3 active voting members | Add members / activate alternates, retry | Chair + Tender Admin | Do not proceed with a sub-quorum committee |
| Constitute blocked: member COI missing | A member has not declared | Each member declares their own COI (identity-guarded) | Each member | Never declare on someone's behalf |
| Constitute blocked: requester on committee | PR requester listed as member | Replace with alternate | Chair | The SoD switch — do not ask admin to disable it |
| Constitute blocked: external on commercial committee | member_kind external + committee type commercial | Move the external to the technical committee only | Chair | Policy §3.3.3 |
| Cannot edit a score / no button | By design — chair has no score write ACL (SOD-04) | Moderation request; original evaluator resolves | Chair → evaluator | Never edit via admin access |
| **Lock Technical** refuses | Unscored assignments or open moderation | Chase completeness; resolve moderation | Chair | — |
| **Reopen Technical** refuses | Opening already authorized/opened | No reopen exists past that point; record concerns in the committee decision | Chair | Do not attempt state edits |
| Opening blocked: qualified-set divergence (guardian `EVA-QUAL-DIVERGENCE`) | Confirmed qualified set drifted from ceremony expectation | Tender Admin re-verifies Confirm Qualified; ceremony reruns cleanly | Tender Admin + Bid Opener | Never open outside the ceremony |
| PR stuck in `evaluation` | Evaluation not completed/locked, committee not closed, or verdict `rejected` | Finish F5/F6; a rejected ruling verdict is a real outcome — the path forward is no-award/retender decisions by the Head of Procurement, not forcing the stage **[Current]** | Chair / HoP | Stage gate |
| Award **Recommend/Endorse** blocked by open tasks | `approve_conditions`/`return` votes spawned evidence-required tasks | Complete the tasks with evidence | Task owner | Evidence-required tasks never auto-close **[Current]** |
| Approval stage raises APR-001 after submit | Award-band matrix rows not activated | System Administrator / HoP activates the matrix rows | Admin | Never approve outside the matrix |
| Guardian weights-deviation alert on release | Configured combined weights differ from 60,40 (shipped param is 70,30) | Administrator aligns configuration to the frozen policy 60/40 | Admin | Weights are policy, not preference **[Configuration-dependent]** |

## J. Checklists and quick reference

**Start of task (constitution):**
- [ ] Committee loaded from the governed template; exactly one chair, one secretary
- [ ] ≥ 3 voting members; alternates identified
- [ ] Every member's COI declared; conflicted members replaced (append-only)
- [ ] PR requester not on the committee
- [ ] No external reviewer on any commercial committee

**Before Lock (Final):**
- [ ] All assignments scored, reasons present
- [ ] Moderations resolved by their original evaluators
- [ ] Technical locked before any commercial visibility; Confirm Qualified recorded
- [ ] Ranking computed with stated calculation basis

**Before Endorse (award):**
- [ ] Evaluation `locked`; committee `closed`; ruling verdict not rejected
- [ ] Non-lowest recommendation justified in writing
- [ ] No open evidence-required committee tasks
- [ ] Budget/dimension gates green (system-enforced; verify no red flags)

**Handoff:**
- [ ] Endorsement or return note recorded in-system (never by e-mail)
- [ ] Closure pack generated, frozen, distributed (with Secretary)
- [ ] Next owner named: Buyer (return) or Award Approver (submit)

**Confidentiality / SoD:**
- [ ] I wrote no scores except my own assignments
- [ ] No commercial data reached technical evaluators pre-lock
- [ ] Non-qualified bidders' commercial envelopes untouched
- [ ] Any delegation done via the Chair Delegate mechanism, audited

**Status glossary (role-relevant):** committee `draft / constituted / closed` · evaluation `not_started / in_progress / moderation / completed / locked` · tender `released / submission_closed / evaluation / awarded` · award `draft / recommended / endorsed / approved / no_award / cancelled` · PR `evaluation → awarded → contracted`.

**Escalation (by role):** scoring impasse → Head of Procurement; suspected envelope breach → Guardian (guardian-flagged audits fire automatically); configuration faults (weights, matrix rows) → System Administrator; award questions → Procurement Buyer / Award Approver.

**Links:** [Committee Member](12_committee_member.md) · [Committee Secretary](14_committee_secretary.md) · [Technical Evaluator](10_technical_evaluator.md) · [Commercial Evaluator](11_commercial_evaluator.md) · [Bid Opener](08_bid_opener.md) · [Tender Administrator](07_tender_administrator.md) · [External Reviewer](15_external_reviewer.md) · [Award Approver](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
