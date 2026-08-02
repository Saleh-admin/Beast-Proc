# BEAST PROC Role Guide — External Reviewer

## A. Guide identity

- **Role:** External Reviewer — an outside subject-matter expert (not an MDLBEAST employee) invited onto an evaluation committee to score **technical** criteria for a specific tender through a least-exposure web portal.
- **System group:** `beast_proc_core.group_role_external_reviewer` ("External Reviewer (Portal)"). Unusually, this group **implies nothing** — not even the baseline BEAST user group — so holding it grants no back-office access by itself. Reviewer accounts are set up with a login plus this group. **[Current]**
- **Second mechanism (the one that matters):** a **committee member row** (`beast.committee.member`) with `member_kind = external` on a specific committee, plus **evaluation assignments** naming you as evaluator. Everything you can see and score keys on those rows — the group only unlocks the minimal read/create permissions the portal needs. **[Current]**
- **Audience:** external specialists (e.g. acoustics, HSE, staging engineers) engaged to review; and the internal staff who brief them.
- **Current-state as-of 2026-08-02.** Describes the `additional-changes` branch state; not yet merged to main/staging. **[Current]**
- **Related roles:** [Technical Evaluator](10_technical_evaluator.md) (the internal counterpart), [Committee Chair](13_committee_chair.md), [Committee Secretary](14_committee_secretary.md), [Tender Administrator](07_tender_administrator.md). Do not confuse with the [Vendor / Supplier Portal User](21_vendor_portal_user.md) — vendors bid; reviewers judge.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. Every purchase runs as **one controlled record** from need to closure: a Purchase Request (PR) is submitted, business-reviewed, budget-checked, approved, sourced and — for competitive routes — tendered, evaluated by committees, awarded, contracted, ordered, delivered and closed. Every step is audited; every decision is attributable to a named person acting in a defined role.

The path is governed by **configuration, not code**: a workflow engine owns the record's state; an Approval Matrix decides who approves each value band; Delegation of Authority (DoA) is resolved at approval time; Segregation-of-Duties (SoD) rules block conflicting combinations; tasks, documents, notifications and an append-only audit trail hang off the record. Requests are **corporate** (Business Unit (BU) spend) or **event** context (tied to a festival such as SoundStorm).

For orientation, the typical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` loops as governed exits; event PRs may run a different configured stage set. **[Configuration-dependent]**

You touch exactly one slice of this: the **evaluation** stage of a tender. Vendors submit sealed, multi-envelope bids — **technical** (no prices allowed), **commercial** (the money), administrative. Technical scoring happens first, independently, score-by-score with mandatory reasons; only after the technical phase locks, qualification is confirmed, and a dual-control ceremony opens the commercial envelopes does anyone see prices — and *you never do at all*. As an external reviewer you see the least the job needs: your assigned tender's technical material, bidder identity, and your own scoring slots, through a dedicated portal at **`/reviewer/beast`**. You never see commercial cost data, internal rate cards, other reviewers' in-progress scores, or anything from tenders you are not assigned to — these are server-enforced restrictions, not screen conventions. Working in-system matters doubly for externals: your scores are recorded under **your own named account** with an audit event per score, which is what makes an outside opinion usable evidence inside a governed award. A score sent by e-mail is not a score.

## C. Role definition

**Mission.** Provide independent, reasoned technical scores on the criteria assigned to you, inside the confidentiality walls, so the committee's technical result is credible.

**Authority / decision rights:**

- **Create scores** for your own assignments — score value 0–100, a **reason is mandatory**, and disqualifying/extreme scores (default bounds 20/95 **[Configuration-dependent]**) require evidence. Only the assigned evaluator may create a score, and scores are **immutable once created**. **[Current]**
- Nothing else. You do not vote on committee outcomes unless separately seated as such, do not moderate, do not rank, do not open anything.

**Access model (all server-enforced):**

- **The group implies nothing.** Access rights: read + create on score rows; read-only on evaluations, assignments, criteria and invitations. **[Current]**
- **Own-assignments-only record rules:** you can see only assignments where you are the evaluator, only your own score rows, only evaluations that carry your assignments, and only the criteria/invitations of the tenders you are assigned to. **[Current]**
- **Independent-scoring blackout:** evaluators see only their own scores until the evaluation reaches completed/locked. **[Current]**
- **Technical-only:** external reviewers are barred from **commercial** committees at constitution (policy §3.3.3 — the block matches "commercial" in the committee type). The portal renders bidder identity and your scoring slots, **never commercial cost data**; supporting scope documents are **listed by title only and never served for download** through the portal. Internal Event Operational Pricelists are hidden from vendors and technical reviewers alike. **[Current]**
- **Attribution:** portal scores are created **as your acting user** (no system-account shortcut), so the model's "score only your assigned criteria/vendors" guard applies to you personally and every score writes an `EVA-SCORE` audit event attributed to you. Submissions are all-or-nothing — either all your entered scores save, or none do. **[Current]**

**Required inputs:** your portal login; your committee seat with COI declared; your assignments; the tender's technical material as presented in the portal; your professional judgement.

**Outputs / evidence:** score rows with reasons (and evidence where bounds require), each carrying an `EVA-SCORE` audit attribution to you.

**Restricted info — never yours:** commercial envelopes and any price data; other evaluators' in-progress scores; internal rate cards/pricelists; tenders you are not assigned to; document *contents* beyond what the portal renders (titles are listed for context only).

> **Confidentiality:** everything you see is confidential tender material. Do not copy, photograph, forward or discuss it outside the committee process. Attempted access to commercial envelope content is itself audit-logged and guardian-flagged. **[Current]**

> **SoD:** your independence is the product. Declare any conflict of interest (COI) **before** access — COI declaration by all members before access is a protected invariant, and a conflicted member is replaced by an alternate. Never score a bidder you have a relationship with; vote-style abstention and replacement exist for exactly this. **[Current]**

**Never-do:** share your login (your account *is* the attribution chain); attempt back-office URLs; solicit or accept price information; score outside your assignments (blocked anyway); communicate with bidding vendors about the tender; submit opinions by e-mail instead of the portal.

**Upstream handoff to you:** the Tender Administrator / Committee Chair seat you on the committee and (at evaluation start) assignments are generated; the Committee Secretary chases your COI declaration. **Downstream from you:** the Committee Chair (moderation, technical lock) — once your scores are in with reasons, your job is done unless moderation asks you to revisit.

**Provisioning and backup.** How your login and group are granted: no automatic provisioning code is evidenced — account creation, the group grant, and the committee seat appear to be a **manual System Administrator / access-request step**. **[Not evidenced]** — confirm the exact onboarding path with the System Administrator. There is no delegation mechanism for reviewers; if you drop out, the committee replaces you with an alternate member (append-only membership). **[Current]**

## D. My work and navigation

Your entire surface is the reviewer portal — you have no BEAST back-office menus (the group does not include baseline back-office access). **[Current]**

1. **Log in** with your named account. Access is by standard authenticated session — **there are no tokenized links**; every reviewer route requires login (`auth='user'`). If a colleague forwards you a link, it will still demand *your* login. **[Current]**
2. **`/reviewer/beast`** — home page, heading **"My Reviews"**: lists the evaluations where you hold assignments and that are open for scoring. An evaluation appears **only while it is in progress or in moderation** — before start and after completion/lock, the list is empty for it. **[Current]**
3. **Open** (link) → **`/reviewer/beast/eval/<id>`** — your scoring slots for that evaluation: assigned criteria × bidders, bidder identity shown, scope documents listed by title for context (not downloadable here), no commercial data anywhere. **[Current]**
4. Enter score + reason per slot → **Submit Scores** (page heading **"Score — Tender"**). Saving is all-or-nothing. **[Current]**
5. **Notifications:** expect logistics communication from the Committee Secretary through the agreed engagement channel; in-product notification delivery to external reviewers is configuration. **[Configuration-dependent]**

Note: internal evaluators with assignments can use the same portal — it is not externals-only; but for you it is the only door. **[Current]**

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| tendering / bidding | Observation only — engagement + COI happen here | Sign engagement terms (off-system) **[Not evidenced]**; declare COI on your member row before access | COI is personal and mandatory before any bid content access | COI declaration on record | Committee Chair / Secretary | Conflicted → replaced by alternate | — |
| evaluation (in progress / moderation) | My assignments are open for scoring | Score each assigned criterion × bidder with a reason via `/reviewer/beast`; provide evidence for extreme scores | Score 0–100; reason mandatory; own assignments only; no commercial data sought or used | Score rows + `EVA-SCORE` audits attributed to me | Committee Chair (technical lock) | Moderation: the chair may request it on my score — **I** resolve it by an appended revision (my original is never edited) **[Current]** | Committee timetable (communicated by Secretary) **[Not evidenced]** as system SLA |
| evaluation (completed / locked) and beyond | Nothing — my portal list empties | None | — | — | Chair → Buyer → Award Approver | — | — |

**Not applicable to this role:** every other stage — draft through sourcing, and awarded through closed. You also never appear on non-competitive routes (direct purchases, framework call-offs) because no evaluation exists there. Commercial evaluation is structurally closed to you.

## F. Step-by-step operating guide

### F1. Onboarding and COI

1. **Trigger:** MDLBEAST engages you for a specific tender's technical review.
2. **Provisioning:** a named login carrying the External Reviewer group is created for you, and you are seated on the technical committee as an external member. This appears to be a manual administrator step — confirm timing with your MDLBEAST contact. **[Not evidenced]** (no auto-provisioning found)
3. **Control checks:** you can only be seated on a **technical** committee — a commercial seat is blocked at constitution. **[Current]**
4. **Declare COI:** before the committee is constituted and before you can access any bid content, declare your conflict-of-interest status on your member row — the declaration is personal (only you, on your own row). If you have a conflict with any bidder, say so now; you will be replaced by an alternate, cleanly and without blame. **[Current]**
5. **Done when:** your COI is on record and the committee constitutes.

### F2. Score your assignments

1. **Trigger:** the evaluation starts (internal step) and assignments generate; your portal home now lists the review.
2. **Where:** log in → **`/reviewer/beast`** → **"My Reviews"** → **Open** the evaluation.
3. **What to review:** the technical material the portal presents per bidder; scope documents are listed **by title** for orientation — if you need a document's content, request it through the Committee Secretary/Chair through the agreed channel; the portal deliberately does not serve files. **[Current]**
4. **Control checks before you type:**
   - You are scoring **only** slots assigned to you (others are not shown — and creation outside your assignment is blocked server-side). **[Current]**
   - No price or commercial information is in front of you; if any reaches you by accident (e.g. a vendor e-mails you), stop and report to the Chair — do not use it.
5. **Action:** enter a score (0–100) **and a reason** for each slot; attach/state evidence where the score is disqualifying or extreme (default bounds 20/95 **[Configuration-dependent]**). Click **Submit Scores**.
6. **System result:** all-or-nothing save; each score row is immutable and writes an `EVA-SCORE` audit event under your name. You will see your own scores; other evaluators' scores stay hidden from you until the evaluation completes/locks. **[Current]**
7. **Correction/refusal:** made a mistake? You cannot edit a submitted score. Tell the Committee Chair — the lawful path is a **moderation request** (raised by the chair), which **you** resolve by appending a revision. Refusing to score an assignment is a committee-composition problem — raise it with the chair early.
8. **Escalation:** anything smelling of interference (a vendor contacting you, price data offered) goes to the Chair immediately; such events are exactly what the Guardian oversight layer exists for.
9. **Done when:** every slot assigned to you has a score with a reason, and no moderation is pending on your rows.

### F3. Moderation (if requested)

1. **Trigger:** the Committee Chair requests moderation of one of your scores (e.g. variance vs other evaluators, or thin rationale). The chair can never change your score — only ask you to reconsider. **[Current]**
2. **Where:** the evaluation remains open to you while in moderation (the portal serves in-progress and moderation states). **[Current]** The backend moderation resolution action (**Resolve (append revision)**) is an internal screen; how an external reviewer records the revision in practice — portal vs assisted session — is **[Not evidenced]**; coordinate with the Secretary.
3. **Action:** reconsider on the merits; resolve by an appended revision (your original score is preserved forever). You may also confirm your original score with a strengthened reason — moderation is a challenge, not an instruction. **[Current]**
4. **Done when:** the moderation record is resolved and the evaluation returns from `moderation` to `in_progress`. **[Current]**

### F4. Disengage

1. When the technical phase locks, your portal list empties for that evaluation — that is normal completion, not an error. **[Current]**
2. Return/destroy any material per your engagement terms; your confidentiality obligations survive the engagement.
3. **Done when:** the review no longer appears and no open questions remain from the committee.

## G. Decision guide

Your decisions are scoring judgements. The system frames them like this:

| Situation | Do | Why |
|---|---|---|
| Strong submission on an assigned criterion | Score high, with the concrete reason | The reason is mandatory and becomes evidence **[Current]** |
| Weak but not disqualifying | Score mid, state the specific gap | Committee variance moderation works only on reasoned scores |
| Disqualifying weakness (very low score) | Score below the low bound **with evidence** | Extreme scores demand evidence, server-enforced **[Configuration-dependent]** bounds |
| Perfect score temptation | Only above the high bound with evidence | Same rule, top end |
| You need a document's full content | Ask via the Secretary/Chair | The portal lists titles only, never serves files **[Current]** |
| You realise a bidder relationship mid-review | Stop; report to Chair; expect replacement | COI integrity beats completion |
| Anyone offers you price/commercial info | Refuse and report | Technical/commercial boundary — the wall you exist behind |
| Asked to "just e-mail your scores" | Refuse; portal only | Attribution: a score outside the system carries no `EVA-SCORE` audit and is not a score |

The **technical vs commercial boundary** in one line: your world is *what* is being offered and *how well*; the *price* is a different envelope, a different committee, and a later phase — never yours.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the corporate AV BU runs an RFQ for studio acoustic treatment; the configured playbook for the band includes a committee, and the chair wants one external acoustics specialist — you. **[Configuration-dependent]** (whether an RFQ carries a committee is playbook configuration)
**Starting state:** tender `submission_closed`; committee `draft`; you have a fresh login + External Reviewer group; assignments not yet generated.

**Your actions:**
1. Declare COI on your member row (no relationships with the three bidders).
2. After constitution and evaluation start, log in to `/reviewer/beast` — one review listed under **"My Reviews"**.
3. **Open** it: 2 assigned criteria × 3 bidders = 6 slots; bidder identity visible, no prices anywhere.
4. Score all 6 with reasons; one bidder's method statement is inadequate → 18/100 with the specific evidence noted; **Submit Scores** (all-or-nothing save succeeds).

**BU/event context:** corporate; no event material involved.
**Route + why:** value band → `rfq`; RFQ's evaluation strength floor is pass/fail — your template presents the criteria accordingly. **[Configuration-dependent]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Admin | Login + group + committee seat (manual) **[Not evidenced]** | Reviewer | account live |
| Reviewer | COI declared | Chair | committee constitutes |
| Chair/Bid Opener | Evaluation started; assignments generated | Reviewer | slots visible in portal |
| Reviewer | 6 scores + reasons + evidence (`EVA-SCORE` ×6) | Chair | scoring complete |
| Chair | Lock Technical | Tender Admin / Bid Opener | reviewer's list empties |

**Exception loop:** your first submission failed because one slot's reason was blank — nothing saved (all-or-nothing); you completed the reason and resubmitted.
**Confidentiality & SoD:** you never saw the commercial envelope; your 18/100 needed and had evidence.
**Final result:** technical result locked on the strength of attributed, reasoned scores.
**Common mistake + recovery:** e-mailing scores to the secretary "to save time" — not a score; entered properly via the portal before lock.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm rigging is mostly bought under an MSA call-off — **no evaluation exists for the call-off, so no reviewer is engaged**. One out-of-coverage requirement (a bespoke suspended stage element) becomes an RFQ package whose committee wants an external structural engineer — you.
**Starting state:** the RFQ package's tender closed; you are seated as an external member on its technical committee.

**Your actions:**
1. COI declared; you note you once subcontracted for one bidder four years ago — the chair rules it declarable-but-not-disqualifying and records it; had it been current, an alternate would replace you. **[Current]** (conflicted members are replaced by alternates)
2. Score your assigned structural criteria per bidder through the portal. The event's operational facts (load-in windows, ground conditions from the Operational Addendum) appear as technical context; MDLBEAST's internal event rate card does **not** — internal pricelists are hidden from technical reviewers. **[Current]**
3. Submit; done.

**BU/event context:** event context shapes the technical material you see (operational addendum facts); it never adds commercial visibility.
**Route + why:** MSA coverage → call-off for covered lines (no committee); the uncovered line took its value-band route with a committee. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off executed — no evaluation | PO Issuer | covered lines done |
| Reviewer | COI declared (historic link recorded) | Chair | seat confirmed |
| Reviewer | Structural criteria scored + reasons | Chair | technical complete |
| Chair | Lock; ceremony (internal); award chain | Award Approver | PR → `awarded` |

**Exception loop:** the COI judgement call — declared, ruled on, recorded — instead of silence.
**Confidentiality & SoD:** internal rates invisible; your access confined to the one assigned package.
**Final result:** one PR, two packages; your name appears only where your judgement was used.
**Common mistake + recovery:** assuming you would review the call-off too — nothing to review; call-offs skip competition by design.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging services escalated from RFQ to a formal RFP (documented route deviation); multi-package, sealed envelopes, T1–T9 technical criteria; three committees — Technical (approving), Safety (approving), Commercial (score-only). You are the external staging expert.
**Starting state:** the chair proposes you for both Technical and Commercial committees "for continuity".

**Your actions:**
1. The Commercial seat is **blocked at constitution** — externals never sit on commercial committees; you are seated on Technical only. **[Current]**
2. COI declared; evaluation starts; portal lists the review; your assignments cover T2 (Methodology) and T3 (Personnel) across four bidders.
3. Score 8 slots with reasons. Your T2 score of 30 for one bidder diverges sharply from an internal evaluator's 85 → the chair opens **moderation**; the evaluation flips to `moderation` and stays open to you. You re-examine, hold your position, and resolve by an appended revision restating your original score with strengthened evidence — the chair cannot overwrite you (SOD-04). **[Current]**
4. Technical locks at 27 total score rows; one bidder falls below the 70 technical floor — eliminated, their commercial envelope sealed forever. You learn this only as an outcome; you never see any price. **[Current]**
5. Your portal list empties; engagement ends.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Chair | Proposes reviewer for 2 committees | System | Commercial seat blocked; Technical seated |
| Reviewer | COI + 8 scores with reasons | Chair | scoring complete |
| Chair | Moderation request on T2 outlier | Reviewer | evaluation `moderation` |
| Reviewer | Revision appended — original stands | Chair | back `in_progress`, then lock |
| Tender Admin / Bid Openers | Confirm Qualified + dual-control opening | Chair | commercial phase (no reviewer access) |
| Chair / Buyer | Rank, endorse, submit | Award Approver | PR → `awarded` |

**Exception loop:** the moderation round — challenged, reconsidered, resolved by you alone, immutably.
**Confidentiality & SoD:** the commercial wall held at constitution, at record-rule level, and at portal rendering; your dissent survived because scores cannot be overwritten.
**Final result:** a defensible technical result carrying a documented expert dissent.
**Common mistake + recovery:** treating moderation as an order to raise the score — it is not; the correct act is a reasoned resolution, either way.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Login works but `/reviewer/beast` shows nothing | Evaluation not started, already locked, or you have no assignments yet | Ask the Committee Secretary for the timetable; the list only shows in-progress/moderation reviews with your assignments **[Current]** | Secretary / Chair | Don't request broader access "to check" |
| Access error opening a review link a colleague sent | Own-assignments-only record rules — it isn't your review | Only your own assignments are reachable; ignore the link | — | Never borrow someone's session |
| **Submit Scores** saves nothing | All-or-nothing save: one slot missing a score/reason failed the batch | Complete every slot's score + reason; resubmit **[Current]** | Reviewer | — |
| Score refused: evidence required | Score beyond the extreme bounds (default 20/95) | Provide the evidence the form asks for | Reviewer | Don't soften a justified score to dodge the rule |
| Can't edit a submitted score | Scores are immutable by design | Tell the Chair; moderation → you append a revision | Chair → Reviewer | Never ask admin to edit it |
| Asked to score a criterion not shown to you | It isn't assigned to you (or belongs to a commercial kind) | Decline; assignment changes are a chair/tender-admin act, frozen after technical lock **[Current]** | Chair | — |
| Vendor contacts you directly | Interference with independence | Report to the Chair immediately; do not respond on substance | Chair / Guardian | Silence |
| You see (or are offered) price data | Boundary breach — technical reviewers never see prices | Stop, report; access attempts on commercial envelopes are audit-logged and guardian-flagged **[Current]** | Chair / Guardian | Using it in your score |
| Back-office URL gives access error | Your group carries no back-office access — by design | Use the portal | — | — |
| Account/group questions (new engagement) | Provisioning appears manual — no self-service is evidenced | System Administrator / your MDLBEAST contact **[Not evidenced]** | Admin | Shared accounts |

## J. Checklists and quick reference

**Before I start:**
- [ ] Named login received; it is mine alone (never shared)
- [ ] Seated on a **technical** committee as external member
- [ ] COI declared on my own member row — before any content access
- [ ] I know my committee contact (Secretary) and the timetable

**Before Submit Scores:**
- [ ] Every assigned slot has a score 0–100 **and a reason**
- [ ] Evidence attached/stated for any score beyond the extreme bounds
- [ ] I used only material presented in the portal or formally provided — no side-channel information, no price data
- [ ] Nothing copied, photographed or forwarded

**Handoff (end of scoring):**
- [ ] All slots submitted (all-or-nothing save succeeded)
- [ ] Open moderation on my rows resolved by my appended revision
- [ ] Outstanding document requests closed through the Secretary
- [ ] Next owner: Committee Chair (technical lock)

**Confidentiality / SoD:**
- [ ] No commercial/price data sought, received or used
- [ ] No contact with bidders about the tender
- [ ] Any conflict declared the moment it surfaced
- [ ] All scoring done as me, in the portal — attribution intact

**Status glossary (role-relevant):** evaluation `not_started / in_progress / moderation / completed / locked` (portal shows you in_progress + moderation only) · committee `draft / constituted / closed` · tender `released / submission_closed / evaluation / awarded` · score: immutable once created; changes only as appended revisions.

**Escalation (by role):** scoring/process questions → Committee Secretary, then Committee Chair; interference, price exposure, integrity concerns → Committee Chair (Guardian oversight is alerted by the system on flagged events); account/access → System Administrator.

**Links:** [Technical Evaluator](10_technical_evaluator.md) · [Committee Chair](13_committee_chair.md) · [Committee Secretary](14_committee_secretary.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [Vendor / Supplier Portal User](21_vendor_portal_user.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
