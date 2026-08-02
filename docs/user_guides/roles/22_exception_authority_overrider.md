# BEAST PROC Role Guide — Exception Authority (Overrider)

## A. Guide identity

- **Role name:** Exception Authority (Overrider). System display name: **Overrider**.
- **System group:** `beast_proc_core.group_role_overrider` (implies `beast_proc_core.group_beast_user`). **[Current]**
- **Audience:** the small set of senior users authorised to record a **governed override** — a documented, audited exception to a system-derived value or restriction.
- **Purpose of this guide:** explain when an override is legitimate, exactly how to record one, what the system writes on your behalf, and — just as important — what can **never** be overridden.
- **Current-state as of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** "Exception Authority" and "Overrider" are the same role. Do not confuse it with the [Head of Procurement](06_head_of_procurement.md) (who approves route deviations, restriction lifts and fast tracks under separate authority keys) or with the [Fast-Track User](09_fasttrack_user.md) (who requests emergency stage skips through the Emergency Procurement Authorization, not through overrides). Guardian oversight of your work is described in the [Guardian guide](23_guardian_compliance.md).

A defining fact about this role: the Overrider group has **no access-control rows of its own** — it grants no extra screens and no extra data. Your entire authority is a single server-side Python gate: the governed-override service `beast.override.log.record()`, which refuses to run unless the acting user holds the Overrider role (or is a BEAST administrator) **and** supplies a documented reason. **[Current]**

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**: a Business Unit (BU) employee raises a Purchase Request (PR), the request is approved on business merit, funded against an exact budget line, sourced by the route the configuration recommends, competed where policy demands competition, evaluated by committees under sealed-envelope discipline, awarded, contracted where value or duration requires a contract, turned into a Purchase Order (PO), delivered, receipted and closed. Nothing important happens by e-mail or memory — every decision is taken in the system, attributed to a named user, and written to an append-only audit trail.

The typical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as the correction and exit loops. Route-dependent stages are skipped automatically: a direct or framework call-off purchase passes through tendering/bidding/evaluation without stopping, and event-context PRs may run a differently configured workflow **[Configuration-dependent]**. Delegation of Authority (DoA) is not a stage of its own — it is resolved at approval time by the Approval Matrix.

What makes the platform trustworthy is that its rules are **configuration, not habit**: a workflow engine is the only thing allowed to move a record between states; an approval matrix decides who approves at each value band; a Segregation of Duties (SoD) engine blocks conflicted actions (a requester can never approve their own request; a tender preparer can never open their own sealed bids); tasks with SLAs route the work; documents and notifications ride along with every record.

Key vocabulary: the **PR** is the requester's hub document; a **sourcing case** is the buyer's execution record; a **tender** (or RFQ/RFP) is the competition; the **award**, **contract**, **PO**, **receipt** and **closeout** complete the chain. A request is either **corporate** (BU) context or **event** context (tied to a festival such as a fictional flagship event) — exactly one per request.

For you specifically, BEAST PROC's design means exceptions are a first-class, governed object — not a favour done in a back office. When a system-derived value is genuinely wrong and the normal correction path cannot fix it, the platform provides one sanctioned door: the governed override. It demands your role, your reason, the old and the new value, and it tells the Guardians what you did. Everything else — sealed bids, scores, the audit trail, protected stages — stays shut, even to you.

## C. Role definition

- **Mission:** keep the platform honest under exceptional circumstances — record legitimate, documented exceptions through the sanctioned override service so that work can proceed **without** anyone editing data outside governance.
- **Authority / decision rights:** you may execute a governed override where a wired override surface exists and configuration permits it. Every override requires **all** of: (1) your role (checked server-side, not by menu visibility), (2) an explicit action code (what was overridden), (3) a documented reason — a blank reason is refused with error THR-001, (4) the old and new value where applicable. **[Current]**
- **Required inputs:** the affected record, the business justification (who asked, why the normal path fails), and evidence that the normal correction path was considered.
- **Outputs / evidence:** an **append-only** row in the Override Log (`beast.override.log`) carrying model, record, action code, old/new value, reason, your identity and a timestamp — plus a **guardian-flagged `OVERRIDE` audit event**. Override log rows can never be edited or deleted; attempting either raises APR-001 ("the override log is append-only"). **[Current]**
- **Visibility:** the Overrider group adds no data visibility. You see what your other roles let you see. The Override Log register menu itself sits under **Configuration ▸ Platform & Integrations ▸ "Override Log"**, which is visible to administrators and auditors — not to the Overrider group by default **[Current]**; you work from the record you are overriding, not from the register.
- **Restricted information:** an override never grants access. Sealed commercial envelopes, evaluation scores in progress and confidential internal rate cards remain invisible to you unless another role you hold allows them.
- **Never-do actions:** never edit a record's state (the workflow engine is the sole state mutator — direct state writes raise APR-001); never bypass a sealed-bid, scoring or COI control; never override "as admin" to avoid documenting a reason; never approve anything by e-mail or on someone's behalf.
- **SoD boundaries:** the override gate is deliberately explicit — it is one of the few gates *not* routed through the configurable authority resolver, because it must work on arbitrary records **[Current]**. Guardian oversight is the compensating control: every override is guardian-flagged, and Guardians review the Override Log and audit trail.
- **Upstream handoffs:** requesters, buyers or FP&A escalate to you when a derived value is wrong and the governed correction paths (return for correction, governed reclassification, configuration change) cannot fix it.
- **Downstream handoffs:** the [Guardian](23_guardian_compliance.md) reviews the flagged event; the [Auditor](24_auditor.md) can trace it forever; the record's normal owner continues the lifecycle.
- **Delegation/backup:** there is no override-specific delegation mechanism. Backup coverage is achieved by granting the role to another user via the role assignment register (ZROL01) — a granted assignment is itself audited. **[Current]**

> **Control note:** Menu visibility is not authorisation. Even if a screen or button is visible to you, the server re-checks the Overrider role and the reason inside `beast.override.log.record()`. Conversely, hiding the button from others does not protect anything — the Python gate does.

## D. My work and navigation

Work does not queue for this role: overrides are demand-driven. You will typically be pulled in by a task, a comment or a direct request from the record owner.

1. **"My Role Workspace"** (BEAST PROC root menu) — tasks assigned or escalated to you appear here with **Claim** / **Complete** buttons. **[Current]**
2. **"My Notifications"** — in-app notifications from the notification rule engine. **[Current]**
3. **The affected record itself** — the wired override surface today is on the Purchase Request line: the line icon button **"Override Dimension (governed)"**, which opens the wizard **"Override Financial Dimension"** with an **"Apply Override"** button. **[Current]**
4. **Override Log register** — under **Configuration ▸ Platform & Integrations**, visible to administrators and auditors. If you need to review your own past overrides and cannot see this menu, ask an administrator or work from the record's Audit stat button. **[Current]**

The override service itself is generic — its action code can describe a stage skip, an approver substitution, a field value or a gate bypass — but each use needs a wired surface or a sanctioned system caller. The financial-dimension override (and the governed line-GL correction flow, which records through the same service) are the production-wired surfaces evidenced today; do not expect a generic "override anything" button. **[Current]**

Finding a record: use **"Purchase Requests (ZPR04)"** or the global search on the **Command Center** page (Reporting ▸ "Command Center (ZHOME)").

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| draft / returned | A system-derived financial dimension on a PR line is wrong and the requester cannot correct it through normal entry | Record a governed dimension override via **"Override Dimension (governed)"** | Route/config permits dimension override; value genuinely derived (not user-entered); reason documented | Override Log row + guardian-flagged `OVERRIDE` audit | Requester continues to **Submit** | If config forbids override: route to configuration change instead | None fixed; act promptly so the PR is not blocked |
| submitted → budget_check | FP&A or the approver flags a derived value that blocks clearance and cannot be reclassified | Assess; prefer the governed correction paths (Correct GL / Correct Dims / reclassification) owned by FP&A; override only if those cannot apply | Same as above | Same | FP&A / approver | Return the request to the requester if the data itself is wrong | None fixed |
| sourcing → evaluation | Someone asks you to "unblock" a gate (sealed envelope, score, protected stage) | **Refuse** and redirect to the governed alternative (retender, moderation, fast track) | Confirm the target is on the never-override list (§G) | A comment on the record documenting the refusal and redirect | Record owner / Head of Procurement | n/a | Escalate pressure to the Guardian |
| awarded → closed | Rare governed exceptions surfaced by system flows (e.g. governed GL corrections recorded through the override service) | Record only through the wired surface, with reason | Authority + reason + old/new value | Override Log + audit | Record owner | n/a | None fixed |

**Not applicable stages:** you own no lifecycle stage. `business_review`, `tendering`, `bidding`, `evaluation`, `contracted`, `po_issued`, `delivered`, `closed` never *require* an Overrider action; rows above describe the exceptional pulls only.

## F. Step-by-step operating guide

### F.1 Record a governed financial-dimension override (PR line)

1. **Trigger:** a requester, buyer or FP&A reviewer reports that a **system-derived** dimension value on a PR line is wrong (for example, a defaulted cost centre that does not match reality), and normal data entry cannot change it. Remember: ordinary draft data entry by the requester is *not* an override — only changing a system-derived value is. **[Current]**
2. **Where:** open the PR (**"Purchase Requests (ZPR04)"** or a link from the requester), open the affected line, and click the line icon **"Override Dimension (governed)"**.
3. **What to review before acting:**
   - Is the value genuinely derived (from the dimension rule engine, a catalogue item or a GL default) rather than typed by a person? A human-entered value is never overwritten by the system and should be corrected by its owner, not overridden. **[Current]**
   - Could a governed correction do the job instead — a targeted return to the requester, FP&A's **"Correct GL"** / **"Correct Dims"** clearance actions, or a configuration fix to the dimension defaults? Prefer those: they fix the cause, not the symptom.
   - Does configuration permit the override? Dimension overrides require the workflow route to allow dimension override, or the global parameter default which ships permissive. **[Configuration-dependent]**
4. **Control checks the system performs for you:** Overrider role (or administrator) — otherwise APR-001 "Overriding a system restriction requires the Overrider role"; a non-blank reason — otherwise THR-001 "An override requires a documented reason". **[Current]**
5. **Exact action:** in the wizard **"Override Financial Dimension"**, enter the new value and a full reason (who requested it, why the derived value is wrong, why no correction path applies), then click **"Apply Override"**.
6. **System result + audit:** the dimension value changes; an append-only Override Log row is written (model, record, action code, old value, new value, reason, you, timestamp); a guardian-flagged `OVERRIDE` audit event is logged on the record. Guardians will see it. **[Current]**
7. **Next owner:** the requester (or whoever owns the record's current stage) continues the normal flow.
8. **Correction/refusal:** if the wizard blocks because configuration forbids the override, do **not** look for another door — hand the case to an administrator as a configuration-change request, or to FP&A for a governed reclassification.
9. **Done when** the line shows the corrected value, the Override Log row exists, and the record owner has been told they can proceed.

### F.2 Handle a request to override something else

1. **Trigger:** anyone asks you to "override", "force through" or "unblock" something that is not a wired override surface — a stage gate, an approval, a sealed envelope, a score.
2. **Where:** the record in question, plus this guide's §G table.
3. **What to review:** identify what actually blocks them. Every BEAST PROC block names an error code, a reason, a required action and an owner (BUD-001, FD-001, APR-001, TND-001, THR-001, QUO-001 …). The required action in the error message is almost always the right path. **[Current]**
4. **Decision:** if the block is on the never-override list (§G), refuse. If a governed alternative exists (fast track for genuine emergencies, retender by the Head of Procurement, moderation for a wrong score, a budget transfer for a shortfall, a configuration version for a wrong rule), redirect to it and name the owning role.
5. **Exact action:** record your assessment as a comment on the record so the redirect is traceable. Do not perform ad-hoc data edits — even where your other roles' permissions would technically allow a write, an undocumented edit is an ungoverned change and will surface in audit.
6. **System result:** no override row — and that is the correct outcome.
7. **Next owner:** the role you redirected to.
8. **Escalation:** if you are pressured to bypass a control, flag it to a Guardian; guardian review of exceptional activity is the standing compensating control.
9. **Done when** the requesting party knows the governed path and its owner.

### F.3 What can NEVER be overridden

These are protected invariants with **no configuration bypass and no override path** — refuse every request that touches them: **[Current]**

- **Sealed-envelope separation** — technical evaluators never see commercial content before the technical lock; access attempts are themselves audited.
- **Preparer-never-opens (SOD-02)** — the tender releaser can never open its sealed bids; opening also requires dual control (authorizer ≠ executor).
- **Non-qualified bidders' commercial envelopes stay sealed forever.**
- **Quorum (≥3) and COI declarations before committee access.**
- **Score immutability** — the only change path is chair-requested moderation resolved by the original evaluator.
- **Policy floors can be raised, never lowered** (e.g. the 70/100 technical pass floor).
- **The audit trail, timeline and Override Log are append-only** — even for administrators.
- **Record states** — only the workflow engine writes them; a direct state edit raises APR-001.
- **Protected workflow stages** — cannot be skipped, even by an approved emergency Fast Track.
- **Requester-approves-own-request and the other blocking SoD rules** — the SoD engine always runs; rules can be tuned in configuration, but the engine cannot be switched off. **[Current]** (Rule tuning is a governed configuration act — see the [System Administrator guide](25_system_administrator.md).)

## G. Decision guide

### G.1 Override, correct, reconfigure or refuse?

| Situation | Decision | Why |
|---|---|---|
| Derived dimension value wrong on one record; config permits override | **Override** (F.1) with full reason | The sanctioned purpose of the role |
| Value wrong because the requester typed it wrong | **Return for correction** (record owner fixes it) | Human-entered values are corrected by their owner, not overridden |
| The same derived value is wrong on *every* record | **Configuration change** (dimension registry / GL Account Defaults, via the System Administrator) | Fix the cause once; overrides are per-record symptoms |
| Budget shortfall or "no exact budget line" verdict | **Redirect to FP&A** — transfer, materialize destination, correct dims | Budget has its own governed remedy set (BUD-001 verdicts) |
| "Skip the tender, it's urgent" | **Redirect to Fast Track** (Emergency Procurement Authorization, HoP-approved, guardian-supervised) | Emergency is a governed exception, never an override — and even Fast Track cannot skip protected stages |
| "Reopen the sealed bids / show me the prices" | **Refuse** | Never-override list (§F.3) |
| "Change that evaluator's score" | **Refuse**; redirect the chair to request moderation | Score immutability; SOD-04 |
| "Approve it for him, he's on leave" | **Refuse**; use the standing DoA delegate or the per-decision **"Delegate this decision"** wizard | Approvals are identity-bound; delegation is the governed substitute |

### G.2 Is the reason good enough?

A reason that will survive audit states: *what* was wrong, *who* verified it, *why* the normal path failed, and *what* the new value is based on. "Requested by manager" is not a reason; "Cost centre derived from GL default 640210 refers to the closed venue project; Finance (fictional J. Analyst) confirmed the active cost centre is CC-EVENTS-02; reclassification unavailable because the line is not yet reserved" is.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Marketing BU raises a corporate PR for promotional print (fictional PR/26/00901, two lines, RFQ-band value). The GL default derives cost centre "CC-MKT-OLD" onto line 2 — a cost centre Finance retired last quarter. The requester cannot change it: the value is system-derived.

**Starting state:** PR in `draft`, line 2 carrying the wrong derived cost centre.

**Your actions:**
1. Confirm with the requester and an FP&A contact that the value is derived and factually wrong (screenshot of the GL default, Finance's confirmation).
2. Check that a configuration fix is queued: the GL Account Defaults row will be corrected by the administrator, but today's PR cannot wait. One-record symptom + cause being fixed = legitimate override.
3. Open PR/26/00901 → line 2 → **"Override Dimension (governed)"** → wizard **"Override Financial Dimension"**.
4. New value: CC-MKT-02. Reason: derived cost centre retired; confirmed by Finance; GL-default correction requested separately (reference the master-data request).
5. Click **"Apply Override"**.

**BU/event context:** corporate; no event controls run.
**Route + why:** RFQ by value band — untouched by your action; the override concerns financial coding only.
**Input/output artifacts:** Finance confirmation (input); Override Log row + guardian-flagged `OVERRIDE` audit (output).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Reports blocked line, evidence of wrong derivation | Overrider | PR still `draft` |
| Overrider | **Apply Override** + reason → Override Log + `OVERRIDE` audit | Requester | Line corrected, PR still `draft` |
| Requester | **Submit** | Business Approver | `submitted` |
| Guardian | Reviews the flagged override | — | No concern raised |

**Exception/correction loop:** your first wizard attempt is refused with THR-001 because you left the reason blank while gathering the Finance reference — you complete the reason and re-apply. Nothing was written by the failed attempt.
**Confidentiality & SoD:** you saw only the PR line coding — no vendor or price data. The override is attributed to you personally, not to "the system".
**Final result:** the PR proceeds; the Guardian saw exactly one flagged override with a complete reason.
**Common mistake + recovery:** overriding a value the requester *typed*. Correct recovery: don't — ask the requester to fix their own entry in `draft`, or have the approver return the PR with instructions.

### Example 2 — Event framework call-off

**Scenario facts:** during the build-up of a fictional festival, an event-context PR calls off cleaning services under an active framework (MSA). The Event dimension derives correctly, but a derived sub-dimension default points at last year's sub-event structure. FP&A cannot clear the line: the budget verdict says the signature has no exact budget line.

**Starting state:** PR in `budget_check`; FP&A's per-line clearance workspace shows the line `blocked`.

**Your actions:**
1. **First, do nothing.** FP&A owns the budget remedies: **"Correct GL"**, **"Correct Dims"**, **"Request Budget Transfer…"**, materialize destination. Confirm with FP&A that they attempted "Correct Dims" and it cannot apply here because the value is config-derived, not a per-line entry. Only then is an override in scope.
2. Verify the workflow route in force allows dimension override **[Configuration-dependent]** — if the route forbids it, hand the case to the System Administrator as a configuration change and stop.
3. Route allows it: open the PR line → **"Override Dimension (governed)"** → set the current-year sub-event value → reason (FP&A verdict quoted, config-derivation explained, FP&A contact named) → **"Apply Override"**.
4. Tell FP&A to click **"Refresh Rows"** in the clearance workspace and re-clear.

**BU/event context:** event context — the Event dimension is mandatory and the PR carries event controls (the operational addendum obligation belongs to the tender path, not to your action).
**Route + why:** `framework_calloff` — active MSA coverage wins the route assessment. The call-off skips competition only; budget clearance and DoA still apply, which is exactly why the blocked dimension mattered.
**Input/output artifacts:** FP&A's blocked-verdict text (input); Override Log row + `OVERRIDE` audit; re-run clearance producing a `cleared` reservation (downstream output).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| FP&A | Blocked verdict "no exact budget line", remedies exhausted | Overrider | PR `budget_check`, line blocked |
| Overrider | Governed dimension override + reason | FP&A | Line signature corrected |
| FP&A | **Refresh Rows** → clear → reservation `cleared` | Approval chain | `budget_check` approval proceeds |
| Buyer | Executes the call-off after `approved` | PO Issuer | Call-off confirmed, draft PO control |

**Exception/correction loop:** had the route forbidden the override, the correct loop is: administrator creates a new configuration version fixing the L2 per-GL dimension row (maker-checker applies), FP&A re-resolves — slower, but it repairs every future PR.
**Confidentiality & SoD:** you never saw framework pricing or internal rate cards; the override touched a coding value only. FP&A — not you — performs the clearance (SOD-08 keeps requesters away from clearing their own PRs; your override does not touch that control).
**Final result:** call-off executed on a correct financial signature; one guardian-flagged override on record.
**Common mistake + recovery:** overriding *before* FP&A exhausts the clearance remedies. Recovery: none needed if caught early — withdraw from the case and let FP&A run "Correct Dims"; if you already overrode, the log stands (append-only) — add a comment noting the preferred path for next time.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a fictional stage-infrastructure requirement starts as an RFQ, is re-assessed above the RFP band and escalates to a formal tender with technical and commercial committees, sealed envelopes and a dual-control opening ceremony. After the technical lock, vendor "NorthBuild" scores 64/100 — below the 70 floor — and is not confirmed as qualified. The buyer's director asks you to "override the qualification so we can at least see NorthBuild's price".

**Starting state:** tender in `evaluation`; technical locked; **"Confirm Qualified"** recorded without NorthBuild; opening ceremony pending.

**Your actions:**
1. Identify what is being asked: opening a **non-qualified bidder's commercial envelope**. That is on the never-override list — non-qualified commercial envelopes stay sealed **forever**, and the opening ceremony itself would block on a qualified-set divergence with a guardian alert. **[Current]**
2. **Refuse**, in writing, on the record: state the invariant and that no role — Overrider or administrator — has a bypass.
3. Redirect to the governed alternatives, each with its owner: if the requirement was mis-specified, the Head of Procurement can **"Retender"** (governed supersession with lineage); if a score is believed wrong, the Committee Chair can request **moderation**, resolved only by the original evaluator; if the concern is market price levels, the buyer can open a **BAFO round** with the qualified bidders.
4. Flag the pressure to a Guardian — an attempted circumvention of envelope discipline is exactly what guardian oversight exists for.
5. Separately, a *legitimate* override does arise in the same case: a governed line-GL correction is needed on one PR line before award readiness, and the correction flow records through the override service with your reason. You perform that one properly (reason, old/new value). **[Current]**

**BU/event context:** corporate, multi-package; committees constituted with COI declarations; envelope separation in force.
**Route + why:** escalated `rfp`/`tender` — value band re-assessment on the sourcing case; competitive route drives sealed envelopes and committees.
**Input/output artifacts:** the director's request (input); your written refusal + guardian flag; one legitimate override log row for the GL correction (output).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer's director | Request to unseal a non-qualified bid | Overrider | No change |
| Overrider | Written refusal citing the sealed-forever invariant; guardian flagged | Guardian / Head of Procurement | No change — control held |
| Overrider | Governed GL correction with reason (legitimate) | Buyer | Award readiness unblocked |
| Bid Opener ×2 | **Authorize Opening** then **Open Commercial Envelopes** (qualified set only) | Committee | Ranking computed |

**Exception/correction loop:** the refusal *is* the loop — the case proceeds correctly without the demanded exception. NorthBuild's envelope remains sealed permanently.
**Confidentiality & SoD:** you never viewed any envelope content; dual control on the opening (authorizer ≠ executor ≠ preparer) stayed intact; your one legitimate override was reasoned and flagged.
**Final result:** award recommended from qualified bidders; audit shows one refusal trail and one clean override.
**Common mistake + recovery:** treating administrator access as an override path ("admin can write anything"). Recovery: it cannot — envelope discipline, append-only logs and the opening ceremony's server-side checks are not ACL matters; an admin write attempt would still be blocked or permanently visible. Route the business problem to its governed owner instead.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| APR-001 "Overriding a system restriction requires the Overrider role" | Acting user lacks the role (menu visibility misled them) | Route the override to an authorised Overrider; or grant the role via ZROL01 (audited) | System Administrator | The role gate itself |
| THR-001 "An override requires a documented reason" | Blank/whitespace reason | Write the full reason and re-apply | Overrider | Reason requirement |
| Dimension override wizard refuses | Route/config disallows dimension override **[Configuration-dependent]** | Configuration change (new config version, maker-checker) or FP&A reclassification | System Administrator / FP&A | Do not hunt for an unwired edit path |
| APR-001 on editing the Override Log | The log is append-only by design | Record a *new* override if a prior one was wrong; the old row stands as evidence | Overrider | Append-only log |
| APR-001 on a direct state write | Only the workflow engine mutates states | Use the record's own buttons; for stuck stages, the stage owner advances or a Fast Track (governed) skips | Stage owner / Fast-Track User | Engine-only state writes; protected stages |
| Asked to override a budget verdict (BUD-001) | Misrouted request — budget has its own remedies | FP&A clearance workspace: Reserve / Correct GL / Correct Dims / Create Line / Transfer | Budget Approver (FP&A) | Exact-signature budget matching |
| Asked to override vendor qualification (QUO-001) | Misrouted — qualification is a vendor-master control | Buyer runs qualification; restrictions lift only by Head of Procurement decision | Buyer / Head of Procurement | Qualification gate |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Is the value **system-derived** (not human-entered)?
- [ ] Has the normal correction path (return / correct / reclassify / reconfigure) been attempted or ruled out?
- [ ] Is this a one-record symptom (override) or a systemic defect (configuration change)?
- [ ] Is the target on the never-override list (§F.3)? If yes — refuse now.

### Before-apply checklist
- [ ] Reason states what was wrong, who verified, why normal paths failed, basis of the new value
- [ ] Old and new values captured
- [ ] Configuration permits this override **[Configuration-dependent]**
- [ ] The record owner knows an override is being recorded

### Handoff checklist
- [ ] Record owner told to proceed (and which button is next)
- [ ] FP&A told to **"Refresh Rows"** if clearance was involved
- [ ] Configuration-change request raised where the cause is systemic
- [ ] Refusals documented on the record with the governed alternative named

### Confidentiality / SoD checklist
- [ ] No sealed or commercial content viewed or requested
- [ ] Override attributed to you personally (never shared logins)
- [ ] Guardian flag accepted as normal — never ask for it to be suppressed
- [ ] Pressure to bypass a control reported to a Guardian

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Governed override | Documented exception via `beast.override.log.record()` — role + reason + append-only log + guardian flag |
| `OVERRIDE` audit event | Guardian-flagged audit row written for every override |
| APR-001 | Authorization/lifecycle error — wrong role, wrong state, or append-only violation |
| THR-001 | Threshold/justification error — here: missing override reason |
| Protected stage | Workflow stage that cannot be skipped, even by Fast Track |
| Fast Track (EPA) | The governed *emergency* path — HoP-approved stage skipping; not an override |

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
