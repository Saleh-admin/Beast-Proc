# BEAST PROC Role Guide — Guardian (Compliance Oversight)

## A. Guide identity

- **Role name:** Guardian (Compliance Oversight). The system displays it as **BEAST PROC Guardian**.
- **Your access role:** your access role in the system is called **Guardian**. An administrator assigns it.
- **Operational layer on top of the role:** holding the role is necessary but not enough. Operational guardianship is assigned per **Guardian Rule**. Each rule names **1 to 3 independent users, who must already hold the Guardian role** — the system refuses the rule otherwise. All named guardians of a rule are alerted at the same time, and each is tracked individually.
- **Audience:** the named compliance overseers of exceptional procurement activity — fast tracks, overrides, deviations, security flags.
- **Purpose of this guide:** what raises a guardian alert, how to acknowledge and review, how to close Emergency Recovery Reviews and fast-track post-use reviews, and what a Guardian must never do (silently alter a transaction).
- **Current-state as-of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** the [Auditor](24_auditor.md) reads everything after the fact; the Guardian is alerted **while it happens** and owes an acknowledgement and a review. The [Head of Procurement](06_head_of_procurement.md) approves fast tracks; the Guardian supervises them. "Compliance oversight" and "Guardian" are the same role in this pack.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**. A Business Unit (BU) employee raises a Purchase Request (PR — a request to buy). The request is approved on business merit and funded against an exact budget line. It is sourced by the configured route, competed where policy demands competition, evaluated under sealed-envelope discipline, awarded, contracted where value or duration requires it, turned into a Purchase Order (PO), delivered, receipted and closed. Every decision is taken in the system, attributed to a named person, and written to an audit trail that can only grow — which is why acting in-system, never by e-mail, is non-negotiable.

The typical corporate request journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Guardian acts across the BEAST PROC journey](published/assets/figures/lifecycle_23.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the correction and exit loops. Non-competitive routes (direct purchases, framework call-offs) pass through the tender and evaluation stages without stopping. Event-context requests may follow a differently configured journey — your site's settings decide this.

Everything that governs the journey is configuration, not code habit. Only the workflow engine moves records between stages. The approval matrix decides who approves at each value band; approval authority is resolved at approval time, not as a stage of its own. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block conflicted actions. Tasks with deadlines on a Sunday–Thursday calendar route the work; documents and in-app notifications travel with every record.

Key vocabulary: the **PR** is the requester's hub; a **sourcing case** is the buyer's execution record; a **tender** (or RFQ/RFP) is the competition; **award, contract, PO, receipt and closeout** complete the chain. Each request is **corporate** or **event** context — exactly one.

For you specifically: BEAST PROC deliberately allows governed exceptions — emergency fast tracks that skip stages, documented overrides, route deviations, cross-GL budget transfers — because a festival business sometimes cannot wait. The compensating control is **you**. Every one of those exceptions is flagged for guardian review, and the sharpest of them (a fast-track activation) sends a personal, deadline-tracked alert to every named guardian. You can acknowledge, comment, flag concern and review; you can close the mandatory after-the-fact reviews. You can never silently change the transaction itself. Oversight without interference is the design.

## C. Role definition

- **Mission:** ensure every exceptional act — fast track, override, deviation, security flag — is seen, acknowledged, questioned where needed, and closed with a recorded review, so speed never quietly becomes impunity.
- **Authority / decision rights:**
  - Acknowledge (or, by inaction, escalate) guardian alerts — only the alerted guardian may acknowledge their own alert.
  - Close a fast track's **post-use review**. Only a **named guardian of that fast track's rule** may do it. A mandatory outcome is required, all catch-up actions must be done, and the review cannot close while the event's Emergency Recovery Review is still open.
  - Close an **Emergency Recovery Review**: a mandatory outcome, and every emergency reason line must carry its after-the-fact "why it happened" explanation — the system refuses otherwise (the message mentions ATT-001). Closing is final — there is no reopen.
  - Review and annotate the Exception Register and Breach Register (**"Mark Reviewed"**, **"Close"** buttons).
- **Required inputs:** the fast track's justification, evidence document and declared catch-up actions; the flagged audit entries; register entries; the recovery review's reason lines.
- **Outputs / evidence:** recorded acknowledgements, comments and flagged concerns on alerts, closed post-use reviews, closed recovery reviews, reviewed register entries. Your reviews are themselves checked by the no-conflict engine: a built-in rule warns when a fast-track user is also the sole guardian reviewing it.
- **Visibility:** broad read-oversight. The Guardian role can see most operational areas — Sourcing, Tendering, Evaluation, Award, Budget, Vendors, Contracts, Purchase Orders, Delivery & Closure, Documents, Reporting Center — plus the oversight home: **"Fast Track & Oversight"** with **"Guardian Center"**, **"Guardian Rules"**, **"Emergency Recovery Reviews"**, **"Exception Register"** and **"Breach Register"**.
- **Restricted info:** seeing a menu is not authorisation — data-level rules still apply. For example, sealed commercial envelopes stay sealed to you regardless of your menus.
- **Never-do actions:** never alter the supervised transaction — your access on the oversight registers deliberately lets you annotate and review existing rows but never create them, and you never author fast tracks; never acknowledge on behalf of another guardian; never suppress or "tidy" a flag; never approve procurement decisions — that is other roles' authority.
- **No-conflict boundaries:** the built-in "fast-track user as sole guardian" check is a *warning*, not a block; the intent is that guardians are independent of the emergency actors. Each rule names 1–3 independent users.
- **Upstream handoffs:** the system itself is your main upstream — alerts fire automatically when a fast track activates, and flagged entries accumulate from overrides, deviations and security events. The Head of Procurement hands you approved fast tracks to supervise.
- **Downstream handoffs:** unacknowledged alerts escalate to administrators automatically (checked every hour once past the deadline); concerns you flag go to the Head of Procurement or the System Administrator by subject; everything you close becomes the [Auditor](24_auditor.md)'s permanent record.
- **Delegation/backup:** built in — a rule names up to 3 guardians, and its acknowledgement mode decides whose acknowledgement satisfies the obligation: **any one guardian**, the **designated lead**, or **all guardians**. There is no ad-hoc delegation; changing the named users is an administrator act on the Guardian Rule.

> **Control note:** the guardian layer is fail-loud by design. If you do nothing, the alert escalates to administrators and the escalation is recorded — silence is recorded, never assumed.

## D. My work and navigation

1. **"Fast Track & Oversight"** (root menu) — your home. Children: **"Emergency Fast Track"** (the emergency authorisation records), **"Guardian Center"**, **"Guardian Rules"** (both guardian/admin-only), **"Emergency Recovery Reviews"**, **"Exception Register"**, **"Breach Register"**.
2. **Alerts as activities and tasks** — a fast-track activation creates, for each named guardian: a warning activity, a personal acknowledgement record, and a deadline-tracked task that escalates to administrators. Your tasks surface in **"My Role Workspace"** with **Claim**/**Complete**; alerts carry an **"Acknowledge"** button.
3. **"My Notifications"** — the notification rules route guardian-relevant events to you, for example "Guardian alert raised" and the exception notice when a non-lowest bidder is recommended for award.
4. **Audit Center** — this register is for auditors and administrators; your day-to-day evidence view is the flagged entries on each record (the Audit button on transaction forms) and the registers.
5. **Filters:** in the registers, filter alerts by state (Sent / Acknowledged / Escalated) and by the fast-track reference. Recovery reviews list under "Emergency Recovery Reviews" as Open or Closed.

The standard acknowledgement deadline is 4 working hours (Sunday–Thursday calendar). Your site can change it per Guardian Rule or globally — check with your administrator.

### What raises a guardian flag (the alert catalogue you actually see)

- **Fast track:** an entry for every skipped stage; a breach entry when the Head of Procurement decides after the 24-hour deadline (the fast track proceeds, but the lateness is registered); activation entries in the Exception Register; the alert, acknowledgement and escalation records themselves.
- **Overrides:** every governed override raises a guardian flag (see the [Overrider guide](22_exception_authority_overrider.md)).
- **Sourcing:** a confirmed route deviation; a suspected order-splitting pattern.
- **Tender/evaluation:** release weights that differ from the configured 60/40 split — note the platform ships with 70/30 pre-set, so out of the box this fires on **every** release until an administrator corrects the setting; minimum-invitation exceptions; an attempt to reach sealed commercial content; a seal verification failure, which aborts the opening; an opening set that differs from the confirmed qualified list; cost-sheet overrides and tamper signals.
- **Budget:** a cross-GL budget transfer executed under elevated authority.
- **PO:** an amendment beyond the tolerance — flagged, never blocked.
- **Approvals/no-conflict:** a blocked attempt to break a no-conflict rule (flagged when serious); an approval deadlock escalation (the no-conflict exclusions emptied the approver list).
- **Award:** a notification when a non-lowest award is recommended.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Any (fast track active) | Activation sends personal alerts; each skipped stage is logged | **Acknowledge** the alert; comment or flag concern if warranted | Justification, evidence document, expiry, vendor identified for sourcing-stage skips | Recorded acknowledgement; comment on the alert | Fast-Track user continues; Head of Procurement owns approval | Inaction → automatic escalation to administrators | Acknowledgement deadline, normally 4 working hours (your site can change it) |
| Sourcing | Route deviation confirmed; anti-splitting pattern | Review the flagged entry and exception record | Deviation reason present; approver appropriate | "Mark Reviewed" on the register entry / comment | Buyer / Head of Procurement | Raise concern to the Head of Procurement | None fixed |
| Tendering (release) | Weights deviation flag; minimum-invitation exception | Review; if the weights flag is the pre-set 70/30 artefact, route a settings fix to the administrator | Snapshot weights vs the 60/40 policy | Comment / configuration-change request | Tender Admin / System Administrator | — | None fixed |
| Bidding | Attempted access to sealed content | Review who attempted access and why | Was it a misconfigured dual-role user or a probe? | Comment; concern to Head of Procurement/administrator | — | — | Promptly — this is a live confidentiality signal |
| Evaluation / opening | Seal verification failure; opening set differs from the qualified list | Review the aborted or blocked ceremony evidence | Fingerprints, confirmed qualified list | Comment; support the investigation | Bid Opener / Tender Admin | — | Promptly |
| Award | Non-lowest award recommended | Review the non-lowest justification | Justification recorded (the system enforced its presence upstream) | Comment | Award Approver | — | Before award approval where possible |
| Purchase Order | Amendment beyond tolerance | Review the amendment against the award | Was a material-change record opened? | Comment / register review | Buyer / PO Issuer | — | None fixed |
| Budget (any) | Cross-GL transfer executed | Review the evidence reference on the transfer | Elevated authority + evidence reference present | Comment | FP&A | — | None fixed |
| Post-use review (fast track) | Fast track expired or active → review opened | **"Close Review"** with an outcome | All catch-up actions done; the event's recovery review closed first | Closed review; audit entry | — | The system blocks a premature close | Until closed, the fast track stays open |
| Event close (recovery review) | An event with emergency activity closes → a recovery review opens automatically | Complete every reason line's "why it happened"; **"Close Review"** with an outcome | The system refuses if any explanation is missing (message mentions ATT-001) | Closed, final record | — | No reopen — final | Blocks the fast tracks' post-use reviews until closed |

**Not applicable stages:** Draft, Submitted, Business Review, Contract, Delivery and Closed carry no guardian-specific duty unless an exception lands there — the Guardian follows exceptions, not the lifecycle.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Exceptions are fast but never dark: guardian alerts and an append-only audit trail](published/assets/figures/fig_oversight.svg)

*Figure — Exceptions are fast but never dark: guardian alerts and an audit trail that can only grow.*


### F.1 Acknowledge a fast-track alert

1. **Trigger:** an emergency fast track is approved and activates. Every named guardian of the applicable Guardian Rule receives a warning activity, an acknowledgement record, and a deadline-tracked task that escalates to administrators.
2. **Where:** **"Fast Track & Oversight" ▸ "Guardian Center"**, or the task in **"My Role Workspace"**, or the activity on the fast-track record.
3. **What to review before acknowledging:** the justification and evidence document; the expiry; which stages it intends to skip (protected stages can never be skipped, even here); whether a vendor is identified when sourcing or tender stages are skipped; the declaration.
4. **Control checks:** only *you* can acknowledge *your* alert. If you try to acknowledge a colleague's, the system refuses with a message (it mentions APR-001) saying only the alerted guardian may acknowledge. Whether one guardian, the lead, or all guardians must acknowledge is set on the rule.
5. **Exact action:** open the alert → optionally record a **comment or flagged concern** → click **"Acknowledge"**.
6. **System result + audit:** the alert moves from Sent to Acknowledged; your acknowledgement task completes; the acknowledgement is recorded on the fast track for the Guardians' file.
7. **Next owner:** the Fast-Track user proceeds under your watch; the Head of Procurement remains the approval authority.
8. **Correction/refusal/escalation:** if the justification is inadequate, acknowledge (you saw it) **and** flag the concern in the comment, then escalate to the Head of Procurement. Do not try to stop the transaction by editing it — you have no such write path, by design.
9. **Done when** the alert shows Acknowledged and any concern is recorded in the comment.

### F.2 Close a fast track's post-use review

1. **Trigger:** the fast track reaches its post-use review (started from active or expired via **"Start Post-Use Review"** — an open button anyone involved can press).
2. **Where:** the fast-track record, under **"Fast Track & Oversight" ▸ "Emergency Fast Track"**.
3. **What to review:** what was actually skipped (each skip is logged per stage); whether the catch-up actions declared on the fast track are all done; the outcome of the emergency.
4. **Control checks:** only a **named guardian of the fast track's rule** may close (the system refuses others). A mandatory outcome is required. Open catch-up actions block the close, and if the related event's Emergency Recovery Review is still open, closure is blocked until it closes.
5. **Exact action:** click **"Close Review"**, record the outcome.
6. **System result + audit:** the fast track moves to Closed; its audit trail is complete.
7. **Next owner:** none — the exception file is complete.
8. **Done when** the fast track shows Closed with your outcome recorded.

### F.3 Close an Emergency Recovery Review

1. **Trigger:** an event closes while requests under it carried active emergency fast tracks. The system automatically opens **one recovery review per event**, with a reason line per fast track.
2. **Where:** **"Fast Track & Oversight" ▸ "Emergency Recovery Reviews"**.
3. **What to review and complete per reason line:** the *declared* justification (carried over from the fast track) versus the mandatory after-the-fact **"why it happened"**; optionally the root cause (planning / scope change / vendor failure / external / safety / other), whether it was preventable, and the corrective action.
4. **Control checks:** closing requires an outcome and **every** "why it happened" filled — otherwise the system refuses with a message (it mentions ATT-001). The close button is available to Guardians and administrators. Closure is **final** — there is no reopen.
5. **Exact action:** fill each reason line → click **"Close Review"** → record the outcome.
6. **System result + audit:** the review moves from Open to Closed; the closure is recorded with you as reviewer; the event's fast tracks can now close their post-use reviews.
7. **Next owner:** corrective actions go to the roles they name (for example, planning improvements to the BU, vendor issues to the Vendor Performance Owner).
8. **Done when** the review shows Closed and each fast track's post-use review is unblocked.

### F.4 Review guardian-flagged activity and the registers

1. **Trigger:** flagged entries accumulate (see the catalogue in §D) and the system creates register entries itself — activations write high-severity exception entries automatically; late Head of Procurement decisions write breach entries.
2. **Where:** the **"Exception Register"** and **"Breach Register"**; the Audit button on the affected record.
3. **What to review:** the pattern over time (is the same buyer deviating routes monthly? is the weights flag firing on every release — a settings artefact, not misconduct?), the quality of reasons, and whether the right authority was used.
4. **Exact action:** **"Mark Reviewed"** on entries you have assessed; **"Close"** where the entry supports it; comments for concerns.
5. **System result:** your review is recorded. You never created or deleted a register row — the system writes them, you review them.
6. **Escalation:** systemic misconfiguration → System Administrator; behavioural or authority concerns → Head of Procurement; both in writing on the record.
7. **Done when** no unreviewed entries remain in your scope and concerns are routed.

### F.5 You are asked to guard your own emergency

1. **Trigger:** the no-conflict engine warns that the fast-track user is also the sole guardian. This built-in check warns rather than blocks.
2. **Action:** do not proceed as the sole reviewer of your own fast track. Ask the administrator to add an independent guardian to the rule (rules take up to 3), or hand the review to another named guardian.
3. **Done when** an independent guardian carries the review.

## G. Decision guide

### G.1 Acknowledge, flag, or escalate?

| Observation | Decision |
|---|---|
| Fast track justified, evidence attached, skips within policy (no protected stages — the engine enforces this anyway) | **Acknowledge**, no comment needed |
| Fast track justified but the catch-up actions look thin | **Acknowledge + comment** naming the missing actions; check them at post-use review |
| Justification generic ("urgent"), or vendor pre-selected without basis | **Acknowledge + flagged concern**, escalate to the Head of Procurement |
| Same requester/BU repeatedly emergency-routing avoidable purchases | Pattern concern → Head of Procurement; suggest a planning corrective action in the next recovery review |
| A blocked no-conflict attempt, or an attempt to reach sealed content | Review immediately; if deliberate probing is plausible, escalate to the Head of Procurement + System Administrator |
| The weights flag fires on every release | Settings artefact (the pre-set 70/30 vs the 60/40 policy) → System Administrator to fix the setting |

### G.2 Can I close this review?

| Question | If NO |
|---|---|
| Post-use review: are all catch-up actions done? | The system blocks the close — chase the owners first |
| Post-use review: is the event's recovery review closed? | The system blocks the close — close the recovery review first (F.3) |
| Am I a **named guardian of this fast track's rule**? | Hand it to one who is |
| Recovery review: does every reason line carry "why it happened"? | The system refuses (message mentions ATT-001) — complete the lines with the emergency actors |
| Recovery review: is the outcome statement written? | Write it — closure is final; the outcome is the permanent record |

### G.3 Deviation legitimate vs breach

A deviation with authority, a documented reason and a guardian flag is the system working as designed — review it, don't fight it. A breach is: action without the authority, a missing or false reason, a late mandatory decision (a late fast-track approval writes a high-severity breach entry automatically), or an attempt to touch a never-bypass control. Breaches go to the Breach Register and to the Head of Procurement.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a corporate Facilities request (fictional PR/26/00812) runs a routine RFQ. Two guardian-relevant signals occur: an Overrider records a governed dimension override in Draft, and later the buyer recommends a **non-lowest** bidder (better delivery terms), which sends the exception notification to the Guardian role.

**Starting state:** request mid-lifecycle; one flagged override entry; one notification in **"My Notifications"**.

**Your actions:**
1. Open the flagged override entry from the request's Audit button; read the reason: a derivation defect confirmed by Finance, with a configuration fix requested. Adequate — note it reviewed, no concern.
2. On the non-lowest notification: open the award record via the notification; verify the justification exists and is substantive (the system enforced its presence; you assess its quality).
3. The justification cites documented delivery-criticality; comment "reviewed, no concern" on the record.

**BU/event context:** corporate; no event controls.
**Route + why:** RFQ by value band; competitive but below tender rigour — your oversight is the flag review, not the ceremony.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Overrider | Governed override + reason (guardian-flagged) | Guardian | Flag reviewed |
| Buyer | **Recommend** non-lowest + justification → guardian notification | Guardian | Justification reviewed |
| Guardian | Comments "reviewed, no concern" | Award Approver | Award approval proceeds |

**Exception/correction loop:** had the justification been "better vendor" with no substance, you would have flagged concern to the Head of Procurement **before** award approval — commenting, never editing the award.
**Confidentiality & no-conflict:** you read decision evidence, not sealed content; you took no procurement decision.
**Final result:** two clean flag reviews on the permanent record.
**Common mistake + recovery:** treating every flag as an incident. Recovery: flags are the system *showing* you governed exceptions. Review quality and pattern; reserve escalation for missing authority or hollow reasons.

### Example 2 — Event framework call-off (with an emergency)

**Scenario facts:** during a fictional festival's load-in, a generator failure forces an emergency. The requester presses **"Emergency request"** on an event request, a fast track is submitted with justification and evidence, and the Head of Procurement clicks **"Approve & Activate"** within the deadline. The fast track skips the sourcing and tendering stages toward an identified framework vendor (a call-off would have been the route anyway). You are one of two named guardians on the "Event Operations" Guardian Rule, whose acknowledgement mode is "any one guardian".

**Starting state:** fast track Active; your alert Sent, with a 4-working-hour acknowledgement deadline; the activation already wrote a high-severity Exception Register entry.

**Your actions:**
1. Open the alert from **"Guardian Center"** (or the task in "My Role Workspace"). Review: justification (generator failure, safety-adjacent), evidence document attached, expiry set, and a vendor identified for the skipped sourcing stages — the engine required that.
2. Click **"Acknowledge"**. Because the rule's mode is "any one guardian", the obligation is satisfied; your co-guardian's alert remains individually tracked.
3. Watch the skip entries as the skip executes: Sourcing and Tendering are skipped; Budget Check is **not** — it is a protected stage and the engine refuses, so FP&A still clears the funds.
4. After the emergency, someone starts the post-use review. You verify the catch-up actions (retrospective documentation, framework coverage confirmation) are complete — one is still open, so your **"Close Review"** attempt is blocked. You chase the buyer; the action completes.
5. Weeks later the event closes → the recovery review opens automatically, with one reason line for this fast track. With the requester you complete "why it happened" (generator vendor failure), root cause vendor failure, preventable = yes (no redundancy planned), corrective action (redundant power in the next event's plan). Click **"Close Review"** with the outcome.
6. Return to the fast track and now close its post-use review with the outcome.

**BU/event context:** event context — the emergency window, derived from the event's schedule, made the red button available.
**Route + why:** emergency is **not a route**; the underlying supply was framework-covered. The fast track skipped competition stages only — budget, approvals and audit all ran.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | **"Emergency request"** + justification + evidence | Head of Procurement | Fast track pending approval |
| Head of Procurement | **"Approve & Activate"** (within 24h) | Guardians (alert fan-out) | Fast track Active, alerts Sent |
| Guardian (you) | **"Acknowledge"** (recorded) | Fast-Track user | Obligation satisfied (any-one mode) |
| Engine | Skips executed and logged; protected stages refused | FP&A / approvers | Competition skipped, controls kept |
| Guardian (you) | Recovery review reason lines completed → **"Close Review"** | — | Recovery review Closed (final) |
| Guardian (you) | Fast track **"Close Review"** + outcome | — | Fast track Closed |

**Exception/correction loop:** the block on the premature post-use close is the built-in correction loop — closure waits for the catch-up actions and the recovery review.
**Confidentiality & no-conflict:** you were not the fast-track actor (the system would have warned if you were the sole guardian of your own emergency); you altered nothing in the transaction.
**Final result:** a complete, closed exception file: alert → acknowledgement → skips → registers → recovery review → post-use review.
**Common mistake + recovery:** acknowledging a colleague's alert "to be helpful" — the system refuses, and rightly: each guardian's sight is tracked individually. Recovery: each guardian acts on their own alert; if one is away, the rule's membership and acknowledgement mode are the administrator's lever.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a fictional site-infrastructure RFQ re-assesses above the band and escalates to a formal tender with technical and commercial committees. Your oversight file fills up: (a) the weights-deviation flag fires at release; (b) during the bidding blackout, an attempt to reach sealed content is logged against a dual-role user; (c) at the opening ceremony one submission's seal verification fails, and the opening aborts; (d) a blocked no-conflict attempt records the tender releaser trying to run the opening.

**Starting state:** tender in Evaluation, pending a clean re-run of the opening; four guardian-flagged signals to settle.

**Your actions:**
1. **Weights deviation:** compare the release snapshot to the 60/40 policy. The tender was released while the setting still held the pre-set 70/30 — a settings artefact, not misconduct. Route a correction to the System Administrator. Note that the tender's own frozen snapshot governs it from release, so document rather than disturb.
2. **Envelope attempt:** identify the actor — a user holding both technical-evaluator and buyer roles, whose buyer visibility legitimately showed commercial rows; the *attempt* on the evaluator path was blocked and logged. Flag the dual-role setup to the System Administrator for review; no evidence of misconduct.
3. **Seal mismatch:** the ceremony aborted exactly as designed — no content was exposed. Support the investigation: the vendor resubmitted after a portal timeout, and the stale version failed verification. The Bid Opener re-runs against the verified versions. You record the review on the register entry.
4. **Blocked opening attempt:** the releaser tried to execute the opening — blocked and flagged (the preparer never opens). Confirm it was a workflow misunderstanding, comment the review, and remind the tender team of the two-person opening roles (authoriser ≠ executor ≠ preparer).
5. Mark all four reviews complete; escalate only item 2's configuration question.

**BU/event context:** corporate, multi-package, committees under conflict-of-interest and quorum discipline.
**Route + why:** escalated to a formal tender — the rigour (sealed envelopes, ceremony, committees) is exactly what generates your signal set.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Admin | **Release** → weights-deviation flag (settings artefact) | Guardian | Reviewed; settings fix → admin |
| Access rules | Sealed-content attempt blocked + logged | Guardian | Reviewed; dual-role query → admin |
| Bid Opener | Opening aborted on seal mismatch | Guardian / Tender Admin | Re-run on verified seals |
| No-conflict engine | Releaser blocked from the opening | Guardian | Reviewed; coaching note |
| Bid Opener ×2 | Clean two-person opening (each envelope logged) | Committee | Ranking proceeds |

**Exception/correction loop:** the aborted opening is the loop — the system refused to open on unverifiable seals, and the ceremony re-ran cleanly.
**Confidentiality & no-conflict:** at no point did you view envelope content; every disposition happened via comments and register reviews.
**Final result:** four signals settled — one settings fix, one configuration query, two "system worked as designed" confirmations.
**Common mistake + recovery:** demanding the ceremony proceed "since everyone is assembled" after a seal mismatch. Recovery: never — the abort protects the tender's integrity; fix the cause, re-verify, re-run.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| Message (mentions APR-001): only the alerted guardian may acknowledge | Trying to acknowledge a colleague's alert | Each guardian acknowledges their own; if coverage is thin, the administrator adjusts the rule's membership or acknowledgement mode | Guardian / System Administrator | Individual acknowledgement tracking |
| Alert escalated before you saw it | The acknowledgement deadline (normally 4 working hours) passed | Acknowledge now; the escalation stays on record — that is correct; review your alert routing | Guardian | The escalation record |
| **"Close Review"** on the fast track blocked | Open catch-up actions, or the event's recovery review is still open | Complete the actions with their owners; close the recovery review first | Guardian + emergency actors | Catch-up-actions and recovery-review-first gates |
| Recovery review won't close (message mentions ATT-001) | A reason line's "why it happened" is empty | Obtain the after-the-fact explanation from the emergency actors, then close | Guardian | Mandatory per-fast-track explanations |
| Recovery review closed with a wrong outcome | Closure is final — no reopen | Record the correction as a comment on the review and in the next governance review; you cannot edit the closed record | Guardian | Final closure |
| System refuses the Guardian Rule's user list | A named user does not hold the Guardian role, or the count is outside 1–3 | Grant the role via the role assignment screen first, then name the user | System Administrator | Role-membership requirement |
| Weights-deviation flag on every release | The pre-set 70/30 vs the 60/40 policy — a settings artefact | The administrator corrects the setting; historical tenders keep their frozen snapshots | System Administrator | Frozen release snapshots |
| Warning: you would guard your own fast track | You are (or would be) the sole guardian of your own emergency | An independent guardian takes the review; expand the rule's membership | Guardian / System Administrator | Guardian independence |
| You want to stop a running fast track | Guardians observe; they don't block | Flag concern + escalate to the Head of Procurement, who holds the approval/rejection authority | Head of Procurement | Guardian non-interference |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Open alerts in **"Guardian Center"** — any still Sent past half their deadline?
- [ ] New entries in the Exception / Breach registers?
- [ ] Open reviews under "Emergency Recovery Reviews"?
- [ ] Guardian-flagged entries on records you supervise since last review?

### Before-acknowledge checklist
- [ ] Justification read and evidence document opened
- [ ] Skip scope understood (protected stages are excluded by the engine)
- [ ] Vendor identified where sourcing-stage skips apply
- [ ] Concern (if any) written in the comment **before** acknowledging

### Before-close checklist (post-use review / recovery review)
- [ ] All catch-up actions completed (fast track)
- [ ] Recovery review closed before the fast-track review (order matters)
- [ ] Every "why it happened" filled; root cause and corrective action captured (recovery review)
- [ ] Outcome statement written for the permanent record

### Confidentiality / no-conflict checklist
- [ ] No transaction data edited — reviews and comments only
- [ ] Own alerts only; never acknowledge for others
- [ ] Not guarding your own emergency
- [ ] Sealed or commercial content never requested through oversight visibility

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Guardian Rule | Names 1–3 guardians + an acknowledgement mode (any one / lead / all) + an optional deadline override |
| Alert states | Sent → Acknowledged, or Sent → Escalated (deadline passed) |
| Fast Track | Draft → Pending Approval → Active → Expired/Post-Use Review → Closed (or Rejected) |
| Emergency Recovery Review | Open → Closed (final); opens automatically when an event with emergency activity closes |
| Sole-guardian warning | The no-conflict engine warns when a fast-track user is also the sole guardian reviewing it |
| Exception vs Breach register | Governed exceptions (activations, deviations) vs control breaches (for example a late approval decision) |

### Escalation contacts (by role)
- Fast-track authority questions, behavioural concerns, retender → **Head of Procurement**
- Settings artefacts (weights setting, dual-role grants, rule membership) → **System Administrator**
- Historical trace and assurance queries → **Auditor**
- Vendor-caused emergencies / performance follow-up → **Vendor Performance Owner**

### Links
[Fast-Track User](09_fasttrack_user.md) · [Head of Procurement](06_head_of_procurement.md) · [Overrider](22_exception_authority_overrider.md) · [Auditor](24_auditor.md) · [System Administrator](25_system_administrator.md) · [Bid Opener](08_bid_opener.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
