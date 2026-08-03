# BEAST PROC Role Guide — Vendor / Supplier Portal User

## A. Guide identity

- **Role name:** Vendor / Supplier Portal User — an external supplier's named person acting for their company in MDLBEAST's vendor portal.
- **System group mapping:** vendors sign in as standard external portal users — there is **no internal BEAST access role** for vendors. Your authority comes from an identity chain, not from a role: MDLBEAST's record of your company links to your company's qualification record, which names your personal login. Every tender invitation is addressed to that login through this chain, and the system only ever shows you your own company's records.
- **How you get in:** you sign in with your portal username and password. Vendor pages are reachable from /vendor and /my, and all BEAST vendor pages live under /vendor/beast/…. **E-mail links never carry access by themselves** — every BEAST vendor page requires you to be signed in. If a link from an e-mail doesn't work, sign in first.
- **Audience:** supplier account managers, bid teams, and catalogue administrators at vendor companies.
- **Purpose:** what you can do in the portal, what MDLBEAST can and cannot see of your bid before opening, and the gates (qualification, acknowledgements, deadlines) that decide whether your submission counts.
- **Current-state as of 2026-08-02.** Examples are fictional.
- **Related roles:** internally your counterparts are the [Tender Administrator](07_tender_administrator.md) (runs the tender), [Procurement Buyer](04_procurement_buyer.md) (qualification, POs), [Category Manager](05_category_manager.md) (your catalogue proposals), [Vendor Performance Owner](20_vendor_performance_owner.md) (your performance record). Do not confuse this role with the [External Reviewer](15_external_reviewer.md), an outside *evaluator* with a different portal.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. Internally it carries every purchase as **one controlled record** from the first request to final closure: a business need is requested and approved, funding is cleared, a sourcing route is chosen, competition is run where required, an award is approved, a contract is signed where required, a purchase order (PO) is issued, deliveries are received and certified, and the file is closed. MDLBEAST's setup — workflows, approval rules, approval authority, and no-conflict rules that stop one person holding both sides of a sensitive step — decides who does what. Tasks, notifications, documents and a permanent, uneditable history make every step owned and provable.

The internal journey (for orientation — you never see these stages directly) is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Vendor acts across the BEAST PROC journey](published/assets/figures/lifecycle_21.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

**Where you fit:** vendors meet this machine at four points. (1) **Competition** — you are invited to tenders, RFQs (requests for quotation) and RFPs (requests for proposal), ask questions, acknowledge addenda, and submit **sealed** bids through the portal. Sealing means your commercial content gets a digital fingerprint and is not used by MDLBEAST's evaluators until a recorded, two-person opening ceremony — and technical evaluators can never retrieve commercial content at all. (2) **Event operational facts** — for event procurements (festivals such as SoundStorm) you complete a typed **Event Operational Addendum** describing operational facts (shipping, crew, storage, catering…); MDLBEAST costs those facts internally with rates you never see. (3) **Orders** — you acknowledge issued POs in the portal. (4) **Your catalogue** — you maintain your own product and price catalogue and propose items; nothing you upload becomes MDLBEAST master data without internal governance.

Everything you do is attributed to your named login and your company's qualification record, and it is all recorded. Acting in the portal — not by e-mail — is what makes your bid valid: only portal submissions are sealed, timestamped by the BEAST server clock, and protected by the equal-treatment rules (anonymous published Q&A, addenda notified to all bidders alike). A bid e-mailed to a buyer is not a bid.

The rest of this guide is written from your seat: one company, one login, only your own records.

## C. Role definition

**Mission:** represent your company in MDLBEAST competitions and orders — accurately, on time, and through the portal.

**Authority / decision rights:**
- Accept or decline tender invitations; withdraw a bid (with a mandatory reason) before close.
- Ask clarification questions; acknowledge addenda.
- Author and submit your bid content: typed addendum responses, cost sheets, priced RFP lines or workbook, envelope documents.
- Acknowledge (or raise exceptions against) issued POs.
- Maintain your vendor catalogue and propose new items and prices.
- Declare subcontracting on engagements.

**Required inputs:** your portal login; a current qualification (see below); the tender documents, deadlines and addenda; your company's own pricing and operational data.

**Outputs / evidence:** acknowledgements, questions, typed addendum sections, sealed bid submissions with fingerprint-verified receipts, PO acknowledgements, catalogue import receipts, subcontract declarations.

**Visibility — what you can see:** your own invitations, the tender's published clarifications (all bidders see the same answers; askers stay anonymous), issued addenda for your tenders, your own submissions and receipts, your POs **only once they are issued** (and later acknowledged or closed), your own catalogue and imports, your own subcontract declarations.

**Restricted info — what you can never see:** other vendors' anything (bids, questions as attributed, prices, invitations); MDLBEAST internal rates and the confidential event pricing data; evaluation scores, committee records, award deliberations; budgets; internal settings. The system enforces this on its own side — it is not a display choice.

**Never do:**
- Never share your portal login or let colleagues submit under your name — every action is attributed to the named person.
- Never send bid content by e-mail or side channels; it will not be sealed and cannot be evaluated as a bid.
- Never put prices in **technical** envelope fields — the published response templates reject price content in technical fields, and mixing prices into technical material can compromise your bid's compliance.
- Never rely on someone "reopening" a closed tender — after close, the only paths are a formal addendum *before* close (deadline extension) or a governed retender.
- Never treat blank as zero: a blank price is a blocker, not a free item.

**No-conflict rules (yours to know):** MDLBEAST separates the preparer, opener and evaluator duties internally. Your protection: the person who released the tender can never open your sealed bid alone, opening is a two-person recorded ceremony, and the commercial envelopes of bidders who failed the technical stage are never opened at all.

**Qualification and expiry.** Your company's qualification record moves Invited → Pending → Validation → Approved, and can later Expire. MDLBEAST's profile of your company also tracks a status (Unqualified / In Progress / Qualified / Expired) plus a restriction status. Consequences:
- Tender invitations are qualification-gated — an unqualified or expired vendor is blocked at the invitation step.
- Awards require an invitable vendor; expiry discovered late can stall an award to you.
- Restriction (Restricted / Suspended) is decided internally by the Head of Procurement. Keep your documents current and respond to renewal requests early.

**Handoffs.** Upstream to you: invitations (Tender Administrator), addenda, POs (PO Issuer). Downstream from you: sealed bids (opened only in the opening ceremony), typed addendum responses (which feed MDLBEAST's internal estimate), catalogue proposals (Category Manager governance), PO acknowledgements (Buyer follow-up on exceptions).

**Delegation/backup:** additional named logins for your company are arranged with MDLBEAST vendor management. We could not confirm any self-service way to delegate access in the portal itself.

## D. My work and navigation

Sign in, then use these pages (exact on-page headings quoted):

| Page (heading) | Where | What it is |
|---|---|---|
| **"Tender Invitations"** | /vendor/beast/invitations (each invitation has its own detail page) | All your invitations, with per-tender **required actions** (acknowledge, addenda, typed addendum progress, price RFP lines, submit) |
| **"Clarifications — Tender"** | reached from the invitation | Ask questions (**Submit Question**) and read published answers — equal for all bidders, askers anonymous |
| **"Addenda — Tender"** | reached from the invitation | Issued addenda; **Acknowledge** each one (mandatory before you can submit) |
| **"Submit Bid — Tender"** | reached from the invitation | Envelope submission — **Validate & Submit (seals on close)** |
| **"Cost Sheet — Tender"** | reached from the invitation | Structured cost sheet: **Save Cost Sheet**, **Add requirement**, link **Fill Cost Sheet** |
| **"Catalogue & Pricing Workbook — Tender"** | reached from the invitation | Priced RFP lines: **Download Workbook (.xlsx)**, **Import Workbook**, **Confirm Catalogue Response** |
| **"Event Operational Addendum — …"** | reached from the invitation | Typed 13-section navigator: **Save Section**, **Answer this section Not applicable**, **Submit Complete Addendum** |
| Invitation actions | on the invitation page | **Acknowledge Participation** / **Decline** (also **Withdraw / Decline Participation** later, with a reason) |
| **"My Bid Submissions"** / **"Submission Receipt — Tender"** | /vendor/beast/submissions | Read-only receipts of what you submitted, with fingerprints (link **My Submission Receipts**) |
| Purchase orders | /vendor/beast/pos | Your issued POs and the acknowledgement action |
| **"Vendor catalogue"** / **"My catalogue — …"** / **"Catalogue import"** | /vendor/beast/catalogue | Your catalogue: **Download Excel template**, **Upload filled workbook**, **Confirm atomic import** |

Notifications reach you as portal messages or e-mails from the tender record (for example when vendors are invited, when addenda are issued, when a PO is issued). There is no vendor-facing "Command Center"; the pages above are the surface.

**Messages to expect (typical):**
- Invitation issued to your company (tender released).
- Addendum issued — acknowledge it before you can submit.
- Clarification answers published.
- Late-submission notice if your bid missed the deadline (it is stored, flagged, and excluded per policy).
- PO issued / transmission complete.
- Catalogue import results and proposal outcomes.

**Finding a record:** start at **"Tender Invitations"** — each invitation links to all its tender pages. POs are listed on the PO page; the catalogue and imports on the catalogue pages.

## E. Role stage map

The stages below are MDLBEAST's internal stages; you experience them as portal states.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Tendering → tender released | Invitation issued to my company | **Acknowledge Participation** or **Decline** (with a reason) | My qualification is current — an expired vendor is blocked at the invitation step | Invitation Acknowledged / Declined | Me (bid prep) | Decline ends participation | Bid by the published submission deadline (BEAST server clock) |
| Bidding (tender open) | Bid window open | Prepare and submit: questions, addenda acknowledgements, typed addendum, cost sheet, priced lines, envelopes; **Validate & Submit (seals on close)** | All issued addenda acknowledged; validation passes; no prices in technical fields; blank is never zero | Submitted bid + **Submission Receipt** with fingerprint | MDLBEAST (close & seal) | **Withdraw / Decline Participation** with a reason, before close only | Deadline is hard; late submissions are stored but flagged late and never sealed |
| Clarification window (tender paused) | Tender paused for Q&A | Read the answers; note: **submission is refused while the pause is on** | — | — | The Tender Administrator resumes bidding | — | — |
| Bidding close → Evaluation | Submissions sealed at close | Nothing — wait; respond only to formal clarification requests | — | Sealed bid (unchangeable) | Bid Opener / committees | No changes after close; no path back | — |
| Award / Contract | Award decided internally | Contracting if you win (an off-portal legal flow) | — | — | Legal / Buyer | — | — |
| Purchase Order | PO issued to my company | **Acknowledge** the PO (or raise an accept-with-clarification / reject exception) | The PO is visible only once issued | PO Acknowledged | Buyer (exceptions open a follow-up task) | An exception keeps the PO issued, with Buyer follow-up | — |
| Delivery | I deliver; MDLBEAST receives and certifies; non-conformances may be raised | Deliver per the PO; respond to non-conformance issues through your MDLBEAST contact (we could not confirm a portal page for this) | — | Delivery documents | Goods Receiver | Non-conformance correction loop | — |
| Any time | Catalogue upkeep | Maintain the catalogue, propose items and prices | The import must validate; it is all-or-nothing | Unchangeable import receipt; proposals → catalogue requests | Category Manager | Rejected proposals returned with reasons | — |

**Not applicable:** every internal stage from Draft through Sourcing, evaluation scoring, award approval, and closure. You never see or act on them.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![The vendor journey through the portal](published/assets/figures/fig_vendor_journey.svg)

*Figure — The vendor journey through the portal.*

![Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control](published/assets/figures/fig_envelopes.svg)

*Figure — Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control.*


### F0. First-time setup — how your access actually works

1. **Onboarding:** MDLBEAST vendor management invites your company; you complete the onboarding steps (general, business, billing and legal information) on the qualification record. Your company's record progresses Invited → Pending → Validation → Approved.
2. **Your login:** a named portal login is created for your company and linked on the qualification record. The system resolves every tender invitation to that login through the identity chain (company profile → qualification record → your login) — which is why invitations "belong" to a specific login, not loosely to a company e-mail address.
3. **Sign in** with your username and password at the portal; your landing pages are under /vendor and /my, and all BEAST pages under /vendor/beast/….
4. **If a colleague needs access:** arrange it with MDLBEAST vendor management (see Section C, delegation). Never share the existing login.
5. **Done when** you can open **"Tender Invitations"** and see your company's records — and only them.

> **Control note:** links in invitation e-mails are conveniences, not credentials. Access is granted by your signed-in session and the identity chain — never by possessing a link. If a link fails, sign in and navigate. Do not forward links expecting them to grant access to others: they can't, and sharing logins is prohibited.

### F1. Accept (or decline) an invitation

1. **Trigger:** a notification that your company is invited; the invitation appears under **"Tender Invitations"**.
2. **Where:** open the invitation detail page. The **required-actions** list on the tender tells you exactly what is outstanding (acknowledge, addenda, typed addendum progress, price RFP lines, submit).
3. **Review:** the scope, the deadlines (submission and clarification), and the required envelopes and documents.
4. **Action:** **Acknowledge Participation** — or **Decline** with a reason.
5. **System result:** the invitation moves to Acknowledged or Declined; MDLBEAST sees the response.
6. **Done when** the invitation is acknowledged and the required-actions list is your work plan.

### F2. Ask questions and track addenda

1. **Q&A:** on **"Clarifications — Tender"**, press **Submit Question** before the clarification deadline. Your identity as the asker is never exposed; answers are published to **all** invited vendors equally.
2. **Addenda:** every issued addendum appears on **"Addenda — Tender"**; press **Acknowledge** on each. **You cannot submit a bid while any issued addendum is unacknowledged.** An addendum may extend the submission deadline — always re-check the dates after acknowledging.
3. **Clarification window:** if the tender enters a clarification pause, **submission is refused until bidding resumes**.
4. **Done when** all addenda show acknowledged and your questions are answered, or the deadline has passed.

### F3. Complete the Event Operational Addendum (event tenders)

1. **Trigger:** the tender is for an event; the typed addendum appears in your required actions.
2. **Where:** **"Event Operational Addendum — …"** (from the invitation).
3. **What it is:** a typed, sectioned form (13 sections: Event → Supplier → shipping in both directions → Storage → Crew → Transport → Catering → Onsite → Plant → Insurance → HSE → Additional) capturing **operational facts** — what you need, what you bring, headcounts, weights, dates. Event and supplier details are prefilled and read-only; you never re-enter them, and the bid never silently updates your master data.
4. **Action per section:** fill the typed rows and **Save Section**, or press **Answer this section Not applicable**. Your progress (%) shows on the required actions.
5. **Control notes:** this is **not** your price. Mark each supplier-provided item's commercial treatment honestly (included / separately priced / excluded / unsure); anything "separately priced" must then appear in your commercial envelope. MDLBEAST costs the operational facts internally with **confidential rates you never see**.

> **Confidentiality:** the addendum flows one way. Your operational facts go in; MDLBEAST's internal rates, estimates and the resulting operational cost never come back out to you. Do not ask buyers for "the internal number" — they are barred from sharing it, and the request is noted.
6. **Action:** **Submit Complete Addendum** when every section is saved or marked not applicable.
7. **System result:** your submission feeds MDLBEAST's internal operational estimate (their side, invisible to you).
8. **Done when** the addendum shows complete in the required actions.

### F4. Price the bid — cost sheet and/or workbook

1. **Cost sheet:** on **"Cost Sheet — Tender"**, enter structured cost lines (quantity × duration × unit cost); use **Add requirement** for items the sheet doesn't list; **Save Cost Sheet** as you go. The cost sheet gets a digital fingerprint and **can no longer be changed once the tender leaves its open states** — finish before close.
2. **Priced RFP lines (workbook):** on **"Catalogue & Pricing Workbook — Tender"**: **Download Workbook (.xlsx)** (one worksheet per spend pool; MDLBEAST's requested lines are locked cells you cannot alter), fill in your prices, **Import Workbook**. The import is **all-or-nothing**: any error is reported row by row and nothing partial is saved; fix and re-import.
3. **New items:** rows you add that aren't in your catalogue become structured **catalogue proposals** routed into MDLBEAST's governance — they never publish themselves.
4. **Catalogue-response gate:** some tenders require your catalogue response before close — a complete import satisfies it automatically, or press **Confirm Catalogue Response** explicitly. Whether this gate applies is set per tender.
5. **Comparison semantics:** every requested line should end up priced / included elsewhere / excluded / no-bid / clarification required — **a blank is never treated as zero**. Unanswered lines currently show as a required action rather than hard-blocking submission — do not rely on that; answer everything.
6. **Done when** the cost sheet is saved, the workbook imported cleanly, and the required actions show pricing complete.

> **Control note:** the requested lines you price come from MDLBEAST's sealed tender lines — you cannot change their wording, quantity or identity, only respond to them. Anything extra you offer goes in as *your* sub-item or requirement, flagged for MDLBEAST review; your original wording and price are preserved word-for-word through any internal tidying on their side.

### F5. Submit the sealed bid

1. **Where:** **"Submit Bid — Tender"**.
2. **Pre-checks the system enforces:** the tender must be open for bidding (not paused for clarification, not closed); **all issued addenda acknowledged**; your envelope content must pass validation (problems are collected and reported, and the validation report is kept).
3. **Action:** press **Validate & Submit (seals on close)**.
4. **What sealing means for you:** your submission gets a digital fingerprint and a version number. If you submit again before close, the new version replaces the old one per envelope. At the close of submissions your bid is **sealed**, and the seal is verified again at opening — any mismatch stops the opening and is investigated, so your content cannot be altered undetected.
5. **What MDLBEAST sees before opening:** your bid is not evaluated until closing and the ceremony. Technical content is evaluated first, by technical evaluators who **cannot access your commercial envelope at all** (attempts are logged). Your **commercial envelope and pricing are used only after a recorded, two-person opening ceremony**, and **only if you passed the technical threshold — the commercial envelope of a bidder who failed the technical stage is never opened, ever**.

   | Moment | What MDLBEAST works with |
   |---|---|
   | Bid window open | Your acknowledgements, questions, addendum progress — not your envelope content as evaluation input |
   | After close (sealed) | Technical envelope → technical evaluators only; commercial envelope untouched |
   | Technical lock + recorded qualification confirmation | The list of technically qualified bidders |
   | Opening ceremony (two different Bid Openers, seals re-verified) | Qualified bidders' commercial envelopes + cost sheets |
   | Never | Non-qualified bidders' commercial content; a withdrawn or late bid's sealed content |

> **No-conflict rules (their side, your protection):** the person who released the tender is barred from opening bids; an opening needs prior authorization by one Bid Opener and execution by a *different* one; and every opening writes a permanent record that includes your bid's fingerprint.
6. **Timing:** lateness is judged by the **BEAST server clock** against the published deadline. Late submissions are stored and flagged late, are never sealed, and are excluded per policy (you are notified).
7. **Receipts:** **"My Bid Submissions"** / **"Submission Receipt — Tender"** show exactly what was received, when, and its fingerprint — keep these.
8. **Withdraw:** before close only, **Withdraw / Decline Participation** with a mandatory reason. Withdrawn bids are never sealed or opened. After close, withdrawal is refused.
9. **Done when** your receipt exists, no required actions remain, and the deadline hasn't passed.

### F6. Acknowledge a purchase order

1. **Trigger:** a notification that a PO was issued; it appears at /vendor/beast/pos (POs are visible to you only from issuance onward).
2. **Review:** lines, prices, dates and terms against your bid or award.
3. **Action:** acknowledge via the PO page. If something is wrong, use the exception path (accept with clarification, or reject) — the PO stays issued and a Buyer follow-up task is created (a 16-hour follow-up).
4. **Done when** the PO shows acknowledged (or your exception is with the Buyer).

### F7. Maintain your catalogue

1. **Where:** the **"Vendor catalogue"** pages.
2. **Action:** **Download Excel template** → fill it in → **Upload filled workbook** → review the validation → **Confirm atomic import**. Imports are staged, validated, and all-or-nothing, with a permanent receipt.
3. **Control notes:** your catalogue is yours — separate from everyone else's, versioned, with prices that cannot be changed within a version. It is **never published automatically** into MDLBEAST master data; proposals go through Category Manager governance.
4. **Done when** the import shows imported and your items and prices are current.

### F8. Declare subcontracting

1. **Trigger:** you intend to subcontract part of an engagement.
2. **Where:** subcontract declarations are records you can write on your own engagements through the portal. We could not confirm the exact page entry point in the current system — if you cannot find it, ask your MDLBEAST contact.
3. **Why it matters:** MDLBEAST enforces cumulative subcontracting limits internally (30% and 50% bands with committee approvals; second-tier subcontracting is prohibited by policy). An undeclared or over-limit subcontract can block the award or PO on their side. Declare early and accurately.
4. **Done when** the declaration is recorded and any MDLBEAST approval outcome is communicated.

## G. Decision guide

**Participate or decline:**

| Situation | Decision |
|---|---|
| In scope, deliverable, deadline feasible | **Acknowledge Participation** and plan against the required actions |
| Out of scope / no capacity | **Decline** with an honest reason (protects your standing) |
| Qualification expiring during the window | Renew immediately with vendor management — expiry blocks invitations to you |

**Question vs assumption:** never price an ambiguity — **Submit Question** before the clarification deadline. Answers are published to everyone, so you lose no advantage by asking.

**Invitation states and your move:**

| State you see | Meaning | Your move |
|---|---|---|
| Invited | Invitation issued, unanswered | **Acknowledge Participation** or **Decline** promptly |
| Acknowledged | You are in | Work the required-actions list |
| Declined | You are out | Nothing further (your reason is recorded) |
| Pre-bid vetting pending | MDLBEAST is reviewing your participation | Wait; respond to any information requests |
| Cancelled | Invitation withdrawn (e.g. the tender was cancelled or re-run) | Watch for a successor tender invitation |

**Where does a number go?**

| Content | Where |
|---|---|
| Prices, commercial terms | Commercial envelope / cost sheet / workbook only |
| Methodology, staffing, quality, HSE | Technical envelope (no prices — enforced) |
| Operational facts for an event | Event Operational Addendum (not prices) |
| Item you provide within your price | Addendum: treatment "included" |
| Item you provide at extra cost | Addendum: "separately priced" **and** priced commercially |

**Resubmit or withdraw:**

| Situation | Decision |
|---|---|
| Found an error before close | Fix it and submit again — the new version replaces the old envelope |
| Cannot honour the bid | **Withdraw / Decline Participation** with a reason, before close |
| After close | No changes possible; respond only to formal clarifications |

**PO acknowledge vs exception:** acknowledge only what you can deliver as written; otherwise raise the exception path — never "acknowledge and renegotiate later".

**Competitive tender vs framework call-off (what your workload looks like):**

| Signal | Competitive (RFQ/RFP/Tender) | Framework call-off |
|---|---|---|
| Invitation in the portal | Yes — full required-actions list | No — no competition is run |
| Bid content | Envelopes, cost sheet, workbook, typed addendum (event) | None |
| First thing you see | Invitation notification | The issued PO on the PO page |
| Your key control | Sealed submission before the deadline | Line-by-line PO check before acknowledging |
| Prices come from | Your bid | The framework's contracted prices |

## H. Worked examples

All examples are fictional (fictional vendor "Falcon Supplies Example LLC", a named bids login at that company).

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** MDLBEAST's IT Business Unit (corporate context) runs an RFQ for 200 monitors. Falcon is invited. Fictional refs: tender TND/2026/9101, PO P09920.

**Starting state:** the invitation is visible under **"Tender Invitations"**; required actions: acknowledge, price the lines, submit.

**My actions (vendor):**
1. **Acknowledge Participation.**
2. **"Clarifications — Tender"** → **Submit Question** about delivery staging; the published answer is visible to all bidders, my name to none.
3. **Download Workbook (.xlsx)**, price the requested lines (locked cells untouched), **Import Workbook**. The first import fails on one row (a unit-of-measure mismatch) — the error report names the row; I fix it and re-import (all-or-nothing, so nothing partial was saved).
4. **"Submit Bid — Tender"** → **Validate & Submit (seals on close)**. A receipt with a fingerprint appears under **"My Bid Submissions"**.
5. Weeks later, Falcon wins; PO P09920 appears on the PO page once issued; I acknowledge it.

**BU/event context:** corporate — no operational addendum required. **Route & why (their side):** RFQ, per MDLBEAST's configured value ranges.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Invitation | Me | Invitation Invited |
| Me | **Acknowledge Participation** | MDLBEAST | Acknowledged |
| Me | Priced workbook + sealed submission (receipt fingerprint) | MDLBEAST close/seal | Bid Submitted → Sealed at close |
| MDLBEAST (award/PO chain) | PO issued | Me | PO visible, then Acknowledged |

**Exception loop:** the failed workbook import (fixed and re-imported).
**Confidentiality & fairness:** my prices stayed sealed until MDLBEAST's recorded opening; I never saw competitors' data; my question was published anonymously.
**Final result:** a compliant bid, an award, an acknowledged PO.
**Common mistake + recovery:** e-mailing the priced workbook to the buyer "as backup" — it is not a bid and leaks your price outside the sealed channel. Recovery: import and submit through the portal before the deadline, and flag the e-mail to MDLBEAST.

### Example 2 — Event framework call-off

**Scenario facts:** Falcon holds a framework agreement (MSA — a standing master contract) with MDLBEAST for equipment rental. For a SoundStorm-style event, MDLBEAST executes a **call-off** under the framework — no competition, no invitation, no bidding for me this time. Fictional ref: PO P09931.

**Starting state:** nothing in **"Tender Invitations"** — correctly, because a valid call-off skips competition only; MDLBEAST's internal approvals, budget and PO authority all still ran on their side.

**My actions (vendor):**
1. Notification: PO issued. On the PO page I open P09931, check the items against the framework's contracted prices and the event dates, and acknowledge.
2. One line's delivery window clashes with site access; I raise it via the exception path instead of acknowledging blind — MDLBEAST's Buyer gets a follow-up task, the date is amended through their change control, and I then acknowledge.
3. Separately, I keep my **vendor catalogue** current (template → upload → **Confirm atomic import**) so future frameworks and tenders reference accurate items — my prices remain versioned and are never published automatically as MDLBEAST master data.

**BU/event context:** event — the PO carries the event engagement; my portal experience is order-side only. Had this been an event *tender*, an Event Operational Addendum would have been mandatory for every bidder.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| MDLBEAST call-off/PO chain | PO issued under the framework | Me | PO visible |
| Me | Exception (date clash) | Buyer | PO stays issued, follow-up task |
| MDLBEAST change control | Amended dates | Me | PO re-presented |
| Me | Acknowledge | MDLBEAST | PO Acknowledged |

**Exception loop:** the PO exception instead of a blind acknowledgement.
**Confidentiality & fairness:** framework prices are contractual; no competition data existed to protect; my catalogue stayed isolated.
**Final result:** a clean call-off delivery footing with an accurate acknowledgement.
**Common mistake + recovery:** acknowledging a wrong PO to "keep things moving" and renegotiating by phone — the acknowledged record then contradicts reality. Recovery: tell the Buyer immediately so the PO change-control path corrects it formally.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** MDLBEAST escalates an event staging package from RFQ to a formal sealed tender (multi-package, committees, two-person opening). Falcon bids. Fictional refs: tender TND/2026/9140, addendum ADD-2, a subcontract declaration for a crane operator.

**Starting state:** an invitation with a long required-actions list: acknowledge, typed Event Operational Addendum, cost sheet, priced RFP lines, addenda, submit.

**My actions (vendor):**
1. **Acknowledge Participation**; assemble the bid team.
2. **Event Operational Addendum:** complete all 13 sections — crew counts, shipping weights, storage needs; mark the generator supply "separately priced" (so it must also appear in my commercial pricing) and catering "Not applicable". **Save Section** each time; finally **Submit Complete Addendum**.
3. **Q&A:** two questions submitted; the answers are published to all bidders.
4. **ADD-2 issued** (a spec change plus a deadline extension): **Acknowledge** it — until I do, submission is blocked; the new deadline replaces the old.
5. **Cost sheet:** structured lines (quantity × days × unit cost), **Add requirement** for the separately-priced generator; **Save Cost Sheet** — finished before close, after which it can no longer be changed.
6. **Subcontracting:** declare the crane-operator subcontract (well under 30%); MDLBEAST checks its limits internally.
7. **Technical envelope:** methodology and HSE documents — no prices anywhere in technical fields (the template enforces this).
8. **Submit:** **Validate & Submit (seals on close)**. Two days later we correct a staffing table and submit again — the new version replaces the old, and the receipt updates.
9. **Close:** the bid is sealed. Silence is normal: technical evaluation happens first; my commercial envelope stays untouched until the recorded two-person opening — and would never be opened at all if we scored below the technical threshold.
10. Falcon qualifies technically; commercial envelopes are opened in the ceremony; the award follows internally.

**BU/event context:** event — the operational addendum was mandatory because it is an event procurement. My operational facts were costed internally with rates I never see, and that internal cost affects the ranking without ever being shown to me.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Invitation + ADD-2 | Me | Acknowledged; deadline extended |
| Me | Complete typed addendum | MDLBEAST estimation (internal) | Addendum complete |
| Me | Cost sheet + technical envelope + declaration | Sealed submission | Submitted; version 2 replaces version 1 |
| MDLBEAST close | Seal + verify at the ceremony | Bid Opener (two-person control) | Sealed → opened (qualified bidders only) |
| MDLBEAST award chain | Award decision | Me (if won) | Contract/PO follow |

**Exception loop:** the replacing resubmission after the staffing correction, plus the blocked submit until ADD-2 was acknowledged.
**Confidentiality & fairness:** sealed envelopes with fingerprint receipts; technical evaluators structurally cut off from my prices; the preparer never the opener on MDLBEAST's side; my competitors invisible to me and I to them.
**Final result:** a compliant, versioned, sealed bid evaluated under recorded controls.
**Common mistake + recovery:** leaving requested RFP lines blank, assuming "blank means included" — blank is never zero, and unanswered lines show as an outstanding required action. Recovery before close: mark each line priced / included elsewhere / excluded / no-bid explicitly and re-import.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| E-mail link doesn't open the tender | Every BEAST vendor page requires you to be signed in; links carry no access by themselves | Sign in at the portal, then navigate from **"Tender Invitations"** | You | Never ask for "a direct link that skips login" |
| Can't see an expected invitation | The invitation is addressed to a different login at your company, or your qualification blocked it | Confirm with MDLBEAST vendor management which login the invitation went to; renew your qualification | You + vendor management | Don't share logins to "see it" |
| Submit refused | An unacknowledged addendum; the tender paused in clarification; or the deadline passed | Acknowledge all addenda; wait for bidding to resume; deadlines are final (server clock) | You | No side-channel submissions |
| Validation errors on submit | Content problems (missing or invalid fields; prices in technical fields) | Read the kept validation report; fix each named problem; resubmit | You | Don't relocate prices into technical text to "pass" |
| Workbook import fails | Row-level errors; locked cells altered | Fix the named rows in the .xlsx; re-import (all-or-nothing) | You | Never edit locked cells |
| Bid marked late | The deadline passed on the BEAST server clock | It is stored, flagged late, never sealed, and excluded per policy | MDLBEAST | No exceptions by phone |
| Need to change a submitted bid | Before close: allowed | Submit again — the new version replaces the old | You | After close: nothing changes; never ask for reopening |
| Must exit the tender | Commercial or capacity reasons | **Withdraw / Decline Participation** with a reason, before close | You | After close, withdrawal is refused |
| PO not visible | POs appear only once issued | Wait for the issuance notification | MDLBEAST PO Issuer | — |
| PO wrong | Content mismatch against the award | Exception path on acknowledgement → Buyer follow-up task | Buyer | Don't acknowledge-then-dispute |
| Catalogue upload rejected | Template or validation errors | Fix per the staged validation report; **Confirm atomic import** only when clean | You | — |
| Qualification expired mid-tender | Renewal missed | Contact vendor management immediately; expiry blocks invitations and can stall awards | You + vendor management | Never misstate document validity |
| Cost sheet suddenly read-only | The tender left its open states — cost sheets freeze | If a genuine correction is essential, request it formally: corrections after the freeze need MDLBEAST Head-of-Procurement authority and are flagged in their records | MDLBEAST | Never ask a buyer to "quickly edit" it |
| My proposed new item vanished | It became a catalogue proposal in MDLBEAST governance | Track outcomes via your catalogue pages or your contact; approval, mapping or rejection comes with reasons | Category Manager | — |
| Two colleagues need to work the same bid | One named login per person, through the identity chain | Arrange additional named logins via vendor management; coordinate internally meanwhile | Vendor management | Never share credentials |

## J. Checklists and quick reference

**Start of each tender:**
- [ ] Invitation acknowledged (or declined with a reason)
- [ ] Deadlines diarised: clarification + submission (BEAST server clock)
- [ ] Required-actions list reviewed — it is the definitive to-do
- [ ] Qualification valid through the tender window

**Before submitting a bid:**
- [ ] Every issued addendum acknowledged
- [ ] Typed Event Operational Addendum complete (event tenders): every section saved or marked Not applicable
- [ ] Cost sheet saved; workbook imported with zero errors
- [ ] Every requested line answered — nothing blank (blank is never zero)
- [ ] No prices anywhere in technical content
- [ ] Subcontracting declared
- [ ] **Validate & Submit (seals on close)** pressed; receipt saved from **"My Bid Submissions"**

**Handoff checklist (post-award/PO):**
- [ ] PO checked line by line against the award before acknowledging
- [ ] Exceptions raised formally, not verbally
- [ ] Delivery documentation ready for MDLBEAST's receiving process

**Confidentiality / fair play:**
- [ ] Login personal, never shared; all actions attributed to me
- [ ] Bid content only via the portal — nothing by e-mail
- [ ] No attempts to learn competitors' content or evaluation internals
- [ ] The operational addendum contains facts, not hidden pricing games

**Sealed-envelope facts (memorise):**
- Submit any number of times before close — each version replaces the last per envelope; the final one seals.
- The seal is a digital fingerprint taken at close and re-verified at opening; a mismatch stops the opening.
- Technical evaluators can never reach your commercial content; attempts are logged.
- Fail the technical threshold → your commercial envelope is never opened, by anyone, ever.
- Late = server clock past the deadline: stored, flagged, never sealed, excluded per policy.
- Withdrawn before close = never sealed, never opened.

**Status glossary (what you'll see or infer):**
- Invitation: Invited → Acknowledged / Declined (later Cancelled if withdrawn)
- Submission: Draft → Submitted → Sealed (or Late, Withdrawn)
- Tender (their side): released → clarification pause → submissions closed → evaluation → awarded
- PO: visible from Issued; then Acknowledged, eventually Closed
- Catalogue import: Uploaded → Validated → Imported
- Qualification: Unqualified / In Progress / Qualified / Expired; restriction None / Restricted / Suspended

**Deadlines quick card:**
- Clarification deadline: the last moment to **Submit Question**.
- Submission deadline: judged by the **BEAST server clock** — not your clock, not your e-mail timestamp.
- Addendum with a new deadline: the extension applies only once the addendum is issued — and you must still **Acknowledge** it to submit.
- Clarification pause: submission refused until bidding resumes.
- After close: sealed; no edits, no withdrawal, no reopening.

**Escalation contacts (by role, via your MDLBEAST contact points):** tender content, deadlines and addenda → Tender Administrator; qualification and onboarding → Procurement Buyer / vendor management; PO issues → Procurement Buyer; catalogue proposals → Category Manager; performance and improvement matters → Vendor Performance Owner.

**Links:** [Tender Administrator](07_tender_administrator.md) · [Procurement Buyer](04_procurement_buyer.md) · [Category Manager](05_category_manager.md) · [Vendor Performance Owner](20_vendor_performance_owner.md) · [External Reviewer](15_external_reviewer.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
