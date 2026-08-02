# BEAST PROC Role Guide — Committee Secretary

## A. Guide identity

- **Role:** Committee Secretary — the **non-voting organiser** of an evaluation committee: keeps the membership record straight, supports the chair's process, and produces and distributes the frozen closure pack that documents the committee's work.
- **System group:** `beast_proc_core.group_role_committee_secretary` (implies `beast_proc_core.group_beast_user`). **[Current]**
- **Second mechanism:** the group gives you screens and permissions; being *the* secretary of a specific committee comes from a **committee member row** (`beast.committee.member`) with role *Secretary*. The secretary role is explicitly **non-voting** — voting roles are chair and voting members only. **[Current]**
- **Audience:** internal staff appointed as evaluation-committee secretaries (often procurement coordinators or PMO staff).
- **Current-state as-of 2026-08-02.** Describes the `additional-changes` branch state; not yet merged to main/staging. **[Current]**
- **Related roles:** [Committee Chair](13_committee_chair.md), [Committee Member (Voting)](12_committee_member.md), [Tender Administrator](07_tender_administrator.md), [Technical Evaluator](10_technical_evaluator.md), [Auditor](24_auditor.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries a business need as **one controlled record** from intake to closure: a Purchase Request (PR) is submitted, reviewed, budget-checked, approved, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed — with every step audited and every decision made by a named person acting in a defined role.

The path is **configuration, not code**: a workflow engine owns the PR's state; an Approval Matrix decides who approves each value band; Delegation of Authority (DoA) resolves at approval time (it is not a workflow stage); Segregation-of-Duties (SoD) rules block conflicting act-combinations; tasks with SLAs land in role worklists; documents attach to the record; the audit trail is append-only — even administrators cannot rewrite it. **[Current]**

The records you will meet most: the **PR** (the need), the **tender** (`TND/…` — the sealed competitive exercise), the **evaluation** with its **committees**, member rows, votes, scores and moderation records, and the **closure pack** — your signature deliverable. Downstream sit the **award**, **contract**, **purchase order (PO)**, receipts and closeout. Requests are **corporate** (Business Unit (BU)) or **event** context (tied to a festival, with event dimensions and an Operational Addendum).

The typical corporate PR journey:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as governed exits. Event-context PRs can run a different configured stage set. **[Configuration-dependent]**

As Committee Secretary you live inside the `evaluation` stage. You are the committee's registrar and archivist: you keep member rows current (appointments, alternates, deactivations — always append-only), make sure conflict-of-interest (COI) declarations are on record before anyone touches bid content, and turn the committee's completed work into a **frozen, distributed closure pack** with logged acknowledgements. What you deliberately do **not** do is just as defining: you never vote, never score, never open envelopes, and never decide. Working in-system matters because the closure pack and the audit trail — not meeting notes on someone's laptop — are what auditors, the Guardian oversight layer, and future disputes rely on.

## C. Role definition

**Mission.** Make the committee's work administratively flawless and its record complete: correct membership, COI hygiene, organised documents, and a frozen closure pack in the right hands.

**Authority / decision rights (server-side reality, not menu visibility):**

- Maintain committee records: your group can **write** committee rows and **write/create** committee member rows — appointing members, recording alternates, deactivating conflicted members per the chair's instruction. **[Current]**
- Produce the **closure pack**: **Generate**, **Freeze**, **Distribute** are gated server-side to *secretary or chair*. Only a **frozen** pack can be distributed. **[Current]**
- Everything else in the evaluation world is **read-only** for your group: evaluations, scores, tender content. **[Current]**

**What the secretary must NOT do (and mostly cannot, server-enforced):**

- **Vote.** The secretary is a non-voting role; vote eligibility keys on voting roles (chair, voting). **[Current]**
- **Score, or touch scores.** Your group has no create or write permission on score rows; scores are created only by the assigned evaluator and changed only via chair-requested moderation resolved by the original evaluator. Your visibility of scores is **read-only**. **[Current]**
- **Constitute the committee.** The **Constitute** button is presented to the Tender Administrator and Committee Chair, and constitution checks run under their action — you prepare, they constitute. **[Current]**
- **Close voting, decide, or endorse.** **Close Voting**, **Approve Outcome** / **Reject Outcome**, **Endorse & Close** belong to the chair (or the chair's registered delegate). **[Current]**
- **Open envelopes.** The commercial opening is the Bid Opener's dual-control ceremony; you have no part in it. **[Current]**
- **Declare COI for a member.** COI declaration is personal — only the member's own user (or an administrator) can declare; the identity guard, not the ACL, is the control. You chase declarations; you never enter them. **[Current]**
- **Communicate results outside the system.** Distribution happens via the frozen pack with logged recipients — not by e-mail attachments.

**Required inputs:** the committee template composition, the chair's membership instructions, members' COI declarations, and (at closure time) the committee's completed votes, decision and endorsement.

**Outputs / evidence:** accurate member rows (append-only history), the generated → frozen → distributed closure pack, distribution acknowledgements, and the audit events the system writes (`COM-PACK-FREEZE`, `COM-PACK-DISTRIBUTE`). **[Current]**

**Visibility and restricted information.** Your group's grants are read-oriented: you can read evaluation and committee records to do your job. You are **not** in the bid-submission full-access rule (that rule names tender admin, bid opener, buyer, chair, admin), and no secretary-specific grant to commercial envelope content is evidenced — treat commercial bid content as outside your remit. **[Not evidenced]** Non-qualified bidders' commercial envelopes stay sealed forever; internal event pricelists are confidential — never include either in packs or correspondence beyond what the system generates.

> **SoD:** the secretary's power is *administrative*, deliberately separated from *judgement*. If you also hold another BEAST role (e.g. evaluator on a different tender), the record rules and SoD engine treat each act separately — but never act in two capacities on the same committee.

**Upstream handoffs to you:** Tender Administrator (committee creation from template, tender timetable), Committee Chair (membership decisions, closure instruction). **Downstream from you:** the chair (a constituted-ready committee), and the pack recipients — chair, buyer, approvers, auditors — who acknowledge the frozen pack.

**Delegation/backup:** no standing secretary-delegation mechanism is evidenced; a replacement secretary is appointed by updating the member rows (append-only). **[Not evidenced]**

## D. My work and navigation

1. **Menus** — **BEAST PROC → Evaluation**: your group is in the effective menu gating for **Evaluation Center** and **Committee Reviews** (not **My Scoring** — you do not score). **[Current]**
2. **Tasks and notifications** — **BEAST PROC → My Role Workspace** (Claim/Complete on tasks) and **My Notifications**. Closure-pack distribution creates a logged notification for each recipient. **[Current]**
3. **Closure pack** — on the committee record: **Generate**, **Freeze**, **Open Pack Document**, **Distribute** (visible to secretary and chair). **[Current]**
4. **Finding a record:** open the tender's **Open Evaluation Workspace** (from a tender in submission-closed/evaluation/awarded state) or filter **Committee Reviews** by state (`draft / constituted / closed`).
5. **Command Center (ZHOME)** — landing dashboard with **My Open Tasks**. **[Current]**

Menu visibility is not authorization: even where a menu shows, the server-side rules above decide what you can actually change.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| tendering / bidding | Observation — prepare the committee roster early | Draft member rows from the template; start COI chase | Template composition current; candidate availability | Member rows (draft committee) | Tender Administrator / Chair | — | — |
| evaluation (constitution) | Committee must be constitution-ready | Complete member rows; record alternates; confirm every COI declared; deactivate conflicted members per chair | Quorum ≥ 3 voting members; exactly one chair + one secretary; requester not a member; no externals on commercial committees (all enforced at Constitute) | Clean membership record (append-only) | Chair / Tender Admin click **Constitute** | Failed constitution names the blocking reason — fix membership, retry | — |
| evaluation (in progress) | Organiser duties | Meeting logistics; track scoring completeness read-only; chase members via tasks | No score/vote entry by me — read-only | Up-to-date member records | Chair | — | — |
| evaluation (closure) | Committee closed — record must be packaged | **Generate** → **Freeze** → **Distribute** the closure pack; pick recipients | Only a frozen pack distributes; recipients selected; acknowledgements tracked | Frozen pack + `COM-PACK-FREEZE` / `COM-PACK-DISTRIBUTE` audits | Recipients acknowledge; Buyer/Award chain proceeds | Regenerate before freeze if content wrong; after freeze the pack is immutable | — |
| awarded and later | Observation only | None | — | — | Award Approver / Legal | — | — |

**Not applicable to this role:** draft, submitted, business_review, budget_check, approved, sourcing, contracted, po_issued, delivered, closed — no secretary action exists in these stages. Non-competitive routes (direct, framework call-off) have no committee and therefore no secretary work.

## F. Step-by-step operating guide

### F1. Prepare the committee for constitution

1. **Trigger:** a competitive tender's evaluation record exists and a committee has been created from the governed committee template. **[Configuration-dependent]** (composition comes from `beast.committee.template` data)
2. **Where:** BEAST PROC → Evaluation → **Committee Reviews** → open the committee.
3. **What to review:** member list vs the template; exactly one chair and one secretary; member kinds (internal/external) correct; alternates identified for anyone likely conflicted.
4. **Control checks you verify before the chair constitutes:**
   - Quorum will hold: **≥ 3 active voting members** (hard block at Constitute, THR-001). **[Current]**
   - **COI declared by every member** — a protected invariant; access to bid content is barred until all declarations are in. Each member clicks their own COI declaration (identity-guarded); your job is the chase list, never the click. **[Current]**
   - The **PR requester is not a member** (blocked at constitution). **[Configuration-dependent]** — on by default.
   - **No external reviewer sits on a commercial committee** (blocked at constitution, policy §3.3.3). **[Current]**
5. **Your actions:** create/update member rows; record declared alternates; deactivate a conflicted member and activate the alternate when the chair instructs — the history is append-only (rows are deactivated, never deleted). **[Current]**
6. **Exact action:** the constitution itself is the chair's or Tender Administrator's **Constitute** click — hand off when the roster is clean.
7. **System result:** committee `draft → constituted`; audited.
8. **Correction/refusal:** a blocked constitution names the reason and owner in the error (BEAST error format); fix the roster item named and hand back.
9. **Done when:** committee shows `constituted` with a complete, COI-clean membership record.

### F2. Support the running evaluation (read-only organiser)

1. **Trigger:** evaluation `in_progress` (or `moderation`).
2. **Where:** Evaluation Center — read the evaluation, assignment completeness and (read-only) score rows.
3. **What you do:** meeting logistics; keep the chair informed of unscored assignments; log administrative comments on the record where useful; track vote completeness before the chair's **Close Voting** (all members voted, one immutable vote each with mandatory reason). **[Current]**
4. **What you never do:** enter or edit a score or vote; nudge content of anyone's judgement; touch moderation records (moderation is chair-requested, evaluator-resolved). **[Current]**
5. **Done when:** the chair has what they need to close voting and decide.

### F3. Produce and distribute the closure pack

1. **Trigger:** the committee's work is complete (voting closed, outcome decided, **Endorse & Close** done — committee `closed`) and a distributable record is required.
2. **Where:** the committee's closure pack record.
3. **Steps:**
   1. Click **Generate** — compiles the pack (server-gated to secretary or chair). **[Current]**
   2. Review via **Open Pack Document** — check completeness *before* freezing.
   3. Click **Freeze** — the pack becomes immutable; audit `COM-PACK-FREEZE`. **[Current]**
   4. Pick recipients in **"Distribute To"**, then click **Distribute** — only a **frozen** pack can be distributed (the error tells you to freeze first, and names the Committee Secretary as owner); each recipient gets a logged notification and acknowledges receipt. Audit `COM-PACK-DISTRIBUTE` records who distributed to whom. **[Current]**
4. **Known content boundary:** the pack compiles the committee-model audit history. Per-submission envelope-opening events (`OPEN-BID`) live in the tender/evaluation audit trail, **not** in the pack — point auditors to the Audit Center for the opening chain rather than promising it in the pack. **[Current]**
5. **Correction:** wrong content found *before* freeze → regenerate. Found *after* freeze → the frozen pack stands; the correction is a new generation/pack and a note — never an edit to frozen evidence. **[Current]**
6. **Done when:** the pack is frozen, distributed to all named recipients, and acknowledgements are coming in.

### F4. Records hygiene at wrap-up

1. Confirm member rows reflect final reality (alternates, deactivations, roles).
2. Confirm all committee documents are attached to the record (Documents on the transaction), not sitting in mailboxes.
3. Verify distribution acknowledgements; chase stragglers via tasks/notifications.
4. **Done when:** an auditor could reconstruct the committee's composition and process from the record alone.

## G. Decision guide

The secretary makes administrative decisions only. Judgement calls (scores, votes, outcome, endorsement) are structurally someone else's.

**Membership administration:**

| Situation | Do | Don't |
|---|---|---|
| Member declares a conflict | Record the deactivation + activate the declared alternate per chair instruction (append-only) | Delete the conflicted row; leave a sub-quorum committee |
| Proposed member is the PR requester | Flag to chair; constitution will block anyway | Rely on the block — fix the roster first |
| External specialist proposed | Fine for a technical committee; **never** roster them on a commercial committee | Add externals to commercial committees "for information" |
| Missing COI declarations | Chase the member — declaration is personal | Declare on their behalf |

**Closure pack:**

| Situation | Do |
|---|---|
| Pack content incomplete | Regenerate before freezing |
| Chair asks to "quickly fix" a frozen pack | Refuse — frozen means frozen; produce a new pack/note instead |
| Recipient asks for the pack by e-mail | Distribute in-system so receipt is logged and acknowledged |
| Auditor asks for envelope-opening minutes | Point to the Audit Center audit chain (`OPEN-BID` events) — not the pack **[Current]** |

**Technical vs commercial boundary:** you organise, you don't inspect. Commercial bid content is outside your grant — if a screen or export would show you (or a recipient) commercial data they should not see, stop and route through the chair.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Facilities BU buys workshop tooling; corporate context; value in the RFQ band; the configured playbook for that band mandates a committee. **[Configuration-dependent]**
**Starting state:** tender submissions closed; committee created from template with you as secretary.

**Secretary actions:**
1. Verify 3 voting members + chair + you; one member is on leave — record the declared alternate.
2. Chase two outstanding COI declarations via tasks; confirm all declared.
3. Hand to the chair — **Constitute** succeeds first time.
4. During scoring, report two unscored assignments to the chair (read-only tracking).
5. After **Endorse & Close**: **Generate** → review → **Freeze** → **Distribute** to chair, buyer and the BU head; track acknowledgements.

**BU/event context:** corporate — no event dimensions or Operational Addendum involved.
**Route + why:** value band → `rfq` per the published sourcing-routes configuration. **[Configuration-dependent]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Admin | Committee created from template | Secretary | committee `draft` |
| Secretary | Roster clean, COI complete | Chair | ready to constitute |
| Chair | Constitute | Evaluators | committee `constituted` |
| Chair | Endorse & Close | Secretary | committee `closed` |
| Secretary | Pack frozen + distributed | Recipients / Buyer | pack immutable, acknowledged |

**Exception loop:** one COI declaration missing at the planned constitution date — constitution held (protected invariant); resolved the same day when the member declared.
**Confidentiality & SoD:** you read scores, entered none; no commercial content handled.
**Final result:** committee record complete; award chain proceeded on an auditable base.
**Common mistake + recovery:** deleting the conflicted member's row — wrong: deactivate and add the alternate; membership history is append-only.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm site logistics run under an MSA call-off — **no committee exists for the call-off package** (a call-off skips competition and evaluation, never approvals/budget/audit). One out-of-coverage line spawned an RFQ package with a committee; that is where you work. **[Current]**
**Starting state:** RFQ package tender released; committee `draft`.

**Secretary actions:**
1. Roster the committee; the Event Ops requester was proposed as a member — flag and replace before constitution (the system would block anyway).
2. Ensure the event's scope documents (Operational Addendum outputs) are attached to the record; internal event pricelist rates are confidential and are not committee material for technical members. **[Current]**
3. COI chase → constitution → support scoring → pack: generate, freeze, distribute to chair, buyer, and the Head of Procurement.

**BU/event context:** event context adds event financial dimensions and the Operational Addendum on the PR; your pack documents the committee, not internal rates.
**Route + why:** MSA coverage → `framework_calloff` for covered lines; the uncovered line took its value-band route. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off executed (no committee) | PO Issuer | call-off confirmed |
| Secretary | RFQ committee roster clean | Chair | `constituted` |
| Chair | Outcome + Endorse & Close | Secretary | committee `closed` |
| Secretary | Frozen pack distributed | Recipients | acknowledged |

**Exception loop:** requester-as-member caught at roster stage — replaced before the constitution block fired.
**Confidentiality & SoD:** event pricelist confidentiality respected; secretary neither voted nor scored.
**Final result:** one PR, two packages — only the competitive one produced committee records, correctly.
**Common mistake + recovery:** opening a committee for the call-off package "for completeness" — there is nothing to evaluate; no committee is created for non-competitive packages.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging services re-routed from RFQ to RFP with a documented deviation; three committees (Technical approving, Safety approving, Commercial score-only); an external reviewer on the Technical committee; sealed envelopes; a moderation episode; a conditions vote.
**Starting state:** committees created; you are secretary of all three. **[Configuration-dependent]** (multi-committee setups are template/config-driven)

**Secretary actions:**
1. Roster all three committees. The external specialist is fine on Technical; the same person suggested for Commercial is removed from your roster before constitution (the system blocks externals on commercial committees regardless). **[Current]**
2. COI: five members, one conflict declared → alternate activated, conflicted row deactivated (append-only).
3. During scoring: track 27 expected score rows; report gaps; observe the chair's moderation request — you touch nothing.
4. Voting: Safety votes `approve_conditions` → an evidence-required task spawns; you track it because the award recommendation blocks until it closes. **[Current]**
5. After all committees close: one pack per committee — generate, review, freeze, distribute (chair, buyer, HoP, auditor). When the auditor asks for opening minutes, you point at the Audit Center's opening audit chain — not the pack. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Secretary | Rosters clean ×3, external kept off Commercial | Chair | `constituted` ×3 |
| Chair | Moderation requested | Original evaluator | revision appended |
| Committees | Votes closed; Technical (ruling) approves | Chair | verdict approved |
| Secretary | Packs frozen + distributed ×3 | Recipients | acknowledged |
| Buyer/Chair | Recommend → Endorse → Submit | Award Approver | PR → `awarded` |

**Exception loop:** the conditions vote's evidence task stayed open at the buyer's first recommendation attempt — blocked by the system; you chased the evidence owner; recommendation succeeded after closure.
**Confidentiality & SoD:** eliminated bidder's commercial envelope never opened (sealed forever); external reviewer confined to technical material; secretary read-only throughout.
**Final result:** three frozen packs, complete member history, clean award chain.
**Common mistake + recovery:** freezing before the chair's final review — the frozen pack is immutable; recovery was a superseding pack plus a note, not an edit.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Constitute** fails: quorum (THR-001) | < 3 active voting members | Add members/activate alternates; hand back to chair | Secretary → Chair | Sub-quorum committees |
| Constitute fails: COI missing | A member hasn't declared | Chase the member; declaration is personal | Member | Never declare for them |
| Constitute fails: requester on roster | PR requester listed | Replace with alternate | Secretary | The requester-SoD control |
| Constitute fails: external on commercial committee | member_kind external + commercial type | Remove/move the external | Secretary | Policy §3.3.3 |
| I can't edit a score/vote (no button, or access error) | By design — secretary is read-only on judgement records | Route to the assigned evaluator (scores) or chair (moderation/votes) | Evaluator / Chair | Never via admin access |
| **Distribute** refuses | Pack not frozen | **Freeze** first (the error says so and names the secretary as owner) | Secretary | Distributing unfrozen drafts |
| Frozen pack has an error | Frozen = immutable | New pack/generation + explanatory note | Secretary | Editing frozen evidence |
| Recipient claims non-receipt | Looking in e-mail, not the system | Point to the logged notification; acknowledgement is tracked in-system | Recipient | E-mail side-channels |
| Auditor can't find opening minutes in the pack | Pack holds committee-model audits only | Audit Center → tender/evaluation `OPEN-BID` audit chain | Secretary → Auditor | — |
| Award recommendation blocked after voting | Open evidence-required task from a conditions/return vote | Track and chase the task owner; it never auto-closes | Task owner | Closing evidence tasks without evidence |

## J. Checklists and quick reference

**Start of task (new committee):**
- [ ] Roster matches the governed template; one chair, one secretary (me)
- [ ] ≥ 3 voting members + named alternates
- [ ] COI chase list opened; all declarations personal
- [ ] Requester not on the roster; no externals on commercial committees

**Before handing to the chair (Constitute):**
- [ ] Every COI declared
- [ ] Conflicted members deactivated, alternates activated (append-only)
- [ ] Member kinds (internal/external) correct

**Closure-pack checklist:**
- [ ] Committee `closed` (voting closed, outcome decided, endorsed)
- [ ] Generate → content reviewed via Open Pack Document
- [ ] Freeze (immutable) → recipients picked → Distribute
- [ ] Acknowledgements tracked; stragglers chased

**Confidentiality / SoD:**
- [ ] I entered no scores, no votes, no moderation resolutions
- [ ] No commercial bid content handled or forwarded
- [ ] All committee material lives on the record, not in mailboxes

**Status glossary (role-relevant):** committee `draft / constituted / closed` · closure pack `draft / frozen` · evaluation `not_started / in_progress / moderation / completed / locked` · tender `released / submission_closed / evaluation / awarded` · PR `evaluation → awarded`.

**Escalation (by role):** roster/quorum disputes → Committee Chair; missing COI → the member, then Chair; suspected confidentiality breach → Guardian; pack/config faults → System Administrator; process questions → Tender Administrator.

**Links:** [Committee Chair](13_committee_chair.md) · [Committee Member](12_committee_member.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [External Reviewer](15_external_reviewer.md) · [Auditor](24_auditor.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
