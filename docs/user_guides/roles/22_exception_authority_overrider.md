# BEAST PROC Role Guide — Exception Authority (Overrider)

## A. Guide identity

- **Role name:** Exception Authority (Overrider). The system displays it as **Overrider**.
- **Your access role:** your access role in the system is called **Overrider**. An administrator assigns it.
- **Audience:** the small set of senior users allowed to record a **governed override** — a documented, audited exception to a value or restriction the system worked out on its own.
- **Purpose of this guide:** when an override is legitimate, exactly how to record one, what the system writes on your behalf, and — just as important — what can **never** be overridden.
- **Current-state as of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** "Exception Authority" and "Overrider" are the same role. Do not confuse it with the [Head of Procurement](06_head_of_procurement.md), who approves route deviations, restriction lifts and fast tracks under separate authority. Do not confuse it with the [Fast-Track User](09_fasttrack_user.md), who requests emergency stage skips through the emergency path, not through overrides. Guardian oversight of your work is described in the [Guardian guide](23_guardian_compliance.md).

A defining fact about this role: the Overrider role opens **no extra screens and no extra data**. Your entire authority is a single check the server runs when you record an override. The override service refuses to run unless you hold the Overrider role (or are a system administrator) **and** you give a documented reason.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**. A Business Unit (BU) employee raises a Purchase Request (PR — a request to buy). The request is approved on business merit and funded against an exact budget line. It is then sourced by the route the configuration recommends, competed where policy demands competition, evaluated by committees under sealed-envelope discipline, awarded, contracted where value or duration requires a contract, turned into a Purchase Order (PO), delivered, receipted and closed. Nothing important happens by e-mail or memory. Every decision is taken in the system, attributed to a named user, and written to an audit trail that can only grow — never be edited.

The typical corporate request journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Exception Authority (Overrider) acts across the BEAST PROC journey](published/assets/figures/lifecycle_22.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the correction and exit loops. Stages that do not apply to a route are skipped automatically: a direct purchase, or a call-off under a framework agreement, passes through Tendering, Bidding and Evaluation without stopping. Event-context requests may follow a differently configured journey — your site's settings decide this. Approval authority — who is allowed to approve at each value — is not a stage of its own; the system resolves it at approval time from the approval matrix.

What makes the platform trustworthy is that its rules are **configuration, not habit**. Only the workflow engine can move a record between stages. The approval matrix decides who approves at each value band. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block conflicted actions: a requester can never approve their own request; a tender preparer can never open their own sealed bids. Tasks with deadlines route the work, and documents and notifications travel with every record.

Key vocabulary: the **PR** is the requester's hub document. A **sourcing case** is the buyer's execution record. A **tender** — or RFQ (request for quotation) or RFP (request for proposal) — is the competition. The **award**, **contract**, **PO**, **receipt** and **closeout** complete the chain. A request is either **corporate** (BU) context or **event** context (tied to a festival such as a fictional flagship event) — exactly one per request.

For you specifically: exceptions are a governed, first-class act — not a favour done in a back office. When a system-derived value is genuinely wrong and the normal correction path cannot fix it, the platform provides one sanctioned door: the governed override. It demands your role, your reason, the old and the new value — and it tells the Guardians what you did. Everything else — sealed bids, scores, the audit trail, protected stages — stays shut, even to you.

## C. Role definition

- **Mission:** keep the platform honest under exceptional circumstances. Record legitimate, documented exceptions through the sanctioned override service, so work proceeds **without** anyone editing data outside governance.
- **Authority / decision rights:** you may record an override only where the system provides an override button and your site's settings permit it. Every override requires **all** of: (1) your role — the server checks it, regardless of what menus show; (2) a note of what was overridden; (3) a documented reason — a blank reason is refused with a message (it mentions THR-001) saying an override needs a documented reason; (4) the old and new value where applicable.
- **Required inputs:** the affected record, the business justification (who asked, why the normal path fails), and evidence that the normal correction path was considered.
- **Outputs / evidence:** a permanent row in the **Override Log** — the record, what was overridden, the old and new value, your reason, your identity and a timestamp — plus an automatic alert entry that Guardians review. Override Log rows can never be edited or deleted; trying shows a message (it mentions APR-001) saying the log can only grow.
- **Visibility:** the Overrider role adds no data visibility. You see what your other roles let you see. The Override Log register itself sits in the configuration area and is visible to administrators and auditors — not to Overriders by default. You work from the record you are overriding, not from the register.
- **Restricted information:** an override never grants access. Sealed commercial envelopes, evaluation scores in progress and confidential internal rate cards stay invisible to you unless another role you hold allows them.
- **Never-do actions:** never edit a record's stage directly — only the workflow engine moves records, and the system refuses a direct edit; never bypass a sealed-bid, scoring or conflict-of-interest control; never override "as admin" to avoid documenting a reason; never approve anything by e-mail or on someone's behalf.
- **No-conflict boundaries:** the override check is deliberately simple and self-contained, because it must work on any record. The compensating control is Guardian oversight: every override alerts the Guardians, and Guardians review the Override Log and the audit trail.
- **Upstream handoffs:** requesters, buyers or FP&A escalate to you when a derived value is wrong and the governed correction paths (return for correction, governed reclassification, configuration change) cannot fix it.
- **Downstream handoffs:** the [Guardian](23_guardian_compliance.md) reviews the flagged entry; the [Auditor](24_auditor.md) can trace it forever; the record's normal owner continues the lifecycle.
- **Delegation/backup:** there is no override-specific delegation. For backup coverage, an administrator grants the role to another user through the role assignment screen — the grant itself is audited.

> **Control note:** seeing a screen or button is not authorisation. Even if a button is visible to you, the server re-checks your role and your reason before anything happens. And hiding the button from others protects nothing on its own — the server check does.

## D. My work and navigation

Work does not queue for this role: overrides are demand-driven. You will usually be pulled in by a task, a comment or a direct request from the record owner.

1. **"My Role Workspace"** (BEAST PROC root menu) — tasks assigned or escalated to you appear here, with **Claim** and **Complete** buttons.
2. **"My Notifications"** — your in-app notifications.
3. **The affected record itself** — today the override button lives on the Purchase Request line: the line icon **"Override Dimension (governed)"**, which opens the **"Override Financial Dimension"** window with an **"Apply Override"** button.
4. **Override Log register** — in the configuration area, visible to administrators and auditors. If you need to review your own past overrides and cannot see this menu, ask an administrator, or use the Audit button on the record itself.

The override service is generic — it can describe a stage skip, an approver substitution, a field value or a gate bypass — but each use needs a button the system actually provides. Today, the financial-dimension override (and the governed line GL correction, which records through the same service) are the overrides wired into the system. Do not expect a generic "override anything" button.

Finding a record: use the **Purchase Requests** list, or the global search on the **Command Center** page (under Reporting).

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Draft / Returned | A system-derived financial dimension on a request line is wrong and the requester cannot correct it through normal entry | Record a governed dimension override via **"Override Dimension (governed)"** | Your site's settings permit dimension overrides; the value is genuinely system-derived (not typed by a person); reason documented | Override Log row + Guardian alert | Requester continues to **Submit** | If settings forbid the override: route to a configuration change instead | None fixed; act promptly so the request is not blocked |
| Submitted → Budget Check | FP&A or the approver flags a derived value that blocks clearance and cannot be reclassified | Assess; prefer FP&A's governed correction paths (Correct GL / Correct Dims / reclassification); override only if those cannot apply | Same as above | Same | FP&A / approver | Return the request to the requester if the data itself is wrong | None fixed |
| Sourcing → Evaluation | Someone asks you to "unblock" a gate (sealed envelope, score, protected stage) | **Refuse** and redirect to the governed alternative (retender, moderation, fast track) | Confirm the target is on the never-override list (§F.3) | A comment on the record documenting the refusal and redirect | Record owner / Head of Procurement | n/a | Escalate pressure to the Guardian |
| Award → Closed | Rare governed exceptions surfaced by system flows (e.g. governed GL corrections recorded through the override service) | Record only through the button the system provides, with a reason | Authority + reason + old/new value | Override Log + audit entry | Record owner | n/a | None fixed |

**Not applicable stages:** you own no lifecycle stage. Business Review, Tendering, Bidding, Evaluation, Contract, Purchase Order, Delivery and Closed never *require* an Overrider action; the rows above describe the exceptional pulls only.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Exceptions are fast but never dark: guardian alerts and an append-only audit trail](published/assets/figures/fig_oversight.svg)

*Figure — Exceptions are fast but never dark: guardian alerts and an audit trail that can only grow.*


### F.1 Record a governed financial-dimension override (request line)

1. **Trigger:** a requester, buyer or FP&A reviewer reports that a **system-derived** dimension value on a request line is wrong (for example, a defaulted cost centre that does not match reality), and normal data entry cannot change it. Remember: ordinary data entry by the requester in Draft is *not* an override — only changing a system-derived value is.
2. **Where:** open the request (from the **Purchase Requests** list or a link from the requester), open the affected line, and click the line icon **"Override Dimension (governed)"**.
3. **What to review before acting:**
   - Is the value genuinely derived — from a dimension rule, a catalogue item or a GL (general ledger) account default — rather than typed by a person? The system never silently overwrites a human-entered value, and neither should you: its owner corrects it.
   - Could a governed correction do the job instead — a targeted return to the requester, FP&A's **"Correct GL"** / **"Correct Dims"** clearance actions, or a fix to the dimension defaults in configuration? Prefer those: they fix the cause, not the symptom.
   - Do your site's settings permit the override? The workflow route must allow dimension overrides; the standard setting allows them, but your site may differ — check with your administrator.
4. **Control checks the system performs for you:** it checks you hold the Overrider role (or are an administrator) — otherwise it shows a message (it mentions APR-001) saying an override needs the Overrider role. It checks your reason is not blank — otherwise it shows a message (it mentions THR-001) saying an override needs a documented reason.
5. **Exact action:** in the **"Override Financial Dimension"** window, enter the new value and a full reason (who requested it, why the derived value is wrong, why no correction path applies), then click **"Apply Override"**.
6. **System result + audit:** the dimension value changes. A permanent Override Log row is written (record, what was overridden, old value, new value, reason, you, timestamp), and a Guardian alert entry is logged on the record. Guardians will see it.
7. **Next owner:** the requester (or whoever owns the record's current stage) continues the normal flow.
8. **Correction/refusal:** if the window blocks because your site's settings forbid the override, do **not** look for another door. Hand the case to an administrator as a configuration-change request, or to FP&A for a governed reclassification.
9. **Done when** the line shows the corrected value, the Override Log row exists, and the record owner knows they can proceed.

### F.2 Handle a request to override something else

1. **Trigger:** anyone asks you to "override", "force through" or "unblock" something the system provides no override button for — a stage gate, an approval, a sealed envelope, a score.
2. **Where:** the record in question, plus this guide's §G table.
3. **What to review:** identify what actually blocks them. Every block in BEAST PROC shows a message with a reason, a required action and an owner. The required action in the message is almost always the right path.
4. **Decision:** if the block is on the never-override list (§F.3), refuse. If a governed alternative exists — a fast track for genuine emergencies, a retender by the Head of Procurement, moderation for a wrong score, a budget transfer for a shortfall, a configuration change for a wrong rule — redirect to it and name the owning role.
5. **Exact action:** record your assessment as a comment on the record, so the redirect is traceable. Do not make ad-hoc data edits. Even where your other roles would technically let you write, an undocumented edit is an ungoverned change and will surface in audit.
6. **System result:** no override row — and that is the correct outcome.
7. **Next owner:** the role you redirected to.
8. **Escalation:** if you are pressured to bypass a control, flag it to a Guardian. Guardian review of exceptional activity is the standing compensating control.
9. **Done when** the requesting party knows the governed path and its owner.

### F.3 What can NEVER be overridden

These are protected by design, with **no configuration bypass and no override path** — refuse every request that touches them:

- **Sealed-envelope separation** — technical evaluators never see commercial content before the technical lock; even attempts to look are recorded.
- **The preparer never opens** — the person who released a tender can never open its sealed bids; opening also needs two different people (one authorises, another executes).
- **Non-qualified bidders' commercial envelopes stay sealed forever.**
- **Committee discipline** — at least 3 voting members, and conflict-of-interest declarations before anyone gets access.
- **Scores cannot be changed once saved** — the only change path is moderation, requested by the chair and resolved by the original evaluator.
- **Policy floors can be raised, never lowered** (for example the 70/100 technical pass floor).
- **The audit trail, timeline and Override Log can only grow** — even administrators cannot edit or delete entries.
- **Record stages** — only the workflow engine moves them; the system refuses a direct edit.
- **Protected workflow stages** — cannot be skipped, even by an approved emergency fast track.
- **The requester-never-approves rule and the other blocking no-conflict rules** — the no-conflict engine always runs. Administrators can tune the rules in configuration, but the engine cannot be switched off. (Rule tuning is a governed configuration act — see the [System Administrator guide](25_system_administrator.md).)

## G. Decision guide

### G.1 Override, correct, reconfigure or refuse?

| Situation | Decision | Why |
|---|---|---|
| Derived dimension value wrong on one record; settings permit an override | **Override** (F.1) with a full reason | The sanctioned purpose of the role |
| Value wrong because the requester typed it wrong | **Return for correction** (the record owner fixes it) | Human-entered values are corrected by their owner, not overridden |
| The same derived value is wrong on *every* record | **Configuration change** (dimension registry / GL account defaults, via the System Administrator) | Fix the cause once; overrides are per-record symptoms |
| Budget shortfall or "no exact budget line" verdict | **Redirect to FP&A** — transfer, create the destination line, correct dimensions | Budget has its own governed remedy set |
| "Skip the tender, it's urgent" | **Redirect to Fast Track** (the emergency path — approved by the Head of Procurement, supervised by Guardians) | Emergency is a governed exception, never an override — and even a fast track cannot skip protected stages |
| "Reopen the sealed bids / show me the prices" | **Refuse** | Never-override list (§F.3) |
| "Change that evaluator's score" | **Refuse**; redirect the chair to request moderation | Scores cannot be changed once saved |
| "Approve it for him, he's on leave" | **Refuse**; use the standing delegate arrangement or the per-decision **"Delegate this decision"** window | Approvals are tied to the named person; delegation is the governed substitute |

### G.2 Is the reason good enough?

A reason that will survive audit states: *what* was wrong, *who* verified it, *why* the normal path failed, and *what* the new value is based on. "Requested by manager" is not a reason. This is: "Cost centre derived from GL account default 640210 refers to the closed venue project; Finance (fictional J. Analyst) confirmed the active cost centre is CC-EVENTS-02; reclassification unavailable because the line is not yet reserved."

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Marketing BU raises a corporate request for promotional print (fictional PR/26/00901, two lines, RFQ-band value). The GL account default derives cost centre "CC-MKT-OLD" onto line 2 — a cost centre Finance retired last quarter. The requester cannot change it: the value is system-derived.

**Starting state:** request in Draft, line 2 carrying the wrong derived cost centre.

**Your actions:**
1. Confirm with the requester and an FP&A contact that the value is derived and factually wrong (screenshot of the GL account default, Finance's confirmation).
2. Check that a configuration fix is queued: the administrator will correct the GL account default, but today's request cannot wait. One-record symptom, with the cause being fixed — a legitimate override.
3. Open PR/26/00901 → line 2 → **"Override Dimension (governed)"** → the **"Override Financial Dimension"** window.
4. New value: CC-MKT-02. Reason: derived cost centre retired; confirmed by Finance; correction of the GL account default requested separately (reference the master-data request).
5. Click **"Apply Override"**.

**BU/event context:** corporate; no event controls run.
**Route + why:** RFQ by value band — untouched by your action; the override concerns financial coding only.
**Input/output artifacts:** Finance confirmation (input); Override Log row + Guardian alert entry (output).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Reports blocked line, evidence of wrong derivation | Overrider | Request still in Draft |
| Overrider | **Apply Override** + reason → Override Log + Guardian alert | Requester | Line corrected, request still in Draft |
| Requester | **Submit** | Business Approver | Submitted |
| Guardian | Reviews the flagged override | — | No concern raised |

**Exception/correction loop:** your first attempt is refused — the message (it mentions THR-001) says an override needs a documented reason, because you left the reason blank while gathering the Finance reference. You complete the reason and re-apply. The failed attempt wrote nothing.
**Confidentiality & no-conflict:** you saw only the request line's coding — no vendor or price data. The override is attributed to you personally, not to "the system".
**Final result:** the request proceeds; the Guardian saw exactly one flagged override with a complete reason.
**Common mistake + recovery:** overriding a value the requester *typed*. Correct recovery: don't — ask the requester to fix their own entry in Draft, or have the approver return the request with instructions.

### Example 2 — Event framework call-off

**Scenario facts:** during the build-up of a fictional festival, an event-context request calls off cleaning services under an active framework agreement (MSA — a master services agreement). The Event dimension derives correctly, but a derived sub-dimension default points at last year's sub-event structure. FP&A cannot clear the line: the budget verdict says there is no exact budget line for this coding.

**Starting state:** request in Budget Check; FP&A's per-line clearance workspace shows the line blocked.

**Your actions:**
1. **First, do nothing.** FP&A owns the budget remedies: **"Correct GL"**, **"Correct Dims"**, **"Request Budget Transfer…"**, create the destination line. Confirm with FP&A that they attempted "Correct Dims" and it cannot apply here, because the value comes from configuration, not from a per-line entry. Only then is an override in scope.
2. Verify the workflow route in force allows dimension overrides — your site's settings decide this. If the route forbids it, hand the case to the System Administrator as a configuration change and stop.
3. The route allows it: open the request line → **"Override Dimension (governed)"** → set the current-year sub-event value → write the reason (FP&A verdict quoted, the configuration source explained, FP&A contact named) → **"Apply Override"**.
4. Tell FP&A to click **"Refresh Rows"** in the clearance workspace and re-clear.

**BU/event context:** event context — the Event dimension is mandatory and the request carries event controls (the operational addendum obligation belongs to the tender path, not to your action).
**Route + why:** framework call-off — active framework coverage wins the route assessment. The call-off skips competition only; budget clearance and approval authority still apply, which is exactly why the blocked dimension mattered.
**Input/output artifacts:** FP&A's blocked-verdict text (input); Override Log row + Guardian alert; a re-run clearance producing a cleared reservation (downstream output).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| FP&A | Blocked verdict "no exact budget line", remedies exhausted | Overrider | Request in Budget Check, line blocked |
| Overrider | Governed dimension override + reason | FP&A | Line coding corrected |
| FP&A | **Refresh Rows** → clear → reservation cleared | Approval chain | Budget Check approval proceeds |
| Buyer | Executes the call-off after Approved | PO Issuer | Call-off confirmed, draft PO control |

**Exception/correction loop:** had the route forbidden the override, the correct loop is: the administrator fixes the per-GL dimension row through a new configuration version (one person makes the change, a different person approves it), and FP&A re-runs the derivation — slower, but it repairs every future request.
**Confidentiality & no-conflict:** you never saw framework pricing or internal rate cards; the override touched a coding value only. FP&A — not you — performs the clearance; a no-conflict rule keeps requesters away from clearing their own requests, and your override does not touch that control.
**Final result:** call-off executed on a correct financial coding; one Guardian-flagged override on record.
**Common mistake + recovery:** overriding *before* FP&A exhausts the clearance remedies. Recovery: none needed if caught early — withdraw from the case and let FP&A run "Correct Dims". If you already overrode, the log row stands (it can only grow) — add a comment noting the preferred path for next time.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a fictional stage-infrastructure requirement starts as an RFQ, is re-assessed above the RFP band, and escalates to a formal tender with technical and commercial committees, sealed envelopes and a two-person opening ceremony. After the technical lock, vendor "NorthBuild" scores 64/100 — below the 70 floor — and is not confirmed as qualified. The buyer's director asks you to "override the qualification so we can at least see NorthBuild's price".

**Starting state:** tender in Evaluation; technical scores locked; the qualified list confirmed without NorthBuild; opening ceremony pending.

**Your actions:**
1. Identify what is being asked: opening a **non-qualified bidder's commercial envelope**. That is on the never-override list — non-qualified commercial envelopes stay sealed **forever**, and the opening ceremony itself would refuse to run if the opening set differed from the confirmed qualified list, alerting the Guardians.
2. **Refuse**, in writing, on the record: state the rule, and that no role — Overrider or administrator — has a bypass.
3. Redirect to the governed alternatives, each with its owner: if the requirement was mis-specified, the Head of Procurement can **"Retender"** (a governed restart with full lineage); if a score is believed wrong, the Committee Chair can request **moderation**, resolved only by the original evaluator; if the concern is market price levels, the buyer can open a best-and-final-offer round with the qualified bidders.
4. Flag the pressure to a Guardian — an attempted circumvention of envelope discipline is exactly what Guardian oversight exists for.
5. Separately, a *legitimate* override does arise in the same case: one request line needs a governed GL correction before the award can proceed, and that correction flow records through the override service with your reason. You perform that one properly (reason, old and new value).

**BU/event context:** corporate, multi-package; committees constituted with conflict-of-interest declarations; envelope separation in force.
**Route + why:** escalated to a formal tender/RFP — the value band re-assessment on the sourcing case drives the competitive route, sealed envelopes and committees.
**Input/output artifacts:** the director's request (input); your written refusal + Guardian flag; one legitimate override log row for the GL correction (output).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer's director | Request to unseal a non-qualified bid | Overrider | No change |
| Overrider | Written refusal citing the sealed-forever rule; Guardian flagged | Guardian / Head of Procurement | No change — control held |
| Overrider | Governed GL correction with reason (legitimate) | Buyer | Award readiness unblocked |
| Bid Opener ×2 | **Authorize Opening**, then **Open Commercial Envelopes** (qualified set only) | Committee | Ranking computed |

**Exception/correction loop:** the refusal *is* the loop — the case proceeds correctly without the demanded exception. NorthBuild's envelope remains sealed permanently.
**Confidentiality & no-conflict:** you never viewed any envelope content; the two-person opening control (authoriser ≠ executor ≠ preparer) stayed intact; your one legitimate override was reasoned and flagged.
**Final result:** award recommended from qualified bidders; the audit trail shows one refusal and one clean override.
**Common mistake + recovery:** treating administrator access as an override path ("admin can write anything"). Recovery: it cannot — envelope discipline, the grow-only logs and the opening ceremony's server checks bind administrators too; an admin attempt would be blocked or permanently visible. Route the business problem to its governed owner instead.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| Message (mentions APR-001): an override needs the Overrider role | The acting user lacks the role (a visible menu misled them) | Route the override to an authorised Overrider; or have an administrator grant the role through the role assignment screen (audited) | System Administrator | The role check itself |
| Message (mentions THR-001): an override needs a documented reason | Blank reason | Write the full reason and re-apply | Overrider | Reason requirement |
| The dimension override window refuses | Your site's route settings disallow dimension overrides | Configuration change (new version, made by one person and approved by another) or FP&A reclassification | System Administrator / FP&A | Do not hunt for an unwired edit path |
| Message (mentions APR-001) when editing the Override Log | The log can only grow, by design | Record a *new* override if a prior one was wrong; the old row stands as evidence | Overrider | Grow-only log |
| Message (mentions APR-001) on a direct stage edit | Only the workflow engine moves records | Use the record's own buttons; for stuck stages, the stage owner advances, or a governed fast track skips | Stage owner / Fast-Track User | Engine-only stage moves; protected stages |
| Asked to override a budget verdict | Misrouted request — budget has its own remedies | FP&A clearance workspace: Reserve / Correct GL / Correct Dims / Create Line / Transfer | Budget Approver (FP&A) | Exact budget-line matching |
| Asked to override vendor qualification | Misrouted — qualification is a vendor-master control | The buyer runs qualification; restrictions lift only by Head of Procurement decision | Buyer / Head of Procurement | Qualification gate |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Is the value **system-derived** (not typed by a person)?
- [ ] Has the normal correction path (return / correct / reclassify / reconfigure) been attempted or ruled out?
- [ ] Is this a one-record symptom (override) or a systemic defect (configuration change)?
- [ ] Is the target on the never-override list (§F.3)? If yes — refuse now.

### Before-apply checklist
- [ ] Reason states what was wrong, who verified it, why normal paths failed, and the basis of the new value
- [ ] Old and new values captured
- [ ] Your site's settings permit this override (check with your administrator if unsure)
- [ ] The record owner knows an override is being recorded

### Handoff checklist
- [ ] Record owner told to proceed (and which button is next)
- [ ] FP&A told to **"Refresh Rows"** if clearance was involved
- [ ] Configuration-change request raised where the cause is systemic
- [ ] Refusals documented on the record with the governed alternative named

### Confidentiality / no-conflict checklist
- [ ] No sealed or commercial content viewed or requested
- [ ] Override attributed to you personally (never shared logins)
- [ ] Guardian visibility accepted as normal — never ask for a flag to be suppressed
- [ ] Pressure to bypass a control reported to a Guardian

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Governed override | A documented exception recorded through the override service — role + reason + grow-only log + Guardian alert |
| Guardian alert | The automatic entry Guardians review for every override |
| APR-001 (in a message) | The system refused: wrong role, wrong stage, or an attempt to edit a grow-only log |
| THR-001 (in a message) | The system refused: a required justification is missing — here, the override reason |
| Protected stage | A workflow stage that cannot be skipped, even by a fast track |
| Fast Track | The governed *emergency* path — stage skipping approved by the Head of Procurement; not an override |

### Escalation contacts (by role)
- Systemic configuration defects → **System Administrator**
- Route/tender exceptions, retender, restriction lifts → **Head of Procurement**
- Budget verdicts and reclassification → **Budget Approver (FP&A)**
- Score disputes → **Committee Chair** (moderation request)
- Pressure to bypass controls → **Guardian**

### Links
[Guardian (Compliance Oversight)](23_guardian_compliance.md) · [Auditor](24_auditor.md) · [System Administrator](25_system_administrator.md) · [Head of Procurement](06_head_of_procurement.md) · [Budget Approver (FP&A)](03_budget_approver_fpa.md) · [Fast-Track User](09_fasttrack_user.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
