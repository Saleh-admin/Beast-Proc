# BEAST PROC Role Guide — Fast-Track User (Emergency)

## A. Guide identity

- **Role:** Fast-Track User — the person authorized to raise and execute an Emergency Procurement Authorization (EPA) when a genuine emergency cannot wait for the normal competitive process.
- **System group:** your access role in the system is called **Emergency Fast Track User**. An administrator assigns it. It includes the standard staff access everyone gets.
- **Audience:** staff granted emergency authority (often senior requesters, buyers or operations leads), their backups, the Head of Procurement, and the Guardians who oversee them.
- **Purpose:** how to request, activate and execute an EPA; what an emergency may skip and what it may NEVER skip; and the oversight (Guardian, registers, post-event Emergency Recovery Review) that follows every use.
- **Current-state as of 2026-08-02.** This guide describes the system as it works today.
- **Related roles:** [Requester](01_requester.md) (raises the underlying request and can press **Emergency request**), [Head of Procurement](06_head_of_procurement.md) (by default the only approver of an EPA), [Guardian (Compliance Oversight)](23_guardian_compliance.md) (acknowledges alerts, closes reviews), [Auditor](24_auditor.md). The EPA is its own record in the system. The Emergency Recovery Review (ERR) is a separate post-event record — it is NOT the emergency request itself.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. One controlled record — the Purchase Request (PR) — carries every business need from intake to closure: business and budget approvals, approval authority worked out at approval time, sourcing routes, tenders with sealed bids, committee evaluation, award, contract, purchase order, receipt and closeout. Routing and approvals come from your site's settings, not from code changes, and every action lands in an audit trail that can only grow — never be edited.

The full journey of a corporate request:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Fast-Track User acts across the BEAST PROC journey](published/assets/figures/lifecycle_09.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the loop and exit states. Which stages a given request really visits depends on its route — call-off and direct packages pass straight through the competition stages — and on the workflow your site configured. Event requests can run a different, shorter workflow.

Two contexts matter: **corporate / Business Unit (BU)** procurement and **event** procurement — a request tied to an event such as a festival, carrying event financial codes and an Operational Addendum requirement.

For you, the essential idea is this: **an emergency is a governed exception, never a sourcing route**. BEAST PROC has no "skip everything" switch. It has the Emergency Procurement Authorization — a separate record with its own life cycle, its own approver (the Head of Procurement, on a 24-hour decision clock), its own Guardian oversight, an automatic Exception Register entry on every activation, and a mandatory Emergency Recovery Review after the event closes. What the EPA buys you is the right to jump the request forward over the *competition* stages (Sourcing, Tendering, Bidding, Evaluation) — with an identified vendor and a documented justification. What it never buys you is a way around business approval, budget clearance, award approval, contract requirements, purchase-order authority, the no-conflict rules, or the audit trail. The protected stages simply cannot be skipped, even by Fast Track. Acting in-system is what makes an emergency defensible afterwards; acting outside it is what turns an emergency into a finding.

## C. Role definition

- **Mission:** get a genuine emergency moving fast — inside the guardrails — and leave a complete record that survives the post-event review.
- **Authority / decision rights (enforced by the system):**
  - Create and submit EPA records; keep their follow-up actions up to date.
  - Execute the approved skip (**Execute Redirect**) on the linked request while the EPA is active and unexpired.
  - You do NOT approve EPAs — the Head of Procurement does, per your site's authority settings. And you do NOT close post-use reviews — only the named Guardian does.
- **Required inputs (checked at submission):** a written justification, a business-continuity declaration, an evidence document, an applicable Guardian rule, and a future expiry date.
- **Outputs / evidence:** the EPA record; Guardian-flagged audit records when the emergency starts and for each skipped stage; a high-severity Exception Register entry for every activation; follow-up actions; the post-use review; and your reason lines in the event's Emergency Recovery Review (ERR).
- **Visibility:** the Fast Track & Oversight menus (Emergency Fast Track, Emergency Recovery Reviews, Exception and Breach Registers) plus your normal baseline access.
- **Restricted info:** the Guardian rules are read-only oversight data for you; you cannot edit Guardian membership.
- **Never do:**
  - Never treat Fast Track as a route for "urgent but plannable" work — the direct urgent route exists for that, and the sourcing engine decides it.
  - Never execute a skip over the vendor-selection stages without an identified vendor — the system blocks it.
  - Never try to skip a protected stage (Business Review, Budget Check, Award approval, Contract) — the system refuses, even for Fast Track.
  - Never act on an expired EPA — the system expires stale EPAs automatically every hour, and checks again at the moment you skip.
  - Never bypass the Guardian: activation needs an applicable Guardian rule, and the skip needs the Guardian's acknowledgement first.
- **SoD boundaries:** the guides call these **no-conflict rules** — the system never lets one person hold both sides of a sensitive step. Here: if the Fast-Track User is also the only Guardian, the system raises a warning at review time — keep the two duties in different hands. The Head of Procurement's approval runs its own no-conflict check too.
- **Handoffs:** upstream from the Requester (the request plus the **Emergency request** button); to the Head of Procurement (approval, 24-hour clock); to the Guardian (alert acknowledgement, review closure, ERR closure); downstream the request continues through whatever stages remain (award approval, contract, purchase order, delivery, closure) with their normal owners.
- **Delegation/backup:** an administrator manages role membership through dated role assignments. Guardian rules name 1–3 guardians each, and fast-track flows can create guardian assignments automatically.

## D. My work and navigation

1. **Menus** (exact labels; the Fast Track menus show for Fast-Track Users, the Head of Procurement, Guardians, Auditors and admins):
   - **Fast Track & Oversight** ▸ **Emergency Fast Track** (the EPA records), **Emergency Recovery Reviews**, **Exception Register**, **Breach Register**. (**Guardian Center** and **Guardian Rules** are Guardian and admin screens.)
   - **My Role Workspace** / **My Notifications** — tasks and alerts (for example the Head of Procurement's decision task, or guardian alerts).
2. **From the request:** the **Emergency request** button on the request form starts everything — it checks eligibility and creates the draft EPA plus the Head of Procurement's task.
3. **EPA form buttons:** **Submit** · **Approve & Activate** / **Reject** (Head of Procurement) · **Execute Redirect** · **Start Post-Use Review** · **Close Review** (Guardian) · **Simulate Route**. The status bar shows Draft → Pending Approval → Active → Post-Use Review → Closed; Expired and Rejected exist but sit outside the main bar.
4. **Finding a record:** the Emergency Fast Track list, filtered by status; ERRs under **Emergency Recovery Reviews** (references look like ERR/2026/…).

## E. Role stage map

The EPA has its own life cycle that runs alongside the request. Request-stage view first:

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Draft–Submitted (act) | An emergency is identified | **Emergency request** on the request; complete and **Submit** the EPA | Eligibility window (event window or lead days); reason and need date; the submission requirements | Draft EPA; a Guardian-flagged audit record; the Head of Procurement's task | Head of Procurement | The Head of Procurement can **Reject** (reason mandatory) | Decision clock: 24 hours; the approval task deadline (default 8 hours) is a site setting |
| Business Review, Budget Check (watch) | Protected approval stages — they CANNOT be skipped | None; approvals run normally | Budget clearance and approval authority as usual | — | Business / Budget Approvers | Normal return and refuse loops | — |
| Sourcing / Tendering / Bidding / Evaluation (act) | EPA active: these are the skippable competition stages | **Execute Redirect** to the target stage | EPA active and unexpired; Guardian acknowledgement in; at least one identified vendor | A Guardian-flagged audit record per skipped stage; an Exception Register entry | The owner of the landing stage (e.g., Award Approver) | The system refuses protected or non-skippable targets; forward only | Guardian acknowledgement deadline (default 4 hours), then hourly escalation — a site setting |
| Award → Closed (watch) | Post-award — no new EPA possible; the remaining controls run normally | Track the follow-up actions | Award approval, contract requirement, purchase-order authority and receipt rules all unchanged | — | Award Approver / Legal / PO Issuer / Receiver | — | — |
| Post-use (act) | The EPA served its purpose or expired | **Start Post-Use Review**; complete the follow-up actions | All follow-ups done; the event's ERR closed first | The post-use review record | Guardian (**Close Review**) | The Guardian refuses closure until the conditions are met | — |

EPA life cycle (8 states): Draft → Pending Approval → Approved → Active → Expired or Post-Use Review → Closed, with Rejected as the refusal exit. Approved is a momentary hop — approval activates immediately.

Not applicable to this role: routine stage duties (sourcing decisions, tender administration, evaluation, receipt) — you touch them only by skipping past them.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Exceptions are fast but never dark: guardian alerts and an append-only audit trail](published/assets/figures/fig_oversight.svg)

*Figure — Exceptions are fast but never dark: guardian alerts and an append-only audit trail.*

![Corporate/BU vs event context: same controls, different coding, documents and urgency](published/assets/figures/fig_event_context.svg)

*Figure — Corporate/BU vs event context: same controls, different coding, documents and urgency.*


### F1. Raise the emergency (request side)

1. **Trigger:** a genuine emergency — safety, business continuity, or an unforeseeable failure that the need date proves cannot wait.
2. **Open:** the request (create it first if none exists — one business need, one request).
3. **Action:** press **Emergency request**. Give the emergency reason and the need date.
4. **Control checks (the system enforces them):**
   - Blocked once the request is past award or finished — emergencies are pre-award instruments.
   - **Eligibility window:** for an event request, the need date must fall inside the event's emergency window (its operational period extended by the event's configured emergency lead days). For a corporate request, it must fall within the configured lead-days horizon — 7 days from today by default. Your site's settings hold the exact values.
5. **What the system does:** flags the request as business continuity; stamps the Head of Procurement's decision deadline (24 hours by policy — the exact hours are a site setting); writes a Guardian-flagged audit record; and creates a draft EPA plus the Head of Procurement's task.
6. **Done when:** the draft EPA exists and is linked to the request.

### F2. Complete and submit the EPA

1. **Open:** **Fast Track & Oversight ▸ Emergency Fast Track** → your draft EPA.
2. **Complete:** the written justification (what happened, why it could not be foreseen, what breaks if we wait); the business-continuity declaration; the attached evidence document; a realistic **future expiry**; and the vendor, if you already know who will perform.
3. **Control check:** an applicable Guardian rule must exist — no guardian coverage, no emergency. Optionally press **Simulate Route** to preview the skip.
4. **Action:** press **Submit**. The EPA moves to Pending Approval and an approval task opens for the Head of Procurement (default deadline 8 hours — a site setting).
5. **Next owner:** the Head of Procurement — **Approve & Activate** or **Reject** (both no-conflict-checked; a rejection needs a reason). A decision after the 24-hour deadline still proceeds, but the system records it as a breach: the Guardian is alerted and a high-severity Breach Register entry is written. The design is "breach, not block".
6. **What the system does on approval:** the EPA passes through Approved and lands on Active (Approved is momentary); a high-severity **Exception Register** entry is written for the activation; Guardians are alerted.
7. **Done when:** the EPA shows Active with an unexpired window.

### F3. Execute the skip (Execute Redirect)

1. **Trigger:** the EPA is Active, and the request sits in (or has reached) a skippable stretch of its workflow.
2. **Open:** the EPA form.
3. **Control checks (all enforced):**
   - The EPA is Active and not expired — checked at the moment you skip, and stale EPAs also expire automatically every hour.
   - The Guardian has acknowledged the alert, per the rule's acknowledgement mode. Unacknowledged alerts escalate to administrators hourly after the deadline (default 4 hours — a site setting).
   - **At least one identified vendor** when the skip crosses any of Sourcing, Tendering, Bidding or Evaluation.
   - The engine's fixed rules: forward only; it refuses to jump OVER a protected stage (Business Review, Budget Check, Award approval and Contract in the standard workflow — your site's workflow decides which stages carry the protection, but Fast Track can never bypass the protection itself), and over any stage marked non-skippable.
4. **Action:** press **Execute Redirect** to the target stage.
5. **What the system does:** each skipped stage is marked on the request's timeline as skipped by fast track, with a Guardian-flagged audit record. The request lands on the target stage and its normal owner takes over.
6. **Next owner:** the landing stage's owner — typically the award approval chain, then Legal (contract check), then the PO Issuer. None of their controls are weakened: budget sign-off and contract checks are re-run when the purchase order is confirmed, and only the PO Issuer confirms a purchase order.
7. **Done when:** the request shows the target stage and the skip records exist.

### F4. Post-use review and closure

1. **Trigger:** the emergency is resolved, or the EPA expired.
2. **Action:** press **Start Post-Use Review**. The EPA moves from Active (or Expired) to Post-Use Review.
3. **Complete the follow-up actions** on the EPA — the clean-up commitments recorded during the emergency (for example: regularize the documentation, complete a retrospective quotation). Closure is blocked until all are done.
4. **The Guardian closes:** **Close Review** is reserved for a **named guardian of the applicable rule** — not you, and not just any guardian-group member. A mandatory outcome is recorded. If the EPA belongs to an event whose Emergency Recovery Review (ERR) is still open, the EPA cannot close until the ERR closes.
5. **Done when:** the EPA shows Closed.

### F5. The Emergency Recovery Review (ERR) — what you owe it

1. **Trigger (automatic):** when an event closes and any of its requests carried EPAs in active-family states, the system opens ONE ERR for the event and alerts the Guardian. The ERR has exactly two states: Open → Closed.
2. **Your part:** each EPA gets a reason line pairing your declared justification with a mandatory after-the-fact **"why it happened"**, plus the root cause (planning / scope change / vendor failure / external / safety / other), whether it was preventable, and the corrective action. Fill yours honestly and promptly — the Guardian cannot close the ERR until every "why it happened" is filled.
3. **Closure:** the Guardian records the outcome and closes the ERR. Closure is final — there is no reopen.

> **Control note:** the ERR is the post-event ratification-and-learning record, not an approval. It exists so that every emergency is explained after the fact by the people who invoked it.

## G. Decision guide

**Is this an emergency at all?**

| Situation | Decision |
|---|---|
| An unforeseeable failure threatening safety, the event or business continuity; the need date is inside the emergency window | EPA — **Emergency request** |
| Urgent but foreseeable (short lead time, known date) | Normal request — the route engine can resolve **direct urgent** on its own |
| An active framework agreement covers the need | **Framework call-off** — already fast, no EPA needed |
| A post-award problem (purchase order, delivery) | Not an EPA — use purchase-order change control or the non-conformance path |

**What can be skipped vs never**

| Element | Skippable? |
|---|---|
| Sourcing / Tendering / Bidding / Evaluation stages | Yes, with an identified vendor and an active EPA |
| Business Review, Budget Check (protected approval stages) | **Never** — protected stages resist Fast Track |
| Award approval, contract requirement, PO Issuer authority | **Never** — they run when the request arrives there |
| Budget clearance / financial sign-off | **Never** — re-checked at award and at purchase-order confirmation |
| Guardian alert, Exception Register entry, audit trail | **Never** — automatic on every activation |
| No-conflict rules (a requester cannot approve, a receiver cannot certify, …) | **Never** |

**Vendor identified vs not**

| Situation | Decision |
|---|---|
| A vendor is known and workable | Record them on the EPA before **Execute Redirect** |
| No vendor yet | You cannot skip the vendor-selection stages; either identify one or let sourcing run (possibly direct urgent) |

**Corporate vs event window**

| Situation | Decision |
|---|---|
| Event request, need date inside the event window plus its emergency lead days | Eligible — the lead days are a site setting |
| Event request, need date outside that window | Not eligible as an event emergency — challenge the premise or plan normally |
| Corporate request, need date within the lead-days horizon (default 7) | Eligible — the horizon is a site setting |

## H. Worked examples

*All names, values and records below are fictional examples.*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Saturday night, the head-office server-room cooling unit fails; a replacement is needed within 5 days or systems shut down. Corporate context. A normal RFQ would take weeks. A qualified HVAC vendor is known.

**Starting state:** no request yet.

**Actions (Fast-Track User):**
1. Create the request (one line, spend pool set, the justification once on the header); press **Emergency request** with the reason and need date (+5 days — inside the corporate lead-days horizon). The draft EPA and the Head of Procurement's task are created, and the start of the emergency is audited.
2. Complete the EPA: justification, business-continuity declaration, evidence (the incident report), vendor identified, expiry +7 days. **Submit**.
3. The Head of Procurement presses **Approve & Activate** within the 24-hour deadline → EPA Active; the Exception Register entry is written; the Guardian is alerted and acknowledges.
4. The request passes Business Review and Budget Check normally — protected stages, no skip possible; FP&A clears the budget as usual.
5. From Sourcing, press **Execute Redirect** targeting the award stage: Sourcing, Tendering, Bidding and Evaluation are skipped, each with its own audit record; the identified-vendor check passes.
6. Award approval, then the purchase order: the PO Issuer runs the readiness checks and issues; the budget is committed at purchase-order confirmation as always.
7. After the installation: **Start Post-Use Review**; the follow-up action "obtain two retrospective comparative quotes" is completed; the named Guardian records the outcome and presses **Close Review**.

**Context & route:** corporate BU; the EPA replaced what would have been an RFQ competition — nothing else.

**Artifacts:** the EPA record, four skip audit records, the Exception Register entry, the post-use review.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Fast-Track User | **Emergency request** + EPA **Submit** | Head of Procurement | EPA Pending Approval |
| Head of Procurement | **Approve & Activate** (within 24h) | Fast-Track User / Guardian | EPA Active; exception registered |
| Fast-Track User | **Execute Redirect** (vendor identified) | Award Approver | Request jumps to award; skips audited |
| PO Issuer | Readiness + Issue PO | Vendor | PO issued; budget committed |
| Guardian (named) | **Close Review** | — | EPA Closed |

**Exception loop:** the first skip attempt fails — the Guardian had not yet acknowledged the alert. Wait for the acknowledgement (alerts escalate hourly past the deadline), then re-run.

> **Confidentiality & no-conflict:** the Head of Procurement's approval is no-conflict-checked; you never approve your own EPA; the Guardian who closes the review is a named guardian — and if you were the sole guardian yourself, the system would flag it.

**Final result:** cooling restored in 4 days with a complete, defensible record.

**Common mistake + recovery:** trying to **Execute Redirect** past Budget Check before FP&A clearance. The system refuses protected stages. Recovery: let the approval stages finish — they take hours, not weeks — then skip the competition stretch.

### Example 2 — Event framework call-off

**Scenario facts:** fictional festival "Desert Lights 2026", three days before gates open (inside the event's emergency window). A storm damages a generator compound. Power distribution is covered by an active framework agreement (call-off — no EPA needed); the replacement heavy-lift crane scope is NOT covered by any framework.

**Starting state:** an event request raised with two lines: the covered power scope and the uncovered crane scope. Execution splits: package 1 = framework call-off, package 2 would be competitive.

**Actions (Fast-Track User):**
1. Recognize what needs the EPA: **only package 2**. The call-off is already the fast lane for covered scope — competition is skipped by coverage, while budget, approval authority and purchase-order authority still run.
2. Press **Emergency request** on the request: the need date is inside the event window (the event's operational period plus its configured emergency lead days — a site setting).
3. Complete and **Submit** the EPA with an identified crane vendor (qualified, known from a prior event); evidence = the storm damage report.
4. The Head of Procurement approves within the deadline; the Guardian acknowledges; **Execute Redirect** jumps package 2's competition stages, each skip audited.
5. Award approval, the contract check and purchase-order issuance run normally for both packages; the event's Operational Addendum requirement is unaffected by the emergency.
6. Weeks later the event closes → the system opens **ERR/2026/00003** for Desert Lights because EPAs were used. Your reason line: the declared justification versus "why it happened" (external weather event), preventable = no, corrective action = a pre-event standby crane framework for future editions.
7. The named Guardian closes the ERR; only then can the EPA's post-use review close.

**Context & route:** event context; a framework call-off and an emergency skip side by side — coverage and emergency are different instruments.

**Artifacts:** the call-off record (package 1), the EPA and its skips (package 2), the ERR reason line.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Fast-Track User | EPA submit (event-window eligibility) | Head of Procurement | Pending Approval |
| Head of Procurement | Approve & Activate | Fast-Track User | Active; exception registered |
| Fast-Track User | Execute Redirect (crane vendor identified) | Award Approver | Package 2 at award |
| System (event close) | ERR opened | Guardian + Fast-Track User | ERR Open |
| Fast-Track User | "Why it happened" + corrective action filled | Guardian | ERR closeable |
| Guardian (named) | ERR closed, then EPA **Close Review** | — | ERR Closed, EPA Closed |

**Exception loop:** you initially raised the EPA for BOTH lines; the covered power line did not need one — the call-off path handled it. Recovery: scope the EPA narrative to the uncovered scope; the Guardian's review notes the over-broad initial request.

> **Confidentiality & no-conflict:** guardian oversight runs per named rule (1–3 named guardians). Keep Fast-Track and Guardian duties in separate hands — the system warns when the Fast-Track User is the sole guardian.

**Final result:** the event opened on time; both the shortcut and its justification are on the record.

**Common mistake + recovery:** using an EPA where framework coverage exists. Coverage is computed by the system, not assumed — check the covered-item status first; if coverage is valid, call off instead.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a SAR 3.4M stage-production RFP for "Desert Lights 2026" is in Evaluation when, ten days before load-in, the leading bidder withdraws and the second-ranked bid lapses. Re-tendering would miss the event. The committee's evaluation record identifies a compliant, qualified vendor able to mobilize.

**Starting state:** the request in Evaluation; the tender opened and scored; the award chain not yet started; the event's emergency window open.

**Actions (Fast-Track User):**
1. **Emergency request** on the request (need date inside the event window); complete the EPA citing the withdrawal evidence and identifying the mobilizable vendor; **Submit**. The Head of Procurement's task opens with the stamped 24-hour deadline.
2. The Head of Procurement is traveling and decides at hour 30 — the approval still proceeds, but the system records it as a breach: the Guardian is alerted and a high-severity **Breach Register** entry is written. This is the designed behavior: a late decision is a recorded breach, never a silent pass.
3. The Guardian acknowledges (after one hourly escalation to administrators — the acknowledgement deadline had lapsed; the deadline is a site setting).
4. **Execute Redirect** from Evaluation to the award stage: only Evaluation is skipped, and the skip is audited; the identified-vendor check passes.
5. The downstream controls run at full strength: award approval per the approval settings (the requester is excluded from approving), the SAR 5,000,000 / 12-month contract trigger is assessed, and the PO Issuer alone confirms the purchase order.
6. Follow-up actions recorded on the EPA: complete a retrospective evaluation memo; brief the committee; feed the lessons into the ERR.
7. The event closes → the ERR opens. Your reason line records the root cause (vendor failure), preventable = partially, corrective action = bid-validity extensions on event-critical tenders. The Guardian closes the ERR, then the EPA review.

**Context & route:** event, high value, a formal RFP interrupted — the EPA rescued the timeline without touching the award, contract or purchase-order controls.

**Artifacts:** the EPA, the late-approval breach entry, the skip audit record, the Exception Register entry, the ERR reason line.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Fast-Track User | EPA submit (withdrawal evidence) | Head of Procurement | Pending Approval, 24h clock |
| Head of Procurement | Approve at hour 30 → breach recorded in the Breach Register | Guardian | EPA Active; breach recorded |
| Fast-Track User | Execute Redirect (Evaluation skipped) | Award Approver | Request at the award stage |
| Award Approver / Legal / PO Issuer | Normal award, contract and PO controls | Vendor | Contracted, PO issued |
| Guardian (named) | ERR close, then EPA close | — | Both Closed |

**Exception loop:** the late approval above — nothing for you to "fix", but everything to disclose: the breach entry is part of the file, and the ERR narrative must address it.

> **Confidentiality & no-conflict:** the sealed-bid record of the interrupted tender stays intact — the EPA never reopens envelopes or alters evaluation data; the withdrawn and lapsed bids stay exactly as audited.

**Final result:** the event was staged; the emergency, the late decision and the lessons are all on the permanent record.

**Common mistake + recovery:** expecting the EPA to shorten the award approval. It cannot — the award is a protected approval stage. Recovery: prepare the award file in parallel so the approvers can decide quickly on complete information.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Emergency request** refused | The request is past award or finished, or the need date is outside the emergency window | Use post-award instruments (purchase-order change / non-conformance); or challenge the timeline — if it fits normal lead days, it is not an emergency | Fast-Track User | The eligibility window |
| EPA **Submit** blocked | Missing justification / declaration / evidence document / future expiry / no applicable Guardian rule | Supply the missing element; if no Guardian rule covers the scope, escalate to the Guardian owner — do not proceed uncovered | Fast-Track User / Guardian | Guardian coverage |
| **Execute Redirect** blocked — vendor | The skip crosses Sourcing / Tendering / Bidding / Evaluation without an identified vendor | Identify the vendor on the EPA, or let sourcing run | Fast-Track User | The identified-vendor check |
| **Execute Redirect** blocked — protected stage | The target requires jumping Business Review / Budget Check / Award / Contract | Let the protected stage complete; skip only the competition stretch | Stage owners | The protected-stage rule |
| **Execute Redirect** blocked — guardian acknowledgement | The alert has not been acknowledged per the rule's mode | Wait; alerts escalate hourly past the deadline | Guardian | The acknowledgement condition |
| The EPA shows Expired | The expiry passed (hourly automatic check, plus a check at skip time) | Do not act on it; if the emergency persists, raise a fresh EPA with fresh justification | Fast-Track User → Head of Procurement | Expiry |
| The Head of Procurement's decision is late | The 24-hour deadline passed | The decision still proceeds; the breach record and Breach Register entry are automatic — disclose it in the review, never dispute the record | Head of Procurement / Guardian | Breach recording |
| Cannot close the post-use review | Follow-up actions open, or the event's ERR is still open, or you are not the named guardian | Finish the follow-ups; the Guardian closes the ERR first; only the named guardian closes the review | Fast-Track User / Guardian | Named-guardian closure |
| The ERR won't close | A reason line's "why it happened" is empty — the system shows a message (it mentions ATT-001) | Every EPA holder fills in their line | Fast-Track Users / Guardian | Mandatory after-the-fact reasons |
| Someone expects a committee ratification of the emergency | The procurement policy mentions a Procurement Committee ratification step | We could not confirm this in the current system — do not describe or rely on one | — | — |

## J. Checklists and quick reference

**Before requesting an emergency**
- [ ] Genuinely unforeseeable, and the need date proves normal routes cannot serve
- [ ] Not covered by an active framework agreement (coverage is computed — check)
- [ ] Inside the eligibility window (event window or corporate lead days)
- [ ] Evidence document in hand

**Before Execute Redirect**
- [ ] EPA Active, expiry in the future
- [ ] Guardian acknowledgement in
- [ ] Vendor identified (if skipping vendor-selection stages)
- [ ] The target stage is forward and does not jump a protected stage

**Handoff / aftermath**
- [ ] Landing-stage owner informed (award chain, Legal, PO Issuer)
- [ ] Follow-up actions recorded and tracked to completion
- [ ] Post-use review started; the named Guardian engaged
- [ ] ERR reason line filled at event close ("why it happened", root cause, corrective action)

**Confidentiality / no-conflict**
- [ ] I never approve my own EPA (the Head of Procurement approves, no-conflict-checked)
- [ ] Fast-Track and sole-Guardian duties not combined (the system warns)
- [ ] Only the named Guardian closes reviews; only Guardians close ERRs
- [ ] Every skip, breach and exception stays on the record — no tidying up

**Status glossary (EPA):** Draft → being prepared · Pending Approval → with the Head of Procurement (24h clock) · Approved → a momentary hop on approval · Active → skips can run until expiry · Expired → the window lapsed, unusable · Post-Use Review → the accountability phase · Closed → done (guardian-closed) · Rejected → refused, with a reason. **ERR:** Open → reasons being gathered · Closed → guardian-ratified, final.

**Escalation (by role):** EPA approval and emergencies policy → Head of Procurement · guardian coverage, alerts, review and ERR closure → Guardian · register questions and audit → Auditor · budget clearance during the emergency → Budget Approver (FP&A) · landing-stage execution → Award Approver / Legal / PO Issuer as applicable.

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
