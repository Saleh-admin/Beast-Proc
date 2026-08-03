# BEAST PROC Glossary & Status Reference

**Purpose:** the shared vocabulary and status dictionary for the whole guide pack — terms A–Z, every status flow with its meaning and next actor, the six sourcing routes, and the error messages users actually see. Current-state as of **2026-08-02**.

Where behavior depends on your site's settings, is planned but not built, or could not be confirmed, the text says so plainly.

> **Control note:** statuses below use the names you see on screen. Never edit a status directly — the system moves records itself, through the governed actions described in the guides.

---

## 1. Terms A–Z

### A

- **Addendum (formal / tender addendum)** — the ONLY change path for released tender content. Issued by the [Tender Administrator](07_tender_administrator.md), notified to all invited vendors equally, with **mandatory acknowledgement** before a vendor can submit a bid. It may extend the submission deadline — the single permitted change to frozen content. Distinct from the *Operational Addendum* (see O).
- **Anticipated True Cost (ATC)** — the vendor's Total Quoted Cost plus MDLBEAST's internal Operational Cost estimate. It feeds the price-competitiveness score (lowest true cost ÷ this true cost × 100). It informs the ranking — it never replaces the committee's decision.
- **Approval Matrix (approval chart)** — configuration rows that decide WHO approves at each approval point, by company, value band, context, organization unit, category, risk and department. A row can resolve to a role pool, a named approver with a windowed alternate, or the department head. **All shipped template rows are switched off** — approvals only work after your administrator switches rows on.
- **Audit trail** — the append-only record of every significant action. It cannot be changed — **not even by the System Administrator**. The [Auditor](24_auditor.md) reads it through the Audit Center.
- **Award** — the decision record produced from a locked evaluation: proposed → recommended (by the Buyer) → endorsed (by the Chair) → **Submit for DoA Approval** → approved, at which point it can never change. One live award per tender.
- **Award recommendation / override / confirmation** — *recommendation* = the Buyer's justified proposal (a non-lowest choice requires a documented justification and alerts oversight automatically); *override of the recommendation* = there is **no dedicated override wizard** — deviating from the computed basis is done via **Propose Basis** plus the non-lowest justification; *confirmation* = the chart-resolved authority approval that locks the award (the shipped chart rows for awards are off until your site activates them).

### B

- **BAFO (Best and Final Offer)** — a governed re-pricing round the Buyer may open on an award when ties or very close results are detected.
- **Band** — a value range (in SAR, excluding VAT) used by configuration: *approval bands* decide who approves at a stage; *route bands* decide the recommended sourcing route. Never quote a threshold from memory — say "the configured threshold" and check the live settings.
- **Bid opening ceremony** — the dual-control commercial opening: one [Bid Opener](08_bid_opener.md) records **Authorize Opening**, a **different** Bid Opener runs **Open Commercial Envelopes**; the person who prepared or released the tender is barred (a no-conflict rule); every opened envelope's seal fingerprint is re-verified; only the recorded qualified set is opened; non-qualified envelopes stay sealed forever.
- **Bid submission** — a vendor's sealed envelope response. Sealed with a tamper-evident digital fingerprint when submissions close; once sealed it cannot be changed, and only the opening ceremony may read it.
- **Budget clearance** — the FP&A act of matching every request line to exactly ONE budget line (an exact signature match) and creating a reservation — all-or-nothing across the request. Requesters never pick among budget candidates.
- **Budget reservation** — an earmark against a budget line: *cleared* holds the budget, *consumed* when the PO is confirmed, *released* on rejection, cancellation or closure. Reservations are either official (internal budget) or provisional (external budget mode).
- **Budget transfer** — moves budget authority between lines. Two classes: **standard** (same GL account; FP&A authority) and **cross-GL** (a separately governed class with elevated authority, a mandatory evidence reference, and an automatic alert to the Guardian). Transfers move money line-to-line — execution never polices either side's dimensions; hygiene is enforced where budget-line signatures are created or changed.
- **Budget verdict** — see §4. The clearance workspace shows per-row verdicts ("covers", "SHORT …", "no exact budget line…"); the deeper validation engine returns pass / info / warning / rebudget / fail — only rebudget and fail block.
- **Business Line** — the request field choosing **corporate** or **event** context. Exactly one per request; event context makes the Event mandatory and activates the event controls.
- **Business Unit (BU)** — the requesting organization unit; corporate requests carry department and organization keys, and approval-chart rows can be scoped by them.
- **Buy Something** — the requester intake screen: catalogue-first browse and search with a persistent cart, plus the free-text fallback ("Can't find it? Apply for a new item"). Reached from the Command Center tile **"Buy Something"**.

### C

- **Call-off** — streamlined execution under valid framework/MSA coverage. It skips competition, invitations, evaluation and the award recommendation ONLY — never business approval, budget, approval authority, vendor eligibility, PO authority or audit.
- **Catalogue item** — an approved, reusable purchasable specification under exactly one spend pool. Optional on a request line (free-text lines are first-class). Items are **standard** (reusable) or **one-time** (buttons "Add as Standard / Reclassify", "Mark One-Time"); availability can be scoped corporate, event or both — your site's settings decide.
- **Catalogue request** — the governed "new item" application (raised from free-text intake, vendor-added bid items, or workbook proposals), reviewed by the [Category Manager](05_category_manager.md) with a financial-mapping step done by FP&A.
- **Clarification (tender Q&A)** — vendor questions during bidding; answers are published to all invited vendors; the asker's identity is never exposed.
- **Closure Pack** — the frozen narrative document generated at procurement closure (and the committee's closure pack at evaluation close), distributed by the [Committee Secretary](14_committee_secretary.md) / generated at **Close Procurement File**.
- **COI (Conflict of Interest)** — the mandatory personal declaration by EVERY committee member before evaluation access; conflicted members are replaced by declared alternates and deactivated (membership history is never erased). Only the member themselves (or an administrator) can declare their conflict.
- **Command Center** — the role-aware landing page: search, workspace tiles (**Buy Something**, **My Work**, **My Requests**, **Procurement Cases**, **Suppliers & Contracts**) and KPI counters. The full five-workspace redesign beyond this pilot slice is planned but not available yet.
- **Committee (evaluation committee)** — the constituted body that scores and/or approves an evaluation. Multiple weighted committees per tender are supported; a zero-weight committee is a non-scoring engagement committee. Roles: chair, secretary (non-voting), voting member, observer.
- **Committee constitution** — **Constitute** validates: at least 3 members (a hard rule), exactly one chair and one secretary, conflict-of-interest declared by all, the requester excluded (a no-conflict rule), and external reviewers barred from any commercial committee. Composition can load from governed committee templates where your site provides them.
- **Cross-GL transfer** — see *Budget transfer*.

### D

- **Decision method** — an evaluation setting (weighted automatic / weighted manual / manual) that changes how the committee records its conclusion — never which controls apply.
- **Delegation** — three distinct mechanisms: (1) a **standing authority delegate**: a windowed, optionally department-scoped substitute for a resolved department head, managed by the [Head of Procurement](06_head_of_procurement.md) or an administrator; delegating to yourself is blocked; (2) the **per-decision delegate wizard** ("Delegate this decision") on a single approval; (3) a **delegated role assignment**, which requires a reason and an end date.
- **DoA (Delegation of Authority / approval authority)** — who is allowed to approve at this value. It is an approval-time service, NOT a workflow stage: the chart resolves the principal (including deriving the department head up the management chain), standing delegates substitute, and the requester is excluded from the resolved approver set. If that exclusion empties the set, the decision escalates to the configured escalation pools. The old "DoA Approval" stage survives only as a band name inside Budget Check.

### E

- **Envelope** — a compartment of a bid: **technical** (no prices allowed — published templates reject price content in technical fields), **commercial** (prices), **administrative**. Technical evaluators can never see commercial rows — the system withholds them — and ranking lines stay hidden until the technical lock.
- **ERR (Emergency Recovery Review)** — the post-event ratification review, opened automatically at event close for every event whose requests used emergency authorities; one reason line per emergency use with a mandatory after-the-fact "why it happened". Closed only by the [Guardian](23_guardian_compliance.md); an emergency record cannot close while its review is open. Note: the review is *not* the emergency request itself (see *Fast-track*).
- **Evaluation** — the scoring container per tender: assignments, scores, moderation, the technical lock, the qualified confirmation, the commercial opening, ranking, completion, and the final lock.
- **Evaluation assignment** — one evaluator × criterion × bidder scoring slot, generated automatically at evaluation start (every voting member scores every non-price criterion of their committee's kind); frozen once the technical scores lock.
- **Evaluation mode (policy strength)** — full / pass-fail / commercial / none (plus "inherit" as an instruction), resolved from the catalogue item, then the spend pool and its ancestors, and bounded by the route's policy floor — floors can raise rigor, never lower it.
- **Event (festival event) vs Tender** — the *Event* is the business/festival event (name, venue, dates, event dimension, Event Operational Pricelist); the *Tender* is the sourcing exercise (invitations, sealed bids, deadlines). In user-facing text: say **Event** for the festival and **Tender / RFQ / RFP** for the sourcing exercise. Avoid the ambiguous phrase "sourcing event".
- **Event profile** — configuration describing an event's shape; together with the spend pool it selects the Operational Addendum's CONTENT — never whether one applies.
- **Execution package** — a group of COMPATIBLE request lines executed together (same company, event, route, currency, evaluation mode, addendum requirement…). One request can yield an MSA call-off + an RFQ + a tender package while the requester keeps one view with per-package progress. This is the live meaning of "package" — see *Supplier package* for the reserved term.
- **External budget confirmation** — where an entity runs its budget outside the system, clearance produces a *provisional* reservation backed by an external reference and a signed attestation; where evidence is required, an approver confirms it, and the provisional amount is later reconciled in full. Your site's settings decide the mode (it ships set to external).
- **External Reviewer** — an outside specialist with a login that carries only reviewer access; works exclusively on the reviewer portal, on their own assignments, technical content only, never commercial data.

### F

- **Fast-track / EPA (Emergency Procurement Authority)** — the governed emergency exception (never a sourcing route): the requester's justification, declaration and evidence → the [Head of Procurement](06_head_of_procurement.md) decides against a stamped deadline (a late decision proceeds but is recorded as a breach and alerts the Guardian) → controlled stage-skips (protected stages can never be skipped) → a post-use review closed by the named Guardian.
- **Financial dimensions (L1–L10)** — the ten-level dimension registry with stable codes (cost centre … event / sub-event). As shipped, levels 1–3 plus the event dimension are enabled — your site's settings decide. Per-GL curated rows ("the GL's law") override the general tree; genuine deviations are logged for review without blocking.
- **Formal tender** — the most rigorous competitive route, with sealed envelopes, committees and the full award chain; see §3.
- **Framework / framework coverage** — an MSA-type agreement whose signed, active contract feeds **coverage lines**. "Under MSA" is a status the system **computes live** from a coverage line (item, contracted supplier, unit and price, validity, company and event applicability, quantity rules, remaining ceiling) — never a stale checkbox.

### G

- **GL / Effective GL** — the general-ledger account anchoring a line's financial signature. The effective GL resolves in order: the line's own GL → the catalogue item's GL → the spend domain's default GL. Changing it is governed (**Correct GL**, mandatory reason, audited).
- **Guardian** — compliance oversight. The Guardian access role grants the screens, but operational guardianship is assigned per guardian rule to one to three named people. Guardians are alerted on every fast-track and override; alerts escalate hourly if unacknowledged.

### M–N

- **MSA (Master Service Agreement)** — see *Framework*.
- **NCR / Non-conformance** — the rejection and defect loop on receipts; closing a major or critical non-conformance automatically spawns a vendor scorecard. The system never auto-restricts a vendor — restriction is always a decided action.
- **Notifications** — the in-app notification catalogue (40 shipped rules; in-app by default, switchable to email per rule — your site's settings decide). Users read them under **"My Notifications"**.

### O

- **Operational Addendum** — the typed, versioned, event-context vendor form capturing operational FACTS (shipping, storage, crew, transport, catering, onsite, plant, insurance, HSE) across a 13-section navigator. It is **not** the commercial cost sheet; vendors never see internal rates. **Every event request's tender requires one** — the event mandates it; the event profile, the spend pool and a governed default template only pick the CONTENT. Submitting a typed response automatically creates the internal operational estimate.
- **Override log / governed override** — overriding a system-derived value (for example a derived financial dimension) requires the [Exception Authority](22_exception_authority_overrider.md) role plus a documented reason, and writes an append-only audit entry that alerts the Guardian. Ordinary draft data entry is NOT an override.

### P–Q

- **Playbook (procurement playbook)** — closest-match configuration supplying the evaluation and response templates, the committee flag, the minimum qualified vendors and the document types per context, category and amount band. It deliberately carries **no route**.
- **PO / PO control** — the order lane: readiness checklist → Create PO → **Issue PO**. There is **no PO approval cycle**; the controls are the readiness checklist, the contract gate, and the [PO Issuer](18_po_issuer.md) as the only confirm authority.
- **PR (Procurement/Purchase Request)** — the requester-facing hub document: ONE request per business need, one shared business justification, and multiple independently controlled requirement lines (each with a mandatory spend pool, its own financial signature, one budget line with one active reservation, and one route). On screen, requesters simply see "request".
- **Procurement case** — the buyer-side sourcing record (the "Sourcing Workbench") and the umbrella term for the buyer's execution view. Use it only in buyer-facing material; requesters see their request and its packages.
- **Quorum** — a minimum of 3 committee members; enforced at constitution and again when voting closes (non-abstaining votes must still reach it).

### R–S

- **RFQ (Request for Quotation)** — the lighter competitive route; its evaluation floor is pass-fail. See §3.
- **RFP (Request for Proposal)** — the structured competitive route with sealed envelopes and full evaluation; its evaluation floor is full evaluation. See §3.
- **Ruling vote (weight-leader)** — the verdict of an evaluation is the decision of the **highest-weight approving committee** (ties go to the lead committee). Always in force, not just for ties; lower-weight decisions are advisory; heavier score-only committees never rule. A "rejected" verdict blocks the award recommendation and the stage exit.
- **Sealed bid** — a submitted bid envelope locked with a tamper-evident digital fingerprint when submissions close; it cannot be changed; the fingerprint is re-verified at opening (a mismatch aborts the opening and alerts the Guardian).
- **SoD (Segregation of Duties) — the no-conflict rules** — the system never lets one person hold both sides of a sensitive step. It checks the history before allowing a second action (for example, the person who released a tender cannot open its bids) and enforces direct different-person guards (the receiver never certifies their own receipt; a requester never approves their own request; the opening authorizer and executor differ). Blocked attempts show an error and are recorded; serious ones alert the Guardian. Your site can tune the rules, but the engine always runs.
- **Sourcing case** — see *Procurement case*.
- **Sourcing route** — one of six execution methods (see §3), recommended by the system and confirmed by the Buyer; deviations need a reason and an approval. Distinct from the **workflow route** (see W).
- **Spend pool / spend domain** — the business classification tree. The **top-level spend domain** is the control anchor (default GL account, a hidden fallback product, the category manager, the sourcing and evaluation profiles); its child **spend pools** are the mandatory classification on every request line (they are not purchasable products). Which levels key the budget is configured — the default is the top three.
- **Supplier package** — a RESERVED term for the "Requester Supplier-Package Headers" workstream, which is planned but not available yet. Do not use it for execution packages.

### T–W

- **T-code** — the shortcut codes shown on menu and screen names (ZPR01 Create Request, ZFUND01 Funding Clearance, ZHOME Command Center, ZWFD01 Workflow Designer, …), launchable from **"My Launchpad"**.
- **Tender** — the sourcing exercise record: criteria, invitations, controlled documents, addenda, sealed submissions, deadlines and the release fingerprint. See *Event vs Tender* under E.
- **Vendor qualification / restriction** — the supplier profile lifecycle: qualification runs Unqualified → In Progress → Qualified → Expired (the QUO-001 gate blocks invitations and awards for unqualified vendors); restriction is None / Restricted / Suspended — imposed and lifted only by a [Head of Procurement](06_head_of_procurement.md) decision through the restriction wizard; never automatic.
- **Workflow route** — a submit-time configuration choosing which workflow a request runs (corporate or event), the required document types, and dimension-override permission by department and context. Unrelated to the sourcing route.

---

## 2. Status reference — every status flow

Columns: status (as shown on screen) · meaning · who acts next (linked to guides).

### 2.1 The request — 18 statuses

| Status | Meaning | Who acts |
|---|---|---|
| Draft | Being built; the header is editable; its requester can delete it | [Requester](01_requester.md) |
| Submitted | The journey has started; receipt confirmed | [Business Approver](02_business_approver_department_head.md) (task); the Buyer or Head of Procurement holds the advance button |
| Business Review | The business approval is open (resolved by the approval chart) | [Business Approver / Dept Head](02_business_approver_department_head.md) |
| Budget Check | Funding clearance + the FP&A approval (+ the authority-band follow-on) | [Budget Approver (FP&A)](03_budget_approver_fpa.md) |
| DoA Approval (retired) | A retired stage — it survives only as an approval band name; older records were repointed to Budget Check | — |
| Approved | A recorded milestone; passes to Sourcing automatically | Automatic |
| Sourcing | Execution packages / sourcing cases in progress | [Buyer](04_procurement_buyer.md) |
| Tendering | The tender is being authored and released (competitive routes) | [Tender Administrator](07_tender_administrator.md) |
| Bidding | Vendors are submitting sealed bids | [Vendor](21_vendor_portal_user.md) / [Tender Admin](07_tender_administrator.md) |
| Evaluation | Scoring, the opening ceremony, the committee decision | [Committee Chair](13_committee_chair.md) + evaluation roles |
| Award | The award approval stage is open | [Award Approver](16_award_approver_committees.md) |
| Contract | The contract lane is active; the PO gate is forming | [Legal / Contract Manager](17_legal_contract_manager.md) |
| Purchase Order | The PO readiness and issue lane | [PO Issuer](18_po_issuer.md) / [Buyer](04_procurement_buyer.md) |
| Delivery | Receipts, certification, the non-conformance loop | [Goods Receiver](19_goods_receiver_closeout.md) |
| Closed | Final; closure pack frozen; reservations released | — |
| Returned | Sent back with flagged lines and an instruction; the same journey resumes on re-**Submit** | [Requester](01_requester.md) |
| Rejected | Refused with a reason (also where an in-flight administrator cancel lands); reservations released | [Requester](01_requester.md) (a new request if needed) |
| Cancelled | Withdrawn before the journey started (Draft only) | — |

### 2.2 Sourcing case

| Status | Meaning | Who acts |
|---|---|---|
| Intake | The package is created; a buyer is assigned by category affinity | [Buyer](04_procurement_buyer.md) |
| Route Assessment | The route engine ran; the route awaits confirmation (a deviation needs a reason and an approver) | [Buyer](04_procurement_buyer.md); deviation → the configured approver, default [Head of Procurement](06_head_of_procurement.md) |
| Strategy Approval | The route is confirmed; the strategy is completed here (this spawns the tender for competitive routes and executes call-offs) | [Buyer](04_procurement_buyer.md) |
| Completed | Done; the request advances when no sibling package is still open | — |
| Cancelled | Withdrawn | — |

Framework coverage: Draft, Active, Expired, Exhausted. Call-off: Draft, Confirmed, PO Created, Cancelled (confirming is a buyer authority with the ceiling checked safely; cancelling is refused once the PO exists).

### 2.3 Tender — 9 statuses

| Status | Meaning | Who acts |
|---|---|---|
| Draft | Authoring: criteria, invitations, documents | [Tender Administrator](07_tender_administrator.md) |
| Release Approved | Release approved; the goalposts snapshot freezes (minimum invitations, the technical pass mark, the combined weights) | [Tender Administrator](07_tender_administrator.md) |
| Released | Live to vendors; the content fingerprint is frozen and the releaser recorded (they can never open the bids) | [Vendor](21_vendor_portal_user.md) |
| Clarification | The Q&A window; **submissions are refused** in this status | [Tender Admin](07_tender_administrator.md) (resume bidding) |
| Submissions Closed | The deadline passed (automatic) or an early close; bids sealed | [Bid Opener](08_bid_opener.md) (**Start Evaluation**) |
| Evaluation | The evaluation is running | Evaluation roles |
| Awarded | Marked awarded (Head-of-Procurement authority) | — |
| Superseded | Replaced by a governed **Retender** successor | [Head of Procurement](06_head_of_procurement.md) |
| Cancelled | Cancelled with a reason (alerts the Guardian) | [Head of Procurement](06_head_of_procurement.md) |

There is no path back from Submissions Closed or Evaluation to Released — reopening means an addendum deadline extension (before close) or a governed retender.

### 2.4 Vendor invitation & bid submission

Invitation: Draft → Invited → Acknowledged / Declined / Cancelled. The qualification gate (QUO-001) runs before any invite; pre-bid vetting decisions are Pending / Approved / Rejected.

| Bid status | Meaning | Who acts |
|---|---|---|
| Draft | Being prepared on the portal | [Vendor](21_vendor_portal_user.md) |
| Submitted | Received; the content validated; each new version supersedes the last per envelope | The system (seals at close) |
| Validated | Exists in the list, but we could not confirm anything currently sets it — treat as reserved | — |
| Sealed | Locked with a tamper-evident fingerprint; unchangeable; only the opening ceremony reads it | [Bid Opener](08_bid_opener.md) |
| Late | Received after the deadline; flagged; never sealed or opened | [Tender Admin](07_tender_administrator.md) (per policy) |
| Rejected | Exists in the list, but we could not confirm anything currently sets it — treat as reserved | — |
| Withdrawn | The vendor withdrew, with a mandatory reason, before close; it never seals | — |

### 2.5 Evaluation — 5 statuses

| Status | Meaning | Who acts |
|---|---|---|
| Not Started | Created automatically when the strategy completes (competitive routes); the template confirmation is pending | [Buyer](04_procurement_buyer.md) (Confirm Template), [Bid Opener](08_bid_opener.md) (Start) |
| In Progress | Assignments generated; scoring open; then the technical lock → Confirm Qualified → the ceremony → ranking | Evaluators, [Chair](13_committee_chair.md), [Tender Admin](07_tender_administrator.md), [Bid Opener](08_bid_opener.md) |
| Moderation | A chair-requested moderation is open; resolved only by the ORIGINAL evaluator (they append a revision) | The original evaluator |
| Completed | The ranking exists; evaluators can now see each other's scores | [Chair](13_committee_chair.md) (Lock) |
| Locked | Final; feeds the award | [Buyer](04_procurement_buyer.md) |

Committee: Draft → Constituted → Closed. Vote choices: approve, approve with conditions, return, reject, abstain on conflict — one vote per member, unchangeable, with a mandatory reason; conditions and returns spawn evidence-required tasks that block the award recommendation until done.

### 2.6 Award — 6 statuses

| Status | Meaning | Who acts |
|---|---|---|
| Draft | The basis is proposed (lowest compliant, or a justified alternative); ties may suggest a re-pricing round | [Buyer](04_procurement_buyer.md) |
| Recommended | The Buyer's recommendation, with the blockers passed (budget, dimensions, qualification, allocations, verdict, subcontracting gate) | [Committee Chair](13_committee_chair.md) |
| Endorsed | The Chair's endorsement (or a return to draft with a note) | [Buyer](04_procurement_buyer.md)/Chair — **Submit for DoA Approval** |
| Approved | The authority approval locked it; the record can never change | [Legal](17_legal_contract_manager.md) (contract lane) |
| No Award | A reasoned no-award (Head-of-Procurement authority; alerts the Guardian) | [Buyer](04_procurement_buyer.md) (re-award is possible) |
| Cancelled | An administrator cancel with a mandatory reason (alerts the Guardian) | — |

### 2.7 Contract — 9 statuses

| Status | Meaning | Who acts |
|---|---|---|
| Assessment | Whether a formal contract is required is assessed (configured triggers; shipped default SAR 5,000,000 or 12 months) | [Legal](17_legal_contract_manager.md) |
| Drafting / Negotiation / Internal Approval | The drafting cycle; every raised review work item (legal, insurance, finance, tax, HSE, information security) must complete before signature (the CTR-001 message otherwise) | [Legal](17_legal_contract_manager.md) |
| Signature | Out for signature (e-signature sync or external) | [Legal](17_legal_contract_manager.md) / [Vendor](21_vendor_portal_user.md) |
| Signed / Active | Executed; the PO gate becomes passable; framework contracts feed coverage | [PO Issuer](18_po_issuer.md)/[Buyer](04_procurement_buyer.md) |
| Expired | Expired automatically at end of life; renewal tasks open | [Legal](17_legal_contract_manager.md) |
| Terminated | Legal-only; alerts the Guardian | — |

Contract operating modes (e-signature, internal, external, PO-only) are your site's settings. Note: the e-signature **simulation** setting ships switched on and must be switched off in production — ask your administrator to confirm.

### 2.8 PO control — 7 statuses

| Status | Meaning | Who acts |
|---|---|---|
| Draft | Created from the award or call-off flow | [Buyer](04_procurement_buyer.md) (**Run Readiness Checklist**) |
| Ready | All readiness rows pass (award, contract gate, budget, vendor, dimensions, price drift, dates, tax, capital spend, subcontracting, blockers) | [Buyer](04_procurement_buyer.md) (**Create PO**) |
| PO Created | The purchase order exists; cleared reservations are consumed at confirmation | [PO Issuer](18_po_issuer.md) (**Issue PO**) |
| Issued | Confirmed and transmitted; a vendor exception (clarify or reject) keeps this status and opens a 16-hour buyer task | [Vendor](21_vendor_portal_user.md) (acknowledge) |
| Acknowledged | The vendor acknowledged | Delivery lane |
| Closed | Completion confirmed (by the requester or business approver), then closed | — |
| Cancelled | Cancelled | — |

PO changes: Draft → Assessed → Executed / Rejected; a material executed change returns the request to Business Review.

### 2.9 Receipt, non-conformance, closure

Receipt: Pending (submit only from here; corrections arrive as a new receipt) → an outcome of Partial / Accepted / Rejected / Conditional. Certification is by the receiver's colleague or the buyer — **never the same person who received**. Capital-spend lines need an asset reference.

Non-conformance: Open → Vendor Responded → Correction In Progress → Ready for Reinspection → Accepted / Rejected / Escalated → Closed (closing needs evidence; a major or critical case spawns a vendor scorecard).

Closure: Draft → Blocked / Ready → Closed — the checklist: deliveries complete, no open non-conformance, an approved closure scorecard (your site can switch this off), the invoicing rule (shipped default: fully invoiced or not invoiced at all — your site can change it), contract obligations, and no open tasks or PO changes. Closing is the [Closeout Approver](19_goods_receiver_closeout.md)'s authority and releases the remaining reservations.

### 2.10 Emergency fast-track — 8 statuses — and the post-event review

| Status | Meaning | Who acts |
|---|---|---|
| Draft | The justification, declaration, evidence, guardian rule and expiry are being assembled | [Fast-Track User](09_fasttrack_user.md)/[Requester](01_requester.md) |
| Pending Approval | The Head of Procurement's task is open against a stamped deadline | [Head of Procurement](06_head_of_procurement.md) |
| Approved | A momentary hop — it immediately becomes Active | — |
| Active | Skips can be executed (protected stages are never skippable; a vendor must be identified when skipping selection stages) | [Fast-Track User](09_fasttrack_user.md) |
| Expired | Expired — checked hourly and again at the moment of any skip | — |
| Post-Use Review | The after-the-fact review is open | The named [Guardian](23_guardian_compliance.md) |
| Closed | The review closed (all residual actions done; the event's post-event review must not be open) | — |
| Rejected | The Head of Procurement refused, with a reason | — |

Post-event review: Open → Closed (the Guardian closes it once every "why it happened" is filled; it is final and cannot reopen).

### 2.11 Budget records

| Record | Statuses | Notes |
|---|---|---|
| Budget version | Draft, Active, Superseded, Closed | FP&A activates and closes |
| Reservation | Draft, Cleared, Released, Consumed | Cleared and Consumed hold budget; expiry is configurable |
| Transfer | Draft, Done, Cancelled | Done is frozen — reversing means an opposite transfer |
| External confirmation | Pending, Approved, Rejected | The evidence chain in external budget mode |

### 2.12 Vendor & catalogue records

| Record | Statuses |
|---|---|
| Vendor scorecard | Draft, Submitted, Approved (approval is the Performance Owner's; nobody approves their own scoring) |
| Improvement plan | Draft, Active, Review, Completed, Failed (outcomes only ever PROPOSE restriction) |
| Qualification | Unqualified, In Progress, Qualified, Expired |
| Restriction | None, Restricted, Suspended (a Head-of-Procurement decision only) |
| Catalogue item | Draft, Published (plus archive) |
| Catalogue request | New, In Review, Financial Mapping, Approved (plus a **Reject** action) |
| Vendor import batch | Uploaded, Validated, Imported (all-or-nothing) |
| Operational addendum | Draft, Published, Archived (versioned; history never erased) |
| Formal (tender) addendum | Draft, Issued (plus mandatory vendor acknowledgement) |
| Response template | Draft, Published (published means unchangeable) |

---

## 3. Route reference — the six sourcing routes

There is **no "catalogue" route** — catalogue items are an input, never a route. The value bands and floors live in the published sourcing-route settings — quote the policy bands as the governed intent and check the live settings before certifying a boundary.

| Route | When it applies (precedence order: framework → urgency → value band → condition rules) | Evaluation floor | Key gates |
|---|---|---|---|
| Framework call-off | Active framework/MSA coverage validly covers the line — always wins first | None | Coverage validity + ceiling headroom; the call-off confirm authority; it never suppresses a required event addendum |
| Direct (low value) | Low value — below the configured low-value threshold | None | The anti-splitting watch (a 30-day window with band-jump auditing; it warns unless your site configures it to block) |
| Direct (urgent) | Days-to-need below the configured lead time AND at least one qualified vendor | None | A justification; a qualified vendor exists |
| RFQ | The middle value band; simpler competitive quotes | Pass-fail | At least 3 qualified invitees (fewer is a formalized, notified exception); the release gates |
| RFP | The higher value band; structured proposals | Full | Sealed envelopes; both technical AND commercial criteria mandatory; a committee per the playbook |
| Formal tender | The top band — or by deviation per policy (above the RFP band, a tender is a documented deviation) | Full | The full ceremony chain: release fingerprint, sealed bids, the 70-point floor, dual-control opening, the award chain |

Cross-route floors: **minimum qualified vendors = 3** (the competition floor; fewer is a formalized exception); **technical pass mark = 70/100** (it can be raised per template, never lowered); **combined weighting = Technical 60% / Commercial 40%** (the governed default; frozen per tender at release). A route deviation (choosing a route other than the recommended one) requires a documented reason and the configured deviation approver — default the [Head of Procurement](06_head_of_procurement.md).

---

## 4. Error & message reference

Every hard block shows a message naming an error code, with the reason, the required action and the owner ("BEAST PROC Error <code> — <Title> / Reason / Required Action / Owner").

### 4.1 Error codes you may see on screen

| Code | Symptom (what you see) | Meaning | Owner (default) |
|---|---|---|---|
| FD-001 | "Mandatory financial dimension missing" at submit, readiness, award, PO or transfer | A required dimension is empty or out of bounds, or the dimension setup is inconsistent (also used for coverage and setup conflicts) | [Requester](01_requester.md) (data) / the finance administrator (setup) |
| BUD-001 | A budget block at clearance, validation, reconciliation or PO | The single budget error code — the message's reason explains which check failed | [Budget Approver (FP&A)](03_budget_approver_fpa.md) |
| APR-001 | "No active matrix row", an unresolvable department head, a refused stage change, or a delegation without a reason | The approval and authority guard | The administrator / [Head of Procurement](06_head_of_procurement.md) (configuration) |
| TND-001 | Release blocked; a sealed row refused an edit; an invalid template, deadline or weights | The tender lifecycle guard | [Tender Administrator](07_tender_administrator.md) |
| QUO-001 | A vendor cannot be invited or awarded | The vendor qualification gate | [Buyer](04_procurement_buyer.md) / vendor onboarding |
| THR-001 | Quorum, score bounds, a non-lowest choice without justification, a missing mandatory reason | The threshold and justification guard | The acting role |
| ATT-001 | An invalid submission; missing attestation or evidence; unfilled review reasons | The attachment and attestation guard | The acting role |
| CTR-001 | PO confirmation refused; signature blocked by open review items | The contract gate | [Legal / Contract Manager](17_legal_contract_manager.md) |
| COST-001 | Mandatory dimension enforcement when a line is snapshotted | Cost-string and dimension enforcement | [Requester](01_requester.md) |
| AA-001 / DEPT-001 / BP-SEC-001 | Analytic, department-context and security guards | Context and security validation | The acting role / the administrator |

### 4.2 Budget verdicts

- **The validation engine** (its result is stored on the request as the budget validation status and summary): pass / info / warning / rebudget / fail, across nine checks (context completeness, mapping legality, budget line, availability, period, funding source, capital versus operating spend, duplicate reservation, reservation status). **Only rebudget and fail block.** The severities and tolerances are shipped policy your site can tune.
- **Clearance workspace row verdicts** (the exact wording you see): "already reserved" · "no GL — signature incomplete…" · "no active budget version" · "no exact budget line — correct dimensions or same-GL transfer" · "covers" · "SHORT <amount> — transfer into this line". Five remedy actions per row: **Reserve** / **Correct GL** / **Correct Dims** / **Create Line** / **Transfer**.

### 4.3 No-conflict blocks & escalation surfaces

| Surface | Symptom | Meaning | Owner |
|---|---|---|---|
| No-conflict block | The action is refused with a message explaining the conflict | The system matched a no-conflict rule (for example: a requester approving their own request, the tender preparer opening bids, a requester clearing their own budget). The attempt is recorded; serious ones alert the Guardian | The [Guardian](23_guardian_compliance.md) reviews; do NOT retry under another login |
| Deadlock escalation | "Approval escalated" — excluding the requester emptied the approver set | The decision moves to the configured escalation pools (default: the administrator plus the [Head of Procurement](06_head_of_procurement.md)); the requester stays excluded. The escalation alerts the Guardian | The escalation pool |
| Guardian alert (sent → acknowledged → escalated) | A Guardian to-do; it escalates hourly to administrators if unacknowledged | A fast-track, override or flagged exception needs oversight acknowledgement | The named [Guardian](23_guardian_compliance.md) |
| Seal mismatch / qualified-set divergence | The commercial opening aborts | A seal fingerprint failed re-verification, or the set being opened diverged from the confirmed qualified set | The [Bid Opener](08_bid_opener.md) stops; the [Guardian](23_guardian_compliance.md) reviews |

> **Control note:** none of these can be bypassed by editing records, approving by email, or using administrator access as a workaround. The correct recovery is always the governed path the message names: correct the data, obtain the configured approval, or escalate to the owning ROLE.

---

## 5. Abbreviations

| Abbr. | Meaning |
|---|---|
| ATC | Anticipated True Cost |
| AVL | Approved Vendor List (the qualification gate) |
| BAFO | Best and Final Offer |
| BU | Business Unit |
| CAPEX / OPEX | Capital / operating expenditure |
| COI | Conflict of Interest |
| DoA | Delegation of Authority — approval authority: who is allowed to approve at this value |
| EPA | Emergency Procurement Authority (the fast-track record) |
| ERR | Emergency Recovery Review (the post-event review) |
| FD | Financial Dimension |
| FP&A | Financial Planning & Analysis (the Budget Approver) |
| FX | Foreign exchange (rates are frozen and audited at reservation and ranking) |
| GL | General Ledger (account) |
| GRN | Goods Receipt Note — the goods receipt |
| HoP | Head of Procurement |
| KPI | Key Performance Indicator (vendor scorecards) |
| MSA | Master Service Agreement (a framework agreement) |
| NCR | Non-Conformance Report — a non-conformance |
| PO | Purchase Order |
| PR | Procurement/Purchase Request — the request |
| RFQ / RFP | Request for Quotation / Request for Proposal |
| SAR | Saudi Riyal (all policy thresholds exclude VAT) |
| SCC | Service Completion Certificate |
| SLA | Service Level Agreement (the stage timers; Sunday–Thursday calendar) |
| SoD | Segregation of Duties — the formal name for the no-conflict rules |
| T-code (Zxxx) | Transaction shortcut code (ZPR01, ZFUND01, ZHOME, ZWFD01, …) |
| UoM | Unit of Measure |
| VAT | Value Added Tax |

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
