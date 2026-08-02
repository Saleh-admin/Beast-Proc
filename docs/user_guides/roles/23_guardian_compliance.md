# BEAST PROC Role Guide — Guardian (Compliance Oversight)

## A. Guide identity

- **Role name:** Guardian (Compliance Oversight). System display name: **BEAST PROC Guardian**.
- **System group:** `beast_proc_core.group_role_guardian` (implies `beast_proc_core.group_beast_user`). **[Current]**
- **Operational layer on top of the group:** holding the group is necessary but not sufficient — operational guardianship is assigned per **Guardian Rule** (`beast.guardian.rule`), each naming **1 to 3 independent users who must already hold the Guardian group** (the system refuses the rule otherwise). All named guardians of a rule are alerted simultaneously and tracked individually. **[Current]**
- **Audience:** the named compliance overseers of exceptional procurement activity — fast tracks, overrides, deviations, security flags.
- **Purpose of this guide:** what fires a guardian alert, how to acknowledge and review, how to close Emergency Recovery Reviews and fast-track post-use reviews, and what a Guardian must never do (silently alter a transaction).
- **Current-state as-of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** the [Auditor](24_auditor.md) reads everything after the fact; the Guardian is alerted **while it happens** and owes an acknowledgement and a review. The [Head of Procurement](06_head_of_procurement.md) approves fast tracks; the Guardian supervises them. "Compliance oversight" and "Guardian" are the same role in this pack.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**: a Business Unit (BU) employee raises a Purchase Request (PR); the request is approved on business merit, funded against an exact budget line, sourced by the configured route, competed where policy demands competition, evaluated under sealed-envelope discipline, awarded, contracted where value or duration requires it, turned into a Purchase Order (PO), delivered, receipted and closed. Every decision is taken in-system, attributed to a named person, and written to an append-only audit trail — which is why acting in-system, never by e-mail, is non-negotiable.

The typical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as correction/exit loops. Non-competitive routes (direct purchases, framework call-offs) pass through the tender/evaluation stages without stopping; event-context PRs may run a differently configured workflow **[Configuration-dependent]**.

Everything that governs the journey is configuration, not code habit: a workflow engine is the sole mover of states; the Approval Matrix decides who approves at each value band (Delegation of Authority is resolved at approval time, not as a stage); a Segregation of Duties (SoD) engine blocks conflicted actions; tasks with SLAs on a Sunday–Thursday calendar route the work; documents and in-app notifications ride with every record.

Key vocabulary: the **PR** is the requester's hub; a **sourcing case** is the buyer's execution record; a **tender/RFQ/RFP** is the competition; **award, contract, PO, receipt, closeout** complete the chain. Each request is **corporate** or **event** context — exactly one.

For you specifically: BEAST PROC deliberately allows governed exceptions — emergency fast tracks that skip stages, documented overrides, route deviations, cross-GL budget transfers — because a festival business sometimes cannot wait. The compensating control is **you**. Every one of those exceptions raises a guardian-flagged audit event, and the sharpest of them (fast-track activation) fans out a personal, SLA-tracked alert to every named guardian. You can acknowledge, comment, flag concern and review; you can close the mandatory after-the-fact reviews; you can never silently change the transaction itself. Oversight without interference is the design. **[Current]**

## C. Role definition

- **Mission:** ensure every exceptional act — fast track, override, deviation, security flag — is seen, acknowledged, questioned where needed, and closed with a recorded review, so speed never quietly becomes impunity.
- **Authority / decision rights:**
  - Acknowledge (or escalate by inaction) guardian alerts — only the alerted guardian may acknowledge their own alert. **[Current]**
  - Close a fast track's **post-use review** — restricted to a **named guardian of that fast track's rule**; a mandatory outcome is required, all residual actions must be done, and the review cannot close while the event's Emergency Recovery Review (ERR) is still open. **[Current]**
  - Close an **Emergency Recovery Review** (`beast.err`): mandatory outcome, and every emergency reason line must carry its ex-post "why it happened" explanation (error ATT-001 otherwise). Terminal — no reopen. **[Current]**
  - Review and annotate the Exception Register and Breach Register (**"Mark Reviewed"**, **"Close"** buttons). **[Current]**
- **Required inputs:** the fast track's justification, evidence document and declared residual actions; the flagged audit events; register entries; the ERR reason lines.
- **Outputs / evidence:** acknowledgements (`GDN-ACK` audits), comments/flagged concerns on alerts, closed post-use reviews, closed ERRs (`ERR-CLOSE` audit), reviewed register entries. Your review consultations are themselves SoD-checked: the guardian review path runs the SoD engine's `GDN-REVIEW` check — seed rule **SOD-06** warns when a Fast-Track user is also the sole Guardian. **[Current]**
- **Visibility:** broad read-oversight. The navigation gating gives the Guardian group visibility of most operational trees — Sourcing, Tendering, Evaluation, Award, Budget, Vendors, Contracts, Purchase Orders, Delivery & Closure, Documents, Reporting Center — plus the oversight home: **"Fast Track & Oversight"** with **"Guardian Center"**, **"Guardian Rules"**, **"Emergency Recovery Reviews"**, **"Exception Register"**, **"Breach Register"**. **[Current]**
- **Restricted info:** menu visibility is not authorisation — record rules still apply (for example, sealed commercial envelopes obey envelope rules regardless of your menus).
- **Never-do actions:** never alter the supervised transaction (your access-control profile is deliberately **write-only on the oversight registers — you can annotate and review existing rows but never create them**, and you never author fast tracks); never acknowledge on behalf of another guardian; never suppress or "tidy" a flag; never approve procurement decisions — that is other roles' authority.
- **SoD boundaries:** SOD-06 (fast-track user as sole guardian) is a seeded *warning*; independence of guardians from the emergency actors is the intent. Guardians of a rule must be independent users (1–3 per rule).
- **Upstream handoffs:** the system itself is your main upstream — alerts fire automatically on fast-track activation; guardian-flagged audits accumulate from overrides, deviations and security hits. The Head of Procurement hands you approved fast tracks to supervise.
- **Downstream handoffs:** unacknowledged alerts escalate to BEAST administrators (hourly cron past the SLA) **[Current]**; concerns you flag go to the Head of Procurement or the System Administrator by subject; everything you close becomes the [Auditor](24_auditor.md)'s permanent record.
- **Delegation/backup:** built into the model — a rule names up to 3 guardians and its `ack_mode` decides whose acknowledgement satisfies the obligation: **any one guardian**, the **designated lead**, or **all guardians**. There is no ad-hoc delegation; changing the named users is an administrator act on the Guardian Rule. **[Current]**

> **Control note:** the guardian layer is fail-loud by design. If you do nothing, the alert escalates to administrators with a `GDN-ESCALATE` audit — silence is recorded, never assumed.

## D. My work and navigation

1. **"Fast Track & Oversight"** (root menu) — your home. Children: **"Emergency Fast Track"** (the EPA records), **"Guardian Center"**, **"Guardian Rules"** (both guardian/admin-gated), **"Emergency Recovery Reviews"**, **"Exception Register"**, **"Breach Register"**. **[Current]**
2. **Alerts as activities and tasks** — a fast-track activation creates, for each named guardian: a warning activity, a personal acknowledgement record and an SLA-tracked task ("GUARDIAN: acknowledge Fast Track …") that escalates to administrators. Your tasks surface in **"My Role Workspace"** with **Claim**/**Complete**; alerts carry an **"Acknowledge"** button. **[Current]**
3. **"My Notifications"** — in-app notification rules route guardian-relevant events to the Guardian role, e.g. NTF-108 "Guardian alert raised — notify Guardians" and NTF-132 "EXCEPTION — non-lowest award recommended". **[Current]**
4. **Audit Center** — is auditor/admin-gated; your day-to-day evidence view is the flagged events on each record (the Audit stat button on transaction forms) and the registers. **[Current]**
5. **Filters:** in the registers, filter by state (`sent` / `acknowledged` / `escalated` for alerts) and by the fast-track reference. ERRs list under "Emergency Recovery Reviews" with `open`/`closed` states.

Default acknowledgement SLA is 4 working hours (Sunday–Thursday calendar), overridable per Guardian Rule or by the global parameter. **[Configuration-dependent]**

### What raises a guardian flag (the alert catalogue you actually see) **[Current]**

- **Fast track:** `FT-SKIP` per skipped stage, `FT-APPROVE-LATE` (HoP decision after the 24h deadline — proceeds but breach-registered), activation exception-register entries, `GDN-ALERT`/`GDN-ACK`/`GDN-ESCALATE`.
- **Overrides:** every governed override writes a guardian-flagged `OVERRIDE` audit (see the [Overrider guide](22_exception_authority_overrider.md)).
- **Sourcing:** `SRC-ROUTE-DEVIATION` (deviated route confirmed), `SRC-ANTISPLIT` (suspected order-splitting pattern).
- **Tender/evaluation:** `EVA-WEIGHTS-DEVIATION` (release weights differ from the configured 60/40 — note the shipped parameter seed is 70,30, so out of the box this fires on **every** release until an administrator corrects the parameter **[Configuration-dependent]**), minimum-invitation exceptions, `SEC-ENVELOPE-ATTEMPT` (attempted access to sealed commercial content), `SUB-SEAL-MISMATCH` (seal verification failure aborts the opening), `EVA-QUAL-DIVERGENCE` (opening set diverges from the confirmed qualified set), `COSTSHEET-OVERRIDE`, `SEC-COSTSHEET-TAMPER`.
- **Budget:** `BUD-TRANSFER-XGL` (cross-GL transfer executed under elevated authority).
- **PO:** `PO-AMEND-BEYOND-TOLERANCE` (amendment beyond tolerance — flagged, never blocked).
- **Approvals/SoD:** `SEC-SOD-HIT` (a blocked SoD violation attempt; guardian-flagged when severity is high), `APR-DEADLOCK-ESCALATED` (approver set emptied by SoD exclusion).
- **Award:** NTF-132 notification when a non-lowest award is recommended.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Any (fast track active) | EPA activation fans out personal alerts; stage skips log `FT-SKIP` | **Acknowledge** the alert; comment/flag concern if warranted | Justification, evidence doc, expiry, vendor identified for sourcing-stage skips | `GDN-ACK` audit; comment on alert | Fast-Track user continues; HoP owns approval | Inaction → `GDN-ESCALATE` to administrators | Ack SLA default 4 working hours **[Configuration-dependent]** |
| sourcing | Route deviation confirmed; anti-splitting pattern | Review the flagged audit and exception entry | Deviation reason present; approver appropriate | "Mark Reviewed" on register entry / comment | Buyer / HoP | Raise concern to HoP | None fixed |
| tendering (release) | `EVA-WEIGHTS-DEVIATION`, minimum-invitation exception | Review; if weights deviation is the 70/30 seed artefact, route a parameter fix to the administrator | Snapshot weights vs policy 60/40 | Comment / config-change request | Tender Admin / System Administrator | — | None fixed |
| bidding | `SEC-ENVELOPE-ATTEMPT` | Review who attempted access to sealed content and why | Was it a misconfigured dual-role user or a probe? | Comment; concern to HoP/admin | — | — | Promptly — this is a live confidentiality signal |
| evaluation / opening | `SUB-SEAL-MISMATCH`, `EVA-QUAL-DIVERGENCE` | Review the aborted/blocked ceremony evidence | Hashes, confirmed-qualified set | Comment; support investigation | Bid Opener / Tender Admin | — | Promptly |
| awarded | NTF-132 non-lowest award recommended | Review the non-lowest justification | Justification recorded (THR-001 enforced upstream) | Comment | Award Approver | — | Before award approval where possible |
| po_issued | `PO-AMEND-BEYOND-TOLERANCE` | Review amendment vs award | Material change record opened? | Comment / register review | Buyer / PO Issuer | — | None fixed |
| budget (any) | `BUD-TRANSFER-XGL` | Review evidence reference on the cross-GL transfer | Elevated authority + evidence_ref present | Comment | FP&A | — | None fixed |
| post-use review (EPA) | Fast track expired/active → review opened | **"Close Review"** with outcome | All residual actions done; event's ERR closed first | Closed review; audit | — | THR-001 blocks premature close | Until closed, the EPA stays open |
| event close (ERR) | Event with emergency activity closes → ERR auto-opens (`ERR-OPEN`) | Complete every reason line's "why it happened"; **"Close Review"** with outcome | ATT-001 if any explanation missing | `ERR-CLOSE` audit; terminal record | — | No reopen — terminal | Blocks the EPAs' post-use reviews until closed |

**Not applicable stages:** `draft`, `submitted`, `business_review`, `contracted`, `delivered`, `closed` carry no guardian-specific duty unless an exception event lands there — the Guardian follows exceptions, not the lifecycle.

## F. Step-by-step operating guide

### F.1 Acknowledge a fast-track alert

1. **Trigger:** an emergency Fast Track (EPA) is approved and activates. Every named guardian of the applicable Guardian Rule receives: a warning activity, an acknowledgement record, and an SLA task escalating to administrators. **[Current]**
2. **Where:** **"Fast Track & Oversight" ▸ "Guardian Center"**, or the task in **"My Role Workspace"**, or the activity on the fast-track record.
3. **What to review before acknowledging:** the EPA's justification and evidence document; its expiry; which stages it intends to skip (protected stages can never be skipped, even here); whether a vendor is identified when sourcing/tender stages are skipped; the D10 declaration.
4. **Control checks:** only *you* can acknowledge *your* alert — attempting to acknowledge a colleague's raises APR-001 "Only the alerted Guardian may acknowledge this alert". Whether one, the lead, or all guardians must acknowledge is the rule's `ack_mode`. **[Current]**
5. **Exact action:** open the alert → optionally record a **comment / flagged concern** → click **"Acknowledge"**.
6. **System result + audit:** alert state `sent` → `acknowledged`; your acknowledgement task completes; `GDN-ACK` audit (guardian-flagged) on the fast track.
7. **Next owner:** the Fast-Track user proceeds under your watch; the Head of Procurement remains the approval authority.
8. **Correction/refusal/escalation:** if the justification is inadequate, acknowledge (you saw it) **and** flag the concern in the comment, then escalate to the Head of Procurement. Do not attempt to stop the transaction by editing it — you have no such write path, by design.
9. **Done when** the alert shows `acknowledged` and any concern is recorded in the comment.

### F.2 Close a fast track's post-use review

1. **Trigger:** the EPA reaches `post_use_review` (started from active/expired via **"Start Post-Use Review"** — an ungated button anyone involved can press).
2. **Where:** the fast-track record, **"Fast Track & Oversight" ▸ "Emergency Fast Track"**.
3. **What to review:** what was actually skipped (`FT-SKIP` audit per stage); whether residual actions (the catch-up obligations declared on the EPA) are all done; the outcome of the emergency.
4. **Control checks:** only a **named guardian of the EPA's rule** may close (APR-001 otherwise); a mandatory outcome is required; open residual actions block with THR-001; and if the related event's ERR is still open, closure is blocked with THR-001 until the ERR closes. **[Current]**
5. **Exact action:** click **"Close Review"**, record the outcome.
6. **System result + audit:** EPA state → `closed`; audit trail completed.
7. **Next owner:** none — the exception file is complete.
8. **Done when** the EPA shows `closed` with your outcome recorded.

### F.3 Close an Emergency Recovery Review (ERR)

1. **Trigger:** an event closes while PRs under it carried active-family EPAs — the system automatically opens **one ERR per event** with a reason line per EPA (`ERR-OPEN`, guardian-flagged). **[Current]**
2. **Where:** **"Fast Track & Oversight" ▸ "Emergency Recovery Reviews"**.
3. **What to review / complete per reason line:** the *declared* justification (related from the EPA) versus the mandatory ex-post **"why it happened"**; optionally the root cause (planning / scope change / vendor failure / external / safety / other), whether it was preventable, and the corrective action.
4. **Control checks:** closing requires an outcome and **every** "why it happened" filled — ATT-001 otherwise. The close button is available to Guardian and administrator. Closure is **terminal** — there is no reopen. **[Current]**
5. **Exact action:** fill each reason line → click **"Close Review"** → record the outcome.
6. **System result + audit:** ERR `open` → `closed`; `ERR-CLOSE` audit (guardian-flagged); reviewer stamped; the event's EPAs can now close their post-use reviews.
7. **Next owner:** corrective actions go to the roles they name (e.g., planning improvements to the BU, vendor issues to the Vendor Performance Owner).
8. **Done when** the ERR shows `closed` and each EPA's post-use review is unblocked.

### F.4 Review guardian-flagged activity and the registers

1. **Trigger:** flagged audits accumulate (see the catalogue in §D) and register entries are created by the system (activation exceptions are written automatically as high-severity entries; late HoP decisions write breach entries). **[Current]**
2. **Where:** **"Exception Register"** and **"Breach Register"**; the Audit stat button on the affected record.
3. **What to review:** pattern over time (is the same buyer deviating routes monthly? is `EVA-WEIGHTS-DEVIATION` firing on every release — a configuration artefact, not misconduct?), reason quality, appropriateness of authority used.
4. **Exact action:** **"Mark Reviewed"** on entries you have assessed; **"Close"** where the register entry's lifecycle supports it; comments for concerns.
5. **System result:** your review is recorded; you never created or deleted a register row — the system writes them, you review them. **[Current]**
6. **Escalation:** systemic misconfiguration → System Administrator; behavioural/authority concerns → Head of Procurement; both in writing on the record.
7. **Done when** no unreviewed entries remain in your scope and concerns are routed.

### F.5 SOD-06: you are asked to guard your own emergency

1. **Trigger:** the SoD engine's `GDN-REVIEW` check fires **SOD-06** ("Fast Track user is also the sole Guardian") — a seeded *warning*, not a block. **[Current]**
2. **Action:** do not proceed as the sole reviewer of your own fast track. Ask the administrator to add an independent guardian to the rule (rules take up to 3), or hand the review to another named guardian.
3. **Done when** an independent guardian carries the review.

## G. Decision guide

### G.1 Acknowledge, flag, or escalate?

| Observation | Decision |
|---|---|
| EPA justified, evidence attached, skips within policy (no protected stages — the engine enforces this anyway) | **Acknowledge**, no comment needed |
| EPA justified but residual actions look thin | **Acknowledge + comment** naming the missing residuals; check them at post-use review |
| Justification generic ("urgent"), or vendor pre-selected without basis | **Acknowledge + flagged concern**, escalate to Head of Procurement |
| Same requester/BU repeatedly emergency-routing avoidable purchases | Pattern concern → HoP; suggest planning corrective action in the next ERR |
| `SEC-SOD-HIT` or `SEC-ENVELOPE-ATTEMPT` | Review immediately; if deliberate probing is plausible, escalate to HoP + System Administrator |
| `EVA-WEIGHTS-DEVIATION` on every release | Configuration artefact (70/30 parameter seed vs 60/40 policy) → System Administrator to fix the parameter **[Configuration-dependent]** |

### G.2 Can I close this review?

| Question | If NO |
|---|---|
| Post-use review: are all residual actions done? | THR-001 — chase the owners first |
| Post-use review: is the event's ERR closed? | THR-001 — close the ERR first (F.3) |
| Am I a **named guardian of this EPA's rule**? | Hand to one who is |
| ERR: does every reason line carry "why it happened"? | ATT-001 — complete the lines with the emergency actors |
| ERR: is the outcome statement written? | Write it — closure is terminal, the outcome is the permanent record |

### G.3 Deviation legitimate vs breach

A deviation with authority + documented reason + flagged audit is the system working as designed — review it, don't fight it. A breach is: action without the authority, a missing/false reason, a late mandatory decision (e.g. `FT-APPROVE-LATE` writes a high-severity breach entry automatically), or an attempt to touch a never-bypass control. Breaches go to the Breach Register and to the Head of Procurement.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a corporate Facilities PR (fictional PR/26/00812) runs a routine RFQ. Two guardian-relevant signals occur: an Overrider records a governed dimension override in draft, and later the buyer recommends a **non-lowest** bidder (better delivery terms), firing notification NTF-132 to the Guardian role.

**Starting state:** PR mid-lifecycle; one `OVERRIDE` flagged audit; one NTF-132 notification in **"My Notifications"**.

**Your actions:**
1. Open the flagged `OVERRIDE` audit from the PR's Audit stat button; read the reason: derivation defect confirmed by Finance, configuration fix requested. Adequate — note it reviewed, no concern.
2. On NTF-132: open the award record via the notification; verify the non-lowest justification exists and is substantive (the system enforced its presence with THR-001, you assess its quality).
3. Justification cites documented delivery-criticality; comment "reviewed, no concern" on the record.

**BU/event context:** corporate; no event controls.
**Route + why:** `rfq` by value band; competitive but below tender rigour — your oversight is the flag review, not the ceremony.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Overrider | Governed override + reason (guardian-flagged) | Guardian | Flag reviewed |
| Buyer | **Recommend** non-lowest + justification → NTF-132 | Guardian | Justification reviewed |
| Guardian | Comments "reviewed, no concern" | Award Approver | Award approval proceeds |

**Exception/correction loop:** had the justification been "better vendor" with no substance, you would have flagged concern to the Head of Procurement **before** award approval — commenting, never editing the award.
**Confidentiality & SoD:** you read decision evidence, not sealed content; you took no procurement decision.
**Final result:** two clean flag reviews on the permanent record.
**Common mistake + recovery:** treating every flag as an incident. Recovery: flags are the system *showing* you governed exceptions; review quality and pattern — reserve escalation for missing authority or hollow reasons.

### Example 2 — Event framework call-off (with an emergency)

**Scenario facts:** during a fictional festival's load-in, a generator failure forces an emergency: the requester presses **"Emergency request"** on an event PR, a Fast Track (EPA) is submitted with justification and evidence, and the Head of Procurement clicks **"Approve & Activate"** within the deadline. The EPA skips the sourcing/tendering stages toward an identified framework vendor (a call-off would have been the route anyway). You are one of two named guardians on the "Event Operations" Guardian Rule (`ack_mode = any`).

**Starting state:** EPA `active`; your alert `sent` with a 4-working-hour acknowledgement deadline; activation already wrote a high-severity Exception Register entry. **[Current]**

**Your actions:**
1. Open the alert from **"Guardian Center"** (or the task in "My Role Workspace"). Review: justification (generator failure, safety-adjacent), evidence document attached, expiry set, vendor identified for the skipped sourcing stages — the engine required that. **[Current]**
2. Click **"Acknowledge"** → `GDN-ACK`. Because `ack_mode = any`, the obligation is satisfied; your co-guardian's alert remains individually tracked.
3. Watch the `FT-SKIP` audits as the skip executes: sourcing and tendering skipped; `budget_check` **not** skipped — it is a protected stage and the engine refuses, so FP&A still clears funds.
4. After the emergency, someone starts the post-use review. You verify residual actions (retrospective documentation, framework coverage confirmation) are complete — one is open, so your **"Close Review"** attempt is blocked with THR-001. You chase the buyer, the residual completes.
5. Weeks later the event closes → the ERR auto-opens (`ERR-OPEN`) with one reason line for this EPA. With the requester you complete "why it happened" (generator vendor failure), root cause `vendor_failure`, preventable = yes (no redundancy planned), corrective action (redundant power in next event's plan). Click **"Close Review"** with the outcome → `ERR-CLOSE`.
6. Return to the EPA and now close its post-use review with the outcome.

**BU/event context:** event context — the emergency window derived from the event's schedule made the red button available.
**Route + why:** emergency is **not a route**; the underlying supply was framework-covered. The EPA skipped competition stages only — budget, approvals and audit all ran.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | **"Emergency request"** + justification + evidence | Head of Procurement | EPA `pending_approval` |
| Head of Procurement | **"Approve & Activate"** (within 24h) | Guardians (alert fan-out) | EPA `active`, alerts `sent` |
| Guardian (you) | **"Acknowledge"** (+`GDN-ACK`) | Fast-Track user | Obligation satisfied (`ack_mode=any`) |
| Engine | `skip_to` — `FT-SKIP` audits; protected stages refused | FP&A / approvers | Competition skipped, controls kept |
| Guardian (you) | ERR reason lines completed → **"Close Review"** | — | ERR `closed` (terminal) |
| Guardian (you) | EPA **"Close Review"** + outcome | — | EPA `closed` |

**Exception/correction loop:** the THR-001 block on the premature post-use close is the built-in correction loop — closure waits for residuals and the ERR.
**Confidentiality & SoD:** you were not the fast-track actor (SOD-06 would have warned if you were the sole guardian); you altered nothing in the transaction.
**Final result:** a complete, closed exception file: alert → ack → skips → registers → ERR → post-use review.
**Common mistake + recovery:** acknowledging a colleague's alert "to be helpful" — the system refuses (APR-001), and rightly: each guardian's sight is tracked individually. Recovery: each guardian acts on their own alert; if one is away, the rule's `ack_mode`/membership is the administrator's lever.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a fictional site-infrastructure RFQ re-assesses above the band and escalates to a formal tender with technical and commercial committees. Your oversight file fills up: (a) `EVA-WEIGHTS-DEVIATION` fires at release; (b) during the bidding blackout a `SEC-ENVELOPE-ATTEMPT` logs against a dual-role user; (c) at the opening ceremony one submission's seal verification fails — `SUB-SEAL-MISMATCH` aborts the opening; (d) a `SEC-SOD-HIT` records a blocked attempt by the tender releaser to run the opening (SOD-02).

**Starting state:** tender `evaluation` pending a clean re-run of the opening; four guardian-flagged signals to disposition.

**Your actions:**
1. **Weights deviation:** compare the release snapshot to policy 60/40. The tender was released while the parameter seed still said 70,30 — configuration artefact **[Configuration-dependent]**. Route a parameter correction to the System Administrator; note the tender's own frozen snapshot governs it from release (frozen goalposts), so document rather than disturb.
2. **Envelope attempt:** identify the actor — a user holding both technical-evaluator and buyer roles whose buyer visibility re-opened commercial rows by rule design; the *attempt* on the evaluator path was blocked and logged. Flag the dual-role configuration to the System Administrator for review; no misconduct evidence.
3. **Seal mismatch:** the ceremony aborted exactly as designed — no content was exposed. Support the investigation: the vendor resubmitted after a portal timeout and the stale version failed verification. The Bid Opener re-runs against the verified versions. You record the review on the register entry.
4. **SOD-02 hit:** the releaser tried to execute the opening — blocked, `SEC-SOD-HIT` (high severity → guardian-flagged). Confirm it was a workflow misunderstanding, comment the review, and remind the tender team of the dual-control roles (authorizer ≠ executor ≠ preparer).
5. Mark all four register/audit reviews complete; escalate only item 2's configuration question.

**BU/event context:** corporate, multi-package, committees under COI + quorum discipline.
**Route + why:** escalated `tender` — the rigour (sealed envelopes, ceremony, committees) is exactly what generates your signal set.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Admin | **Release** → `EVA-WEIGHTS-DEVIATION` (seed artefact) | Guardian | Reviewed; param fix → admin |
| Rule engine | `SEC-ENVELOPE-ATTEMPT` blocked + logged | Guardian | Reviewed; dual-role query → admin |
| Bid Opener | Opening aborted on `SUB-SEAL-MISMATCH` | Guardian / Tender Admin | Re-run on verified seals |
| SoD engine | `SEC-SOD-HIT` blocks releaser from opening (SOD-02) | Guardian | Reviewed; coaching note |
| Bid Opener ×2 | Clean dual-control opening (`OPEN-BID` per submission) | Committee | Ranking proceeds |

**Exception/correction loop:** the aborted opening is the loop — the system refused to open on unverifiable seals, and the ceremony re-ran cleanly.
**Confidentiality & SoD:** at no point did you view envelope content; every disposition happened via comments and register reviews.
**Final result:** four signals dispositioned — one configuration fix, one configuration query, two "system worked as designed" confirmations.
**Common mistake + recovery:** demanding the ceremony proceed "since everyone is assembled" after a seal mismatch. Recovery: never — the abort protects the tender's integrity; fix the cause, re-verify, re-run.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| APR-001 "Only the alerted Guardian may acknowledge" | Trying to acknowledge a colleague's alert | Each guardian acknowledges their own; adjust rule membership/`ack_mode` via the administrator if coverage is thin | Guardian / System Administrator | Individual acknowledgement tracking |
| Alert escalated (`GDN-ESCALATE`) before you saw it | Ack SLA (default 4 working hours) passed | Acknowledge now; the escalation stays on record — that is correct; review your alert routing | Guardian | The escalation record |
| **"Close Review"** on EPA blocked (THR-001) | Open residual actions, or the event's ERR is still open | Complete residuals with their owners; close the ERR first | Guardian + emergency actors | Residual-actions and ERR-first gates |
| ERR won't close (ATT-001) | A reason line's "why it happened" is empty | Obtain the ex-post explanation from the emergency actors; then close | Guardian | Mandatory per-EPA explanations |
| ERR closed with a wrong outcome | Closure is terminal — no reopen | Record the correction as a comment/audit note on the ERR and in the next governance review; you cannot edit the closed record | Guardian | Terminal closure |
| APR-001 creating a Guardian Rule user set | Named user not in the Guardian group, or count outside 1–3 | Grant the group via role assignment (ZROL01) first, then name the user | System Administrator | Group-membership invariant |
| `EVA-WEIGHTS-DEVIATION` on every release | Parameter seed 70,30 vs policy 60/40 **[Configuration-dependent]** | Administrator corrects the parameter; historical tenders keep their frozen snapshots | System Administrator | Frozen release snapshots |
| SOD-06 warning on your review | You are (or would be) the sole guardian of your own fast track | Independent guardian takes the review; expand rule membership | Guardian / System Administrator | Guardian independence |
| You want to stop a running fast track | Guardians observe; they don't block | Flag concern + escalate to the Head of Procurement, who holds the approval/rejection authority | Head of Procurement | Guardian non-interference |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Open alerts in **"Guardian Center"** — any `sent` past half their SLA?
- [ ] New entries in the Exception / Breach registers?
- [ ] Open ERRs under "Emergency Recovery Reviews"?
- [ ] Guardian-flagged audits on records you supervise since last review?

### Before-acknowledge checklist
- [ ] Justification read and evidence document opened
- [ ] Skip scope understood (protected stages excluded by the engine)
- [ ] Vendor identified where sourcing-stage skips apply
- [ ] Concern (if any) written in the comment **before** acknowledging

### Before-close checklist (post-use review / ERR)
- [ ] All residual actions completed (EPA)
- [ ] ERR closed before the EPA review (order matters)
- [ ] Every "why it happened" filled; root cause and corrective action captured (ERR)
- [ ] Outcome statement written for the permanent record

### Confidentiality / SoD checklist
- [ ] No transaction data edited — reviews and comments only
- [ ] Own alerts only; never acknowledge for others
- [ ] Not guarding your own emergency (SOD-06)
- [ ] Sealed/commercial content never requested through oversight visibility

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Guardian Rule | Named 1–3 guardians + `ack_mode` (any / lead / all) + optional SLA override |
| Alert states | `sent` → `acknowledged`, or `sent` → `escalated` (SLA passed) |
| EPA (Fast Track) | `draft → pending_approval → active → expired/post_use_review → closed` (or `rejected`) |
| ERR | Emergency Recovery Review: `open → closed` (terminal), auto-opened at event close |
| `GDN-REVIEW` / SOD-06 | SoD check on the guardian review path; warns on fast-track-user-as-sole-guardian |
| Exception vs Breach register | Governed exceptions (activations, deviations) vs control breaches (e.g. late HoP decision) |

### Escalation contacts (by role)
- Fast-track authority questions, behavioural concerns, retender → **Head of Procurement**
- Configuration artefacts (weights parameter, dual-role grants, rule membership) → **System Administrator**
- Historical trace and assurance queries → **Auditor**
- Vendor-caused emergencies / performance follow-up → **Vendor Performance Owner**

### Links
[Fast-Track User](09_fasttrack_user.md) · [Head of Procurement](06_head_of_procurement.md) · [Overrider](22_exception_authority_overrider.md) · [Auditor](24_auditor.md) · [System Administrator](25_system_administrator.md) · [Bid Opener](08_bid_opener.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
