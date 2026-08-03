# BEAST PROC Role Guide — Committee Secretary

## A. Guide identity

- **Role:** Committee Secretary — the **non-voting organiser** of an evaluation committee. You keep the membership record straight, support the chair's process, and produce and distribute the frozen closure pack that documents the committee's work.
- **Your access role in the system is called Committee Secretary.** An administrator assigns it. It includes standard system access.
- **Second key:** the access role gives you screens and permissions. Being *the* secretary of a specific committee comes from the committee's member list naming you as its Secretary. The secretary is explicitly **non-voting** — only the chair and voting members vote.
- **Audience:** internal staff appointed as evaluation-committee secretaries (often procurement coordinators or PMO staff).
- **Current-state as of 2026-08-02.** This guide describes the newest version of the system, which may not be live on your site yet — check with your administrator.
- **Related roles:** [Committee Chair](13_committee_chair.md), [Committee Member (Voting)](12_committee_member.md), [Tender Administrator](07_tender_administrator.md), [Technical Evaluator](10_technical_evaluator.md), [Auditor](24_auditor.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries a business need as **one controlled record** from intake to closure: a purchase request (PR) is submitted, reviewed, budget-checked, approved, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed. Every step is recorded, and every decision is made by a named person acting in a defined role.

**Your site's settings decide the path, not fixed code:** a workflow owns each request's stage; an approval matrix decides who approves each value band; approval authority — who may approve at this value — is worked out at the moment of approval, not as a stage of its own; no-conflict rules — the system never lets one person hold both sides of a sensitive step — block risky combinations; tasks with deadlines land in role worklists; documents attach to the record; and the audit trail only ever grows — even administrators cannot rewrite it.

The records you will meet most: the **request** (the need), the **tender** (the sealed competitive exercise, with a reference starting TND), the **evaluation** with its **committees**, member entries, votes, scores and moderation records, and the **closure pack** — your signature deliverable. Downstream sit the **award**, **contract**, **purchase order (PO)**, receipts and closeout. Requests are **corporate** (business unit spend) or **event** context (tied to a festival, with event finance codes and an Operational Addendum).

The typical corporate request journey:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Committee Secretary acts across the BEAST PROC journey](published/assets/figures/lifecycle_14.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the governed exits. Event requests can follow a different stage set — your site's settings decide this.

As Committee Secretary you live inside the Evaluation stage. You are the committee's registrar and archivist. You keep member entries current — appointments, alternates, deactivations, always keeping the history. You make sure conflict-of-interest declarations are on record before anyone touches bid content. And you turn the committee's completed work into a **frozen, distributed closure pack** with logged confirmations of receipt. What you deliberately do **not** do defines the role just as much: you never vote, never score, never open envelopes, and never decide. Work in the system, not around it — the closure pack and the audit trail, not meeting notes on someone's laptop, are what auditors, the Guardian oversight team, and future disputes rely on.

## C. Role definition

**Mission.** Make the committee's work administratively flawless and its record complete: correct membership, clean conflict declarations, organised documents, and a frozen closure pack in the right hands.

**Authority / decision rights (what the system actually lets you do, not just what menus show):**

- Maintain committee records: you can update committees and create or update member entries — appointing members, recording alternates, deactivating conflicted members on the chair's instruction.
- Produce the **closure pack**: **Generate**, **Freeze** and **Distribute** are limited by the system to the secretary or the chair. Only a **frozen** pack can be distributed.
- Everything else in the evaluation world is **read-only** for you: evaluations, scores, tender content.

**What the secretary must NOT do (and mostly cannot — the system blocks it):**

- **Vote.** The secretary is non-voting; only the chair and voting members can vote.
- **Score, or touch scores.** You have no way to create or change score entries. Scores are created only by the assigned evaluator and changed only through a chair-requested moderation that the original evaluator resolves. You can read scores, nothing more.
- **Constitute the committee.** The **Constitute** button belongs to the Tender Administrator and the Committee Chair, and the checks run under their action — you prepare, they constitute.
- **Close voting, decide, or endorse.** **Close Voting**, **Approve Outcome** / **Reject Outcome** and **Endorse & Close** belong to the chair (or the chair's registered delegate).
- **Open envelopes.** The commercial opening is the Bid Opener's dual-control ceremony; you have no part in it.
- **Declare a conflict for a member.** The declaration is personal — only the member's own account (or an administrator) can make it; the system checks the identity. You chase declarations; you never enter them.
- **Communicate results outside the system.** Distribution happens through the frozen pack with logged recipients — not e-mail attachments.

**Required inputs:** the committee template composition, the chair's membership instructions, members' conflict-of-interest declarations, and (at closure time) the committee's completed votes, decision and endorsement.

**Outputs / evidence:** accurate member entries (with full history kept), the generated → frozen → distributed closure pack, receipt confirmations, and the audit entries the system writes when you freeze and distribute.

**Visibility and restricted information.** Your access is read-oriented: you can read evaluation and committee records to do your job. You are **not** among the roles with full access to bid submissions, and we could not confirm any secretary-specific access to commercial envelope content in the current system — treat commercial bid content as outside your remit. Non-qualified bidders' commercial envelopes stay sealed forever, and internal event price lists are confidential — never include either in packs or correspondence beyond what the system generates itself.

> **No-conflict note:** the secretary's power is *administrative*, deliberately separated from *judgement*. If you also hold another BEAST role (say, evaluator on a different tender), the system treats each act separately — but never act in two capacities on the same committee.

**Upstream, work reaches you from:** the Tender Administrator (committee creation from the template, tender timetable) and the Committee Chair (membership decisions, closure instruction). **Downstream from you:** the chair (a committee ready to constitute) and the pack recipients — chair, buyer, approvers, auditors — who confirm receipt of the frozen pack.

**Delegation/backup:** we could not confirm a standing stand-in mechanism for secretaries in the current system. A replacement secretary is appointed by updating the member entries (history kept).

## D. My work and navigation

1. **Menus** — **BEAST PROC → Evaluation**: you have **Evaluation Center** and **Committee Reviews** (not **My Scoring** — you do not score).
2. **Tasks and notifications** — **BEAST PROC → My Role Workspace** (Claim / Complete on tasks) and **My Notifications**. Distributing a closure pack creates a logged notification for each recipient.
3. **Closure pack** — on the committee record: **Generate**, **Freeze**, **Open Pack Document**, **Distribute** (visible to secretary and chair).
4. **Finding a record:** open the tender's **Open Evaluation Workspace** (once submissions are closed or later), or filter **Committee Reviews** by status (Draft / Constituted / Closed).
5. **Command Center** — the landing dashboard with **My Open Tasks**.

Seeing a menu is not the same as being allowed to act: the system's own rules above decide what you can actually change.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Tendering / Bidding | Watching — prepare the committee roster early | Draft member entries from the template; start the conflict-declaration chase | Template composition current; candidate availability | Member entries (draft committee) | Tender Administrator / Chair | — | — |
| Evaluation (constitution) | The committee must be ready to constitute | Complete member entries; record alternates; confirm every conflict declared; deactivate conflicted members on the chair's instruction | At least 3 voting members; exactly one chair + one secretary; requester not a member; no externals on commercial committees (the system checks all of this at Constitute) | Clean membership record (history kept) | Chair / Tender Admin click **Constitute** | A failed constitution names the blocking reason — fix the membership, retry | — |
| Evaluation (in progress) | Organiser duties | Meeting logistics; track scoring completeness (read-only); chase members via tasks | No score or vote entry by me — read-only | Up-to-date member records | Chair | — | — |
| Evaluation (closure) | The committee closed — the record must be packaged | **Generate** → **Freeze** → **Distribute** the closure pack; pick recipients | Only a frozen pack distributes; recipients selected; receipt confirmations tracked | Frozen pack + the freeze and distribution log entries | Recipients confirm; the buyer/award chain proceeds | Regenerate before freezing if the content is wrong; after freezing the pack cannot change | — |
| Award and later | Watching only | None | — | — | Award Approver / Legal | — | — |

**Not applicable to this role:** Draft, Submitted, Business Review, Budget Check, Approved, Sourcing, Contract, Purchase Order, Delivery, Closed — no secretary action exists there. Non-competitive routes (direct purchase, framework call-off) have no committee and therefore no secretary work.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Committee structure: conflict-cleared, quorum of at least 3, one chair, a non-voting secretary](published/assets/figures/fig_committee.svg)

*Figure — Committee structure: conflict-cleared, at least 3 voting members, one chair, a non-voting secretary.*


### F1. Prepare the committee for constitution

1. **Trigger:** a competitive tender's evaluation exists and a committee has been created from the governed committee template (your site's settings define the template).
2. **Where:** BEAST PROC → Evaluation → **Committee Reviews** → open the committee.
3. **What to review:** the member list against the template; exactly one chair and one secretary; members correctly marked internal or external; alternates identified for anyone likely to be conflicted.
4. **Control checks you verify before the chair constitutes:**
   - The numbers will hold: **at least 3 active voting members** — the system blocks constitution otherwise.
   - **A conflict-of-interest declaration from every member** — a protected rule; access to bid content is barred until all declarations are in. Each member makes their own declaration (the system checks identity); your job is the chase list, never the click.
   - The **requester is not a member** — blocked at constitution. Your site's settings control this switch; it is on by default.
   - **No external reviewer sits on a commercial committee** — blocked at constitution; this is company policy.
5. **Your actions:** create or update member entries; record declared alternates; deactivate a conflicted member and activate the alternate when the chair instructs. The history is always kept — entries are deactivated, never deleted.
6. **Exact action:** the constitution itself is the chair's or Tender Administrator's **Constitute** click — hand over when the roster is clean.
7. **System result:** committee goes from Draft to Constituted; the audit trail records it.
8. **Correction/refusal:** a blocked constitution names the reason and the owner in the message. Fix the named roster item and hand back.
9. **Done when:** the committee shows Constituted with a complete, conflict-clean membership record.

### F2. Support the running evaluation (read-only organiser)

1. **Trigger:** the evaluation is in progress (or in moderation).
2. **Where:** the Evaluation Center — read the evaluation, assignment completeness and (read-only) the score entries.
3. **What you do:** meeting logistics; keep the chair informed of unscored assignments; log administrative comments on the record where useful; track vote completeness before the chair's **Close Voting** (every member votes once, permanently, with a required reason).
4. **What you never do:** enter or edit a score or vote; nudge the content of anyone's judgement; touch moderation records (moderation is chair-requested and evaluator-resolved).
5. **Done when:** the chair has what they need to close voting and decide.

### F3. Produce and distribute the closure pack

1. **Trigger:** the committee's work is complete (voting closed, outcome decided, **Endorse & Close** done — committee Closed) and a distributable record is required.
2. **Where:** the committee's closure pack record.
3. **Steps:**
   1. Click **Generate** — this compiles the pack (the system limits it to secretary or chair).
   2. Review via **Open Pack Document** — check completeness *before* freezing.
   3. Click **Freeze** — the pack can no longer change; the system logs the freeze.
   4. Pick recipients in **"Distribute To"**, then click **Distribute**. Only a **frozen** pack can be distributed — if you skip the freeze, the message tells you to freeze first and names the Committee Secretary as owner. Each recipient gets a logged notification and confirms receipt. The system logs who distributed to whom.
4. **Known content boundary:** the pack compiles the committee's own history. The envelope-opening events for each bid live in the tender and evaluation audit trail, **not** in the pack — point auditors to the Audit Center for the opening chain rather than promising it in the pack.
5. **Correction:** wrong content found *before* the freeze → regenerate. Found *after* the freeze → the frozen pack stands; the correction is a new pack plus a note — never an edit to frozen evidence.
6. **Done when:** the pack is frozen, distributed to all named recipients, and receipt confirmations are coming in.

### F4. Records hygiene at wrap-up

1. Confirm the member entries reflect final reality (alternates, deactivations, roles).
2. Confirm all committee documents are attached to the record, not sitting in mailboxes.
3. Verify receipt confirmations; chase stragglers via tasks and notifications.
4. **Done when:** an auditor could reconstruct the committee's composition and process from the record alone.

## G. Decision guide

The secretary makes administrative decisions only. Judgement calls — scores, votes, outcome, endorsement — belong to someone else by design.

**Membership administration:**

| Situation | Do | Don't |
|---|---|---|
| A member declares a conflict | Deactivate them and activate the declared alternate on the chair's instruction (history kept) | Delete the conflicted entry; leave the committee with too few members |
| A proposed member is the requester | Flag it to the chair; the constitution would block it anyway | Rely on the block — fix the roster first |
| An external specialist is proposed | Fine for a technical committee; **never** roster them on a commercial committee | Add externals to commercial committees "for information" |
| Missing conflict declarations | Chase the member — the declaration is personal | Declare on their behalf |

**Closure pack:**

| Situation | Do |
|---|---|
| Pack content incomplete | Regenerate before freezing |
| The chair asks to "quickly fix" a frozen pack | Refuse — frozen means frozen; produce a new pack and a note instead |
| A recipient asks for the pack by e-mail | Distribute in the system, so receipt is logged and confirmed |
| An auditor asks for envelope-opening minutes | Point them to the Audit Center's opening record — it is not in the pack |

**Technical vs commercial boundary:** you organise; you don't inspect. Commercial bid content is outside your access — if a screen or export would show you (or a recipient) commercial data they should not see, stop and go through the chair.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Facilities business unit buys workshop tooling; corporate context; value in the RFQ (request for quotation) band; the playbook configured for that band requires a committee — your site's settings decide this.
**Starting state:** tender submissions closed; committee created from the template with you as secretary.

**Secretary actions:**
1. Verify 3 voting members + chair + you. One member is on leave — record the declared alternate.
2. Chase two outstanding conflict declarations via tasks; confirm all are in.
3. Hand to the chair — **Constitute** succeeds first time.
4. During scoring, report two unscored assignments to the chair (read-only tracking).
5. After **Endorse & Close**: **Generate** → review → **Freeze** → **Distribute** to the chair, the buyer and the business unit head; track receipt confirmations.

**BU/event context:** corporate — no event finance codes or Operational Addendum involved.
**Route + why:** the value band pointed to RFQ under your site's configured routing rules.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Admin | Committee created from template | Secretary | committee: Draft |
| Secretary | Roster clean, declarations complete | Chair | ready to constitute |
| Chair | Constitute | Evaluators | committee: Constituted |
| Chair | Endorse & Close | Secretary | committee: Closed |
| Secretary | Pack frozen + distributed | Recipients / Buyer | pack final, receipt confirmed |

**Exception loop:** one conflict declaration was missing on the planned constitution date — constitution held (a protected rule); resolved the same day when the member declared.
**Confidentiality & no-conflict:** you read scores and entered none; no commercial content handled.
**Final result:** committee record complete; the award chain proceeded on an auditable base.
**Common mistake + recovery:** deleting the conflicted member's entry — wrong: deactivate it and add the alternate; membership history is always kept.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm site logistics run under a framework agreement (MSA) call-off — **no committee exists for the call-off package**. A call-off skips competition and evaluation only; it never skips approvals, budget or the audit trail. One out-of-coverage line spawned an RFQ package with a committee — that is where you work.
**Starting state:** the RFQ package's tender released; committee in Draft.

**Secretary actions:**
1. Roster the committee. The Event Ops requester was proposed as a member — flag and replace before constitution (the system would block it anyway).
2. Ensure the event's scope documents (Operational Addendum outputs) are attached to the record. Internal event price list rates are confidential and are not committee material for technical members.
3. Conflict-declaration chase → constitution → support scoring → pack: generate, freeze, distribute to the chair, the buyer and the Head of Procurement.

**BU/event context:** event context adds event finance codes and the Operational Addendum on the request; your pack documents the committee, not internal rates.
**Route + why:** framework coverage sent covered lines to call-off; the uncovered line took its value-band route.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off executed (no committee) | PO Issuer | call-off confirmed |
| Secretary | RFQ committee roster clean | Chair | Constituted |
| Chair | Outcome + Endorse & Close | Secretary | committee: Closed |
| Secretary | Frozen pack distributed | Recipients | receipt confirmed |

**Exception loop:** the requester-as-member problem was caught at roster stage — replaced before the system's block even fired.
**Confidentiality & no-conflict:** event price list confidentiality respected; the secretary neither voted nor scored.
**Final result:** one request, two packages — only the competitive one produced committee records, correctly.
**Common mistake + recovery:** opening a committee for the call-off package "for completeness" — there is nothing to evaluate; no committee is created for non-competitive packages.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging services re-routed from RFQ to RFP (request for proposal) with a documented deviation; three committees (Technical approving, Safety approving, Commercial score-only); an external reviewer on the Technical committee; sealed envelopes; a moderation episode; a conditions vote.
**Starting state:** committees created; you are secretary of all three. Multi-committee set-ups come from your site's templates and settings.

**Secretary actions:**
1. Roster all three committees. The external specialist is fine on Technical; the same person suggested for Commercial is removed from your roster before constitution (the system blocks externals on commercial committees regardless).
2. Conflicts: five members, one conflict declared → alternate activated, the conflicted entry deactivated (history kept).
3. During scoring: track the 27 expected score entries; report gaps; observe the chair's moderation request — you touch nothing.
4. Voting: Safety votes "approve with conditions" → an evidence task appears; you track it, because the award recommendation is blocked until it closes.
5. After all committees close: one pack per committee — generate, review, freeze, distribute (chair, buyer, Head of Procurement, auditor). When the auditor asks for opening minutes, you point to the Audit Center's opening record — not the pack.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Secretary | Rosters clean ×3, external kept off Commercial | Chair | Constituted ×3 |
| Chair | Moderation requested | Original evaluator | revision added |
| Committees | Votes closed; Technical (ruling) approves | Chair | verdict approved |
| Secretary | Packs frozen + distributed ×3 | Recipients | receipt confirmed |
| Buyer/Chair | Recommend → Endorse → Submit | Award Approver | request → Award |

**Exception loop:** the conditions vote's evidence task was still open at the buyer's first recommendation attempt — the system blocked it; you chased the evidence owner; the recommendation succeeded after closure.
**Confidentiality & no-conflict:** the eliminated bidder's commercial envelope was never opened (sealed forever); the external reviewer was confined to technical material; the secretary stayed read-only throughout.
**Final result:** three frozen packs, complete member history, a clean award chain.
**Common mistake + recovery:** freezing before the chair's final review — a frozen pack cannot change; the recovery was a superseding pack plus a note, not an edit.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Constitute** fails: too few members | Fewer than 3 active voting members | Add members or activate alternates; hand back to the chair | Secretary → Chair | Committees with too few members |
| Constitute fails: conflict declaration missing | A member hasn't declared | Chase the member; the declaration is personal | Member | Never declare for them |
| Constitute fails: requester on roster | The requester is listed | Replace with an alternate | Secretary | The requester no-conflict control |
| Constitute fails: external on commercial committee | An external member on a commercial-type committee | Remove or move the external | Secretary | Company policy |
| I can't edit a score or vote (no button, or an access message) | By design — the secretary is read-only on judgement records | Route to the assigned evaluator (scores) or the chair (moderation, votes) | Evaluator / Chair | Never through admin access |
| **Distribute** refuses | The pack is not frozen | **Freeze** first (the message says so and names the secretary as owner) | Secretary | Distributing unfrozen drafts |
| A frozen pack has an error | Frozen packs cannot change | New pack + an explanatory note | Secretary | Editing frozen evidence |
| A recipient claims non-receipt | Looking in e-mail, not the system | Point to the logged notification; receipt is confirmed in the system | Recipient | E-mail side-channels |
| An auditor can't find opening minutes in the pack | The pack holds the committee's own history only | Audit Center → the tender/evaluation opening record | Secretary → Auditor | — |
| The award recommendation is blocked after voting | An open evidence task from a conditions or return vote | Track and chase the task owner; it never closes itself | Task owner | Closing evidence tasks without evidence |

## J. Checklists and quick reference

**Start of task (new committee):**
- [ ] Roster matches the governed template; one chair, one secretary (me)
- [ ] At least 3 voting members + named alternates
- [ ] Conflict-declaration chase list opened; every declaration made personally
- [ ] Requester not on the roster; no externals on commercial committees

**Before handing to the chair (Constitute):**
- [ ] Every conflict of interest declared
- [ ] Conflicted members deactivated, alternates activated (history kept)
- [ ] Members correctly marked internal or external

**Closure-pack checklist:**
- [ ] Committee Closed (voting closed, outcome decided, endorsed)
- [ ] Generate → content reviewed via Open Pack Document
- [ ] Freeze (no more changes) → recipients picked → Distribute
- [ ] Receipt confirmations tracked; stragglers chased

**Confidentiality / no-conflict:**
- [ ] I entered no scores, no votes, no moderation resolutions
- [ ] No commercial bid content handled or forwarded
- [ ] All committee material lives on the record, not in mailboxes

**Status glossary (role-relevant):** committee: Draft / Constituted / Closed · closure pack: Draft / Frozen · evaluation: Not started / In progress / Moderation / Completed / Locked · tender: Released / Submissions closed / Evaluation / Awarded · request: Evaluation → Award.

**Escalation (by role):** roster or membership disputes → Committee Chair; missing conflict declaration → the member, then the Chair; suspected confidentiality breach → Guardian; pack or configuration faults → System Administrator; process questions → Tender Administrator.

**Links:** [Committee Chair](13_committee_chair.md) · [Committee Member](12_committee_member.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [External Reviewer](15_external_reviewer.md) · [Auditor](24_auditor.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
