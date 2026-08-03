# BEAST PROC Role Guide — External Reviewer

## A. Guide identity

- **Role:** External Reviewer — an outside subject-matter expert (not an MDLBEAST employee) invited onto an evaluation committee to score **technical** criteria for one specific tender, through a minimal-exposure web portal.
- **Your access role in the system is called External Reviewer (Portal).** An administrator assigns it. Unusually, this role carries **nothing else with it** — not even the standard staff access — so holding it grants no access to the internal system by itself. Reviewer accounts are a login plus this role.
- **Second key (the one that matters):** you are listed on a specific committee's member list, marked as external, and **scoring assignments** name you as the evaluator. Everything you can see and score follows from those listings — the access role only unlocks the minimal portal permissions.
- **Audience:** external specialists (acoustics, HSE, staging engineers and similar) engaged to review, and the internal staff who brief them.
- **Current-state as of 2026-08-02.** This guide describes the newest version of the system, which may not be live on your site yet — check with your administrator.
- **Related roles:** [Technical Evaluator](10_technical_evaluator.md) (your internal counterpart), [Committee Chair](13_committee_chair.md), [Committee Secretary](14_committee_secretary.md), [Tender Administrator](07_tender_administrator.md). Do not confuse with the [Vendor / Supplier Portal User](21_vendor_portal_user.md) — vendors bid; reviewers judge.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. Every purchase runs as **one controlled record** from need to closure: a purchase request (PR) is submitted, reviewed, budget-checked, approved, sourced and — for competitive routes — tendered, evaluated by committees, awarded, contracted, ordered, delivered and closed. Every step is recorded, and every decision belongs to a named person acting in a defined role.

The path is governed by settings, not fixed code: a workflow owns each record's stage; an approval matrix decides who approves each value band; approval authority — who may approve at this value — is worked out at the moment of approval; no-conflict rules — the system never lets one person hold both sides of a sensitive step — block risky combinations; tasks, documents, notifications and an audit trail that only ever grows all hang off the record. Requests are **corporate** (business unit spend) or **event** context (tied to a festival such as SoundStorm).

For orientation, the typical corporate request journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the External Reviewer acts across the BEAST PROC journey](published/assets/figures/lifecycle_15.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the governed exits. Event requests can follow a different stage set — the site's settings decide this.

You touch exactly one slice of all this: the Evaluation stage of a tender. Vendors submit sealed bids in separate envelopes — **technical** (no prices allowed), **commercial** (the money), and administrative. Technical scoring happens first and independently, score by score, with a reason required every time. Only after the technical phase locks, qualification is confirmed, and a two-person ceremony opens the commercial envelopes does anyone see prices — and *you never do at all*. As an external reviewer you see the least the job needs: your assigned tender's technical material, bidder identity, and your own scoring slots, through a dedicated portal at **/reviewer/beast**. You never see commercial cost data, internal rate cards, other reviewers' in-progress scores, or anything from tenders you are not assigned to. The system refuses these — they are not just hidden on screen. Working in the system matters doubly for externals: your scores are recorded under **your own named account**, each with its own audit entry, and that attribution is what makes an outside opinion usable evidence inside a governed award. A score sent by e-mail is not a score.

## C. Role definition

**Mission.** Provide independent, reasoned technical scores on the criteria assigned to you, inside the confidentiality walls, so the committee's technical result is credible.

**Authority / decision rights:**

- **Create scores** for your own assignments — a value from 0 to 100, with a **reason required** every time. Very low or very high scores (the usual bounds are 20 and 95 — the site can change them) require evidence. Only the assigned evaluator may create a score, and a score **cannot be changed once created**.
- Nothing else. You do not vote on committee outcomes unless separately seated to do so, do not moderate, do not rank, and do not open anything.

**Access model (the system enforces all of this):**

- **The role carries nothing extra.** You can read and create your score entries, and read the evaluations, assignments, criteria and invitations that concern you — nothing more.
- **Own assignments only:** you can see only assignments where you are the evaluator, only your own scores, only evaluations that carry your assignments, and only the criteria and invitations of the tenders you are assigned to.
- **Independent-scoring blackout:** each evaluator sees only their own scores until the evaluation is completed or locked.
- **Technical only:** external reviewers are barred from **commercial** committees at constitution — company policy, enforced by the system. The portal shows bidder identity and your scoring slots, **never commercial cost data**. Supporting scope documents are **listed by title only and never downloadable** through the portal. Internal event price lists are hidden from vendors and technical reviewers alike.
- **Attribution:** portal scores are created **as you** — there is no system-account shortcut — so the "score only your assigned criteria and vendors" guard applies to you personally, and every score writes an audit entry in your name. Saving is all-or-nothing: either all your entered scores save, or none do.

**Required inputs:** your portal login; your committee seat with your conflict of interest declared; your assignments; the tender's technical material as the portal presents it; your professional judgement.

**Outputs / evidence:** score entries with reasons (and evidence where the bounds require it), each carrying an audit entry attributed to you.

**Restricted information — never yours:** commercial envelopes and any price data; other evaluators' in-progress scores; internal rate cards and price lists; tenders you are not assigned to; document *contents* beyond what the portal shows (titles are listed for context only).

> **Confidentiality:** everything you see is confidential tender material. Do not copy, photograph, forward or discuss it outside the committee process. Any attempt to reach commercial envelope content is itself logged and flagged to the oversight team.

> **Independence:** your independence is the product. Declare any conflict of interest **before** access — a declaration from every member before access is a protected rule, and a conflicted member is replaced by an alternate. Never score a bidder you have a relationship with; abstention and replacement exist for exactly this.

**Never do:** share your login (your account *is* the attribution chain); try internal system pages; solicit or accept price information; score outside your assignments (the system blocks it anyway); communicate with bidding vendors about the tender; submit opinions by e-mail instead of the portal.

**Upstream, work reaches you from:** the Tender Administrator and Committee Chair, who seat you on the committee; assignments generate when the evaluation starts; the Committee Secretary chases your conflict declaration. **Downstream from you:** the Committee Chair (moderation, technical lock) — once your scores are in with reasons, your job is done unless moderation asks you to revisit.

**Provisioning and backup.** How your login and role are granted: we could not confirm any automatic set-up in the current system — account creation, the role grant and the committee seat appear to be a **manual administrator step**. Confirm the exact onboarding path with the System Administrator. There is no stand-in mechanism for reviewers; if you drop out, the committee replaces you with an alternate member (membership history is kept).

## D. My work and navigation

Your entire surface is the reviewer portal — you have no internal BEAST menus (your role does not include internal system access).

1. **Log in** with your named account. Access is by normal login session — **there are no special tokenized links**; every reviewer page requires your own login. If a colleague forwards you a link, it will still demand *your* login.
2. **/reviewer/beast** — the home page, headed **"My Reviews"**: it lists the evaluations where you hold assignments and that are open for scoring. An evaluation appears **only while it is in progress or in moderation** — before the start and after completion or lock, the list is empty for it.
3. **Open** (link) → the evaluation's scoring page — your slots for that evaluation: assigned criteria × bidders, bidder identity shown, scope documents listed by title for context (not downloadable here), no commercial data anywhere.
4. Enter a score and a reason per slot → **Submit Scores** (page heading **"Score — Tender"**). Saving is all-or-nothing.
5. **Notifications:** expect logistics communication from the Committee Secretary through the agreed engagement channel. Whether the system itself sends notifications to external reviewers depends on the site's settings.

Note: internal evaluators with assignments can use the same portal — it is not externals-only. For you, though, it is the only door.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Tendering / Bidding | Watching only — engagement + conflict declaration happen here | Sign engagement terms (outside the system — we could not confirm an in-system step); declare your conflict of interest on your member entry before access | The declaration is personal and required before any bid content access | Conflict declaration on record | Committee Chair / Secretary | Conflicted → replaced by an alternate | — |
| Evaluation (in progress / moderation) | My assignments are open for scoring | Score each assigned criterion × bidder with a reason via /reviewer/beast; provide evidence for extreme scores | Score 0–100; reason required; own assignments only; no commercial data sought or used | Score entries + audit entries in my name | Committee Chair (technical lock) | Moderation: the chair may question one of my scores — **I** resolve it by adding a revision (my original is never edited) | The committee timetable, communicated by the Secretary (we could not confirm a system-enforced deadline) |
| Evaluation (completed / locked) and beyond | Nothing — my portal list empties | None | — | — | Chair → Buyer → Award Approver | — | — |

**Not applicable to this role:** every other stage — Draft through Sourcing, and Award through Closed. You also never appear on non-competitive routes (direct purchases, framework call-offs) because no evaluation exists there. Commercial evaluation is structurally closed to you.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Committee structure: conflict-cleared, quorum of at least 3, one chair, a non-voting secretary](published/assets/figures/fig_committee.svg)

*Figure — Committee structure: conflict-cleared, at least 3 voting members, one chair, a non-voting secretary.*


### F1. Onboarding and conflict declaration

1. **Trigger:** MDLBEAST engages you for a specific tender's technical review.
2. **Provisioning:** a named login carrying the External Reviewer role is created for you, and you are seated on the technical committee as an external member. This appears to be a manual administrator step — we could not confirm an automatic one; check timing with your MDLBEAST contact.
3. **Control checks:** you can only be seated on a **technical** committee — a commercial seat is blocked when the committee is constituted.
4. **Declare your conflict of interest:** before the committee is constituted, and before you can access any bid content, declare your status on your own member entry — the declaration is personal (only you, on your own entry). If you have a conflict with any bidder, say so now; you will be replaced by an alternate, cleanly and without blame.
5. **Done when:** your declaration is on record and the committee constitutes.

### F2. Score your assignments

1. **Trigger:** the evaluation starts (an internal step) and assignments generate; your portal home now lists the review.
2. **Where:** log in → **/reviewer/beast** → **"My Reviews"** → **Open** the evaluation.
3. **What to review:** the technical material the portal presents per bidder. Scope documents are listed **by title** for orientation — if you need a document's content, request it through the Committee Secretary or Chair on the agreed channel; the portal deliberately does not hand out files.
4. **Control checks before you type:**
   - You are scoring **only** slots assigned to you — others are not shown, and the system refuses scores outside your assignment anyway.
   - No price or commercial information is in front of you. If any reaches you by accident (a vendor e-mails you, say), stop and report to the Chair — do not use it.
5. **Action:** enter a score (0–100) **and a reason** for each slot; attach or state evidence where the score is very low or very high (the usual bounds are 20 and 95 — the site can change them). Click **Submit Scores**.
6. **System result:** an all-or-nothing save. Each score is permanent and writes an audit entry under your name. You will see your own scores; other evaluators' scores stay hidden from you until the evaluation completes or locks.
7. **Correction/refusal:** made a mistake? You cannot edit a submitted score. Tell the Committee Chair — the lawful path is a **moderation request** (raised by the chair), which **you** resolve by adding a revision. Refusing to score an assignment is a committee-composition problem — raise it with the chair early.
8. **Escalation:** anything that smells of interference — a vendor contacting you, price data offered — goes to the Chair immediately; such events are exactly what the oversight team exists for.
9. **Done when:** every slot assigned to you has a score with a reason, and no moderation is pending on your entries.

### F3. Moderation (if requested)

1. **Trigger:** the Committee Chair questions one of your scores (a big gap against other evaluators, or thin reasoning). The chair can never change your score — only ask you to reconsider.
2. **Where:** the evaluation stays open to you while in moderation (the portal serves reviews in progress and in moderation). The screen where the revision is formally recorded is an internal one; we could not confirm how an external reviewer records it in practice — through the portal or in an assisted session — so coordinate with the Secretary.
3. **Action:** reconsider on the merits and resolve by adding a revision (your original score is preserved forever). You may also confirm your original score with strengthened reasoning — moderation is a challenge, not an instruction.
4. **Done when:** the moderation is resolved and the evaluation returns from moderation to in progress.

### F4. Disengage

1. When the technical phase locks, your portal list empties for that evaluation — that is normal completion, not an error.
2. Return or destroy any material as your engagement terms require; your confidentiality obligations outlive the engagement.
3. **Done when:** the review no longer appears and no open questions remain from the committee.

## G. Decision guide

Your decisions are scoring judgements. The system frames them like this:

| Situation | Do | Why |
|---|---|---|
| Strong submission on an assigned criterion | Score high, with the concrete reason | The reason is required and becomes evidence |
| Weak but not disqualifying | Score mid-range, state the specific gap | Committee moderation only works on reasoned scores |
| Disqualifying weakness (very low score) | Score below the low bound **with evidence** | The system demands evidence for extreme scores; the site sets the bounds |
| Perfect-score temptation | Only above the high bound with evidence | Same rule, top end |
| You need a document's full content | Ask via the Secretary or Chair | The portal lists titles only; it never hands out files |
| You realise mid-review that you know a bidder | Stop; report to the Chair; expect replacement | Conflict integrity beats completion |
| Anyone offers you price or commercial information | Refuse and report | The technical/commercial boundary — the wall you exist behind |
| Asked to "just e-mail your scores" | Refuse; portal only | A score outside the system carries no audit attribution and is not a score |

The **technical vs commercial boundary** in one line: your world is *what* is offered and *how well*; the *price* is a different envelope, a different committee, and a later phase — never yours.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the corporate AV business unit runs an RFQ (request for quotation) for studio acoustic treatment. The playbook configured for the band includes a committee — whether an RFQ carries one depends on the site's settings — and the chair wants one external acoustics specialist: you.
**Starting state:** tender submissions closed; committee in Draft; you have a fresh login with the External Reviewer role; assignments not yet generated.

**Your actions:**
1. Declare your conflict-of-interest status on your member entry (no relationships with the three bidders).
2. After constitution and evaluation start, log in to /reviewer/beast — one review listed under **"My Reviews"**.
3. **Open** it: 2 assigned criteria × 3 bidders = 6 slots; bidder identity visible, no prices anywhere.
4. Score all 6 with reasons. One bidder's method statement is inadequate → 18/100, with the specific evidence noted. **Submit Scores** — the all-or-nothing save succeeds.

**BU/event context:** corporate; no event material involved.
**Route + why:** the value band pointed to RFQ; on the RFQ route the evaluation strength is pass/fail, and your template presents the criteria accordingly — the site's settings decide this.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Admin | Login + role + committee seat (a manual step, as far as we could confirm) | Reviewer | account live |
| Reviewer | Conflict declared | Chair | committee constitutes |
| Chair/Bid Opener | Evaluation started; assignments generated | Reviewer | slots visible in portal |
| Reviewer | 6 scores + reasons + evidence, each logged in my name | Chair | scoring complete |
| Chair | Lock Technical | Tender Admin / Bid Opener | reviewer's list empties |

**Exception loop:** your first submission failed because one slot's reason was blank — nothing saved (all-or-nothing); you completed the reason and resubmitted.
**Confidentiality & independence:** you never saw the commercial envelope; your 18/100 needed evidence and had it.
**Final result:** the technical result locked on the strength of attributed, reasoned scores.
**Common mistake + recovery:** e-mailing scores to the secretary "to save time" — not a score; entered properly through the portal before the lock.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm rigging is mostly bought under a framework agreement (MSA) call-off — **no evaluation exists for the call-off, so no reviewer is engaged**. One out-of-coverage requirement (a bespoke suspended stage element) becomes an RFQ package whose committee wants an external structural engineer: you.
**Starting state:** the RFQ package's tender closed; you are seated as an external member on its technical committee.

**Your actions:**
1. Declare your conflict status. You note you once subcontracted for one bidder, four years ago — the chair rules it declarable but not disqualifying and records it. Had it been current, an alternate would replace you.
2. Score your assigned structural criteria per bidder through the portal. The event's operational facts (load-in windows, ground conditions from the Operational Addendum) appear as technical context; MDLBEAST's internal event rate card does **not** — internal price lists are hidden from technical reviewers.
3. Submit; done.

**BU/event context:** event context shapes the technical material you see (Operational Addendum facts); it never adds commercial visibility.
**Route + why:** framework coverage sent covered lines to call-off (no committee); the uncovered line took its value-band route with a committee.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off executed — no evaluation | PO Issuer | covered lines done |
| Reviewer | Conflict declared (historic link recorded) | Chair | seat confirmed |
| Reviewer | Structural criteria scored + reasons | Chair | technical complete |
| Chair | Lock; ceremony (internal); award chain | Award Approver | request → Award |

**Exception loop:** the conflict judgement call — declared, ruled on, recorded — instead of silence.
**Confidentiality & independence:** internal rates invisible; your access confined to the one assigned package.
**Final result:** one request, two packages; your name appears only where your judgement was used.
**Common mistake + recovery:** assuming you would review the call-off too — nothing to review; call-offs skip competition by design.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging services escalated from RFQ to a formal RFP (request for proposal), with the route change documented. Multi-package, sealed envelopes, nine technical criteria; three committees — Technical (approving), Safety (approving), Commercial (score-only). You are the external staging expert.
**Starting state:** the chair proposes you for both the Technical and the Commercial committee "for continuity".

**Your actions:**
1. The Commercial seat is **blocked at constitution** — externals never sit on commercial committees. You are seated on Technical only.
2. Conflict declared; the evaluation starts; the portal lists the review; your assignments cover Methodology and Personnel across four bidders.
3. Score 8 slots with reasons. Your Methodology score of 30 for one bidder diverges sharply from an internal evaluator's 85 → the chair opens **moderation**; the evaluation flips to moderation and stays open to you. You re-examine, hold your position, and resolve by adding a revision restating your original score with strengthened evidence — the chair cannot overwrite you; the no-conflict rules forbid it.
4. The technical phase locks at 27 score entries. One bidder falls below the technical pass mark of 70 — eliminated, their commercial envelope sealed forever. You learn this only as an outcome; you never see any price.
5. Your portal list empties; the engagement ends.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Chair | Proposes reviewer for 2 committees | System | Commercial seat blocked; Technical seated |
| Reviewer | Conflict declared + 8 scores with reasons | Chair | scoring complete |
| Chair | Moderation request on the outlier | Reviewer | evaluation: moderation |
| Reviewer | Revision added — original stands | Chair | back in progress, then lock |
| Tender Admin / Bid Openers | Confirm Qualified + two-person opening | Chair | commercial phase (no reviewer access) |
| Chair / Buyer | Rank, endorse, submit | Award Approver | request → Award |

**Exception loop:** the moderation round — challenged, reconsidered, resolved by you alone, permanently on record.
**Confidentiality & independence:** the commercial wall held at constitution, in the system's access rules, and in what the portal shows; your dissent survived because scores cannot be overwritten.
**Final result:** a defensible technical result carrying a documented expert dissent.
**Common mistake + recovery:** treating moderation as an order to raise the score — it is not; the correct act is a reasoned resolution, either way.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Login works but /reviewer/beast shows nothing | The evaluation has not started, is already locked, or you have no assignments yet | Ask the Committee Secretary for the timetable; the list only shows reviews in progress or moderation where you hold assignments | Secretary / Chair | Don't request broader access "to check" |
| Access refused on a review link a colleague sent | The system only shows you your own assignments — it isn't your review | Only your own assignments are reachable; ignore the link | — | Never borrow someone's session |
| **Submit Scores** saves nothing | All-or-nothing save: one slot missing a score or reason failed the whole batch | Complete every slot's score and reason; resubmit | Reviewer | — |
| Score refused: evidence required | The score is beyond the extreme bounds (usually 20 and 95) | Provide the evidence the form asks for | Reviewer | Don't soften a justified score to dodge the rule |
| Can't edit a submitted score | Scores are permanent by design | Tell the Chair; moderation → you add a revision | Chair → Reviewer | Never ask an admin to edit it |
| Asked to score a criterion not shown to you | It isn't assigned to you (or it belongs to a commercial committee) | Decline; assignment changes are a chair or tender-admin act, frozen after the technical lock | Chair | — |
| A vendor contacts you directly | Interference with your independence | Report to the Chair immediately; do not respond on substance | Chair / Guardian | Silence |
| You see (or are offered) price data | A boundary breach — technical reviewers never see prices | Stop, report; attempts to reach commercial envelopes are logged and flagged to oversight | Chair / Guardian | Using it in your score |
| An internal system page refuses access | Your role carries no internal access — by design | Use the portal | — | — |
| Account or access questions (new engagement) | Set-up appears to be manual — we could not confirm any self-service | System Administrator / your MDLBEAST contact | Admin | Shared accounts |

## J. Checklists and quick reference

**Before I start:**
- [ ] Named login received; it is mine alone (never shared)
- [ ] Seated on a **technical** committee as an external member
- [ ] Conflict of interest declared on my own member entry — before any content access
- [ ] I know my committee contact (the Secretary) and the timetable

**Before Submit Scores:**
- [ ] Every assigned slot has a score 0–100 **and a reason**
- [ ] Evidence attached or stated for any score beyond the extreme bounds
- [ ] I used only material presented in the portal or formally provided — no side-channel information, no price data
- [ ] Nothing copied, photographed or forwarded

**Handoff (end of scoring):**
- [ ] All slots submitted (the all-or-nothing save succeeded)
- [ ] Any open moderation on my entries resolved by my added revision
- [ ] Outstanding document requests closed through the Secretary
- [ ] Next owner: Committee Chair (technical lock)

**Confidentiality / independence:**
- [ ] No commercial or price data sought, received or used
- [ ] No contact with bidders about the tender
- [ ] Any conflict declared the moment it surfaced
- [ ] All scoring done as me, in the portal — attribution intact

**Status glossary (role-relevant):** evaluation: Not started / In progress / Moderation / Completed / Locked (the portal shows you In progress and Moderation only) · committee: Draft / Constituted / Closed · tender: Released / Submissions closed / Evaluation / Awarded · scores: permanent once created; changes only as added revisions.

**Escalation (by role):** scoring or process questions → Committee Secretary, then Committee Chair; interference, price exposure, integrity concerns → Committee Chair (the system alerts the Guardian oversight team on flagged events); account or access → System Administrator.

**Links:** [Technical Evaluator](10_technical_evaluator.md) · [Committee Chair](13_committee_chair.md) · [Committee Secretary](14_committee_secretary.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [Vendor / Supplier Portal User](21_vendor_portal_user.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
