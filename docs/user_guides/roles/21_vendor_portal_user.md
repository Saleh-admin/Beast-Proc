# BEAST PROC Role Guide — Vendor / Supplier Portal User

## A. Guide identity

- **Role name:** Vendor / Supplier Portal User — an external supplier's named person acting for their company in MDLBEAST's vendor portal.
- **System group mapping:** vendors hold the standard Odoo portal group `base.group_portal` — **no internal BEAST role group**. Your authority comes from an identity chain, not from a group: the BEAST vendor profile (`beast.vendor.profile`) links to your company's qualification record (`portal.vendor`, from the vendor-portal module), which names your login (`vendor_user_id`). Every vendor-facing tender invitation resolves its portal user through that chain, and every record rule then keys on *your* user — you see only your own company's records. **[Current]**
- **How you get in:** you sign in with your portal username and password (standard session login); vendor pages are reachable from `/vendor` and `/my`, and all BEAST vendor pages live under `/vendor/beast/…`. There are **no tokenized links into tender pages** — every BEAST vendor route requires a logged-in session. If an e-mail link doesn't work, log in first. **[Current]**
- **Audience:** supplier account managers, bid teams, and catalogue administrators at vendor companies.
- **Purpose:** what you can do in the portal, what MDLBEAST can and cannot see of your bid before opening, and the gates (qualification, acknowledgements, deadlines) that decide whether your submission counts.
- **Current-state as of 2026-08-02.** Examples are fictional.
- **Related roles:** internally your counterparts are the [Tender Administrator](07_tender_administrator.md) (runs the tender), [Procurement Buyer](04_procurement_buyer.md) (qualification, POs), [Category Manager](05_category_manager.md) (your catalogue proposals), [Vendor Performance Owner](20_vendor_performance_owner.md) (your performance record). Do not confuse this role with the [External Reviewer](15_external_reviewer.md), an outside *evaluator* with a different portal.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. Internally it carries every purchase as **one controlled record** from the first request to final closure: a business need is requested and approved, funding is cleared, a sourcing route is chosen, competition is run where required, an award is approved, a contract is signed where required, a purchase order (PO) is issued, deliveries are received and certified, and the file is closed. Configuration — workflows, an approval matrix, Delegation of Authority (DoA), segregation of duties (SoD) — decides who does what; tasks, notifications, documents and an append-only audit trail make every step owned and provable.

The internal lifecycle strip (for orientation — you never see these states directly) is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

**Where you fit:** vendors meet this machine at four points. (1) **Competition** — you are invited to tenders/RFQs/RFPs, ask questions, acknowledge addenda, and submit **sealed** bids through the portal; sealing means your commercial content is cryptographically fingerprinted and is not used by MDLBEAST's evaluators until a recorded, dual-controlled opening ceremony, and technical evaluators can never retrieve commercial content at all. (2) **Event operational facts** — for event procurements (festivals such as SoundStorm) you complete a typed **Event Operational Addendum** describing operational facts (shipping, crew, storage, catering…); MDLBEAST costs those facts internally with rates you never see. (3) **Orders** — you acknowledge issued POs in the portal. (4) **Your catalogue** — you maintain your own product/price catalogue and propose items; nothing you upload becomes MDLBEAST master data without internal governance.

Everything you do is attributed to your named login and your company's qualification record, and it is auditable. Acting in the portal — not by e-mail — is what makes your bid valid: only portal submissions are sealed, timestamped by the BEAST server clock, and protected by the equal-treatment rules (anonymous published Q&A, addenda notified to all bidders alike). A bid e-mailed to a buyer is not a bid.

The rest of this guide is written from your seat: one company, one login, only your own records.

## C. Role definition

**Mission:** represent your company in MDLBEAST competitions and orders — accurately, on time, and through the portal.

**Authority / decision rights:**
- Accept or decline tender invitations; withdraw a bid (with a mandatory reason) before close. **[Current]**
- Ask clarification questions; acknowledge addenda. **[Current]**
- Author and submit your bid content: typed addendum responses, cost sheets, priced RFP lines / workbook, envelope documents. **[Current]**
- Acknowledge (or raise exceptions against) issued POs. **[Current]**
- Maintain your vendor catalogue and propose new items/prices. **[Current]**
- Declare subcontracting on engagements. **[Current]**

**Required inputs:** your portal login; a current qualification (see below); the tender documents, deadlines and addenda; your company's own pricing and operational data.

**Outputs / evidence:** acknowledgements, questions, typed addendum sections, sealed bid submissions with hash-verified receipts, PO acknowledgements, catalogue import receipts, subcontract declarations.

**Visibility — what you can see:** your own invitations, the tender's published clarifications (all bidders see the same answers; askers are anonymous), issued addenda for your tenders, your own submissions and receipts, your POs **only once they are issued** (and later acknowledged/closed), your own catalogue and imports, your own subcontract declarations. **[Current]**

**Restricted info — what you can never see:** other vendors' anything (bids, questions as attributed, prices, invitations); MDLBEAST internal rates and the confidential Event Operational Pricelist; evaluation scores, committee records, award deliberations; budgets; internal configuration. Server-side record rules enforce this — it is not a display choice. **[Current]**

**Never do:**
- Never share your portal login or let colleagues submit under your name — every action is attributed to the named user.
- Never send bid content by e-mail or side channels; it will not be sealed and cannot be evaluated as a bid.
- Never put prices in **technical** envelope fields — published response templates reject price content in technical fields, and mixing prices into technical material can compromise your bid's compliance. **[Current]**
- Never rely on someone "reopening" a closed tender — after close, the only paths are a formal addendum *before* close (deadline extension) or a governed retender.
- Never treat blank as zero: a blank price is a blocker, not a free item. **[Current]**

**SoD boundaries (yours to know):** MDLBEAST separates preparer/opener/evaluator roles internally; your protection is that the person who released the tender can never open your sealed bid alone, opening is a two-person recorded ceremony, and non-qualified bidders' commercial envelopes are never opened at all. **[Current]**

**Qualification and expiry.** Your company's qualification record (`portal.vendor`) has a lifecycle (new/Invited → pending → validation → approved → expired), and the BEAST profile tracks `unqualified / in_progress / qualified / expired` plus a restriction status. Consequences: **[Current]**
- Tender invitations are qualification-gated — an unqualified or expired vendor is blocked at invitation (error QUO-001).
- Awards require an invitable vendor; expiry discovered late can stall an award to you.
- Restriction (`restricted`/`suspended`) is decided internally by the Head of Procurement; keep your documents current and respond to renewal requests early.

**Handoffs.** Upstream to you: invitations (Tender Administrator), addenda, POs (PO Issuer). Downstream from you: sealed bids (opened by the Bid Opener ceremony), typed addendum responses (feed MDLBEAST's internal estimation), catalogue proposals (Category Manager governance), PO acknowledgements (Buyer follow-up on exceptions).

**Delegation/backup:** additional named users for your company are an onboarding/administration matter with MDLBEAST vendor management; there is no self-service user delegation in the portal. **[Not evidenced]**

## D. My work and navigation

Sign in, then use these pages (exact on-page headings quoted):

| Page (heading) | URL | What it is |
|---|---|---|
| **"Tender Invitations"** | `/vendor/beast/invitations` (detail: `/vendor/beast/invitations/<id>`) | All your invitations with per-tender **required actions** (acknowledge, addenda, typed addendum progress, price RFP lines, submit) **[Current]** |
| **"Clarifications — Tender"** | `/vendor/beast/tender/<id>/clarifications` | Ask questions (**Submit Question**) and read published answers — equal for all bidders, askers anonymous |
| **"Addenda — Tender"** | `/vendor/beast/tender/<id>/addenda` | Issued addenda; **Acknowledge** each (mandatory before you can submit) |
| **"Submit Bid — Tender"** | `/vendor/beast/tender/<id>/submit` | Envelope submission — **Validate & Submit (seals on close)** |
| **"Cost Sheet — Tender"** | `/vendor/beast/tender/<id>/costsheet` | Structured cost sheet: **Save Cost Sheet**, **Add requirement**, link **Fill Cost Sheet** |
| **"Catalogue & Pricing Workbook — Tender"** | `/vendor/beast/invitation/<id>/pricing` | Priced RFP lines: **Download Workbook (.xlsx)**, **Import Workbook**, **Confirm Catalogue Response** |
| **"Event Operational Addendum — …"** | `/vendor/beast/invitation/<id>/addendum` | Typed 13-section navigator: **Save Section**, **Answer this section Not applicable**, **Submit Complete Addendum** |
| Invitation actions | `/vendor/beast/invitation/<id>/acknowledge` / `…/decline` | **Acknowledge Participation** / **Decline** (also **Withdraw / Decline Participation** later, with reason) |
| **"My Bid Submissions"** / **"Submission Receipt — Tender"** | `/vendor/beast/submissions` | Read-only receipts of what you submitted, with fingerprints (link **My Submission Receipts**) |
| Purchase orders | `/vendor/beast/pos`, `/vendor/beast/po/<id>/acknowledge` | Your issued POs and the acknowledgement action |
| **"Vendor catalogue"** / **"My catalogue — …"** / **"Catalogue import"** | `/vendor/beast/catalogue` (+ `/template`, `/upload`, `/import/<id>`, `/import/<id>/confirm`) | Your catalogue: **Download Excel template**, **Upload filled workbook**, **Confirm atomic import** |

Notifications reach you as portal messages/e-mails from the tender record (e.g. when vendors are invited, when addenda are issued, when a PO is issued). **[Current]** There is no vendor-facing "Command Center"; the pages above are the surface.

**Messages to expect (typical):**
- Invitation issued to your company (tender released).
- Addendum issued — acknowledge before you can submit.
- Clarification answers published.
- Late-submission notice if your bid missed the deadline (stored, flagged, excluded per policy). **[Current]**
- PO issued / transmission complete.
- Catalogue import results and proposal outcomes.

**Finding a record:** start at **"Tender Invitations"** — each invitation links to all its tender pages; POs are listed on the PO page; catalogue and imports on the catalogue pages.

## E. Role stage map

Stages below are MDLBEAST's internal PR stages; you experience them as portal states.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `tendering` → tender released | Invitation issued to my company | **Acknowledge Participation** or **Decline** (reason) | My qualification is current (expired ⇒ invitation blocked, QUO-001) | Invitation `acknowledged`/`declined` | Me (bid prep) | Decline ends participation | Bid by the published submission deadline (BEAST server clock) |
| `bidding` (tender `released`) | Bid window open | Prepare and submit: questions, addenda acks, typed addendum, cost sheet, priced lines, envelopes; **Validate & Submit (seals on close)** | All issued addenda acknowledged; validation passes; no prices in technical fields; blank ≠ zero | Submitted bid + **Submission Receipt** with hash | MDLBEAST (close & seal) | **Withdraw / Decline Participation** with reason, before close only | Deadline hard; late submissions are stored but flagged late and never sealed **[Current]** |
| Clarification window (tender `clarification`) | Tender paused for Q&A | Read answers; note: **submission is refused while the window is open** | — | — | Tender Administrator resumes bidding | — | — |
| `bidding` close → `evaluation` | Submissions sealed at close | Nothing — wait; respond only to formal clarification requests | — | Sealed bid (immutable) | Bid Opener / committees | No changes after close; no path back | — |
| `awarded` / `contracted` | Award decided internally | Contracting if you win (off-portal legal flow) | — | — | Legal / Buyer | — | — |
| `po_issued` | PO issued to my company | **Acknowledge** the PO (or raise accept/clarify/reject exceptions) | PO visible only once issued | PO `acknowledged` | Buyer (exceptions open a follow-up task) | Exception keeps the PO `issued` with Buyer follow-up **[Current]** | — |
| `delivered` | I deliver; MDLBEAST receives/certifies; NCRs may be raised | Deliver per PO; respond to non-conformance through your MDLBEAST contact (no portal NCR page) **[Not evidenced]** | — | Delivery documents | Goods Receiver | NCR correction loop | — |
| Any time | Catalogue upkeep | Maintain catalogue, propose items/prices | Import must validate; all-or-nothing | Immutable import receipt; proposals → catalogue requests | Category Manager | Rejected proposals returned with reasons | — |

**Not applicable:** every internal stage (`draft` … `sourcing`, evaluation scoring, award approval, closure). You never see or act on them.

## F. Step-by-step operating guide

### F0. First-time setup — how your access actually works

1. **Onboarding:** MDLBEAST vendor management invites your company; you complete the onboarding steps (general/business/billing/legal information) on the qualification record. Your company's record progresses `new (Invited) → pending → validation → approved`. **[Current]**
2. **Your login:** a named portal user is created for your company and linked on the qualification record (`vendor_user_id`). BEAST resolves every tender invitation to that user through the identity chain (vendor profile → qualification record → your user) — which is why invitations "belong" to a specific login, not loosely to a company e-mail address. **[Current]**
3. **Sign in** with username + password at the portal; your landing pages are under `/vendor` and `/my`, and all BEAST pages under `/vendor/beast/…`.
4. **If a colleague needs access:** arrange it with MDLBEAST vendor management (see Section C, delegation). Never share the existing login.
5. **Done when** you can open **"Tender Invitations"** and see your company's records (and only them).

> **Control note:** links in invitation e-mails are conveniences, not credentials. Access is granted by your session login and the identity chain — never by possessing a link. If a link fails, sign in and navigate; do not forward links expecting them to grant access to others (they can't, and sharing logins is prohibited).

### F1. Accept (or decline) an invitation

1. **Trigger:** notification that your company is invited; the invitation appears under **"Tender Invitations"**.
2. **Where:** open the invitation detail page. The **required-actions** list on the tender tells you exactly what is outstanding (acknowledge, addenda, typed addendum %, price RFP lines, submit). **[Current]**
3. **Review:** scope, deadlines (submission and clarification), required envelopes/documents.
4. **Action:** **Acknowledge Participation** — or **Decline** with a reason.
5. **System result:** invitation state moves to `acknowledged`/`declined`; MDLBEAST sees the response.
6. **Done when** the invitation is acknowledged and the required-actions list is your work plan.

### F2. Ask questions and track addenda

1. **Q&A:** on **"Clarifications — Tender"**, press **Submit Question** before the clarification deadline. Your identity as asker is never exposed; answers are published to **all** invited vendors equally. **[Current]**
2. **Addenda:** every issued addendum appears on **"Addenda — Tender"**; press **Acknowledge** on each. **You cannot submit a bid while any issued addendum is unacknowledged.** **[Current]** An addendum may extend the submission deadline — always re-check dates after acknowledging.
3. **Clarification window:** if the tender enters a clarification pause, **submission is refused until bidding resumes**. **[Current]**
4. **Done when** all addenda show acknowledged and your questions are answered or the deadline has passed.

### F3. Complete the Event Operational Addendum (event tenders)

1. **Trigger:** the tender is for an event; the typed addendum appears in your required actions.
2. **Where:** **"Event Operational Addendum — …"** (from the invitation).
3. **What it is:** a typed, sectioned form (13 sections: Event → Supplier → shipping (both directions) → Storage → Crew → Transport → Catering → Onsite → Plant → Insurance → HSE → Additional) capturing **operational facts** — what you need, what you bring, headcounts, weights, dates. Event and supplier details are prefilled read-only; you never re-enter them, and the bid never silently updates your master data. **[Current]**
4. **Action per section:** fill the typed rows and **Save Section**, or press **Answer this section Not applicable**. Progress (%) shows on your required actions.
5. **Control notes:** this is **not** your price. Mark each supplier-provided item's commercial treatment honestly (included / separately priced / excluded / unsure); "separately priced" items must then appear in your commercial envelope. MDLBEAST costs the operational facts internally with **confidential rates you never see**. **[Current]**

> **Confidentiality:** the addendum flows one way. Your operational facts go in; MDLBEAST's internal rates, estimates and the resulting operational cost never come back out to you. Do not ask buyers for "the internal number" — they are barred from sharing it, and the request is noted.
6. **Action:** **Submit Complete Addendum** when every section is saved or marked not applicable.
7. **System result:** your submission feeds MDLBEAST's internal operational estimate (their side, invisible to you). **[Current]**
8. **Done when** the addendum shows complete in required actions.

### F4. Price the bid — cost sheet and/or workbook

1. **Cost sheet:** on **"Cost Sheet — Tender"**, enter structured cost lines (quantity × duration × unit cost); **Add requirement** for items the sheet doesn't list; **Save Cost Sheet** as you go. The cost sheet is fingerprinted and becomes **immutable once the tender leaves its open states** — finish before close. **[Current]**
2. **Priced RFP lines (workbook):** on **"Catalogue & Pricing Workbook — Tender"**: **Download Workbook (.xlsx)** (one worksheet per spend pool; MDLBEAST's requested lines are sealed/locked cells you cannot alter), fill your prices, **Import Workbook**. Import is **all-or-nothing**: any error is reported row-by-row and nothing partial is saved; fix and re-import. **[Current]**
3. **New items:** rows you add that aren't in your catalogue become structured **catalogue proposals** routed into MDLBEAST's governance — they never publish themselves. **[Current]**
4. **Catalogue-response gate:** some tenders require your catalogue response before close — a complete import satisfies it automatically, or press **Confirm Catalogue Response** explicitly. **[Configuration-dependent]** (per-tender toggle).
5. **Comparison semantics:** every requested line should end up priced / included elsewhere / excluded / no-bid / clarification required — **a blank is never treated as zero**. Unanswered lines currently surface as a required action rather than hard-blocking submission — do not rely on that; answer everything. **[Current]**
6. **Done when** the cost sheet is saved, the workbook imported cleanly, and required actions show pricing complete.

> **Control note:** the requested lines you price come from MDLBEAST's sealed RFP parent lines — you cannot change their wording, quantity or identity, only respond to them. Anything extra you offer goes in as *your* sub-item or requirement, flagged for MDLBEAST review; your original wording and price are preserved verbatim through any internal normalisation. **[Current]**

### F5. Submit the sealed bid

1. **Where:** **"Submit Bid — Tender"**.
2. **Pre-checks the server enforces:** tender must be in its open bidding state (not paused for clarification, not closed); **all issued addenda acknowledged**; envelope payload validation passes (violations are collected and reported; the validation report is retained). **[Current]**
3. **Action:** press **Validate & Submit (seals on close)**.
4. **What sealing means for you:** your submission is fingerprinted (SHA-256) and versioned; if you submit again before close, the new version supersedes the old per envelope; at the close of submissions your bid is **sealed** and the seal is verified again at opening — any mismatch aborts the opening and is investigated, so your content cannot be altered undetected. **[Current]**
5. **What MDLBEAST sees before opening:** your bid is not evaluated until closing and the ceremony. Technical content is evaluated first by technical evaluators who **cannot access your commercial envelope at all** (attempts are audit-logged); your **commercial envelope and pricing are used only after a recorded, two-person opening ceremony**, and **only if you passed the technical threshold — a non-qualified bidder's commercial envelope is never opened, ever**. **[Current]**

   | Moment | What MDLBEAST works with |
   |---|---|
   | Bid window open | Your acknowledgements, questions, addendum progress — not your envelope content as evaluation input |
   | After close (sealed) | Technical envelope → technical evaluators only; commercial envelope untouched |
   | Technical lock + recorded qualification confirmation | List of technically qualified bidders |
   | Opening ceremony (two different Bid Openers, seals re-verified) | Qualified bidders' commercial envelopes + cost sheets |
   | Never | Non-qualified bidders' commercial content; a withdrawn or late bid's sealed content |

> **SoD (their side, your protection):** the person who released the tender is barred from opening bids; the opening needs a prior authorization by one Bid Opener and execution by a *different* one; every opening writes an immutable audit event with your bid's fingerprint. **[Current]**
6. **Timing:** lateness is judged by the **BEAST server clock** against the published deadline. Late submissions are stored and flagged `late`, are never sealed, and are excluded per policy (you are notified). **[Current]**
7. **Receipts:** **"My Bid Submissions"** / **"Submission Receipt — Tender"** show exactly what was received, when, and its fingerprint — keep these.
8. **Withdraw:** before close only, **Withdraw / Decline Participation** with a mandatory reason; withdrawn bids are never sealed or opened. After close, withdrawal is refused. **[Current]**
9. **Done when** your receipt exists, no required actions remain, and the deadline hasn't passed.

### F6. Acknowledge a purchase order

1. **Trigger:** notification that a PO was issued; it appears at `/vendor/beast/pos` (POs are visible to you only from issuance onward). **[Current]**
2. **Review:** lines, prices, dates, terms against your bid/award.
3. **Action:** acknowledge via the PO page. If something is wrong, use the exception path (accept with clarification / reject) — the PO stays issued and a Buyer follow-up task is created (16-hour follow-up). **[Current]**
4. **Done when** the PO shows acknowledged (or your exception is with the Buyer).

### F7. Maintain your catalogue

1. **Where:** **"Vendor catalogue"** pages.
2. **Action:** **Download Excel template** → fill → **Upload filled workbook** → review validation → **Confirm atomic import**. Imports are staged, validated, and all-or-nothing with an immutable receipt. **[Current]**
3. **Control notes:** your catalogue is yours — isolated, versioned, prices immutable per version. It is **never auto-published** into MDLBEAST master data; proposals go through Category Manager governance. **[Current]**
4. **Done when** the import shows imported and your items/prices are current.

### F8. Declare subcontracting

1. **Trigger:** you intend to subcontract part of an engagement.
2. **Where:** subcontract declarations are portal-writable records on your engagements (own-records only). **[Current]** The exact page entry point is not evidenced — if you cannot find it, ask your MDLBEAST contact. **[Not evidenced]**
3. **Why it matters:** MDLBEAST enforces cumulative subcontracting thresholds internally (30% / 50% bands with committee approvals; second-tier subcontracting is prohibited by policy); an undeclared or over-threshold subcontract can block the award/PO on their side. Declare early and accurately. **[Current]** (thresholds are governed policy values)
4. **Done when** the declaration is recorded and any MDLBEAST approval outcome communicated.

## G. Decision guide

**Participate or decline:**

| Situation | Decision |
|---|---|
| In scope, deliverable, deadline feasible | **Acknowledge Participation** and plan against required actions |
| Out of scope / no capacity | **Decline** with an honest reason (protects your standing) |
| Qualification expiring during the window | Renew immediately with vendor management — expiry blocks you (QUO-001) |

**Question vs assumption:** never price an ambiguity — **Submit Question** before the clarification deadline; answers are published to everyone, so you lose no advantage by asking.

**Invitation states and your move:**

| State you see | Meaning | Your move |
|---|---|---|
| `invited` | Invitation issued, unanswered | **Acknowledge Participation** or **Decline** promptly |
| `acknowledged` | You are in | Work the required-actions list |
| `declined` | You are out | Nothing further (reason recorded) |
| Pre-bid vetting pending | MDLBEAST reviewing your participation | Wait; respond to any information requests **[Current]** |
| `cancelled` | Invitation withdrawn (e.g. tender cancelled/retendered) | Watch for a successor tender invitation |

**Where does a number go?**

| Content | Where |
|---|---|
| Prices, commercial terms | Commercial envelope / cost sheet / workbook only |
| Methodology, staffing, quality, HSE | Technical envelope (no prices — enforced) |
| Operational facts for an event | Event Operational Addendum (not prices) |
| Item you provide within your price | Addendum: treatment `included` |
| Item you provide at extra cost | Addendum: `separately priced` **and** priced commercially |

**Resubmit or withdraw:**

| Situation | Decision |
|---|---|
| Found an error before close | Fix and submit again — versioning supersedes the prior envelope |
| Cannot honour the bid | **Withdraw / Decline Participation** with reason, before close |
| After close | No changes possible; respond only to formal clarifications |

**PO acknowledge vs exception:** acknowledge only what you can deliver as written; otherwise raise the exception path — never "acknowledge and renegotiate later".

**Competitive tender vs framework call-off (what your workload looks like):**

| Signal | Competitive (RFQ/RFP/Tender) | Framework call-off |
|---|---|---|
| Invitation in the portal | Yes — full required-actions list | No — no competition is run |
| Bid content | Envelopes, cost sheet, workbook, typed addendum (event) | None |
| First thing you see | Invitation notification | The issued PO at `/vendor/beast/pos` |
| Your key control | Sealed submission before the deadline | Line-by-line PO check before acknowledging |
| Prices come from | Your bid | The framework's contracted prices |

## H. Worked examples

All examples are fictional (fictional vendor "Falcon Supplies Example LLC", user `bids@falconexample.test`).

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** MDLBEAST's IT BU (corporate context) runs an RFQ for 200 monitors. Falcon is invited. Fictional refs: tender TND/2026/9101, PO P09920.

**Starting state:** invitation visible under **"Tender Invitations"**; required actions: acknowledge, price lines, submit.

**My actions (vendor):**
1. **Acknowledge Participation.**
2. **"Clarifications — Tender"** → **Submit Question** on delivery staging; the published answer is visible to all bidders, my name to none.
3. **Download Workbook (.xlsx)**, price the requested lines (sealed cells untouched), **Import Workbook**. First import fails on one row (unit-of-measure mismatch) — the row-addressed error report names it; I fix and re-import (all-or-nothing, so nothing partial was saved).
4. **"Submit Bid — Tender"** → **Validate & Submit (seals on close)**. Receipt with fingerprint appears under **"My Bid Submissions"**.
5. Weeks later, Falcon wins; PO P09920 appears at `/vendor/beast/pos` once issued; I acknowledge it.

**BU/event context:** corporate — no operational addendum required. **Route & why (their side):** RFQ per MDLBEAST's configured value bands **[Configuration-dependent]**.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Invitation | Me | Invitation `invited` |
| Me | **Acknowledge Participation** | MDLBEAST | `acknowledged` |
| Me | Priced workbook + sealed submission (receipt hash) | MDLBEAST close/seal | Bid `submitted` → `sealed` at close |
| MDLBEAST (award/PO chain) | PO issued | Me | PO visible, then `acknowledged` |

**Exception loop:** the failed workbook import (fixed and re-imported).
**Confidentiality & SoD:** my prices stayed sealed until MDLBEAST's recorded opening; I never saw competitors' data; my question was published anonymously.
**Final result:** compliant bid, award, acknowledged PO.
**Common mistake + recovery:** e-mailing the priced workbook to the buyer "as backup" — it is not a bid and leaks your price outside the sealed channel; recovery: import and submit through the portal before the deadline, and flag the e-mail to MDLBEAST.

### Example 2 — Event framework call-off

**Scenario facts:** Falcon holds a framework agreement (MSA) with MDLBEAST for equipment rental. For a SoundStorm-style event, MDLBEAST executes a **call-off** under the framework — no competition, no invitation, no bidding for me this time. Fictional ref: PO P09931.

**Starting state:** nothing in **"Tender Invitations"** — correctly, because a valid call-off skips competition only; MDLBEAST's internal approvals, budget and PO authority all still ran on their side. **[Current]**

**My actions (vendor):**
1. Notification: PO issued. At `/vendor/beast/pos` I open P09931, check items against the framework's contracted prices and the event dates, and acknowledge.
2. One line's delivery window clashes with site access; I raise it via the exception path instead of acknowledging blind — MDLBEAST's Buyer gets a follow-up task, the date is amended through their change control, and I then acknowledge.
3. Separately, I keep my **vendor catalogue** current (template → upload → **Confirm atomic import**) so future frameworks and tenders reference accurate items — my prices remain versioned and are never auto-published as MDLBEAST master data.

**BU/event context:** event — the PO carries the event engagement; my portal experience is order-side only. Had this been an event *tender*, an Event Operational Addendum would have been mandatory for every bidder. **[Current]**

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| MDLBEAST call-off/PO chain | PO issued under framework | Me | PO visible |
| Me | Exception (date clash) | Buyer | PO stays `issued`, follow-up task |
| MDLBEAST change control | Amended dates | Me | PO re-presented |
| Me | Acknowledge | MDLBEAST | PO `acknowledged` |

**Exception loop:** the PO exception instead of a blind acknowledgement.
**Confidentiality & SoD:** framework prices are contractual; no competition data existed to protect; my catalogue stayed isolated.
**Final result:** clean call-off delivery footing with an accurate acknowledgement.
**Common mistake + recovery:** acknowledging a wrong PO to "keep things moving" and renegotiating by phone — the acknowledged record then contradicts reality; recovery: tell the Buyer immediately so the PO change-control path corrects it formally.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** MDLBEAST escalates an event staging package from RFQ to a formal sealed tender (multi-package, committees, dual-control opening). Falcon bids. Fictional refs: tender TND/2026/9140, addendum ADD-2, subcontract declaration for a crane operator.

**Starting state:** invitation with a long required-actions list: acknowledge, typed Event Operational Addendum, cost sheet, priced RFP lines, addenda, submit.

**My actions (vendor):**
1. **Acknowledge Participation**; assemble the bid team.
2. **Event Operational Addendum:** complete all 13 sections — crew counts, shipping weights, storage needs; mark generator supply `separately priced` (so it must also appear in my commercial pricing) and catering `Not applicable`. **Save Section** each time; finally **Submit Complete Addendum**.
3. **Q&A:** two questions submitted; answers published to all bidders.
4. **ADD-2 issued** (spec change + deadline extension): **Acknowledge** it — until I do, submission is blocked; the new deadline replaces the old.
5. **Cost sheet:** structured lines (qty × days × unit cost), **Add requirement** for the separately-priced generator; **Save Cost Sheet** — finished before close, after which it is immutable.
6. **Subcontracting:** declare the crane-operator subcontract (well under 30%); MDLBEAST's thresholds are checked internally.
7. **Technical envelope:** methodology and HSE documents — no prices anywhere in technical fields (the template enforces this).
8. **Submit:** **Validate & Submit (seals on close)**. Two days later we correct a staffing table and submit again — the new version supersedes, receipt updated.
9. **Close:** bid sealed. Silence is normal: technical evaluation happens first; my commercial envelope is untouched until the recorded two-person opening — and would never be opened at all if we scored below the technical threshold. **[Current]**
10. Falcon qualifies technically; commercial envelopes are opened in the ceremony; award follows internally.

**BU/event context:** event — the operational addendum was mandatory because it is an event procurement; my operational facts were costed internally with rates I never see, and that internal cost affects ranking without ever being shown to me. **[Current]**

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Invitation + ADD-2 | Me | Acknowledged; deadline extended |
| Me | Complete typed addendum | MDLBEAST estimation (internal) | Addendum complete |
| Me | Cost sheet + technical envelope + declaration | Sealed submission | `submitted`, v2 supersedes v1 |
| MDLBEAST close | Seal + verify at ceremony | Bid Opener (dual control) | `sealed` → opened (qualified bidders only) |
| MDLBEAST award chain | Award decision | Me (if won) | Contract/PO follow |

**Exception loop:** the superseding resubmission after the staffing correction; plus the blocked-submit until ADD-2 was acknowledged.
**Confidentiality & SoD:** sealed envelopes with hash receipts; technical evaluators structurally cut off from my prices; preparer ≠ opener on MDLBEAST's side; my competitors invisible to me and I to them.
**Final result:** a compliant, versioned, sealed bid evaluated under recorded controls.
**Common mistake + recovery:** leaving requested RFP lines blank assuming "blank means included" — blank is never zero and unanswered lines surface as an outstanding required action; recovery before close: mark each line priced / included elsewhere / excluded / no-bid explicitly and re-import.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| E-mail link doesn't open the tender | All BEAST vendor pages require a logged-in session; there are no token links | Log in at the portal, then navigate from **"Tender Invitations"** | You | Never ask for "a direct link that skips login" |
| Can't see an expected invitation | Invitation addressed to a different user of your company, or qualification blocked it (QUO-001) | Confirm with MDLBEAST vendor management which login the invitation resolves to; renew qualification | You + vendor management | Don't share logins to "see it" |
| Submit refused | Unacknowledged addendum; tender paused in clarification; or past deadline | Acknowledge all addenda; wait for bidding to resume; deadlines are final (server clock) | You | No side-channel submissions |
| Validation errors on submit | Payload violations (missing/invalid fields; prices in technical fields) | Read the retained validation report; fix each named violation; resubmit | You | Don't relocate prices into technical text to "pass" |
| Workbook import fails | Row-level errors; sealed cells altered | Fix the named rows in the .xlsx; re-import (all-or-nothing) | You | Never edit locked/sealed cells |
| Bid marked late | Deadline passed on the BEAST server clock | It is stored, flagged late, never sealed, excluded per policy | MDLBEAST | No exceptions by phone |
| Need to change a submitted bid | Before close: allowed | Submit again — versioning supersedes | You | After close: nothing changes; never ask for reopening |
| Must exit the tender | Commercial/capacity reasons | **Withdraw / Decline Participation** with reason, before close | You | After close, withdrawal is refused |
| PO not visible | POs appear only once issued | Wait for issuance notification | MDLBEAST PO Issuer | — |
| PO wrong | Content mismatch vs award | Exception path on acknowledgement → Buyer follow-up task | Buyer | Don't acknowledge-then-dispute |
| Catalogue upload rejected | Template/validation errors | Fix per the staged validation report; **Confirm atomic import** only when clean | You | — |
| Qualification expired mid-tender | Renewal missed | Contact vendor management immediately; expiry blocks invitations and can stall awards | You + vendor management | Never misstate document validity |
| Cost sheet suddenly read-only | The tender left its open states — cost sheets freeze | If a genuine correction is essential, request it formally: corrections after freeze need MDLBEAST Head-of-Procurement authority and are audit-flagged **[Current]** | MDLBEAST | Never ask a buyer to "quickly edit" it |
| My proposed new item vanished | It became a catalogue proposal in MDLBEAST governance | Track outcomes via your catalogue pages / your contact; approval, mapping or rejection comes with reasons | Category Manager | — |
| Two colleagues need to work the same bid | Single named login per the identity chain | Arrange additional named users via vendor management; coordinate internally meanwhile | Vendor management | Never share credentials |

## J. Checklists and quick reference

**Start of each tender:**
- [ ] Invitation acknowledged (or declined with reason)
- [ ] Deadlines diarised: clarification + submission (BEAST server clock)
- [ ] Required-actions list reviewed — it is the definitive to-do
- [ ] Qualification valid through the tender window

**Before submitting a bid:**
- [ ] Every issued addendum acknowledged
- [ ] Typed Event Operational Addendum complete (event tenders): every section saved or Not applicable
- [ ] Cost sheet saved; workbook imported with zero errors
- [ ] Every requested line answered — nothing blank (blank ≠ zero)
- [ ] No prices anywhere in technical content
- [ ] Subcontracting declared
- [ ] **Validate & Submit (seals on close)** pressed; receipt saved from **"My Bid Submissions"**

**Handoff checklist (post-award/PO):**
- [ ] PO checked line-by-line against the award before acknowledging
- [ ] Exceptions raised formally, not verbally
- [ ] Delivery documentation ready for MDLBEAST's receiving process

**Confidentiality / SoD:**
- [ ] Login personal, never shared; all actions attributed to me
- [ ] Bid content only via the portal — nothing by e-mail
- [ ] No attempts to learn competitors' content or evaluation internals
- [ ] Operational addendum contains facts, not hidden pricing games

**Sealed-envelope facts (memorise):**
- Submit any number of times before close — each version supersedes the last per envelope; the final one seals.
- The seal is a SHA-256 fingerprint taken at close and re-verified at opening; a mismatch aborts the opening. **[Current]**
- Technical evaluators can never reach your commercial content; attempts are audit-logged. **[Current]**
- Fail the technical threshold → your commercial envelope is never opened, by anyone, ever. **[Current]**
- Late = server clock past deadline: stored, flagged, never sealed, excluded per policy. **[Current]**
- Withdrawn before close = never sealed, never opened. **[Current]**

**Status glossary (what you'll see or infer):**
- Invitation: `invited → acknowledged / declined` (later cancelled if withdrawn)
- Submission: `draft → submitted → sealed` (or `late`, `withdrawn`)
- Tender (their side): released → clarification (pause) → submissions closed → evaluation → awarded
- PO: visible from `issued`; then `acknowledged`, eventually `closed`
- Catalogue import: `uploaded → validated → imported`
- Qualification: `unqualified / in_progress / qualified / expired`; restriction `none / restricted / suspended`

**Deadlines quick card:**
- Clarification deadline: last moment to **Submit Question**.
- Submission deadline: judged by the **BEAST server clock** — not your clock, not your e-mail timestamp.
- Addendum with a new deadline: the extension applies only once the addendum is issued — and you must still **Acknowledge** it to submit.
- Clarification pause: submission refused until bidding resumes.
- After close: sealed; no edits, no withdrawal, no reopening.

**Escalation contacts (by role, via your MDLBEAST contact points):** tender content/deadlines/addenda → Tender Administrator; qualification and onboarding → Procurement Buyer / vendor management; PO issues → Procurement Buyer; catalogue proposals → Category Manager; performance/improvement matters → Vendor Performance Owner.

**Links:** [Tender Administrator](07_tender_administrator.md) · [Procurement Buyer](04_procurement_buyer.md) · [Category Manager](05_category_manager.md) · [Vendor Performance Owner](20_vendor_performance_owner.md) · [External Reviewer](15_external_reviewer.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
