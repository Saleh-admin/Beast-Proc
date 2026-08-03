# BEAST PROC Role Guide — Requester

## A. Guide identity

- **Role:** Requester — the business user who needs goods or services and starts a Purchase Request (PR).
- **System group mapping:** your access role in the system is called **Requester**. An administrator assigns it. The role gives you no extra data access. Instead it limits you: you see only your own requests, and configuration screens stay hidden.
- **Audience:** every MDLBEAST employee who raises purchase requests — no procurement or finance knowledge assumed.
- **Purpose:** how to raise, track, correct and close out your own requests. You never need — and never get — access to anyone else's records.
- **Current-state:** as of **2026-08-02**. Where behavior depends on your site's settings, or is only planned, the guide says so in plain words.
- **Related roles / aliases:** "business owner" (you, when you confirm delivered work at the end), "initiator". If you also hold a staff role (for example Buyer), that role's wider visibility applies on top — see the [Business Approver & Department Head guide](02_business_approver_department_head.md) and the other role guides for those duties.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. Its core idea is simple: **one controlled record carries a business need from the moment you ask for something until the file is closed** — through business approval, budget clearance, sourcing, tendering, evaluation, award, contract, purchase order (PO), delivery and closure. Nothing moves by email, chat or side-agreement. Every step happens in the system, where it is checked, time-stamped and audited.

The document you own is the **Purchase Request (PR)** — one request per business need. It has one shared business justification at the top and one or more requirement lines. Each line carries its own classification (a mandatory **spend pool**), its own financial coding and — later — its own buying route.

Around your request, the system runs several connected records that you mostly see as read-only progress: the buyer's **sourcing case** (how your need will be bought), a **tender** if competition is required (an RFQ asks for prices; an RFP asks for full proposals), an **evaluation** with committees, an **award**, possibly a **contract**, then the **PO** (purchase order), goods receipts and a final closure. You do not operate those records. You watch their progress from your request and act only when something comes back to you.

Configuration decides the path — not anyone's preference. A workflow sets the stages. An **Approval Matrix** decides who must approve at each stage, based on value, business context and organisation unit. This is the platform's **approval authority** — who is allowed to approve at this value — worked out at the moment of approval, not from anyone's job title. **No-conflict rules** — the system never lets one person hold both sides of a sensitive step — stop conflicts such as approving your own request. Route rules pick the buying method. Tasks and in-app notifications tell each role when it is their turn, and every decision is written to a permanent audit trail.

Requests exist in two business contexts: **corporate / Business Unit (BU)** procurement, and **event** procurement (tied to a festival or other event). The context changes what you must fill in — event requests need the Event named and event-specific documents — and can change the stages your request travels. Your site's settings decide the exact event stage chain (see Section E).

Two sentences matter most for you. First: the system is deliberately built so you **cannot** approve your own request, clear its budget, or sit on its evaluation committee — the system refuses these actions outright, it does not just hide buttons. Second: you never need to know procurement rules to submit correctly — the catalogue, the checkout review and the error messages (each names a reason, a required action and an owner) walk you through it.

Typical corporate lifecycle (Returned, Rejected and Cancelled are loop or exit states):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Requester acts across the BEAST PROC journey](published/assets/figures/lifecycle_01.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

There is no separate "approval authority" stage: the system works out who has authority inside the approval stages themselves. Some routes skip steps — direct and framework routes pass through the tender stages without any tender activity, and event requests can run a shorter chain if your site is set up that way.

## C. Role definition

- **Mission:** state a business need once, completely and honestly; keep it correct when it is returned; confirm at the end that what was ordered actually arrived and served the need.
- **Authority / decision rights:**
  - Create, edit and submit your own requests. Delete only your own requests, and only while they are in Draft or Returned.
  - Choose catalogue items or describe free-text needs. Recommend vendors for consideration — consideration only, never a selection.
  - Request a controlled amendment while your request is in Sourcing, Tendering, Bidding or Evaluation.
  - Raise an **Emergency request**. This opens a fast-track case for the Head of Procurement to decide — you do not get emergency powers yourself.
  - Confirm PO completion as the business owner (see the caveat in Section F, step F6).
- **Required inputs:** business justification (once, at the top); per line: spend pool, description, quantity, unit of measure, need date; the Event for event-context requests; supporting documents (four sourcing-pack document slots are mandatory for event context).
- **Outputs / evidence:** the submitted request, its attached documents, your correction notes on returns, your completion confirmation.
- **Visibility:** you see **only your own requests and lines**, plus your own buy-cart lines. Hidden menus are not the control — the system itself refuses access: even a direct link to someone else's request will not open.
- **Restricted information — you cannot read:** approval matrix rows, no-conflict rules, configuration settings, notification rules, playbooks, financial coding rules, budget policy, guardian rules. The system resolves these for you behind the scenes so your submissions still work. You also never see other vendors' bids, evaluation scores or internal rate cards.
- **Never do:**
  - Never approve, endorse or budget-clear anything connected to your own request (the system blocks it anyway — see below).
  - Never split one need into several smaller requests to stay under a threshold. The system audits splitting patterns and reports them to the Guardian.
  - Never bypass a return by starting a fresh request to "avoid the comments".
  - Never send requirements or approvals by email as a substitute for the system.
- **No-conflict boundaries (the system refuses these):**
  - **You cannot approve your own request.** The approval engine excludes you from every approver list for your own request and checks again at the moment of decision.
  - **You cannot clear the budget for your own request** (checked when budget clearance runs).
  - You cannot sit on the evaluation committee of your own request (blocked when the committee is formed).
- **Handoffs:** upstream — none (you start the flow). Downstream — Business Approver (business review), Budget Approver / FP&A (funding), Procurement Buyer (sourcing). Returns come back to you with instructions.
- **Delegation / backup:** there is no requester-side delegation — a colleague raises their own request. (Approver delegation exists but belongs to approver roles.)

## D. My work and navigation

How work reaches you:

1. **Command Center** — the landing page titled **"Command Center"** (menu "Command Center (ZHOME)"). Workspace tiles: **"Buy Something"**, **"My Work"**, **"My Requests"**; buttons **"My Open Requests"**, **"Waiting for My Approval"**, **"My Open Tasks"**. (A fuller redesign of the deeper screens is planned but not available yet — they open standard forms today.)
2. **"Purchase Requests"** menu ▸ **"Create PR (ZPR01)"** and **"Purchase Requests (ZPR04)"** — the latter is also what the **"My Requests"** tile opens. The list already shows only your own requests. ("PR Monitoring (ZPR05)" is a staff view you will not see.)
3. **"My Role Workspace"** — your open tasks (for example, a returned-for-correction task) with **"Claim"** / **"Complete"** buttons.
4. **"My Notifications"** — in-app notices such as "PR submitted — confirm receipt", "Approval refused", "Targeted return — correction required" and "Award approved". Notices always arrive in-app; whether they also go by email is a site setting — check with your administrator.
5. **"My Launchpad"** — shortcuts.

Finding a record: open **"My Requests"**, search by the request reference (for example PR/26/00307) or filter by status. On the request form, the **"Action HQ"** button is your cockpit for what to do next, and the stat buttons open Documents, Timeline and Audit.

> **Control note:** menus you cannot see still exist for other roles; equally, seeing a menu never grants data access. The system checks every action itself.


### What it looks like

![Buy Something — browse the catalogue and add what you need to your cart](published/assets/screens/buy_something.png)

*Screenshot — Buy Something — browse the catalogue and add what you need to your cart.*

![A request form — the stage bar across the top shows where it is; the journey panel on the right shows every step already completed](published/assets/screens/pr_form.png)

*Screenshot — A request form — the stage bar across the top shows where it is; the journey panel on the right shows every step already completed.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Draft | You are composing the request | Build lines (catalogue first), justification, documents; **Submit** | Spend pool per line; context fields; required financial coding (a message mentioning FD-001 means one is missing) | Draft request + attachments | Business Approver | **Cancel** allowed in Draft | — |
| Submitted | Confirmation only | None — wait | — | Receipt notice | Business Approver | — | 16 hours as seeded — your site's settings decide this |
| Business Review | Observation; may be **returned** to you | Answer clarifications if asked | — | — | Business Approver → FP&A | Refusal returns the request with flagged lines and an instruction | 16 hours (seeded) |
| Budget Check | Observation; budget errors may name you as owner | Correct coding **only if returned** | — | — | FP&A | Return loop as above | 16 hours (seeded) |
| Approved | Milestone only (passes automatically) | None | — | Timeline entry | Buyer | — | — |
| Sourcing–Evaluation | Observation; **Request Amendment** window; clarification answers | Respond to buyer or tender-admin questions through the request | Amendments are governed (wizard + return to Business Review) | Amendment record | Buyer / Tender Admin / Committees | An amendment sends the request back to Business Review | — |
| Award, Contract | Observation | None | — | Award-approved notice | Award Approver / Legal | — | — |
| Purchase Order → Delivery | You confirm completion as business owner | Confirm the PO served the need (see F6 caveat) | Goods or services actually delivered | Completion confirmation | PO Issuer / Goods Receiver / Closeout | Non-conformance is handled by the receiver, not you | — |
| Closed | Final state | None | — | Closure pack (staff-side) | — | — | — |
| Returned | **Action stage for you** | Fix exactly what was flagged; **Submit** again | Read the return instruction and the flagged lines | Corrected request (same reference) | Back to the stage that returned it | — | — |
| Rejected / Cancelled | Terminal | Start a new request only if the need still exists | — | — | — | — | — |

Not applicable to this role: operating sourcing cases, tenders, bids, evaluations, awards, contracts, PO issuance, receipts, closures — those stages appear above only where you observe or are handed something back.

**Event-context stage chain:** the standard workflow ships for corporate requests; your site can route event requests down a different, shorter chain with no sourcing or tendering stages (procurement handled at object level, award approval at the Award stage). Do not expect the identical stage bar on event and corporate requests — check with your administrator.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Budget clearance: the request line must match a budget line with the same financial signature](published/assets/figures/fig_budget_match.svg)

*Figure — Budget clearance: the request line must match a budget line with the same financial signature.*

![Corporate/BU vs event context: same controls, different coding, documents and urgency](published/assets/figures/fig_event_context.svg)

*Figure — Corporate/BU vs event context: same controls, different coding, documents and urgency.*


### F1. Create a request — catalogue first (Draft)

1. **Trigger:** you need goods or services.
2. **Where:** Command Center → **"Buy Something"** tile (opens *"Buy Something — Browse the Catalogue"*), or "Purchase Requests" ▸ **"Create PR (ZPR01)"** for the direct form.
3. **Browse and cart:** search the published catalogue (filter by spend pool). Add items to your cart — the cart is strictly personal.
4. **Can't find it?** Use the free-text path — in the catalogue browser press **"Apply for a new item"** (hint: *"Can't find it? Apply for a new item — it's usable immediately"*). A free-text line needs **Spend Pool + Title + Description + Quantity** (plus unit, estimate and date). The system works out the financial coding from the pool — you never pick an account. A governed catalogue request goes to the Category Manager in parallel; **you never wait on master data**.
5. **Checkout:** press **"Next"** through the wizard to *"Buy Something — Checkout"* — a structured review of lines, classification, coding and what happens next — then **"Create Request"**.
6. **Context question:** answer *is this procurement related to an event?* Choosing the event Business Line makes the **Event mandatory**. A request started from an Event page inherits the Event and cannot remove it. Corporate requests need your department key instead.
7. **Header:** write the business justification **once** — never repeated per line.
8. **Vendor suggestions (optional):** use **"Recommend a Vendor"** — an existing vendor, or a name plus contact details. Recommendations are *considered only*. Unknown vendors trigger an onboarding task for the buyer team.
9. **Documents:** attach scope and specifications. For **event** context, the four sourcing-pack document slots are mandatory.
10. **Done when:** every line has a spend pool and the checkout review reads correctly.

### F2. Submit (Draft → Submitted)

1. **Where:** the request form → **"Submit"**.
2. **What the system checks at submit:** context fields (Event for event requests, department for corporate), required financial coding per line (a failure shows a message mentioning FD-001 — a required coding field is missing, and you are named as the owner), spend pool per line, event documents. Every error message follows one format: code — title, reason, required action, owner. Do what the "required action" line says.
3. **System result:** the workflow starts; the state becomes Submitted; a receipt notice confirms intake; the header fields freeze — outside Draft and Returned you cannot edit them.
4. **Next owner:** Business Approver.
5. **Done when:** the status bar shows Submitted and the approval-chain tracker appears on the form (✓ approved / ⏳ waiting / · upcoming).

### F3. Track progress (Submitted → Award)

1. **Where:** **"My Requests"** or the request form; **"Action HQ"** summarises the next action and its owner.
2. Watch the approval chain live. The preview shows who will decide, including any delegation, and **never includes you** for your own request.
3. Budget outcomes appear on your request as a validation status and summary. A block shows a message mentioning BUD-001 with the reason — the owner is FP&A, not you, unless the reason is your coding.
4. **Answer clarifications** through the request's comments when the buyer or tender admin asks — never by side email.
5. **Done when:** the request advances stage by stage; you act only on returns.

### F4. Handle a return (Returned)

1. **Trigger:** a "Targeted return — correction required" or refusal notice; a task in "My Role Workspace"; the request shows Returned.
2. **Where:** open the request; read the **return instruction** and the **flagged lines** — approvers flag exactly which lines need work.
3. Fix **only** what was flagged. Do not change unrelated scope — that belongs in an amendment.
4. Press **"Submit"** again — the same workflow resumes at the stage that returned it; the reference never changes.
5. **Done when:** the state leaves Returned and the timeline shows the resume event.

### F5. Request a change after approval (amendment)

1. **Trigger:** the need changed while the request is in Sourcing, Tendering, Bidding or Evaluation.
2. **Where:** request form → **"Request Amendment"** → wizard *"Controlled Amendment"* → **"Open Amendment"**.
3. **System result:** the request returns to Business Review so approvals re-run over the changed content — an amendment is never a silent edit.
4. **Done when:** the amended request is re-approved and resumes.

### F6. Confirm PO completion (business owner)

1. **Trigger:** the PO for your request has been delivered. Procurement asks the business owner (you, the requester) to confirm the engagement is complete before the file closes.
2. **Authority:** the system accepts completion confirmation from **the requester or a Business Approver**. However, the **"Confirm Completion"** button on the PO screen is shown to Business Approvers and admins, and the PO menus are not part of the requester's screens. We could not confirm a requester-facing button of its own in the current system — in practice, ask your Business Approver to record the confirmation with you if you cannot reach the PO form.
3. **Done when:** the completion confirmation is recorded; closure can proceed (the Closeout Approver owns the final close).

### F7. Emergency (exception, not a route)

1. **Trigger:** genuine business-continuity urgency inside the eligibility window.
2. **Where:** request form → **"Emergency request"**. It needs an emergency reason and a need date; it is blocked after award and in final states.
3. **System result:** a fast-track authority case opens with a decision task for the Head of Procurement (24-hour decision deadline; a late decision is a logged breach, not a block). Everything is flagged to the Guardian and reviewed afterwards.
4. **Never** treat emergency as a way to skip budget or approval — protected stages cannot be skipped even under fast-track.
5. **Done when:** the Head of Procurement approves or rejects; you proceed accordingly.

### F8. Cancel

1. **Where:** request form → **"Cancel"** — available **only in Draft**.
2. After submission you cannot cancel yourself: ask the current stage owner to refuse or return it, or escalate to the System Administrator (an administrative cancel lands the request in Rejected with a mandatory reason).

### F9. Follow up a new-item catalogue request

1. **Trigger:** you used the free-text path or **"Apply for a new item"**. A governed catalogue request went to the Category Manager in parallel with your request.
2. **Where:** "Catalogue" ▸ **"New Item Requests"** shows the progress (new → in review → financial mapping → approved). Your request never waits on it — the free-text line proceeds on its own coding.
3. **Your part:** answer the Category Manager's questions about the specification; FP&A completes the financial mapping.
4. **Done when:** the item is published (next time you can pick it from the catalogue) or the request is rejected with a reason.

### F10. Raise master-data or access requests

1. **Where:** the **"Master Data Requests"** and **"Access Requests"** menus. Use them to request a new master-data value (for example, a missing coding value) or an access change, instead of asking informally.
2. **Flow:** you press **"Submit"**; a Business Approver endorses (**"Business Owner: Endorse"** / **"Grant"**); master-data requests then pass FP&A mapping before the value is published.
3. **Done when:** the request shows published or granted — or rejected with a reason you can address.

## G. Decision guide

**Catalogue item vs free-text line**

| Situation | Do this |
|---|---|
| The item exists in the published catalogue | Pick it — pool, classification and coding fill in automatically |
| Similar item exists but the wrong spec | Pick the closest and note the differences, or free-text with the correct spend pool |
| Nothing fits | Free-text line (Spend Pool + Title + Description + Quantity); a catalogue request runs in parallel — do not wait |

**Corporate vs event context**

| Question | Corporate (BU) | Event |
|---|---|---|
| Related to an event? | No | Yes — the Event field is mandatory, and inherited if started from the Event page |
| Extra intake burden | Department key | Event + four sourcing-pack document slots + event coding |
| Stage chain | Standard chain | Possibly a shorter event chain — your site's settings decide |
| One request, two events? | n/a | Never — one request = one Event; different events = separate requests |

**Returned vs rejected vs amend**

| Signal | Meaning | Your move |
|---|---|---|
| Returned + instruction | Fixable defect | Correct the flagged items, re-**Submit** (same request) |
| Rejected | Need refused | New request only if the need genuinely persists — address the rejection reason |
| Scope changed mid-flight | Not a defect | **"Request Amendment"** (returns to Business Review) |

**Budget error on your request**

| Verdict you see | Whose problem | Your action |
|---|---|---|
| A message mentioning FD-001 (missing coding) | Yours | Fill the named coding field on the line |
| BUD-001 "no GL — signature incomplete" | Usually classification | Check the line's spend pool or catalogue item; FP&A can correct the account through a governed step |
| BUD-001 "no exact budget line" / "SHORT …" | FP&A's (transfer or create the line) | Wait; answer questions if asked |

**Normal vs emergency:** if the need date is beyond normal lead time, submit normally. Emergency is only for the governed exception window and always ends in a review.

**Which notification means what**

| Notification | Meaning | Your action |
|---|---|---|
| "PR submitted — confirm receipt" | Intake confirmed | None |
| "Stage approved" | A gate passed | None — watch the tracker |
| "Approval refused" / "Targeted return — correction required" | Your request is back with you | Open it, fix the flagged items, re-Submit |
| "Award approved" | Decision made | Expect contract and PO steps; prepare to confirm completion later |

## H. Worked examples

*(All examples are fictional.)*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Marketing needs 40 branded winter jackets, estimated SAR 180,000, corporate context, need date in 8 weeks. **Starting state:** no request exists.

1. Command Center → **"Buy Something"**; search "jackets"; the catalogue has "Branded staff apparel — outerwear" under the Merchandising spend pool → add 40 to the cart.
2. **"Next"** → the checkout review shows the line, classification and coding preview → **"Create Request"**.
3. Answer the event question **No**; your department pre-fills from your HR record; write the justification once ("Winter staff kit for Q4 activations").
4. Attach the spec sheet; **"Submit"**.
5. Track in **"My Requests"**: Business Review ✓ → Budget Check ✓ → Approved flashes past (milestone) → Sourcing.
6. The buyer's route assessment lands on **RFQ** (a request for quotes) because of the value band. You see the chosen route in plain language on your request — never the rule table. The value bands are your site's settings; never quote threshold figures.
7. Tender, bidding and evaluation run staff-side; you answer one clarification about sizing through the request.
8. A notice tells you the award was approved; the PO is issued; goods arrive; you confirm completion (via your Business Approver if you cannot reach the PO form — see F6).

**Exception loop:** business review returns the request — "line 1: justify quantity 40 vs headcount 28". You edit only that line's description with the rationale, re-**Submit**; the same request resumes.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Submit request + spec | Business Approver | Submitted |
| Business Approver | Targeted return (flagged line) | Requester | Returned |
| Requester | Corrected line, re-submit | Business Approver | Business Review |
| Business Approver → FP&A → Buyer | Approvals + clearance | Buyer | Sourcing |
| Buyer …chain… PO Issuer | RFQ → award → PO | Requester (business owner) | Purchase Order → Delivery |

**Confidentiality and no-conflict rules:** you never see the three vendors' quotes or scores; had you been nominated as an evaluator on your own request, the system would have blocked it. **Common mistake:** raising a second request for the "extra 12 jackets" to keep it small — recovery: cancel the duplicate draft and use **"Request Amendment"** on the original (splitting patterns are audited).

### Example 2 — Event framework call-off

**Scenario facts:** you are an ops coordinator on the fictional "Desert Lights" festival; you need site cleaning services already covered by a cleaning framework agreement (an MSA — a standing contract you can order against; each order is a call-off). **Starting state:** the Event exists and is active; coverage is live.

1. Start the request **from the Event page** — the Event pre-fills and locks; the context is event; the event coding fills in.
2. Catalogue first: the covered cleaning item shows as available; add it with quantities and dates. "Under MSA" is a status the system works out from live coverage — never a box you tick.
3. Attach the four mandatory sourcing-pack documents (event context).
4. **"Submit"**. Business review and budget clearance run as normal — a call-off skips **competition only**, never business approval, budget, approval authority, vendor eligibility, PO authority or audit.
5. The buyer executes a call-off under the framework. Because the request is event-context, an **operational addendum** applies to the engagement regardless of pool — the event mandates it; the pool only shapes its content.
6. Stage chain: on an event-configured site your request may follow the shorter event chain with no tendering stages — your site's settings decide.
7. The PO issues against the framework; services are delivered during the event; you confirm completion.

**Exception loop:** coverage headroom runs out for one line → the system flags *MSA coverage exception — Procurement review required*, and that line goes down a normal competitive route as its own package while the covered line proceeds. You keep **one** request with per-package progress.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Event request from Event page + documents | Business Approver | Submitted |
| FP&A | Per-line clearance (event coding) | Buyer | Funded |
| Buyer | Call-off under coverage / split package for the uncovered line | PO Issuer | Call-off confirmed |
| PO Issuer | Issue PO | Vendor | Purchase Order |
| Requester | Completion confirmation | Closeout Approver | Toward Closed |

**Confidentiality and no-conflict rules:** internal event rate cards are confidential — requesters and vendors never see them. You cannot clear your own budget lines. **Common mistake:** reusing the same request for a *second* event's cleaning — one request = one Event; recovery: raise a separate request under the other event.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** you need a multi-year AV production partner, estimated SAR 3.5m, corporate context, multiple requirement lines across staging, audio and lighting pools. **Starting state:** none.

1. Build the request with **mixed lines**: two catalogue items plus one free-text line ("Immersive projection design — see brief"), each with its own spend pool; one justification at the top.
2. Recommend two vendors you know (considered only) via **"Recommend a Vendor"**; one is unknown → an onboarding task goes to the buyer team without blocking you.
3. **"Submit"**; business review passes; FP&A matches each line to its exact budget line and reserves funds per line (all-or-nothing across the request). One line is short → FP&A funds it by a governed transfer — you see the clearance outcome, not the mechanics.
4. Sourcing: the value band and line mix push the route to **RFP/Tender** (a request for full proposals). Incompatible lines split into separate execution packages — your request shows each package's progress and lineage.
5. The tender releases; you answer requester clarifications about the projection brief through the request. Sealed envelopes, committee evaluation (with the governed pass mark and weighting), dual-control commercial opening — all invisible to you by design.
6. The award is endorsed and approved; a formal contract is required at this value (contract triggers are your site's settings); Legal completes signature; the PO issues.
7. Delivery runs over months with milestone receipts; at the end you confirm completion and the Closeout Approver closes the file.

**Exception loop:** mid-tender you learn the lighting spec changed → **"Request Amendment"**; the request returns to Business Review, approvals re-run over the changed content, and the tender side handles the change through its own formal addendum — never by editing released content.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Multi-line request + brief | Business Approver | Submitted |
| FP&A | Per-line reservations + one transfer | Buyer | Funded |
| Buyer | Packages: RFP + direct low-value | Tender Admin | Tendering |
| Requester | Amendment (spec change) | Business Approver | Back to Business Review |
| Committees → Award Approver → Legal → PO Issuer | Evaluation → award → contract → PO | Requester | Purchase Order |
| Requester | Completion confirmation | Closeout Approver | Closed |

**Confidentiality and no-conflict rules:** you are excluded from the committee and from every approver list on this request; bid prices stay sealed from you permanently. **Common mistake:** emailing your preferred vendor the budget figure "to help them bid" — that is a confidentiality breach; recovery: report it to the Head of Procurement immediately so the tender team can assess the integrity impact (do not delete anything).

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| A message mentioning FD-001 at submit | A line is missing a required coding field for its context | Fill the named field; for event requests check the Event value | Requester | Do not blank the spend pool or fake a value to pass |
| A BUD-001 block reported on the request | No exact budget line / shortfall / incomplete coding | Read the verdict; fix your line coding only if named; otherwise FP&A transfers or creates the line | FP&A (Requester if coding) | Never ask anyone to "just approve"; funding is a gate |
| Cannot edit the header after submit | The header freezes outside Draft and Returned | Ask the stage owner for a targeted return, or use **"Request Amendment"** later | Stage owner | Direct edits to state or fields |
| Cannot see a colleague's request | Own-records-only rule (by design) | Ask the colleague or a staff role; do not request wider access "temporarily" | — | Sharing logins |
| Approve/Refuse buttons never appear on my own request | The no-conflict rule excludes you | Correct — a different approver decides; deadlocks escalate automatically | Approval engine | Approving via a second account |
| Return notice but unclear what to fix | Instruction not read / flagged lines missed | Open the return instruction and the flagged lines on the request | Requester | Re-submitting unchanged |
| Draft won't delete | The request is past Draft or Returned | Cancel (in Draft) or ask for a refusal or administrative cancel with a reason | Requester / Admin | Deleting via tricks |
| Emergency button refused | Outside the eligibility window or after award | Submit normally; escalate genuine urgency to the Head of Procurement | Requester → Head of Procurement | Fabricating urgency |
| "It's urgent, skip budget" pressure | Misunderstanding of fast-track | Even an approved fast-track cannot skip the protected stages (Business Review, Budget Check, Award) | Head of Procurement / Guardian | Protected stages |

## J. Checklists and quick reference

**Start-of-task**
- [ ] Right context: corporate BU or a specific Event (one Event per request)?
- [ ] Catalogue searched before writing free text?
- [ ] One business need = one request (no splitting)?

**Before Submit**
- [ ] Justification written once at the top
- [ ] Every line: spend pool, description, quantity, unit, need date
- [ ] Event requests: Event set + four sourcing-pack documents attached
- [ ] Coding complete (no missing-coding message on a trial submit)
- [ ] Vendor suggestions entered as recommendations only

**Handoff (after submit / after return)**
- [ ] Approval chain tracker visible and plausible
- [ ] Return instruction fully addressed; only flagged items changed
- [ ] Clarifications answered in-system

**Confidentiality / no-conflict**
- [ ] I did not attempt to approve, clear or evaluate my own request
- [ ] No bid, score or internal rate information shared or sought
- [ ] No approvals or requirements exchanged by email

**Status glossary (requester subset):** Draft — composing · Submitted — receipt confirmed · Business Review — business approval · Budget Check — funding clearance · Approved — milestone (automatic) · Sourcing→Evaluation — procurement executing · Award/Contract — decision and contract · Purchase Order/Delivery — order and receipt · Closed — file complete · Returned — **your action** · Rejected/Cancelled — terminal.

**Escalation (by role, never by name):** stuck approval → the current approver, then the Head of Procurement (deadlocks escalate automatically). Budget questions → the Budget Approver (FP&A). Catalogue gaps → the Category Manager. Emergencies → the Head of Procurement. Suspected integrity issue → the Guardian / Head of Procurement.

**Links:** [Business Approver & Department Head](02_business_approver_department_head.md) · [Budget Approver (FP&A)](03_budget_approver_fpa.md) · [Procurement Buyer](04_procurement_buyer.md) · [Goods Receiver & Closeout](19_goods_receiver_closeout.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
