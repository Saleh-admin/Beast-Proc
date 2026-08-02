# BEAST PROC Role Guide — Requester

## A. Guide identity

- **Role:** Requester — the business user who needs goods or services and starts a Purchase Request (PR).
- **System group mapping:** `beast_proc_core.group_role_requester` (implies the baseline group `beast_proc_core.group_beast_user`). The Requester group adds **no extra data permissions**; instead it activates *restrictions*: own-record visibility rules and a configuration blackout. **[Current]**
- **Audience:** every MDLBEAST employee who raises purchase requests — no procurement or finance knowledge assumed.
- **Purpose:** how to raise, track, correct and close out your own requests without ever needing (or being able) to touch anyone else's records.
- **Current-state:** as of **2026-08-02**, describing the `additional-changes` branch build. Where behavior depends on site configuration or is only planned, it is tagged.
- **Related roles / aliases:** "business owner" (the requester acting as the confirmer of delivered work at PO completion), "initiator". If you also hold a staff role (for example Buyer), the staff role's wider visibility applies on top — see [02_business_approver_department_head.md](02_business_approver_department_head.md) and the other role guides for those duties.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform, built on Odoo. Its core idea is simple: **one controlled record carries a business need from the moment you ask for something until the file is closed** — through business approval, budget clearance, sourcing, tendering, evaluation, award, contract, purchase order (PO), delivery and closure. Nothing moves by email, chat or side-agreement; every step is taken in the system, where it is validated, time-stamped and audited.

The document you own is the **Purchase Request (PR)** — one PR per business need, with one shared business justification on the header and one or more requirement lines. Each line carries its own classification (a mandatory **spend pool**), its own financial coding and — later — its own sourcing route. **[Current]**

Around the PR, the system runs several connected records you will mostly see as read-only progress: the buyer's **sourcing case** (how your need will be bought), a **tender / RFQ / RFP** if competition is required, an **evaluation** with committees, an **award**, possibly a **contract**, then the **PO**, **receipts** and a final **closeout**. You do not operate those records; you watch their progress from your request and act only when something is handed back to you.

What decides the path is **configuration, not preference**: a workflow definition sets the stages; an **Approval Matrix** decides who must approve at each approval stage based on value band, business context and organisation unit (this is the Delegation of Authority, **DoA** — an approval-time authority resolution, not a person's job title); **Segregation of Duties (SoD)** rules stop conflicts such as approving your own request; route rules pick the sourcing method. Tasks and in-app notifications tell each role when it is their turn, and every decision writes an append-only audit trail. **[Current]**

Requests exist in two business contexts: **corporate / Business Unit (BU)** procurement, and **event** procurement (tied to a `beast.event` such as a festival). The context changes what you must fill in at intake — event requests need the Event identified and event-specific documents — and can change the stage chain your request travels. **[Current]**, with the exact event stage chain being site configuration (see Section E).

Two sentences matter most for you as a Requester. First: the system is deliberately built so you **cannot** approve your own request, clear its budget, or sit on its evaluation committee — these are server-side blocks, not just hidden buttons. Second: you never need to know procurement rules to submit correctly — the catalogue, the checkout review and the error messages (each names a reason, a required action and an owner) walk you through it.

Typical corporate lifecycle strip **[Current]** (seeded workflow `BEAST.PR`; `returned`, `rejected`, `cancelled` are loop/exit states):

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

There is no separate "DoA approval" stage: DoA authority is resolved at approval time inside the approval stages. **[Current]** Route-dependent skips apply — direct and framework routes pass through the tendering/bidding/evaluation stages without tender activity, and event workflows can be configured with a shorter chain. **[Configuration-dependent]**

## C. Role definition

- **Mission:** state a business need once, completely and honestly; keep it correct when it is returned; confirm at the end that what was ordered actually arrived and served the need.
- **Authority / decision rights:**
  - Create, edit and submit your own PRs; delete only your own PRs while in `draft` or `returned`. **[Current]** (record rule `pr_rule_requester_unlink`)
  - Choose catalogue items or describe free-text needs; recommend vendors for consideration (consideration only — never a selection). **[Current]**
  - Request a controlled amendment while your PR is in sourcing/tendering/bidding/evaluation. **[Current]**
  - Raise an **Emergency request** (creates a Fast-Track authority record for Head of Procurement decision — you do not get emergency powers yourself). **[Current]**
  - Confirm PO completion as the business owner (server-side you are authorized; see the caveat in Section F, step F6). **[Current]**
- **Required inputs:** business justification (once, on the header), per line: spend pool, description, quantity, UoM, need date; the Event for event-context requests; supporting documents (four sourcing-pack document slots are mandatory for event context). **[Current]**
- **Outputs / evidence:** the submitted PR, its attached documents, your correction notes on returns, your completion confirmation.
- **Visibility:** you see **only your own PRs and lines** (`requester_id = you`) and your own buy-cart lines. **[Current]** Menu visibility is *not* the control — server-side record rules are: even a direct link to someone else's PR is refused.
- **Restricted information — you cannot read:** approval matrix rows, SoD rules, configuration versions/rules, notification rules, playbooks, financial-dimension rules, budget policy, guardian rules. These are deny-ruled for the Requester group; the engine resolves them for you under system authority so your submissions still work. **[Current]** You also never see other vendors' bids, evaluation scores or internal rate cards.
- **Never do:**
  - Never approve, endorse or budget-clear anything connected to your own request (blocked anyway — see SoD below).
  - Never split one need into several smaller PRs to stay under a threshold (anti-splitting detection audits band-jumping patterns to the Guardian). **[Current]**
  - Never bypass a return by starting a fresh PR to "avoid the comments".
  - Never send requirements or approvals by email as a substitute for the system.
- **SoD boundaries (server-enforced):**
  - **SOD-01 — you cannot approve your own PR.** The approval engine excludes you from every resolved approver set for your own request and re-checks at the moment of decision. **[Current]**
  - **SOD-08 — you cannot clear the budget for your own PR** (checked when budget clearance runs). **[Current]**
  - You cannot sit on the evaluation committee of your own request (blocked at committee constitution). **[Current]**
- **Handoffs:** upstream — none (you start the flow). Downstream — Business Approver (business review), Budget Approver / FP&A (funding), Procurement Buyer (sourcing). Returns come back to you with instructions.
- **Delegation / backup:** there is no requester-side delegation mechanism — a colleague raises their own PR. (Approver delegation exists but belongs to approver roles.) **[Current]**

## D. My work and navigation

How work reaches you:

1. **Command Center** — the landing page titled **"Command Center"** (menu "Command Center (ZHOME)"). Workspace tiles: **"Buy Something"**, **"My Work"**, **"My Requests"**; KPI buttons **"My Open Requests"**, **"Waiting for My Approval"**, **"My Open Tasks"**. **[Current]** (The fuller five-workspace redesign is direction only — deeper screens open standard forms. **[Planned]**)
2. **"Purchase Requests"** menu ▸ **"Create PR (ZPR01)"** and **"Purchase Requests (ZPR04)"** — ZPR04 is also what the **"My Requests"** tile opens; your record rules mean the list is already only your requests. **[Current]** ("PR Monitoring (ZPR05)" is a staff view you will not see.)
3. **"My Role Workspace"** — your open tasks (e.g. a returned-for-correction task) with **"Claim"** / **"Complete"** buttons. **[Current]**
4. **"My Notifications"** — in-app notices such as *"PR submitted — confirm receipt to requester"* (NTF-101), *"Approval refused…"* (NTF-104), *"Targeted return — correction required"* (NTF-105), *"Award approved — notify requester and buyer"* (NTF-107). Notifications ship in-app; email delivery is a site configuration. **[Configuration-dependent]**
5. **"My Launchpad"** — T-code shortcuts.

Finding a record: open **"My Requests"**, search by the PR reference (e.g. `PR/26/00307`) or filter by status. On the PR form, the **"Action HQ"** button is your cockpit for what to do next, and stat buttons open Documents, Timeline and Audit.

> **Control note:** menus you cannot see still exist for other roles; equally, seeing a menu never grants data access. Authorization is enforced by server-side access rights and record rules.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `draft` | You are composing the request | Build lines (catalogue-first), justification, docs; **Submit** | Spend pool per line; event/context keys; mandatory dimensions (FD-001 if missing) | Draft PR + attachments | Business Approver | **Cancel** allowed in draft | — |
| `submitted` | Confirmation only | None — wait | — | NTF-101 receipt | Business Approver | — | Stage SLA 16h (seeded) **[Configuration-dependent]** |
| `business_review` | Observation; may be **returned** to you | Answer clarifications if asked | — | — | Business Approver → FP&A | Refusal returns PR with flagged lines + instruction | 16h (seeded) |
| `budget_check` | Observation; budget errors may name you as owner | Correct coding **only if returned** | — | — | FP&A | Return loop as above | 16h (seeded) |
| `approved` | Milestone only (auto-passes) | None | — | Timeline entry | Buyer | — | — |
| `sourcing`–`evaluation` | Observation; **Request Amendment** window; clarification answers | Respond to buyer/tender-admin questions via the PR | Amendments are governed (wizard + return to business_review) | Amendment record | Buyer / Tender Admin / Committees | Amendment sends PR back to business_review | — |
| `awarded`, `contracted` | Observation | None | — | NTF-107 on award approval | Award Approver / Legal | — | — |
| `po_issued` → `delivered` | You confirm completion as business owner | Confirm the PO served the need (see F6 caveat) | Goods/services actually delivered | Completion confirmation | PO Issuer / Goods Receiver / Closeout | Non-conformance handled by receiver, not you | — |
| `closed` | Final state | None | — | Closure pack (staff-side) | — | — | — |
| `returned` | **Action stage for you** | Fix exactly what was flagged; **Submit** again | Read `return instruction` + flagged lines | Corrected PR (same reference) | Back to the stage that returned it | — | — |
| `rejected` / `cancelled` | Terminal | Start a new PR only if the need still exists | — | — | — | — | — |

Not applicable to this role: operating sourcing cases, tenders, bids, evaluations, awards, contracts, PO issuance, receipts, closures — those stages appear above only where you observe or are handed something back.

**Event-context stage chain:** the seeded workflow shipped in the repo is `BEAST.PR` only; workflow **routes** can send event-context PRs down a different definition — the live pilot site runs event PRs on a `BEAST.PR-EVENT` chain **with no sourcing/tendering stages** (procurement handled at object level, award approval at the `awarded` stage). Do not expect the identical stage bar on event and corporate requests. **[Configuration-dependent]**

## F. Step-by-step operating guide

### F1. Create a request — catalogue first (`draft`)

1. **Trigger:** you need goods or services.
2. **Where:** Command Center → **"Buy Something"** tile (opens *"Buy Something — Browse the Catalogue"*), or "Purchase Requests" ▸ **"Create PR (ZPR01)"** for the direct form.
3. **Browse & cart:** search the published catalogue (filter by spend pool). Add items to your cart — the cart is strictly personal. **[Current]**
4. **Can't find it?** Use the free-text path — in the catalogue browser the button **"Apply for a new item"** (hint: *"Can't find it? Apply for a new item — it's usable immediately"*). A free-text line requires **Spend Pool + Title + Description + Quantity** (plus UoM/estimate/date); the GL and financial coding resolve server-side from the pool — you never pick a GL. A governed catalogue request goes to the Category Manager in parallel; **you never wait on master data**. **[Current]**
5. **Checkout:** **"Next"** through the wizard to *"Buy Something — Checkout"* — a structured review of lines, classification, coding and what happens next — then **"Create Request"**. **[Current]**
6. **Context question:** answer *is this procurement related to an event?* Choosing the event Business Line makes the **Event mandatory**; a PR started from an Event page inherits it and cannot remove it. Corporate PRs require your department/organisation key instead. **[Current]**
7. **Header:** write the business justification **once** — never repeated per line.
8. **Vendor suggestions (optional):** use **"Recommend a Vendor"** — existing vendor or name + info. Recommendations are *considered only*; unknown vendors route an onboarding task to the buyer pool. **[Current]**
9. **Documents:** attach scope/specs. For **event** context the four sourcing-pack document slots are mandatory. **[Current]**
10. **Done when:** every line has a spend pool and the checkout review reads correctly.

### F2. Submit (`draft` → `submitted`)

1. **Where:** the PR form → **"Submit"**.
2. **What the system checks at submit:** context keys (Event for event PRs, department for corporate), mandatory financial dimensions per line (failure = **FD-001** *"Mandatory financial dimension missing"* — owner: Requester), per-line spend pool, event documents. Errors follow the standard format: *code — title / reason / required action / owner* — do what the "required action" line says. **[Current]**
3. **System result:** workflow `BEAST.PR` (or the route-resolved definition) starts; state `submitted`; NTF-101 confirms receipt; header fields freeze — outside `draft`/`returned` you cannot edit them. **[Current]**
4. **Next owner:** Business Approver.
5. **Done when:** status bar shows `submitted` and the approval-chain tracker appears on the form (✓ approved / ⏳ waiting / · upcoming). **[Current]**

### F3. Track progress (`submitted` → `awarded`)

1. **Where:** **"My Requests"** or the PR form; **"Action HQ"** summarizes the next action and owner.
2. Watch the approval chain live; the DoA preview shows who will decide, including any delegation basis, and **never includes you** for your own PR (SOD-01). **[Current]**
3. Budget outcomes appear on your PR as the validation status/summary; a block reads as **BUD-001** with the reason — the owner is FP&A, not you, unless the reason is your coding.
4. **Answer clarifications** through the PR chatter/comments when the buyer or tender admin asks — never by side email.
5. **Done when:** the PR advances stage by stage; you act only on returns.

### F4. Handle a return (`returned`)

1. **Trigger:** NTF-105 *"Targeted return — correction required"* and/or NTF-104 refusal notice; a task in "My Role Workspace"; PR state `returned`.
2. **Where:** open the PR; read the **return instruction** and the **flagged lines** — approvers flag exactly which lines need work. **[Current]**
3. Fix **only** what was flagged (editing re-opens in `returned`); do not change unrelated scope — that belongs in an amendment.
4. Press **"Submit"** again — the same workflow instance resumes at the stage that returned it; the reference never changes. **[Current]**
5. **Done when:** state leaves `returned` and the timeline shows the resume event.

### F5. Request a change after approval (amendment)

1. **Trigger:** the need changed while the PR is in `sourcing`, `tendering`, `bidding` or `evaluation`.
2. **Where:** PR form → **"Request Amendment"** → wizard *"Controlled Amendment"* → **"Open Amendment"**.
3. **System result:** the PR is returned to `business_review` to re-run approvals over the changed content — an amendment is never a silent edit. **[Current]**
4. **Done when:** the amended PR is re-approved and resumes.

### F6. Confirm PO completion (business owner)

1. **Trigger:** the PO for your request has been delivered; Procurement asks the business owner (you, the requester) to confirm the engagement is complete before the file closes.
2. **Authority:** the server accepts completion confirmation from **the PR requester or a Business Approver**. **[Current]** However, the **"Confirm Completion"** button on the PO screen is shown to Business Approvers/admins, and the PO menus are not part of the requester surface — in practice you may be asked to confirm via your Business Approver or a task. The requester-facing path is **[Not evidenced]** as a button of its own; ask your Business Approver to record it with you if you cannot reach the PO form.
3. **Done when:** the PO control records completion confirmation; closure can proceed (Closeout Approver owns the final close).

### F7. Emergency (exception, not a route)

1. **Trigger:** genuine business-continuity urgency inside the eligibility window.
2. **Where:** PR form → **"Emergency request"**. Requires an emergency reason and need date; blocked in post-award/terminal states. **[Current]**
3. **System result:** a draft Fast-Track authority record (EPA) opens with a Head of Procurement decision task (24-hour decision deadline policy; a late decision is a logged breach, not a block) **[Current]**; everything is guardian-flagged and reviewed after the event.
4. **Never** treat emergency as a way to skip budget or approval — protected stages cannot be skipped even under fast-track. **[Current]**
5. **Done when:** the Head of Procurement approves or rejects the EPA; you proceed accordingly.

### F8. Cancel

1. **Where:** PR form → **"Cancel"** — available **only in `draft`**. **[Current]**
2. After submission you cannot cancel yourself: ask the current stage owner to refuse/return, or escalate to the System Administrator (an in-flight administrative cancel lands the PR in `rejected` with a mandatory reason). **[Current]**

### F9. Follow up a new-item catalogue request

1. **Trigger:** you used the free-text path or **"Apply for a new item"**; a governed catalogue request went to the Category Manager in parallel with your PR.
2. **Where:** "Catalogue" ▸ **"New Item Requests"** shows request progress (`new → in_review → financial_mapping → approved`); your PR never waits on it — the free-text line proceeds on its own coding. **[Current]**
3. **Your part:** answer the Category Manager's clarifications about the specification; FP&A completes the financial mapping.
4. **Done when:** the item is published (next time you can pick it from the catalogue) or the request is rejected with a reason.

### F10. Raise master-data or access requests

1. **Where:** the **"Master Data Requests"** and **"Access Requests"** menus are part of the baseline surface — use them to request a new master-data value (e.g. a missing coding value) or an access change, instead of asking informally. **[Current]**
2. **Flow:** you **"Submit"**; a Business Approver endorses (**"Business Owner: Endorse"** / **"Grant"**); master-data requests then pass FP&A mapping before the value is published. **[Current]**
3. **Done when:** the request shows `published` / `granted` — or `rejected` with a reason you can address.

## G. Decision guide

**Catalogue item vs free-text line**

| Situation | Do this |
|---|---|
| The item exists in the published catalogue | Pick it — pool, classification, coding auto-fill |
| Similar item exists but wrong spec | Pick the closest and note differences, or free-text with the correct spend pool |
| Nothing fits | Free-text line (Spend Pool + Title + Description + Qty); catalogue request runs in parallel — do not wait |

**Corporate vs event context**

| Question | Corporate (BU) | Event |
|---|---|---|
| Related to an event? | No | Yes — Event field mandatory, inherited if started from the Event |
| Extra intake burden | Department/org key | Event + four sourcing-pack document slots + event dimension |
| Stage chain | Seeded `BEAST.PR` | Possibly a shorter event workflow **[Configuration-dependent]** |
| One PR, two events? | n/a | Never — one PR = one Event; different events = separate PRs |

**Returned vs rejected vs amend**

| Signal | Meaning | Your move |
|---|---|---|
| `returned` + instruction | Fixable defect | Correct flagged items, re-**Submit** (same PR) |
| `rejected` | Need refused | New PR only if the need genuinely persists — address the rejection reason |
| Scope changed mid-flight | Not a defect | **"Request Amendment"** (returns to business_review) |

**Budget error on your PR**

| Verdict you see | Whose problem | Your action |
|---|---|---|
| FD-001 missing dimension | Yours | Fill the named dimension on the line |
| BUD-001 "no GL — signature incomplete" | Usually coding/classification | Check the line's spend pool/catalogue item; FP&A can correct the GL governedly |
| BUD-001 "no exact budget line" / "SHORT …" | FP&A's (transfer/materialize) | Wait; answer questions if asked |

**Normal vs emergency:** if the need date is beyond normal lead time, submit normally. Emergency is only for the governed exception window and always ends in a recovery review.

**Which notification means what**

| Notification | Meaning | Your action |
|---|---|---|
| NTF-101 "PR submitted — confirm receipt" | Intake confirmed | None |
| NTF-103 "Stage approved…" | A gate passed | None — watch the tracker |
| NTF-104 "Approval refused…" / NTF-105 "Targeted return — correction required" | Your PR is back with you | Open the PR, fix flagged items, re-Submit |
| NTF-107 "Award approved — notify requester and buyer" | Decision made | Expect contract/PO steps; prepare to confirm completion later |

## H. Worked examples

*(All examples are fictional.)*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Marketing needs 40 branded winter jackets, est. SAR 180,000, corporate context, need date in 8 weeks. **Starting state:** no PR exists.

1. Command Center → **"Buy Something"**; search "jackets"; the catalogue has "Branded staff apparel — outerwear" under the Merchandising spend pool → add 40 to cart.
2. **"Next"** → checkout review shows the line, classification path and coding preview → **"Create Request"**.
3. Answer the event question **No**; department pre-fills from your HR record; write the justification once ("Winter staff kit for Q4 activations").
4. Attach the spec sheet; **"Submit"**.
5. Track in **"My Requests"**: business review ✓ → budget check ✓ → `approved` flashes past (milestone) → `sourcing`.
6. The buyer's route assessment lands on **RFQ** (value band; a configured band decision — you see the resolved route in plain language on the PR, never the rule table). **[Configuration-dependent]** thresholds; never quote figures — the Approval Matrix and route bands are configuration.
7. Tender/bidding/evaluation run staff-side; you answer one clarification about sizing via the PR.
8. NTF-107 tells you the award was approved; PO is issued; goods arrive; you confirm completion (via your Business Approver if you cannot reach the PO form — see F6).

**Exception loop:** business review returns the PR — "line 1: justify quantity 40 vs headcount 28". You edit only that line's description with the rationale, re-**Submit**; the same instance resumes.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Submit PR + spec | Business Approver | `submitted` |
| Business Approver | Targeted return (flagged line) | Requester | `returned` |
| Requester | Corrected line, re-submit | Business Approver | `business_review` |
| Business Approver → FP&A → Buyer | Approvals + clearance | Buyer | `sourcing` |
| Buyer …chain… PO Issuer | RFQ → award → PO | Requester (business owner) | `po_issued` → `delivered` |

**Confidentiality & SoD:** you never see the three vendors' quotes or scores; had you been nominated as an evaluator on your own PR, constitution would have blocked it. **Common mistake:** raising a second PR for the "extra 12 jackets" to keep it small — recovery: cancel the duplicate draft and use **"Request Amendment"** on the original (anti-splitting patterns are audited).

### Example 2 — Event framework call-off

**Scenario facts:** you are an ops coordinator on the fictional "Desert Lights" festival; you need site cleaning services already covered by a cleaning MSA (framework agreement). **Starting state:** the Event exists and is active; MSA coverage is live.

1. Start the PR **from the Event page** — the Event pre-fills and locks; context is event; the event dimension fills.
2. Catalogue-first: the covered cleaning item shows as available; add it with quantities and dates. "Under MSA" is a **computed** status from a live coverage line — never a checkbox you tick. **[Current]**
3. Attach the four mandatory sourcing-pack documents (event context). **[Current]**
4. **"Submit"**. Business review and budget clearance run as normal — a call-off **skips competition only**, never business approval, budget, DoA, vendor eligibility, PO authority or audit. **[Current]**
5. The buyer executes a framework call-off; because the request is event-context, an **operational addendum** applies to the engagement regardless of pool — the event mandates it; the pool only shapes its content. **[Current]**
6. Stage chain: on an event-configured site your PR may follow the shorter event workflow with no tendering stages. **[Configuration-dependent]**
7. PO issues against the framework; services delivered during the event; you confirm completion.

**Exception loop:** coverage headroom is exhausted for one line → the system flags *MSA coverage exception — Procurement review required* and that line goes down a normal competitive route as its own execution package while the covered line proceeds — you keep **one** PR with per-package progress. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Event PR from Event page + docs | Business Approver | `submitted` |
| FP&A | Per-line clearance (event dimensions) | Buyer | funded |
| Buyer | Call-off under coverage / split package for uncovered line | PO Issuer | call-off confirmed |
| PO Issuer | Issue PO | Vendor | `po_issued` |
| Requester | Completion confirmation | Closeout Approver | toward `closed` |

**Confidentiality & SoD:** internal event rate cards (Event Operational Pricelists) are confidential — requesters and vendors never see them. You cannot clear your own budget lines (SOD-08). **Common mistake:** reusing the same PR for a *second* event's cleaning — one PR = one Event; recovery: raise a separate PR under the other event.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** you need a multi-year AV production partner, est. SAR 3.5m, corporate context, multiple requirement lines across staging, audio and lighting pools. **Starting state:** none.

1. Build the PR with **mixed lines**: two catalogue items plus one free-text line ("Immersive projection design — see brief"), each with its own spend pool; one justification on the header.
2. Recommend two vendors you know (considered-only) via **"Recommend a Vendor"**; one is unknown → an onboarding task routes to the buyer pool without blocking you.
3. **"Submit"**; business review passes; FP&A resolves each line to its exact budget line and reserves per line (all-or-nothing across the request). One line is short → FP&A funds it by governed transfer — you see the clearance outcome, not the mechanics.
4. Sourcing: the value band and line mix push the route to **RFP/Tender**; incompatible lines split into separate execution packages — the PR shows you each package's progress and lineage. **[Current]**
5. Tender releases; you answer requester clarifications about the projection brief through the PR. Sealed bids, committee evaluation (technical floor and weighting per the governed defaults), dual-control commercial opening — all invisible to you by design.
6. Award is endorsed and approved; a formal contract is required at this value **[Configuration-dependent]** (contract triggers are configured); Legal completes signature; PO issues.
7. Delivery runs over months with milestone receipts; at the end you confirm completion and the Closeout Approver closes the file.

**Exception loop:** mid-tender you learn the lighting spec changed → **"Request Amendment"**; the PR returns to `business_review`, approvals re-run over the changed content, and the tender side handles the change through its own formal addendum — never by editing released content.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Multi-line PR + brief | Business Approver | `submitted` |
| FP&A | Per-line reservations + one transfer | Buyer | funded |
| Buyer | Packages: RFP + direct low-value | Tender Admin | `tendering` |
| Requester | Amendment (spec change) | Business Approver | back to `business_review` |
| Committees → Award Approver → Legal → PO Issuer | Evaluation → award → contract → PO | Requester | `po_issued` |
| Requester | Completion confirmation | Closeout Approver | `closed` |

**Confidentiality & SoD:** you are excluded from the committee and from every approver set on this PR; bid prices stay sealed from you permanently. **Common mistake:** emailing your preferred vendor the budget figure "to help them bid" — that is a confidentiality breach; recovery: report it to the Head of Procurement immediately so the tender team can assess integrity impact (do not delete anything).

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **FD-001** "Mandatory financial dimension missing" at submit | A line is missing a required dimension for its context | Fill the named dimension; for event PRs check the Event value | Requester | Do not blank the spend pool or fake a value to pass |
| **BUD-001** block reported on the PR | No exact budget line / shortfall / signature incomplete | Read the verdict; fix your line coding only if named; otherwise FP&A transfers/materializes | FP&A (Requester if coding) | Never ask anyone to "just approve"; funding is a gate |
| Cannot edit header after submit | Header freezes outside `draft`/`returned` | Ask the stage owner for a targeted return, or use **"Request Amendment"** later | Stage owner | Direct state/field edits |
| Cannot see a colleague's PR | Own-record rule (by design) | Ask the colleague or a staff role; don't request wider access "temporarily" | — | Sharing logins |
| Approve/Refuse buttons never appear on my own PR | SOD-01 exclusion | Correct — a different approver decides; deadlocks auto-escalate | Approval engine | Approving via a second account |
| Return notice but unclear what to fix | Instruction not read / flagged lines missed | Open the return instruction + flagged lines on the PR | Requester | Re-submitting unchanged |
| Draft won't delete | PR is past `draft`/`returned` | Cancel (draft) or ask for refusal/administrative cancel with reason | Requester / Admin | Deleting via tricks |
| Emergency button refused | Outside eligibility window or post-award state | Submit normally; escalate genuine urgency to Head of Procurement | Requester → HoP | Fabricating urgency |
| "It's urgent, skip budget" pressure | Misunderstanding of fast-track | Even approved fast-track cannot skip protected stages (business review, budget check, award) | HoP / Guardian | Protected stages |

## J. Checklists and quick reference

**Start-of-task**
- [ ] Right context: corporate BU or a specific Event (one Event per PR)?
- [ ] Catalogue searched before writing free text?
- [ ] One business need = one PR (no splitting)?

**Before Submit**
- [ ] Justification written once on the header
- [ ] Every line: spend pool, description, qty, UoM, need date
- [ ] Event PRs: Event set + four sourcing-pack documents attached
- [ ] Dimensions complete (no FD-001 on trial submit)
- [ ] Vendor suggestions entered as recommendations only

**Handoff (after submit / after return)**
- [ ] Approval chain tracker visible and plausible
- [ ] Return instruction fully addressed; only flagged items changed
- [ ] Clarifications answered in-system

**Confidentiality / SoD**
- [ ] I did not attempt to approve/clear/evaluate my own request
- [ ] No bid, score or internal rate information shared or sought
- [ ] No approvals or requirements exchanged by email

**Status glossary (requester subset):** `draft` composing · `submitted` receipt confirmed · `business_review` business approval · `budget_check` funding clearance · `approved` milestone (auto) · `sourcing`→`evaluation` procurement executing · `awarded`/`contracted` decision & contract · `po_issued`/`delivered` order & receipt · `closed` file complete · `returned` **your action** · `rejected`/`cancelled` terminal.

**Escalation (by role, never by name):** stuck approval → the current approver, then Head of Procurement (deadlocks auto-escalate). Budget questions → Budget Approver (FP&A). Catalogue gaps → Category Manager. Emergencies → Head of Procurement. Suspected integrity issue → Guardian / Head of Procurement.

**Links:** [02_business_approver_department_head.md](02_business_approver_department_head.md) · [03_budget_approver_fpa.md](03_budget_approver_fpa.md) · [04_procurement_buyer.md](04_procurement_buyer.md) · [19_goods_receiver_closeout.md](19_goods_receiver_closeout.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
