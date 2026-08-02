# BEAST PROC Role Guide — Bid Opener

## A. Guide identity

- **Role:** Bid Opener — the ceremony officer who receives the closed tender, starts the evaluation, and (in a two-person dual-control ceremony) opens the sealed commercial envelopes of qualified bidders.
- **System group:** `beast_proc_core.group_role_bid_opener` (implies `beast_proc_core.group_beast_user`). **[Current]**
- **Audience:** staff appointed as Bid Openers, their backups, and auditors reviewing an opening.
- **Purpose:** exactly what a Bid Opener may do, in what order, with whom, and what the system records — including why at least two Bid Openers are always needed.
- **Current-state as-of 2026-08-02** (branch `additional-changes`).
- **Related roles:** [Tender Administrator](07_tender_administrator.md) (prepares and releases — and is therefore SoD-barred from opening), [Committee Chair](13_committee_chair.md) (locks the technical phase), [Technical Evaluator](10_technical_evaluator.md) / [Commercial Evaluator](11_commercial_evaluator.md) (score), [Head of Procurement](06_head_of_procurement.md) (cancel/retender). No aliases; policy documents may say "opening officer".

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform: one controlled Purchase Request (PR) record carries a business need from intake to closure, and every approval, route decision, sealed bid, award and payment-side document hangs off it with a full audit trail. Who approves, which stages run and which sourcing route applies are configuration — workflow definitions, the Approval Matrix, Delegation of Authority (DoA) resolution and route policy — never personal preference. **[Configuration-dependent]**

The spine: a Requester raises a PR (one business justification, one or more requirement lines); business and budget approvals run as configured stages (DoA resolves at approval time, not as a stage); the Buyer's sourcing case assigns each execution package a route — Framework Call-off, Direct Low-Value, Direct Urgent, RFQ, RFP or Tender. Competitive routes produce a tender: the Tender Administrator releases hash-frozen content, vendors submit **sealed multi-envelope bids** (technical, commercial, administrative — each hashed with SHA-256 at submission and sealed at close), committees evaluate, an award is recommended and approved, contracts are gated where required, the PO Issuer issues the purchase order, goods are received and the file closes.

The canonical corporate PR journey:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

plus `returned` / `rejected` / `cancelled` loops. Route-dependent stages are skipped for non-competitive packages, and event-context PRs can run a different configured workflow. **[Configuration-dependent]**

Your slice of that journey is short and heavily controlled. Between "submissions closed" and "prices on the table" sits the most sensitive moment in any tender: the point where a bidder's commercial envelope becomes readable. BEAST PROC splits that moment into structural safeguards no configuration can remove: the technical phase must be fully scored and **locked** first; Procurement must have **recorded** the qualified set; one Bid Opener must **authorize** the opening and a **different** Bid Opener must execute it; the person who released the tender can do neither (SoD rule SOD-02); each envelope's seal is re-verified against its submission hash before anything is shown; and every opening is written to an immutable audit trail. Eliminated bidders' commercial envelopes are never opened — not later, not by anyone. **[Current]** Acting in-system is the whole point of the role: the audit chain IS the opening record.

## C. Role definition

- **Mission:** guarantee that sealed bids are opened only in the mandated order, only for qualified bidders, only under dual control, and that the record proves it.
- **Authority / decision rights (server-side):**
  - **Start Evaluation** on a closed tender (`submission_closed → evaluation`) — the tender-side hand-off from bidding into evaluation is a Bid Opener act, not the Tender Administrator's. **[Current]**
  - **Authorize Opening** (dual-control step 1) and **Open Commercial Envelopes** (step 2) — always two different Bid Openers. **[Current]**
  - Write access to tender events, bid submissions, evaluations and ranking lines exists solely to run the ceremony; everywhere else the role is read-only. **[Current]**
- **Required inputs:** tender in `submission_closed`; technical phase locked; **Confirm Qualified** recorded by the Tender Administrator; a second Bid Opener available.
- **Outputs / evidence:** `EVA-OPEN-AUTH` (authorization), per-submission immutable `OPEN-BID` audit events carrying the sealed payload hash, `EVA-COMM-OPEN` ceremony summary, `OPEN-COSTSHEET` stamps on cost sheets, `opened / opened at / opened by` markers on each submission. **[Current]**
- **Visibility:** full-envelope visibility on bid submissions (the technical-evaluator commercial blackout rule does not apply to Bid Openers). **[Current]** You can reach the **Evaluation Center** menus and read moderation records. **[Current]**
- **Restricted info:** everything you see in a commercial envelope is confidential to the evaluation; eliminated bidders' commercial content stays sealed and unseen forever.
- **Never do:**
  - Never open (or authorize opening) a tender you released — SOD-02 blocks the `TND-RELEASE` author from `OPEN-BID`, and the system also asserts you are a different user from the recorded releaser. **[Current]**
  - Never both authorize AND execute the same ceremony — the executor must differ from the authorizer. **[Current]**
  - Never touch a sealed submission outside the ceremony — sealed rows refuse writes, and envelope-access attempts are guardian-audited (`SEC-ENVELOPE-ATTEMPT`). **[Current]**
  - Never open before technical lock + recorded qualification confirmation, and never open a non-qualified bidder's commercial envelope (the system refuses both). **[Current]**
  - Never relay commercial content to technical evaluators or anyone outside the evaluation.
- **SoD boundaries:** SOD-02 (preparer ≠ opener, blocking); ceremony dual control (authorizer ≠ executor); the checks run against the audit trail and recorded user IDs, not job titles. Administrators are technically exempt from role asserts but the opening controls and audit remain — never ask an admin to stand in. **[Current]**
- **Handoffs:** upstream from the Tender Administrator (closed tender, confirmed qualified set); downstream to the Committee Chair / Commercial Evaluators (ranking computation and completion) and the Buyer (award proposal).
- **Delegation/backup:** appoint at least TWO Bid Openers via role assignment (`beast.role.assignment`); one person can never complete a ceremony alone. **[Current]**

## D. My work and navigation

1. **Menus you see** (effective visibility from navigation gating; menu visibility is presentation — authorization is server-side):
   - **Tendering** ▸ **Tender Monitor**, **Bid Management** — find the closed tender.
   - **Evaluation** ▸ **Evaluation Center** — the evaluation record where the ceremony buttons live. (**Committee Reviews** is not in your menu set. **[Current]**)
   - **My Role Workspace**, **My Notifications**, **My Launchpad** — tasks and alerts.
2. **How work arrives:** the tender closes (deadline cron or the Tender Administrator's early close) and the evaluation team expects the hand-off; coordinate with the Tender Administrator and Chair — there is no dedicated Bid-Opener queue beyond tasks/notifications. **[Current]**
3. **Where the buttons are:**
   - Tender form (**Tender Monitor**): **Start Evaluation** (visible on your role), **Open Evaluation Workspace**.
   - Evaluation form (**Evaluation Center**): **Start Evaluation**, **Authorize Opening**, **Open Commercial Envelopes**. **[Current]**
   - Bid submission form: **Open Envelope Content** (viewing envelope content of an opened/permitted submission). **[Current]**
4. **Finding a record:** filter Tender Monitor by state `submission_closed`; the evaluation record is reachable from the tender via **Open Evaluation Workspace**.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `bidding` (observe) | Bid window running on a tender I will open | None — do not interact with submissions | — | — | Tender Administrator | — | — |
| `bidding → evaluation` hand-off (act) | Tender reached `submission_closed` | **Start Evaluation** (tender or evaluation form) | Committee constituted; I am not the releaser | Tender `evaluation`; evaluation `in_progress`; assignments generated | Evaluators / Chair | HoP **Cancel**/**Retender** if the file is unsound | — |
| `evaluation` — technical phase (observe) | Scoring in progress | None (read-only; moderation records readable) | — | — | Chair (**Lock Technical**) | Chair may **Reopen Technical (Approved Correction)** — impossible once opening is authorized **[Current]** | — |
| `evaluation` — ceremony (act) | Technical locked + qualified set confirmed | **Authorize Opening** (Opener A), then **Open Commercial Envelopes** (Opener B ≠ A) | SOD-02 vs releaser; prior authorization; confirmed-set match; per-envelope seal verification | `EVA-OPEN-AUTH`, per-submission `OPEN-BID` + hash, `EVA-COMM-OPEN` | Chair / Commercial Evaluators (ranking) | Seal mismatch aborts (guardian `SUB-SEAL-MISMATCH`); divergence blocks (guardian `EVA-QUAL-DIVERGENCE`) | Escalate blocks to Guardian/HoP |
| `awarded` → `closed` (observe) | Outcome of the opened tender | None | — | — | Buyer / Award Approver | — | — |

Not applicable to this role: `draft` through `sourcing` and `tendering` (nothing exists for you before a released tender), and everything after evaluation except observation.

## F. Step-by-step operating guide

### F1. Start the evaluation (tender `submission_closed` → `evaluation`)

1. **Trigger:** the tender closed (deadline or early close); the Tender Administrator confirms the file is complete.
2. **Open:** **Tendering ▸ Tender Monitor** → the tender, or the evaluation record via **Open Evaluation Workspace**.
3. **Review:** all timely bids sealed; late bids flagged (never sealed); withdrawals recorded; committee `constituted` (quorum ≥ 3, all COI declared — evaluation start requires it). **[Current]**
4. **Control check:** you must hold the Bid Opener role; if you released this tender, hand this to another Bid Opener now.
5. **Action:** press **Start Evaluation** (on the evaluation form, or the tender-side button — either accepts the hand-off; the evaluation start also drives the tender into `evaluation`). **[Current]**
6. **System result:** evaluation `not_started → in_progress`; scoring assignments auto-generate (every voting member × criterion of their committee's kind × bidder); tender state `evaluation`; audited. This is the moment technical envelopes become workable by assigned evaluators — commercial envelopes remain sealed. **[Current]**
7. **Next owner:** evaluators score; the Chair locks the technical phase.
8. **Done when:** evaluation shows `in_progress` and assignments exist.

### F2. Authorize the opening (dual-control step 1)

1. **Trigger:** the Chair has pressed **Lock Technical** (all technical scores in, variance moderation clean) and the Tender Administrator has pressed **Confirm Qualified** (the recorded qualified set). Both are hard preconditions of the ceremony. **[Current]**
2. **Open:** the evaluation form (**Evaluation Center**).
3. **Control checks (system-enforced, know them anyway):**
   - You hold the Bid Opener role (error APR-001 otherwise).
   - SoD vs the releaser: you are not the tender's recorded releaser (`SOD-02`). **[Current]**
   - Not already authorized — a second authorization is refused. **[Current]**
4. **Action:** **Authorize Opening**.
5. **System result:** `opening authorized by / at` stamped; audit `EVA-OPEN-AUTH`. From this point the technical phase can no longer be reopened. **[Current]**
6. **Next owner:** a DIFFERENT Bid Opener executes.
7. **Done when:** the authorization stamp shows your name and time.

### F3. Open the commercial envelopes (dual-control step 2)

1. **Trigger:** a colleague Bid Opener authorized the ceremony (F2). You are the executor.
2. **Open:** the same evaluation form.
3. **Control checks (all server-enforced, in order):**
   - Technical locked; you hold the Bid Opener role.
   - SOD-02 audit check: the user who performed `TND-RELEASE` on this tender is blocked from `OPEN-BID`; additionally you must differ from the recorded releaser. **[Current]**
   - **Prior authorization required** — no authorization on record, no opening; and the **authorizer cannot execute**: if you authorized, the system refuses you here. **[Current]**
   - **Confirmed-set check:** the currently qualified set must match the set recorded at **Confirm Qualified**; any divergence blocks with a guardian-flagged `EVA-QUAL-DIVERGENCE` audit. **[Current]**
   - **Seal verification:** each qualified submission's seal is recomputed (SHA-256) and compared to the submission-time hash; a mismatch aborts the ceremony with a guardian-flagged `SUB-SEAL-MISMATCH`. **[Current]**
4. **Action:** **Open Commercial Envelopes**.
5. **System result:** each qualified submission is marked `opened / opened at / opened by` under the controlled opening context — **the submission's state remains `sealed`**; "opened" is a marker, and the evaluation carries the ceremony record. Each opening writes an immutable `OPEN-BID` audit event carrying the sealed payload hash; a ceremony summary `EVA-COMM-OPEN` is written; commercial cost sheets are stamped `OPEN-COSTSHEET`. Non-qualified bidders' commercial envelopes stay sealed forever. **[Current]**
6. **Required evidence:** nothing manual — the audit chain is the opening record; there is no separate opening-minutes document. **[Current]** (The committee's closure pack is generated later by the Secretary/Chair; it summarizes committee activity.)
7. **Next owner:** Chair / Commercial Evaluators — **Compute Ranking** (not a Bid Opener button), commercial scoring, completion and lock.
8. **Correction/refusal path:** any blocked check ends the ceremony — do not retry with different people to "get around" a block; report to the Guardian and Head of Procurement.
9. **Done when:** every qualified submission shows opened markers and the `EVA-COMM-OPEN` summary exists.

> **Control note:** the ceremony is deliberately three-person-minimum across the file: preparer (Tender Administrator) ≠ authorizer (Bid Opener A) ≠ executor (Bid Opener B). Frozen policy states it as: dual control on opening — authorizer ≠ executor ≠ preparer. **[Current]**

## G. Decision guide

**Proceed vs refuse to start evaluation**

| Situation | Decision |
|---|---|
| Tender `submission_closed`, committee constituted | **Start Evaluation** |
| Committee not constituted / COI incomplete | Refuse; return to Chair/Tender Administrator |
| You released this tender | Hand to another Bid Opener — SOD-02 will block you |
| File looks unsound (e.g., all bids late) | Do not start; escalate to Head of Procurement (cancel/retender authority) |

**Authorize vs execute**

| Situation | Decision |
|---|---|
| Ceremony not yet authorized, you did not release the tender | You may **Authorize Opening** |
| Ceremony authorized by you | You must NOT execute — a different Bid Opener presses **Open Commercial Envelopes** |
| Ceremony authorized by a colleague | You may execute (if you are not the releaser) |
| Only one Bid Opener available | Stop; request a second Bid Opener appointment (role assignment) — never an admin stand-in |

**Blocked ceremony — what the block means**

| Block | Meaning | Action |
|---|---|---|
| SoD/role error (APR-001 / SOD hit) | Wrong person for this act | Correct person acts; report if it was attempted knowingly |
| `EVA-QUAL-DIVERGENCE` | Qualified set changed after confirmation | Tender Administrator re-confirms the set deliberately; guardian already alerted |
| `SUB-SEAL-MISMATCH` | An envelope's content no longer matches its submission hash | ABORT stands; treat as potential tampering — Guardian + HoP investigate; never open the remaining set casually |
| "prior authorization" missing | Step 1 skipped | Another Bid Opener authorizes first |

**Technical vs commercial boundary:** the technical phase (start evaluation → lock) never exposes prices — technical evaluators are record-rule-blind to commercial rows, and ranking lines stay hidden until technical lock. Your commercial opening is the single sanctioned crossing of that boundary. **[Current]**

## H. Worked examples

*All names, values and records below are fictional examples.*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** corporate RFQ for 40 office chairs (SAR ~180k), tender TND/2026/00101 released by Tender Administrator T. Three sealed bids at close. Two Bid Openers on site: you (Opener A) and a colleague (Opener B).

**Starting state:** tender `submission_closed`; PR `evaluation`-bound; committee constituted.

**Actions (Bid Opener):**
1. Open TND/2026/00101 from **Tender Monitor**; verify 3 sealed bids, none late.
2. Press **Start Evaluation** — tender moves to `evaluation`, assignments generate, evaluators score the technical/pass-fail phase.
3. After the Chair's **Lock Technical** and T's **Confirm Qualified** (all 3 pass), you press **Authorize Opening** (`EVA-OPEN-AUTH`).
4. Opener B presses **Open Commercial Envelopes**: seals verified, 3 `OPEN-BID` audits with payload hashes, `EVA-COMM-OPEN` summary; submissions show opened markers while their state remains `sealed`. **[Current]**
5. Hand off to the Chair for **Compute Ranking**.

**Context & route:** corporate BU purchase, `rfq` route — pass/fail technical strength, ceremony identical in discipline. **[Current]**

**Artifacts:** authorization stamp, 3 `OPEN-BID` events, ceremony summary.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Close submissions (bids sealed) | Bid Opener A | Tender `submission_closed` |
| Bid Opener A | **Start Evaluation** | Evaluators | Tender `evaluation`, evaluation `in_progress` |
| Chair + Tender Admin | Lock Technical + Confirm Qualified | Bid Opener A | Ceremony preconditions met |
| Bid Opener A | **Authorize Opening** (`EVA-OPEN-AUTH`) | Bid Opener B | Authorized |
| Bid Opener B | **Open Commercial Envelopes** (`OPEN-BID` ×3) | Chair | Commercial opened; states stay `sealed` |

**Exception loop:** you accidentally try to execute the opening yourself after authorizing — the system refuses ("dual control: you authorized the ceremony and cannot execute"). Opener B executes. **[Current]**

> **Confidentiality & SoD:** T (releaser) touched nothing in the ceremony; you and Opener B were different people; prices reached only the commercial evaluation.

**Final result:** ranked RFQ feeding a lowest-compliant award proposal.

**Common mistake + recovery:** treating **Start Evaluation** as the Tender Administrator's job. It is yours; if T attempts it the system blocks the role. Recovery: you press it.

### Example 2 — Event framework call-off

**Scenario facts:** event PR split into package 1 (Framework Call-off — cleaning under an active MSA) and package 2 (`rfq` for uncovered VIP scope, tender TND/2026/00102 with an event Operational Addendum). Fictional event "Desert Lights 2026".

**Starting state:** package 1 completes with **no tender, no sealed bids, and no Bid Opener involvement** — call-offs skip competition only. Package 2 closed with 3 sealed bids.

**Actions (Bid Opener):**
1. Recognize your scope: only TND/2026/00102 concerns you. The call-off's controls (budget, DoA, PO authority) run without a ceremony because nothing was sealed.
2. **Start Evaluation** on TND/2026/00102.
3. Technical phase scores the typed Operational Addendum facts and technical envelope; internal event rates (Event Operational Pricelist) stay confidential — they feed the internal estimate, and neither vendors nor technical evaluators can read them. **[Current]**
4. After lock + Confirm Qualified (2 of 3 qualify), Opener B authorizes; you execute **Open Commercial Envelopes**: 2 envelopes opened; the eliminated bidder's commercial envelope stays sealed forever. **[Current]**

**Context & route:** event context; ceremony behavior is identical — context changes content (addendum, event dimensions), never opening discipline.

**Artifacts:** `EVA-OPEN-AUTH`, 2 `OPEN-BID` events, 1 permanently sealed envelope.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Confirm Qualified (2 of 3) | Bid Opener B | Qualified set recorded |
| Bid Opener B | Authorize Opening | Bid Opener (you) | Authorized |
| Bid Opener (you) | Open Commercial Envelopes | Chair / Commercial Evaluators | 2 opened, 1 sealed forever |
| Chair | Compute Ranking → Complete → Lock | Buyer | Award chain starts |

**Exception loop:** between confirmation and opening, the Tender Administrator adjusts the qualified set after a moderation outcome — your opening attempt blocks with guardian-flagged `EVA-QUAL-DIVERGENCE`. Recovery: the Tender Administrator deliberately re-confirms the corrected set; you re-run the ceremony. **[Current]**

> **Confidentiality & SoD:** the eliminated vendor's price is unknown and must stay unknown — never speculate about it in committee discussions. Dual control held: authorizer ≠ executor ≠ releaser.

**Final result:** event package awarded on opened, verified prices; call-off package needed no ceremony.

**Common mistake + recovery:** assuming an event tender needs a different opening procedure. It does not — if you find yourself improvising steps, stop and follow F2–F3 exactly.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** SAR 3.4M stage production RFP, TND/2026/00103, 4 sealed bids, technical + commercial committees, high scrutiny. You are Opener B (executor); Opener A authorizes. The Tender Administrator R released the tender.

**Starting state:** tender `submission_closed`; 27 technical scores expected across the committee.

**Actions (Bid Opener):**
1. **Start Evaluation** (Opener A does it, having verified committee constitution). Assignments generate for every voting member × technical criterion × bidder.
2. During scoring you have read visibility of moderation records but take no part in scores. **[Current]**
3. Chair presses **Lock Technical**: 3 of 4 bidders ≥ the frozen technical threshold (snapshot 70). Tender Administrator R presses **Confirm Qualified** for those 3.
4. Opener A presses **Authorize Opening**. SOD-02 verified: A is not R.
5. You press **Open Commercial Envelopes**. The system re-verifies every seal against the submission hash. One envelope FAILS (`SUB-SEAL-MISMATCH`, guardian-flagged) — the ceremony aborts before anything is shown. **[Current]**
6. Investigation (Guardian + HoP) finds a storage-layer fault, restores the verified document, and re-verification passes; the ceremony re-runs cleanly: 3 `OPEN-BID` audits with payload hashes, `EVA-COMM-OPEN`, cost sheets stamped `OPEN-COSTSHEET`.
7. Hand off: Chair computes ranking (60/40 combined weighting from the tender's frozen snapshot). The 4th bidder's commercial envelope remains sealed forever.

**Context & route:** corporate, high value, `rfp` — full evaluation mode is the route's policy floor.

**Artifacts:** two ceremony attempts fully audited (including the abort), authorization stamps, hashes, seals.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Bid Opener A | Start Evaluation | Committee | Evaluation `in_progress` |
| Chair | Lock Technical (variance moderation clean) | Tender Administrator R | Technical locked |
| Tender Administrator R | Confirm Qualified (3 of 4) | Bid Opener A | Set recorded |
| Bid Opener A | Authorize Opening | Bid Opener B (you) | Authorized |
| Bid Opener B | Open attempt → `SUB-SEAL-MISMATCH` abort | Guardian / HoP | Ceremony aborted, all sealed |
| Bid Opener B | Re-run after resolution → `OPEN-BID` ×3 | Chair | Opened; ranking next |

**Exception loop:** the seal-mismatch abort above — the system aborts the WHOLE ceremony on one bad envelope; you never "open the good ones first".

> **Confidentiality & SoD:** three distinct people (R, A, you) satisfied preparer ≠ authorizer ≠ executor; the abort proved the seals are checked, not assumed; nothing commercial was visible until verification passed.

**Final result:** defensible high-value opening with a documented integrity incident and clean recovery.

**Common mistake + recovery:** on an abort, retrying immediately "to see if it clears". Never — a mismatch means possible tampering; recovery goes through Guardian/HoP investigation first, then a fresh, fully-checked ceremony.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Start Evaluation** refused | Committee not constituted / COI incomplete, or tender not closed | Chair constitutes (quorum ≥ 3, COI all declared); wait for close | Chair / Tender Administrator | Constitution + COI gate |
| Role error (APR-001) on a ceremony button | You do not hold the Bid Opener role (or assignment lapsed) | Role assignment via governance (effective-dated); retry | Head of Procurement / Admin (governance) | Never borrow another user's session |
| SoD block on authorize/execute | You released this tender (SOD-02) | A different Bid Opener acts | Another Bid Opener | SOD-02 |
| "prior authorization" error | Executing without step 1 | Another Bid Opener presses **Authorize Opening** first | Bid Opener A | Dual control |
| "authorizer cannot execute" | Same person for both steps | Second Bid Opener executes | Bid Opener B | Dual control |
| `EVA-QUAL-DIVERGENCE` block | Qualified set changed after confirmation | Tender Administrator deliberately re-confirms; guardian already alerted | Tender Administrator | Confirmed-set integrity |
| `SUB-SEAL-MISMATCH` abort | Envelope content differs from submission hash | Stop; Guardian + HoP investigate; re-run only after resolution | Guardian / HoP | Seal verification |
| Chair asks to reopen technical after authorization | Reopen is impossible once opening is authorized/opened | If truly required, governance path (HoP cancel/retender) — not a reopen | HoP | Irreversibility of authorization |
| A late bid "should be included" | Late bids are never sealed and are excluded per policy | Vendor is notified automatically; do not open late content | — | Late-bid exclusion |
| Pressure to view a non-qualified bidder's price | Non-qualified commercial envelopes are sealed forever | Refuse; report the request to the Guardian | Guardian | Sealed-forever rule |

## J. Checklists and quick reference

**Before Start Evaluation**
- [ ] Tender is `submission_closed`; timely bids sealed; late/withdrawn flagged
- [ ] Committee `constituted`, COI complete
- [ ] I am not this tender's releaser

**Before the ceremony**
- [ ] Technical locked (Chair) and **Confirm Qualified** recorded (Tender Administrator)
- [ ] Two different Bid Openers identified (neither is the releaser)
- [ ] No pending moderation / reopen discussion — authorization is irreversible

**During/after the ceremony**
- [ ] Authorization stamped (`EVA-OPEN-AUTH`) by Opener A
- [ ] Execution by Opener B; per-submission `OPEN-BID` + hash; `EVA-COMM-OPEN` summary
- [ ] Any block treated as a stop, not an obstacle
- [ ] Hand-off to Chair for ranking noted

**Confidentiality / SoD**
- [ ] Preparer ≠ authorizer ≠ executor
- [ ] No commercial content shared with technical evaluators
- [ ] Eliminated bidders' envelopes untouched, forever
- [ ] No admin stand-ins, ever

**Status glossary:** tender `submission_closed` → sealed, awaiting hand-off · `evaluation` → with the committee · evaluation `in_progress` → scoring · `technical_locked` (flag) → prices may be authorized · submission `sealed` → the permanent state; "opened" is a marker + audit, not a state change **[Current]** · `late` → stored, flagged, excluded · `withdrawn` → never sealed or opened.

**Escalation (by role):** integrity incidents (seal mismatch, envelope-access attempts) → Guardian, then Head of Procurement · qualified-set questions → Tender Administrator · scoring/moderation → Committee Chair · missing second Bid Opener → Head of Procurement (role assignment) · structural tender failure → Head of Procurement (cancel/retender).

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
