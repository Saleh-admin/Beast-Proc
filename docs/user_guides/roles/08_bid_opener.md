# BEAST PROC Role Guide — Bid Opener

## A. Guide identity

- **Role:** Bid Opener — the ceremony officer. You receive the closed tender, start the evaluation, and — in a two-person ceremony — open the sealed commercial envelopes of qualified bidders.
- **System group:** your access role in the system is called **Bid Opener**. An administrator assigns it. It includes the standard staff access everyone gets.
- **Audience:** staff appointed as Bid Openers, their backups, and auditors reviewing an opening.
- **Purpose:** exactly what a Bid Opener may do, in what order, with whom, and what the system records — including why at least two Bid Openers are always needed.
- **Current-state as of 2026-08-02.** This guide describes the system as it works today.
- **Related roles:** [Tender Administrator](07_tender_administrator.md) (prepares and releases — and is therefore barred from opening by a no-conflict rule), [Committee Chair](13_committee_chair.md) (locks the technical phase), [Technical Evaluator](10_technical_evaluator.md) / [Commercial Evaluator](11_commercial_evaluator.md) (score), [Head of Procurement](06_head_of_procurement.md) (cancel or retender). Policy documents may say "opening officer" — same role.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. One controlled Purchase Request (PR) record carries a business need from intake to closure. Every approval, route decision, sealed bid, award and payment-side document hangs off it, with a full audit trail. Who approves, which stages run and which sourcing route applies are settings your administrators configure — never personal preference.

The spine: a Requester raises a request (one business justification, one or more requirement lines). Business and budget approvals run as configured stages; approval authority is worked out at approval time, not as a separate stage. The Buyer's sourcing case gives each execution package a route — framework call-off, direct low-value, direct urgent, RFQ, RFP or tender. Competitive routes produce a tender: the Tender Administrator releases frozen content, vendors submit **sealed multi-envelope bids** (technical, commercial, administrative — each given a digital fingerprint at submission and sealed at close), committees evaluate, an award is recommended and approved, contracts are required where policy says so, the purchase order is issued, goods are received and the file closes.

The full journey of a corporate request:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Bid Opener acts across the BEAST PROC journey](published/assets/figures/lifecycle_08.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the loop and exit states. Non-competitive packages skip the competition stages, and event requests can run a different configured workflow — your site's settings decide.

Your slice of that journey is short and heavily controlled. Between "submissions closed" and "prices on the table" sits the most sensitive moment in any tender: the point where a bidder's commercial envelope becomes readable. BEAST PROC splits that moment into safeguards no site setting can remove. The technical phase must be fully scored and **locked** first. Procurement must have **recorded** the qualified bidders. One Bid Opener must **authorize** the opening and a **different** Bid Opener must perform it. The person who released the tender can do neither — a built-in no-conflict rule (the system never lets one person hold both sides of a sensitive step). Each envelope's seal is re-checked against its submission fingerprint before anything is shown. Every opening is written to an audit trail that cannot be edited. Eliminated bidders' commercial envelopes are never opened — not later, not by anyone. Working in-system is the whole point of the role: the audit chain IS the opening record.

## C. Role definition

- **Mission:** guarantee that sealed bids are opened only in the mandated order, only for qualified bidders, only under two-person control — and that the record proves it.
- **Authority / decision rights (enforced by the system):**
  - **Start Evaluation** on a closed tender — the hand-off from bidding into evaluation is your act, not the Tender Administrator's.
  - **Authorize Opening** (two-person step 1) and **Open Commercial Envelopes** (step 2) — always two different Bid Openers.
  - You can edit tender, bid and evaluation records only as far as the ceremony needs; everywhere else the role is read-only.
- **Required inputs:** a tender with submissions closed; the technical phase locked; **Confirm Qualified** recorded by the Tender Administrator; and a second Bid Opener available.
- **Outputs / evidence:** the authorization stamp; an unchangeable audit record for each opened bid, carrying its sealed-content fingerprint; a ceremony summary; opening stamps on the cost sheets; and "opened / opened at / opened by" markers on each submission.
- **Visibility:** you can see all envelopes of every bid — the rule that blinds technical evaluators to commercial content does not apply to you. You can also reach the **Evaluation Center** and read moderation records.
- **Restricted info:** everything you see in a commercial envelope is confidential to the evaluation. Eliminated bidders' commercial content stays sealed and unseen forever.
- **Never do:**
  - Never open (or authorize opening of) a tender you released. The system blocks the recorded releaser from every opening act, and also checks that you are a different person from the releaser.
  - Never both authorize AND perform the same ceremony — the performer must be a different person from the authorizer.
  - Never touch a sealed submission outside the ceremony. Sealed records refuse changes, and any attempt to reach envelope content is flagged to the compliance Guardian.
  - Never open before the technical lock and the recorded qualification confirmation, and never open a non-qualified bidder's commercial envelope. The system refuses both.
  - Never relay commercial content to technical evaluators or anyone outside the evaluation.
- **SoD boundaries:** the guides call these **no-conflict rules** — the system never lets one person hold both sides of a sensitive step. Here: preparer cannot be opener (blocking), and the ceremony's authorizer cannot be its performer. The checks run against the audit trail and the recorded users, not job titles. Administrators can technically bypass role checks, but the opening controls and the audit remain — never ask an admin to stand in.
- **Handoffs:** upstream from the Tender Administrator (closed tender, confirmed qualified set); downstream to the Committee Chair and Commercial Evaluators (ranking and completion) and the Buyer (award proposal).
- **Delegation/backup:** appoint at least TWO Bid Openers through role assignments. One person can never complete a ceremony alone.

## D. My work and navigation

1. **Menus you see** (menus only control what you see — the real permissions sit behind them):
   - **Tendering** ▸ **Tender Monitor**, **Bid Management** — find the closed tender.
   - **Evaluation** ▸ **Evaluation Center** — the evaluation record where the ceremony buttons live. (**Committee Reviews** is not in your menu set.)
   - **My Role Workspace**, **My Notifications**, **My Launchpad** — tasks and alerts.
2. **How work arrives:** the tender closes (automatically at the deadline, or by the Tender Administrator's early close) and the evaluation team expects the hand-off. Coordinate with the Tender Administrator and the Chair — there is no dedicated Bid Opener queue beyond tasks and notifications.
3. **Where the buttons are:**
   - Tender form (**Tender Monitor**): **Start Evaluation** (visible for your role), **Open Evaluation Workspace**.
   - Evaluation form (**Evaluation Center**): **Start Evaluation**, **Authorize Opening**, **Open Commercial Envelopes**.
   - Bid submission form: **Open Envelope Content** (to view the envelope content of an opened, permitted submission).
4. **Finding a record:** filter Tender Monitor by the Submissions Closed status; reach the evaluation record from the tender via **Open Evaluation Workspace**.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Bidding (watch) | The bid window is running on a tender I will open | None — do not interact with submissions | — | — | Tender Administrator | — | — |
| Bidding → Evaluation hand-off (act) | The tender reached Submissions Closed | **Start Evaluation** (tender or evaluation form) | Committee constituted; I am not the releaser | Tender in Evaluation; evaluation in progress; scoring assignments generated | Evaluators / Chair | Head of Procurement can **Cancel** / **Retender** if the file is unsound | — |
| Evaluation — technical phase (watch) | Scoring in progress | None (read-only; moderation records readable) | — | — | Chair (**Lock Technical**) | The Chair may reopen the technical phase as an approved correction — impossible once opening is authorized | — |
| Evaluation — ceremony (act) | Technical locked and qualified set confirmed | **Authorize Opening** (Opener A), then **Open Commercial Envelopes** (Opener B, a different person) | Not the releaser; prior authorization; confirmed set unchanged; every seal re-checked | Authorization stamp, per-bid opening records with fingerprints, ceremony summary | Chair / Commercial Evaluators (ranking) | A seal mismatch aborts the ceremony; a changed qualified set blocks it — both alert the Guardian | Escalate blocks to the Guardian / Head of Procurement |
| Award → Closed (watch) | The outcome of the opened tender | None | — | — | Buyer / Award Approver | — | — |

Not applicable to this role: Draft through Sourcing and Tendering (nothing exists for you before a released tender), and everything after Evaluation except watching.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control](published/assets/figures/fig_envelopes.svg)

*Figure — Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control.*


### F1. Start the evaluation (tender: Submissions Closed → Evaluation)

1. **Trigger:** the tender closed (deadline or early close); the Tender Administrator confirms the file is complete.
2. **Open:** **Tendering ▸ Tender Monitor** → the tender, or the evaluation record via **Open Evaluation Workspace**.
3. **Review:** all on-time bids sealed; late bids flagged (never sealed); withdrawals recorded; the committee constituted — at least 3 voting members, all conflict-of-interest declarations in. Evaluation cannot start without that.
4. **Control check:** you must hold the Bid Opener role. If you released this tender, hand this to another Bid Opener now.
5. **Action:** press **Start Evaluation** — on the evaluation form or the tender form; either accepts the hand-off and moves the tender into Evaluation.
6. **What the system does:** the evaluation moves to in progress; scoring assignments are generated automatically (every voting member × each criterion of their committee's kind × each bidder); the tender shows Evaluation; everything is audited. From this moment, assigned evaluators can work the technical envelopes — commercial envelopes stay sealed.
7. **Next owner:** the evaluators score; the Chair locks the technical phase.
8. **Done when:** the evaluation shows in progress and the assignments exist.

### F2. Authorize the opening (two-person step 1)

1. **Trigger:** the Chair has pressed **Lock Technical** (all technical scores in, score-variance moderation clean) and the Tender Administrator has pressed **Confirm Qualified** (recording the qualified bidders). Both are hard preconditions of the ceremony.
2. **Open:** the evaluation form (**Evaluation Center**).
3. **Control checks (the system enforces them — know them anyway):**
   - You hold the Bid Opener role. If not, the system shows a message (it mentions APR-001) refusing you.
   - You are not this tender's recorded releaser — the no-conflict rule.
   - The ceremony is not already authorized — a second authorization is refused.
4. **Action:** press **Authorize Opening**.
5. **What the system does:** stamps who authorized and when, and writes the audit record. From this point the technical phase can no longer be reopened.
6. **Next owner:** a DIFFERENT Bid Opener performs the opening.
7. **Done when:** the authorization stamp shows your name and time.

### F3. Open the commercial envelopes (two-person step 2)

1. **Trigger:** a colleague Bid Opener authorized the ceremony (F2). You are the performer.
2. **Open:** the same evaluation form.
3. **Control checks (all enforced by the system, in order):**
   - The technical phase is locked, and you hold the Bid Opener role.
   - You are not the person who released this tender — the no-conflict rule, checked against the audit trail.
   - **Prior authorization is required** — no authorization on record, no opening. And the **authorizer cannot perform**: if you authorized, the system refuses you here.
   - **Confirmed-set check:** the qualified bidders right now must match the set recorded at **Confirm Qualified**. Any difference blocks the ceremony and alerts the Guardian.
   - **Seal check:** the system recomputes each qualified bid's fingerprint and compares it to the one taken at submission. A mismatch aborts the whole ceremony and alerts the Guardian.
4. **Action:** press **Open Commercial Envelopes**.
5. **What the system does:** each qualified submission is marked "opened / opened at / opened by" under the controlled opening — **the submission itself stays sealed**; "opened" is a marker, and the evaluation carries the ceremony record. Each opening writes an unchangeable audit record carrying the sealed-content fingerprint; a ceremony summary is written; the commercial cost sheets are stamped as opened. Non-qualified bidders' commercial envelopes stay sealed forever.
6. **Required evidence:** nothing manual — the audit chain is the opening record; there is no separate opening-minutes document. (The committee's closure pack comes later, from the Secretary or Chair; it summarizes committee activity.)
7. **Next owner:** the Chair and Commercial Evaluators — **Compute Ranking** (not your button), commercial scoring, completion and lock.
8. **Correction / refusal path:** any blocked check ends the ceremony. Do not retry with different people to get around a block; report it to the Guardian and the Head of Procurement.
9. **Done when:** every qualified submission shows opened markers and the ceremony summary exists.

> **Control note:** the ceremony deliberately needs at least three people across the file: the preparer (Tender Administrator), the authorizer (Bid Opener A) and the performer (Bid Opener B) must all be different. Policy states it as: two-person control on opening — authorizer, performer and preparer are three different people.

## G. Decision guide

**Proceed vs refuse to start evaluation**

| Situation | Decision |
|---|---|
| Tender Submissions Closed, committee constituted | **Start Evaluation** |
| Committee not constituted / conflict-of-interest declarations incomplete | Refuse; return to the Chair / Tender Administrator |
| You released this tender | Hand to another Bid Opener — the system will block you anyway |
| The file looks unsound (e.g., all bids late) | Do not start; escalate to the Head of Procurement (cancel/retender authority) |

**Authorize vs perform**

| Situation | Decision |
|---|---|
| Ceremony not yet authorized, and you did not release the tender | You may **Authorize Opening** |
| Ceremony authorized by you | You must NOT perform it — a different Bid Opener presses **Open Commercial Envelopes** |
| Ceremony authorized by a colleague | You may perform it (if you are not the releaser) |
| Only one Bid Opener available | Stop; ask for a second Bid Opener to be appointed — never an admin stand-in |

**Blocked ceremony — what the block means**

| Block | Meaning | Action |
|---|---|---|
| Role or no-conflict refusal (the message may mention APR-001) | Wrong person for this act | The correct person acts; report it if it was attempted knowingly |
| Qualified set changed since confirmation | Someone adjusted qualification after it was recorded | The Tender Administrator deliberately re-confirms the set; the Guardian is already alerted |
| Seal mismatch | An envelope's content no longer matches its submission fingerprint | The abort stands; treat it as possible tampering — Guardian and Head of Procurement investigate; never open the remaining set casually |
| "Prior authorization" missing | Step 1 was skipped | Another Bid Opener authorizes first |

**Technical vs commercial boundary:** the technical phase (start evaluation → lock) never exposes prices. The system hides commercial content from technical evaluators, and ranking stays hidden until the technical lock. Your commercial opening is the single sanctioned crossing of that boundary.

## H. Worked examples

*All names, values and records below are fictional examples.*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a corporate RFQ for 40 office chairs (about SAR 180k), tender TND/2026/00101 released by Tender Administrator T. Three sealed bids at close. Two Bid Openers on site: you (Opener A) and a colleague (Opener B).

**Starting state:** tender Submissions Closed; the request heading into Evaluation; committee constituted.

**Actions (Bid Opener):**
1. Open TND/2026/00101 from **Tender Monitor**; check 3 sealed bids, none late.
2. Press **Start Evaluation** — the tender moves to Evaluation, assignments generate, evaluators score the technical / pass-fail phase.
3. After the Chair's **Lock Technical** and T's **Confirm Qualified** (all 3 pass), you press **Authorize Opening**.
4. Opener B presses **Open Commercial Envelopes**: seals re-checked, three opening records written with fingerprints, ceremony summary written. The submissions show opened markers while staying sealed as records.
5. Hand off to the Chair for **Compute Ranking**.

**Context & route:** corporate BU purchase, RFQ route — pass/fail technical strength, but the ceremony discipline is identical.

**Artifacts:** the authorization stamp, three opening records, the ceremony summary.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Close submissions (bids sealed) | Bid Opener A | Tender Submissions Closed |
| Bid Opener A | **Start Evaluation** | Evaluators | Tender in Evaluation; evaluation in progress |
| Chair + Tender Admin | Lock Technical + Confirm Qualified | Bid Opener A | Ceremony preconditions met |
| Bid Opener A | **Authorize Opening** | Bid Opener B | Authorized |
| Bid Opener B | **Open Commercial Envelopes** (3 opening records) | Chair | Commercial opened; records stay sealed |

**Exception loop:** you accidentally try to perform the opening yourself after authorizing — the system refuses ("dual control: you authorized the ceremony and cannot execute"). Opener B performs it.

> **Confidentiality & no-conflict:** T (the releaser) touched nothing in the ceremony; you and Opener B were different people; prices reached only the commercial evaluation.

**Final result:** a ranked RFQ feeding a lowest-compliant award proposal.

**Common mistake + recovery:** treating **Start Evaluation** as the Tender Administrator's job. It is yours; if T attempts it, the system blocks the role. Recovery: you press it.

### Example 2 — Event framework call-off

**Scenario facts:** an event request split into package 1 (framework call-off — cleaning under an active framework agreement) and package 2 (RFQ for uncovered VIP scope, tender TND/2026/00102 with an event Operational Addendum). Fictional event "Desert Lights 2026".

**Starting state:** package 1 completes with **no tender, no sealed bids, and no Bid Opener involvement** — call-offs skip competition only. Package 2 closed with 3 sealed bids.

**Actions (Bid Opener):**
1. Recognize your scope: only TND/2026/00102 concerns you. The call-off's controls (budget, approval authority, purchase-order authority) run without a ceremony because nothing was sealed.
2. **Start Evaluation** on TND/2026/00102.
3. The technical phase scores the typed Operational Addendum facts and the technical envelope. Internal event rates stay confidential — they feed the internal estimate, and neither vendors nor technical evaluators can read them.
4. After the lock and Confirm Qualified (2 of 3 qualify), Opener B authorizes; you perform **Open Commercial Envelopes**: 2 envelopes opened; the eliminated bidder's commercial envelope stays sealed forever.

**Context & route:** event context; the ceremony behaves identically — context changes the content (addendum, event codes), never the opening discipline.

**Artifacts:** the authorization stamp, two opening records, one permanently sealed envelope.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Confirm Qualified (2 of 3) | Bid Opener B | Qualified set recorded |
| Bid Opener B | Authorize Opening | Bid Opener (you) | Authorized |
| Bid Opener (you) | Open Commercial Envelopes | Chair / Commercial Evaluators | 2 opened, 1 sealed forever |
| Chair | Compute Ranking → Complete → Lock | Buyer | Award chain starts |

**Exception loop:** between the confirmation and the opening, the Tender Administrator adjusts the qualified set after a moderation outcome. Your opening attempt blocks, and the Guardian is alerted. Recovery: the Tender Administrator deliberately re-confirms the corrected set; you re-run the ceremony.

> **Confidentiality & no-conflict:** the eliminated vendor's price is unknown and must stay unknown — never speculate about it in committee discussions. The rule held: authorizer, performer and releaser were three different people.

**Final result:** the event package awarded on opened, verified prices; the call-off package needed no ceremony.

**Common mistake + recovery:** assuming an event tender needs a different opening procedure. It does not — if you find yourself improvising steps, stop and follow F2–F3 exactly.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a SAR 3.4M stage production RFP, TND/2026/00103, 4 sealed bids, technical and commercial committees, high scrutiny. You are Opener B (the performer); Opener A authorizes. Tender Administrator R released the tender.

**Starting state:** tender Submissions Closed; 27 technical scores expected across the committee.

**Actions (Bid Opener):**
1. **Start Evaluation** (Opener A does it, having verified the committee is constituted). Assignments generate for every voting member × technical criterion × bidder.
2. During scoring, you can read the moderation records but take no part in the scores.
3. The Chair presses **Lock Technical**: 3 of 4 bidders reach the frozen technical pass mark (70). Tender Administrator R presses **Confirm Qualified** for those 3.
4. Opener A presses **Authorize Opening**. The no-conflict check passes: A is not R.
5. You press **Open Commercial Envelopes**. The system re-checks every seal against its submission fingerprint. One envelope FAILS — the ceremony aborts before anything is shown, and the Guardian is alerted.
6. The investigation (Guardian and Head of Procurement) finds a storage fault, restores the verified document, and the re-check passes. The ceremony re-runs cleanly: three opening records with fingerprints, the ceremony summary, and opening stamps on the cost sheets.
7. Hand off: the Chair computes the ranking (the 60/40 combined weighting frozen at release). The 4th bidder's commercial envelope remains sealed forever.

**Context & route:** corporate, high value, RFP — full evaluation is the route's policy floor.

**Artifacts:** two ceremony attempts fully audited (including the abort), authorization stamps, fingerprints, seals.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Bid Opener A | Start Evaluation | Committee | Evaluation in progress |
| Chair | Lock Technical (variance moderation clean) | Tender Administrator R | Technical locked |
| Tender Administrator R | Confirm Qualified (3 of 4) | Bid Opener A | Set recorded |
| Bid Opener A | Authorize Opening | Bid Opener B (you) | Authorized |
| Bid Opener B | Open attempt → seal mismatch abort | Guardian / Head of Procurement | Ceremony aborted, all sealed |
| Bid Opener B | Re-run after resolution → 3 opening records | Chair | Opened; ranking next |

**Exception loop:** the seal-mismatch abort above — one bad envelope aborts the WHOLE ceremony; you never "open the good ones first".

> **Confidentiality & no-conflict:** three distinct people (R, A, you) kept preparer, authorizer and performer separate. The abort proved the seals are checked, not assumed. Nothing commercial was visible until the check passed.

**Final result:** a defensible high-value opening with a documented integrity incident and a clean recovery.

**Common mistake + recovery:** on an abort, retrying immediately "to see if it clears". Never — a mismatch means possible tampering. Recovery goes through the Guardian and Head of Procurement investigation first, then a fresh, fully-checked ceremony.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Start Evaluation** refused | Committee not constituted / conflict-of-interest declarations incomplete, or the tender is not closed | The Chair constitutes the committee (at least 3 voting members, all declarations in); wait for close | Chair / Tender Administrator | The constitution and conflict-of-interest checks |
| Role refusal on a ceremony button (the message mentions APR-001) | You do not hold the Bid Opener role, or your assignment lapsed | Role assignment through governance (dated); retry | Head of Procurement / Admin (governance) | Never borrow another user's session |
| No-conflict block on authorize or perform | You released this tender | A different Bid Opener acts | Another Bid Opener | The no-conflict rule |
| "Prior authorization" error | Performing without step 1 | Another Bid Opener presses **Authorize Opening** first | Bid Opener A | Two-person control |
| "Authorizer cannot execute" | The same person tried both steps | A second Bid Opener performs the opening | Bid Opener B | Two-person control |
| Opening blocked — qualified set changed | Qualification changed after the confirmation was recorded | The Tender Administrator deliberately re-confirms; the Guardian is already alerted | Tender Administrator | Confirmed-set integrity |
| Seal-mismatch abort | An envelope's content differs from its submission fingerprint | Stop; Guardian and Head of Procurement investigate; re-run only after resolution | Guardian / Head of Procurement | The seal check |
| The Chair asks to reopen the technical phase after authorization | Reopening is impossible once opening is authorized or done | If truly required, the governance path is the Head of Procurement's cancel or retender — not a reopen | Head of Procurement | Authorization is irreversible |
| A late bid "should be included" | Late bids are never sealed and are excluded per policy | The vendor is notified automatically; do not open late content | — | Late-bid exclusion |
| Pressure to view a non-qualified bidder's price | Non-qualified commercial envelopes are sealed forever | Refuse; report the request to the Guardian | Guardian | The sealed-forever rule |

## J. Checklists and quick reference

**Before Start Evaluation**
- [ ] Tender shows Submissions Closed; on-time bids sealed; late and withdrawn bids flagged
- [ ] Committee constituted, conflict-of-interest declarations complete
- [ ] I am not this tender's releaser

**Before the ceremony**
- [ ] Technical locked (Chair) and **Confirm Qualified** recorded (Tender Administrator)
- [ ] Two different Bid Openers identified (neither is the releaser)
- [ ] No pending moderation or reopen discussion — authorization is irreversible

**During/after the ceremony**
- [ ] Authorization stamped by Opener A
- [ ] Opening performed by Opener B; per-bid opening records with fingerprints; ceremony summary written
- [ ] Any block treated as a stop, not an obstacle
- [ ] Hand-off to the Chair for ranking noted

**Confidentiality / no-conflict**
- [ ] Preparer, authorizer and performer are three different people
- [ ] No commercial content shared with technical evaluators
- [ ] Eliminated bidders' envelopes untouched, forever
- [ ] No admin stand-ins, ever

**Status glossary:** tender Submissions Closed → sealed, awaiting hand-off · Evaluation → with the committee · evaluation in progress → scoring · technical locked → prices may be authorized · submission Sealed → the permanent state; "opened" is a marker plus an audit record, not a state change · Late → stored, flagged, excluded · Withdrawn → never sealed or opened.

**Escalation (by role):** integrity incidents (seal mismatch, attempts to reach envelope content) → Guardian, then Head of Procurement · qualified-set questions → Tender Administrator · scoring and moderation → Committee Chair · missing second Bid Opener → Head of Procurement (role assignment) · structural tender failure → Head of Procurement (cancel/retender).

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
