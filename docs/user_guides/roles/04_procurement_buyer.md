# BEAST PROC Role Guide — Procurement Buyer

## A. Guide identity

| | |
|---|---|
| **Role** | Procurement Buyer |
| **Your access role** | The system calls it **Procurement Buyer**. An administrator assigns it. It includes basic staff access. |
| **Who else holds it** | Heads of Procurement and PO Issuers automatically hold Buyer access too — they can do everything in this guide. |
| **Audience** | Procurement staff who run sourcing: route assessment, sourcing strategy, framework call-offs, preparing RFQ/RFP/Tender hand-offs, award recommendation, purchase-order readiness |
| **Purpose** | Explain what the Buyer does at each stage, which buttons to press, which controls apply, and where the Buyer's authority stops |
| **Current-state as of** | 2026-08-02. This guide describes the newest build, not yet released to the live system. |
| **Related roles** | [Head of Procurement](06_head_of_procurement.md) (includes Buyer), [PO Issuer](18_po_issuer.md) (includes Buyer), [Category Manager](05_category_manager.md), [Tender Administrator](07_tender_administrator.md), [Award Approver](16_award_approver_committees.md) |
| **Aliases** | "Buyer", "Procurement Officer", the person assigned to a procurement case |

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement control platform. It carries every purchase from the first business need to final closure as **one controlled record**: a Purchase Request (PR) that is submitted, reviewed, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed. Every step is audited. Every authority comes from configuration, never from personal preference.

The platform is deliberately **configuration-driven**. Only the workflow engine moves a request between stages. The Approval Matrix decides *who* approves at each approval stage, by value band, department and context. Approval authority — who may approve at a given value — is worked out at the moment of approval; it is not a stage of its own. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block actions such as approving your own request. Tasks and deadlines route work to role pools. Documents, comments and a permanent, unchangeable audit trail travel with the record. What a screen shows you is presentation only — the real controls sit inside the system and cannot be bypassed from the screen.

Know the records and you know the system. A **request** (PR) is the requester's need: one per business need, one shared justification, many requirement lines. A **procurement case** is the Buyer-side execution record, created for each compatible package of request lines. A **tender** is the sourcing exercise (RFQ, RFP or full tender) with sealed vendor envelopes. Do not confuse it with a business **event** (a festival such as SoundStorm), which carries its own Event financial dimension. An **award** records the winner. A **contract** covers it where policy requires one. A **purchase order (PO)** commits money. **Receipts** prove delivery. **Closeout** ends the file. Requests run in one of two contexts — **corporate / Business Unit (BU)** or **Event** — and the context changes the required documents, financial coding and addenda.

The standard corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Procurement Buyer acts across the BEAST PROC journey](published/assets/figures/lifecycle_04.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Loop states: Returned, Rejected, Cancelled. Approved is a recorded milestone, not a waiting room — the request moves straight on into Sourcing. Direct and framework routes pass through Tendering, Bidding and Evaluation without stopping. Event requests may follow a shorter configured workflow, so never promise the same stage bar for every request — your site's settings decide this.

For you, BEAST PROC turns "how do we buy this?" into a governed decision. The route engine *recommends* one of six sourcing routes from published rules. You confirm the recommendation, or deviate with a documented reason and the configured deviation approver. Your strategy approval either executes a framework call-off or creates the tender the Tender Administrator runs. Work in the system — never by email or side-channel. Every route, deviation, recommendation and PO then carries its reason, its approver and its audit trail. That is what makes your decision defensible.

## C. Role definition

**Mission.** Turn approved requirement lines into the right sourcing execution — framework call-off, direct purchase or competitive exercise — at the best defensible outcome. Then carry the result through award recommendation to a ready purchase order.

**Authority / decision rights:**
- Own and work procurement cases: **Assess Route**, **Confirm Route** (deviating needs a reason plus the deviation approver), **Approve Strategy**.
- Execute framework call-offs under a valid framework agreement (MSA): press **Confirm** on the call-off. The system re-checks the remaining ceiling at that exact moment, so two call-offs can never spend the same money.
- Confirm the evaluation template proposed for a competitive exercise (**Confirm Template**).
- Drive the award record: **Propose Basis**, **Propose (Lowest Compliant)**, **Recommend**, **Open BAFO Round**, **Re-Award**, **Submit for DoA Approval** (send for approval-authority sign-off).
- Support the vendor lifecycle: **Start Qualification** and **Mark Qualified** on vendor profiles; recommend and invite vendors.
- Prepare purchase orders: **Run Readiness Checklist**, **Create PO**. Issuing the PO is the [PO Issuer](18_po_issuer.md)'s exclusive act.
- Support delivery: activate delivery plans; **Certify** receipts (shared with the Goods Receiver — a no-conflict rule stops the person who received the goods also certifying them).

**Required inputs.** An approved, budget-cleared request with lines classified to spend pools. Published routing rules. Qualified-vendor data. Framework coverage records where they apply.

**Outputs / evidence.** A confirmed route with its recorded basis. Documented deviations. A completed sourcing strategy. A draft tender (competitive routes) or executed call-offs. An award recommendation, with written justification whenever the winner is not the lowest bidder. PO records. The system writes each of these to the audit trail automatically.

**Visibility.** Buyers see all requests, procurement cases, tenders — including both envelopes (the sealed-scoring blackout applies to evaluators, not to Buyers) — awards, vendor profiles, PO records and delivery records. You can technically read event operational pricelists, but the confidential Event Pricelists menu is not shown to Buyers. Treat internal rates as confidential. Never share them with vendors or technical evaluators.

**Restricted information.** Never expose internal operational cost rates, other vendors' bid content, or evaluation scores to any vendor. Clarification answers go to all bidders equally, through the Tender Administrator.

**Never-do actions.**
- Never act as the **only final award approver** — a built-in no-conflict rule blocks a Buyer being the sole approver of the final award.
- Never open sealed bids — bid opening is the [Bid Opener](08_bid_opener.md)'s dual-controlled ceremony.
- Never edit a request's stage directly — only the workflow engine moves stages; the system refuses any direct change (it shows a message mentioning APR-001).
- Never split a requirement to slip under a value band. The system watches for related purchases from the same unit and category within a 30-day window. As shipped it warns; your site can set it to block instead.
- Never instruct a vendor outside the tender record while a tender is live.

**No-conflict boundaries.** You cannot be the sole final award approver. You cannot certify a receipt you received yourself. A route deviation is meant to be approved independently of the person who wrote it — see the honesty note in F2.

**Handoffs.** Upstream: FP&A hands over a budget-cleared request; Approved moves straight into Sourcing, and an automatic notification puts it on the Buyer worklist. Downstream: competitive routes hand a draft tender to the [Tender Administrator](07_tender_administrator.md); awards go to the [Committee Chair](13_committee_chair.md) for endorsement, then to the award approval chain; ready POs go to the [PO Issuer](18_po_issuer.md); contracts go to [Legal](17_legal_contract_manager.md).

**Delegation / backup.** Cases are assigned automatically: category familiarity first, then whoever has the fewest open cases. There is no Buyer-specific delegation record. Role membership itself is managed through dated access assignments; a delegated assignment needs a reason. Approval-side delegation is managed by the [Head of Procurement](06_head_of_procurement.md).

## D. My work and navigation

How work reaches you:
1. **Notification** — "My Notifications" tells you when a request reaches Sourcing.
2. **Tasks** — "My Role Workspace": the workflow engine creates a stage task for your role group, with a deadline on a Sunday–Thursday calendar. **Claim** it, finish with **Complete**.
3. **Worklists** — menu **Sourcing ▸ Sourcing Workbench** is your case queue; **Sourcing ▸ Framework Coverage** and **Sourcing ▸ Framework Call-offs** for framework-agreement work.
4. **Command Center** — the home page shows workspace tiles; the **"Procurement Cases"** tile opens the Sourcing Workbench. KPI buttons: "My Open Requests", "Waiting for My Approval", "My Open Tasks", "Open POs", "Oldest PO (days)".

Menus a Buyer can see: "Purchase Requests" including PR Monitoring; "Sourcing"; "Tendering" (Tender Monitor, Bid Management); "Evaluation" is *not* a Buyer menu — reach evaluation records from the tender's **Open Evaluation Workspace** button or from the request's shortcut buttons; "Award ▸ Award Center"; "Purchase Orders (BEAST) ▸ PO Readiness & Issuance"; "Delivery & Closure"; "Vendors"; "Estimation" (the confidential Event Pricelists entry is hidden); "Contracts ▸ Contract Register" (read); "Reporting"; "Configuration ▸ Procurement Setup" (Spend Classification; Procurement Playbooks are read-only unless you also hold a governance role).

**Finding a record.** Requests by reference under "Purchase Requests"; cases by request reference in the Sourcing Workbench; tenders under "Tender Monitor" (references start with TND/ and the year); awards in the Award Center; POs under PO Readiness & Issuance. The Command Center **Search** box looks everywhere.

Seeing a menu is not permission to act — the system checks your real access on every read and write.


### What it looks like

![A sourcing case — the recommended route, why it was recommended, and the route decision](published/assets/screens/sourcing_case.png)

*Screenshot — A sourcing case — the recommended route, why it was recommended, and the route decision.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Approved (auto-advance) | Nominal owner; milestone only | None — the engine passes straight to Sourcing | — | Timeline and audit entry | Buyer (Sourcing) | — | — |
| Sourcing | Notification plus stage task; cases created automatically per compatible line package | Assess route, confirm route, approve strategy per case | Published routing rules; deviation reason plus approver; anti-splitting; vendor floor | Confirmed route, completed case, new tender or executed call-off | Tender Administrator (competitive) / PO flow (call-off) | **Cancel Case** belongs to the Head of Procurement; request returns go via approvers | Stage deadline as configured — check with your administrator |
| Tendering / Bidding | Observation and support (vendor invitations, cost structures) | Support the Tender Administrator; confirm the evaluation template (**Confirm Template**) | The policy floor is checked automatically at release | Template confirmation is audited | Tender Administrator | Tender cancel/retender is the Head of Procurement's | — |
| Evaluation | Observation; prepare award inputs | Wait for the locked evaluation and closed committee | The ruling committee verdict must not be Rejected | — | Committee Chair / Bid Opener | The request cannot leave Evaluation while the verdict is Rejected | — |
| Award (approval stage) | I build the award before the stage; approving it belongs to others | **Propose** → **Recommend** → (chair **Endorse**) → **Submit for DoA Approval** | Allocations total 100%; every awarded line within the qualified vendor set; budget and financial coding valid; non-lowest justification; no open committee condition tasks | Award recommended/endorsed; audit entries | Award approval chain (from the matrix) | Chair **Return to Buyer** (note required) → award back to Draft | Non-lowest choices are flagged to the Guardian automatically |
| Contract | Observation | None (Legal owns it) | — | — | Legal / Contract Manager | — | — |
| Purchase Order | PO preparation | **Run Readiness Checklist**, **Create PO** | Every readiness check must pass (award, contract gate, budget, vendor, financial coding, price drift, dates, tax, CAPEX, blockers, subcontract) | PO record created | PO Issuer (**Issue PO**) | Cancel via **Cancel** (Buyer, PO Issuer or admin) | A vendor exception keeps the PO issued and gives you a 16-hour task |
| Delivery | Certification support | Optionally **Certify** receipts | Receiver and certifier must be different people; inspection evidence when flagged | Certified receipts | Goods Receiver / Closeout | Non-conformance loop | — |
| Closed | Observation | None | — | — | Closeout Approver | — | — |

**Not applicable to this role:** Draft and Submitted (Requester), Business Review (Business Approver), Budget Check (FP&A). The Buyer never approves those stages — and the no-conflict rules would block approving a request you raised yourself in any case.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![The six sourcing routes and their evaluation floors](published/assets/figures/fig_routes.svg)

*Figure — The six sourcing routes and their evaluation floors.*


### F1. Case intake and route assessment (stage: Sourcing)

1. **Trigger:** a request enters Sourcing. Cases are created automatically, one per group of compatible lines (same framework coverage, spend domain, evaluation mode and need date). You are assigned by category familiarity, then by fewest open cases. Your site can change how lines are grouped.
2. **Open:** Sourcing ▸ Sourcing Workbench → the case (state Intake).
3. **Review:** request lines, spend pools, need date, context (corporate or event), any requester vendor recommendations, existing framework coverage.
4. Press **Assess Route** (or **Re-assess Route**). The engine reads the published routing rules and recommends exactly one of six routes: framework call-off, direct purchase (low value), direct purchase (urgent), RFQ, RFP, or full tender. Precedence: valid framework coverage wins first; then urgency (need date closer than the configured lead time, with at least one qualified vendor); otherwise the configured value band; then any extra configured conditions.
5. **Control checks:** if no routing rules are published, the assessment refuses (a message mentioning APR-001) — escalate to the configuration owners, do not improvise. The anti-splitting check runs here (it warns as shipped; your site can make it block). If qualified vendors are below the configured floor for a competitive route, the case is flagged for market validation and an automatic alert goes out.
6. **System result:** the case moves to Route Assessment with the recommended route recorded and its basis auditable.
7. **Done when:** the case shows a recommended route you can accept — or deviate from, with your reasons ready.

> **Control note:** the value bands (per policy: below SAR 100k direct/low-value; 100k–500k RFQ; 500k–1M RFP; above 1M full tender) are governed configuration, not code. Quote your site's configured bands — the shipped starter bands differ from the policy bands until the Policy Pack values are applied.

### F2. Route confirmation and deviation (stage: Sourcing)

1. **Trigger:** case in Route Assessment.
2. **Review:** the recommended route against business reality — urgency, market depth, framework coverage, event constraints.
3. To accept the recommendation, press **Confirm Route**. The case moves to Strategy Approval; the confirmed route is written to the request and audited.
4. To deviate (choose a different route), first write a **deviation reason** on the case — confirming without one is refused (a message mentioning THR-001). Then press **Confirm Route**. The confirming user must be an approver resolved from the Approval Matrix rows set up for route deviations — or, if none are configured, the configured deviation authority, which defaults to the [Head of Procurement](06_head_of_procurement.md). The approval is recorded and audited, and the Head of Procurement is notified automatically.
5. **Honesty note on self-approval:** the intent is that a deviation is approved independently. Today the system checks that the confirming user holds the deviation authority — but it does **not** check that the person who wrote the deviation is different from the person approving it. Someone who is both Buyer and deviation approver could write and approve their own deviation in one act. This is a known control gap. Do not exploit it: have a different authorized person confirm deviations you wrote, and keep the deviation authority out of ordinary Buyer hands.
6. Market-validation cases (below the vendor floor) follow the same reason-plus-authority path even when the route does not change.
7. **Done when:** the case is in Strategy Approval and the request shows the confirmed route.

### F3. Strategy approval — starting the execution (stage: Sourcing)

1. **Trigger:** case in Strategy Approval.
2. Press **Approve Strategy** (a Buyer act by default; your site can change who holds it).
3. **System result by route:**
   - Framework call-off: call-offs are executed against the coverage line (see F4).
   - Competitive routes (RFQ, RFP, full tender): a **draft tender** is created with a task for the [Tender Administrator](07_tender_administrator.md), and an evaluation record is created automatically. Its template comes from the request's suggestion, then the playbook, then the route's allowed set — your site's settings decide the details.
   - Direct routes: no tender is created; the request passes through the tender and evaluation stages without stopping.
4. The case becomes Completed. The request leaves Sourcing only when **every** sibling case on it is completed or cancelled — the system refuses to move it earlier (a message mentioning APR-001).
5. **Done when:** the case is Completed and the follow-on record (tender or call-off) exists.

> **Control note — evaluation floor:** each route carries a minimum evaluation strength. RFP and full tender need full scoring; RFQ needs at least pass/fail; call-off and direct routes have no floor. A weaker configured evaluation mode cannot survive: releasing an RFP or tender line with a weaker mode is refused (a message mentioning APR-001). Remedies: split the lines, change the route, or get an authorized deviation.

### F4. Framework coverage check and call-off

1. **Trigger:** the route engine found valid framework coverage, or you check coverage proactively under Sourcing ▸ Framework Coverage.
2. **Review:** "Under MSA" is a **live, computed** status from a real coverage line — contracted supplier, covered item or pool, unit and price, validity dates, company and event applicability, quantity rules, remaining ceiling. It is never a stale checkbox.
3. When you approve the strategy of a framework call-off case, the call-offs are created. Open the call-off (Sourcing ▸ Framework Call-offs) and press **Confirm** — a Buyer act. The system re-checks the remaining ceiling at that exact moment, so two simultaneous call-offs cannot spend the same ceiling twice.
4. A confirmed call-off automatically creates the draft PO record; the framework's signed contract satisfies the contract requirement.
5. **Refusal path:** invalid or exhausted coverage produces a coverage-exception outcome ("Procurement review required"), and the need goes through the normal competitive path instead.
6. **Done when:** the call-off is Confirmed (then PO Created), or the exception is documented and the case re-assessed.

> **Control note:** a call-off skips *competition only*. It never skips business approval, budget clearance, approval authority, vendor eligibility, PO authority or audit. For event requests, a call-off does **not** remove a required event operational addendum.

### F5. Supporting a live RFQ/RFP/Tender (stages: Tendering, Bidding, Evaluation)

1. **Trigger:** a draft tender created from your case; the Tender Administrator prepares and releases it.
2. Your acts: confirm the evaluation template (**Confirm Template** — Buyer or Tender Administrator) before evaluation starts; help source invitations (the **Recommend a Vendor** wizard, "Recommend & Invite to Onboard"); monitor under "Tender Monitor".
3. **Control checks to watch:** release requires a published template, a future deadline, the minimum number of invitations against the frozen invitation list, criteria weights totalling 100 per kind (technical AND commercial are mandatory for RFP and full tender), and at least one controlled document. The system enforces all of this automatically when the Tender Administrator releases.
4. Stage gates: the request cannot leave Tendering, Bidding or Evaluation until the tender and evaluation reach the required states — released, then submissions closed, then evaluation completed and locked, committee closed, and a ruling verdict that is not Rejected.
5. **Never-do:** as a Buyer you can see both envelopes; evaluators cannot. Do not pass commercial content to technical evaluators before the commercial opening — the sealed-envelope separation has no exceptions.
6. **Done when:** the evaluation is locked and the committee is closed — award work can begin.

### F6. Award: propose, recommend, BAFO (before/at stage: Award)

1. **Trigger:** evaluation locked, committee closed, ruling verdict not Rejected.
2. Open Award ▸ Award Center → the award record. Only one live award can exist per tender — the system enforces this.
3. Press **Propose Basis** or **Propose (Lowest Compliant)** — the system fills the lines and basis, detects ties, and can suggest a best-and-final round. **Open BAFO Round** runs a best-and-final round when justified.
4. Press **Recommend**. The system checks automatically: evaluation locked, committee closed, verdict not Rejected; allocations total 100%; every awarded line within the confirmed qualified vendor set; the vendor can be invited; budget valid; financial coding valid; a written justification for any non-lowest choice (that exception is also flagged to the Guardian automatically); and no open evidence-required committee condition tasks. If a check fails, the on-screen message names the cause.
5. Hand to the [Committee Chair](13_committee_chair.md): **Endorse**, or **Return to Buyer** (a note is required; the award goes back to Draft).
6. After endorsement, press **Submit for DoA Approval** — this moves the request into the Award approval stage, where the approval chain resolved from the matrix decides. The shipped award-stage matrix rows are switched off, so a deployment must configure them — check with your administrator.
7. **No-conflict rules:** a Buyer cannot be the sole final award approver, and the requester is barred from endorsing or submitting.
8. If no acceptable bid exists, the **No Award** decision belongs to the Head of Procurement. After a No Award or a cancellation you may press **Re-Award** to start a new draft.
9. **Done when:** the award is Approved through the approval chain and the request moves to Contract.

### F7. PO readiness and creation (stage: Purchase Order path)

1. **Trigger:** award approved; contract requirement satisfied (or not required).
2. Open Purchase Orders (BEAST) ▸ PO Readiness & Issuance → the PO record.
3. Press **Run Readiness Checklist** — every check must pass: award approved, contract gate, budget reservation cleared, vendor can be invited, live financial coding, price drift within tolerance (ships strict at 0%; your site can change it), dates, tax, CAPEX, no blockers, subcontract control.
4. Press **Create PO** — this creates the purchase order from the frozen awarded package. Choose detailed awarded items or consolidated spend-domain lines; both reconcile to the identical award amount; consolidation never mixes different account codings; blank prices block the step — blank never means zero.
5. **Issue PO** is not yours unless you also hold the PO Issuer role — issuing confirms the PO and consumes the budget reservation.
6. **Done when:** the PO record shows PO Created and is handed to the [PO Issuer](18_po_issuer.md).

### F8. Vendor qualification support

1. **Trigger:** a needed vendor is unqualified (the system blocks inviting them and says so), or a requester's "recommend a vendor" task lands in the Buyer pool.
2. Open Vendors ▸ Vendor Master & Qualification → profile → **Start Qualification**, later **Mark Qualified** (a Buyer act).
3. **Restriction decisions are not yours:** **Restrict / Suspend** and **Lift Restriction** belong to the [Head of Procurement](06_head_of_procurement.md).
4. **Done when:** the vendor's qualification status allows the invitation.

## G. Decision guide

**Call-off vs competitive**

| Situation | Decision |
|---|---|
| Live framework coverage: item covered, supplier contracted, dates valid, ceiling headroom covers the need | Framework call-off — the route engine picks it first; confirm and execute |
| Coverage exists but is exhausted, expired or out of scope | Coverage exception → re-assess; competitive route per band |
| No coverage, need date inside the configured lead time, at least one qualified vendor | Direct purchase (urgent), with the urgency basis recorded |
| No coverage, value within the configured low band | Direct purchase (low value) |
| Otherwise | Competitive route per your site's configured value band (RFQ / RFP / full tender) |

**Deviation or not**

| Situation | Decision |
|---|---|
| The recommendation fits | **Confirm Route**, no reason needed |
| A business case for a different route | Write the deviation reason, get the resolved deviation approver (default: Head of Procurement), then confirm |
| Below the minimum qualified vendors on a competitive route | Market-validation reason plus deviation authority; expect automatic oversight notification |
| Tempted to split lines to fall under a band | Never — the anti-splitting check will record it; treat it as one need |

**Enough vendors vs exception:** the configured competition floor is 3 qualified invitees (your site can change it). Fewer is a formal exception with a documented reason and an oversight notification — never a silent proceed.

**Non-lowest award:** the lowest compliant bid needs no extra text. Any non-lowest recommendation requires a written justification, and the system flags the exception to the Guardian. Ties → consider **Open BAFO Round**.

**Contract vs direct-to-PO:** the contract requirement comes from configured triggers (default: amount above SAR 5,000,000 or duration over 12 months, plus specific yes/no triggers — your site can change these). The PO readiness checklist enforces the outcome — you never decide this by judgement alone.

**Corporate vs event:** the requester sets the context. For you it changes the workflow shape, the required documents (event requests need an operational addendum, shaped by the event profile and spend pool), the Event financial dimension, and which coverage applies.

**Technical vs commercial boundary:** you may see both envelopes; evaluators may not. Anything you pass into the evaluation must respect the blackout.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** The Facilities BU (corporate context) needs 40 office chairs, estimated SAR 180,000. No framework coverage. Three qualified furniture vendors exist.

**Starting state:** request PR/26/00901 is budget-cleared; Approved moves straight into Sourcing; a case is created and assigned to Buyer Bassem (fictional).

**Buyer actions:**
1. Bassem gets the notification and the stage task in My Role Workspace; opens Sourcing Workbench → the case.
2. **Assess Route** → recommends RFQ (value inside the configured RFQ band; no coverage; not urgent).
3. **Confirm Route** (no deviation) → case moves to Strategy Approval.
4. **Approve Strategy** → draft tender TND/2026/00101 created, with a Tender Administrator task; the evaluation is created automatically (RFQ floor = pass/fail).
5. Bassem presses **Confirm Template** on the evaluation and monitors release and bidding under Tender Monitor.
6. After evaluation lock and committee close, Award Center: **Propose (Lowest Compliant)** → **Recommend** → the chair endorses → **Submit for DoA Approval**.
7. After award approval (no contract needed at this value), PO Readiness & Issuance: **Run Readiness Checklist** → **Create PO** (detailed lines).

**Route + why:** RFQ — the configured value band, no coverage, no urgency.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| FP&A | Budget cleared; request moves on automatically | Buyer | Request in Sourcing; case in Intake |
| Buyer | Confirmed route and approved strategy | Tender Administrator | Draft tender; case Completed |
| Tender Administrator | Released tender, sealed bids | Committee / Bid Opener | Request in Evaluation |
| Buyer | **Recommend** with lowest compliant | Committee Chair | Award Recommended |
| Chair | **Endorse** | Award approval chain | Award Endorsed → request in Award |
| Buyer | **Create PO** | PO Issuer | PO record shows PO Created |

**Exception loop:** one vendor's bid arrives after the deadline — it is stored, flagged late, never sealed, and excluded automatically. Bassem does nothing manual.

**Confidentiality & no-conflict rules:** Bassem never passes prices to the technical evaluators. Bassem cannot be the sole award approver — the approval chain from the matrix decides.

**Final result:** PO created against the awarded package; the request proceeds to Purchase Order after issuance.

**Common mistake + recovery:** pressing **Approve Strategy** while a second case on the same request is still open, then wondering why the request stays in Sourcing. Recovery: the request only moves when *all* its cases are completed or cancelled — finish the other case, or ask the Head of Procurement to cancel it. Never ask an admin to force the stage.

### Example 2 — Event framework call-off

**Scenario facts:** Event "Nightfall 26" (fictional) needs site cleaning services for 10 days, SAR 320,000. An active framework agreement with CleanCo (fictional) covers "event site cleaning — crew-day", with SAR 900,000 remaining ceiling and event applicability. The request is raised in Event context, with the Event dimension set. An operational addendum is required because it is an event request (the spend pool shapes only the addendum's content).

**Starting state:** request PR/26/00912 budget-cleared, in Sourcing; one case created with the framework coverage matched.

**Buyer actions:**
1. **Assess Route** → framework call-off (coverage wins over everything else).
2. **Confirm Route** → **Approve Strategy** → call-off CALL/2026/00031 created against the coverage line.
3. Open the call-off → check item, unit, contracted price, dates, ceiling headroom → **Confirm** (the system re-checks the headroom at that moment).
4. The draft PO record is created automatically; readiness passes using the framework's signed contract; **Run Readiness Checklist** → **Create PO**.
5. Confirm the Event dimension carries through to the PO lines (the readiness checklist covers this).

**Route + why:** framework call-off — live coverage; the competition was already won at framework award time.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| FP&A | Cleared per-line reservations | Buyer | Request in Sourcing |
| Buyer | Route confirmed; strategy approved; call-off **Confirm** | PO flow | Call-off Confirmed → PO Created |
| Buyer | **Run Readiness Checklist**, **Create PO** | PO Issuer | PO record shows PO Created |
| PO Issuer | **Issue PO** | Vendor (portal) | PO Issued; reservation consumed |

**Exception loop:** the headroom check fails because a parallel call-off consumed the ceiling first. The confirm blocks; Bassem documents the shortfall — the need goes back through re-assessment to a competitive route (or Legal and the Head of Procurement renegotiate the framework). There is no Buyer-level override.

**Confidentiality & no-conflict rules:** contracted framework rates are internal; the vendor sees only its own PO. The call-off skipped competition — not budget, approval authority or PO authority.

**Final result:** cleaning ordered under the framework in days, fully audited, with the event addendum satisfied on the request side.

**Common mistake + recovery:** treating "Under MSA" as a checkbox and promising the requester a call-off before checking coverage. Recovery: coverage is computed live — always open Framework Coverage and check validity and ceiling before committing. If it is invalid, record the coverage exception and run the normal route.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** Corporate IT infrastructure refresh, first estimated at SAR 450,000 (RFQ band). Scoping doubles the estimate to SAR 1.6M across two packages (hardware; installation services). High risk → committees, sealed envelopes, the full award chain.

**Starting state:** request PR/26/00925 in Sourcing; two cases created (different spend domains and need dates).

**Buyer actions:**
1. **Assess Route** on case 1 → the recommendation lands in the RFP/tender band per your site's configured bands. Case 2 (services) recommends RFP.
2. Bassem believes the hardware needs full-tender rigor although the band says RFP: he writes a deviation reason ("market concentration; sealed two-envelope competition required") and routes the confirmation to the resolved deviation approver — the Head of Procurement confirms. The deviation is audited and the oversight notification fires.
3. **Approve Strategy** per case → two draft tenders created with Tender Administrator tasks; evaluations created automatically with the full-scoring floor (RFP/tender).
4. During tender preparation Bassem checks vendor depth: only 2 qualified vendors for installation → a market-validation exception is documented with the deviation authority; the Head of Procurement is notified; qualification of a third vendor starts (**Start Qualification** → **Mark Qualified**).
5. The tenders release (Tender Administrator), bids seal, the technical evaluation runs to lock, the Tender Administrator records **Confirm Qualified**, the Bid Openers run the dual-control commercial opening, the ranking computes, the committees vote and close.
6. Award Center per tender: the hardware bids tie within 1% → **Open BAFO Round**; after it closes, **Propose Basis** documents the basis. The recommended installation vendor is not the lowest (a stronger safety record scored higher) → the non-lowest justification is written, and the system flags the exception to the Guardian.
7. **Recommend** → chair **Endorse** → **Submit for DoA Approval**; the approval chain approves. Contract needed? The hardware engagement is below the SAR 5M default trigger and under 12 months → PO-only mode; readiness passes accordingly (your site's triggers decide).
8. **Run Readiness Checklist** → **Create PO** per package (consolidated lines for hardware; detailed for services — never mixing account codings).

**BU/event context:** corporate; no operational addendum; corporate financial coding.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Deviation documented; Head of Procurement approved | Head of Procurement | Case route confirmed as full tender |
| Buyer | Strategy approved ×2 | Tender Administrator | 2 draft tenders |
| Tender Administrator | Release; **Confirm Qualified** after technical lock | Bid Opener | Ceremony authorized |
| Bid Opener ×2 | Dual-control **Open Commercial Envelopes** | Commercial evaluators / Chair | Ranking computed |
| Committee Chair | Voting closed, **Endorse & Close**; award **Endorse** | Buyer → award chain | Award Endorsed |
| Award chain (matrix) | Approval decision | Legal / Buyer | Award Approved; request in Contract |
| Buyer | **Create PO** ×2 | PO Issuer | PO records show PO Created |

**Exception loop:** a committee vote is "approve with conditions" — the condition creates an evidence-required task that **blocks Recommend** until it is closed with evidence. Bassem chases the owner rather than trying to get around it.

**Confidentiality & no-conflict rules:** the tender preparer is kept out of the opening by a no-conflict rule. Bassem (who can see both envelopes) shares nothing with technical evaluators before the opening. Bassem cannot be the sole award approver. The deviation was approved by the Head of Procurement, not self-approved.

**Final result:** two POs on frozen awarded packages, with a complete audit chain from deviation to award exception.

**Common mistake + recovery:** confirming a route deviation yourself because you happen to hold the authority. Recovery: the system may allow it (see the honesty note in F2), but the intent is independent approval — route the confirmation to another authorized person and record it. If it already happened, tell the Head of Procurement and the Guardian rather than leaving it silent.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Assess Route** refuses: no published route policy (message mentions APR-001) | The routing rules are missing or unpublished | Escalate to the configuration owners to publish; do not hand-pick a route | Head of Procurement / Admin | Route engine |
| **Confirm Route** refuses (message mentions THR-001) | Deviation or market validation without a written reason | Write the reason on the case, re-confirm with the authorized approver | Buyer + deviation approver | Reason and authority requirement |
| **Confirm Route** refuses and names approvers | You are not a resolved deviation approver | Route the confirmation to a listed approver / Head of Procurement | Deviation approver | Approval authority |
| Request stuck in Sourcing | A sibling case is still open (or no cases exist) | Complete the remaining case, or the Head of Procurement presses **Cancel Case** | Buyer / Head of Procurement | All-cases-done rule |
| Tender release blocked: evaluation-mode conflict | The item or pool evaluation mode is weaker than the route's floor | Split lines, change route (governed), or get an authorized deviation | Buyer + Tender Administrator | Policy floor (can be raised, never lowered) |
| Vendor cannot be invited | Vendor unqualified or restricted | **Start Qualification** → **Mark Qualified**; restrictions need the Head of Procurement | Buyer / Head of Procurement | Qualification requirement |
| **Recommend** blocked | Verdict Rejected; allocations not 100%; a line outside the qualified set; budget or financial-coding failure; an open committee condition task; missing non-lowest justification | Fix the named cause — the message names the reason, the required action and the owner | As named by the message | Award recommend checks |
| A PO readiness row fails (for example price drift or financial coding) | Price moved against the award baseline (default tolerance 0%); coding invalid | Correct at the source (award/PO change control, or a governed coding correction), then **Run Readiness Checklist** again | Buyer / FP&A | Readiness checklist |
| Call-off **Confirm** fails on the ceiling | Headroom exhausted (possibly by a parallel call-off) | Document the coverage exception; re-assess the route; framework amendment via Legal | Buyer / Legal / Head of Procurement | Ceiling check |
| Anti-splitting warning | A band jump across related purchases within 30 days | Consolidate the need into one case or request; explain to the Guardian if flagged | Buyer | Anti-splitting control |

Every refusal message on screen names its code (such as APR-001, THR-001, QUO-001, BUD-001, FD-001), the reason, the required action and the owner — read the message before escalating.

## J. Checklists and quick reference

**Start-of-task (new case)**
- [ ] Notification / stage task claimed in My Role Workspace
- [ ] Request lines, spend pools, context (corporate/event) and need date reviewed
- [ ] Framework coverage checked live (never assume)
- [ ] Qualified-vendor depth checked against the configured floor

**Before Confirm Route**
- [ ] Recommendation understood (band / urgency / coverage basis)
- [ ] Deviating? Reason written; an authorized approver confirms (not the person who wrote it)
- [ ] No splitting of a single need across cases or requests to dodge a band

**Before Recommend (award)**
- [ ] Evaluation locked; committee closed; ruling verdict not Rejected
- [ ] Allocations total 100%; lines within the confirmed qualified set
- [ ] Budget and financial coding valid
- [ ] Non-lowest justification written (if applicable)
- [ ] No open evidence-required committee tasks

**Handoff checklist**
- [ ] Competitive route: draft tender and Tender Administrator task exist
- [ ] Call-off: coverage checked, **Confirm** done, PO record created
- [ ] Award endorsed before **Submit for DoA Approval**
- [ ] PO record handed to the PO Issuer (never issue it yourself without the role)

**Confidentiality / no-conflict rules**
- [ ] No commercial content to technical evaluators before the opening
- [ ] No internal rates or other vendors' content to any vendor
- [ ] Not the sole final award approver
- [ ] Not certifying a receipt I received

**Status glossary (Buyer subset):** case Intake → Route Assessment → Strategy Approval → Completed/Cancelled; tender Draft → Approved for Release → Released → (Clarification) → Submission Closed → Evaluation → Awarded (plus Superseded/Cancelled); award Draft → Recommended → Endorsed → Approved (plus No Award/Cancelled); call-off Draft → Confirmed → PO Created; PO record Draft → Ready → PO Created → Issued → Acknowledged → Closed.

**Escalation contacts (by role):** route deviation / no-award / vendor restriction / tender cancel → Head of Procurement; budget blocks → Budget Approver (FP&A); tender content → Tender Administrator; evaluation and committee → Committee Chair; contract questions → Legal / Contract Manager; exceptions and flags → Guardian.

**Links:** [Head of Procurement](06_head_of_procurement.md) · [Category Manager](05_category_manager.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [Award Approver & Committees](16_award_approver_committees.md) · [PO Issuer](18_po_issuer.md) · [Legal / Contract Manager](17_legal_contract_manager.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
