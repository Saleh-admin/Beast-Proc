# BEAST PROC Glossary & Status Reference

**Purpose:** the shared vocabulary and status dictionary for the whole guide pack — terms A–Z, every state machine with meaning and next actor, the six sourcing routes, and the error/verdict codes users actually see. Current-state as of **2026-08-02**.

**Tags:** **[Current]** = live behavior · **[Configuration-dependent]** = driven by seeded configuration a site administrator can change · **[Planned]** = target state, not built · **[Not evidenced]** = could not be confirmed.

> **Control note:** internal state **codes** (e.g. `submission_closed`) are quoted for precision; the on-screen labels are the corresponding plain-English names on the status bar. Never edit a state directly — states are written only by the owning engine or governed action.

---

## 1. Terms A–Z

### A

- **Addendum (formal / tender addendum)** — the ONLY change path for released tender content. Issued by the [Tender Administrator](07_tender_administrator.md), notified to all invited vendors equally, with **mandatory acknowledgement** before a vendor can submit a bid. May extend the submission deadline (the single permitted change to a frozen field) **[Current]**. Distinct from the *Operational Addendum* (see O).
- **Anticipated True Cost (ATC)** — Total Quoted Cost (vendor's price) + MDLBEAST Operational Cost (internal estimate). Feeds the C1 Price Competitiveness score (`lowest true cost / this true cost × 100`). It informs ranking — it never replaces the committee's decision **[Current]**.
- **Approval Matrix** (`beast.approval.matrix`) — configuration rows keyed by stage code × company × value band × context × org unit × category × risk × department that resolve WHO approves. Rows resolve a role pool, a named approver + windowed alternate, or the department head. **All shipped template rows are inactive** — approvals only work after a deployment activates rows **[Configuration-dependent]**.
- **Audit trail** (`beast.audit.event`) — append-only record of every significant action. Immutable **even for the System Administrator** **[Current]**. The [Auditor](24_auditor.md) reads it via the Audit Center.
- **Award** (`beast.award`) — the decision record produced from a locked evaluation: propose → recommend (Buyer) → endorse (Chair) → **Submit for DoA Approval** → approved (immutable). One live award per tender **[Current]**.
- **Award recommendation / override / confirmation** — *recommendation* = the Buyer's justified proposal (non-lowest choice requires a documented justification, THR-001, and raises exception notification NTF-132); *override of the recommendation* = there is **no dedicated award-override wizard** — deviating from the computed basis is done via **Propose Basis** plus the non-lowest justification **[Current]**; *confirmation* = the matrix-resolved DoA approval that locks the award **[Configuration-dependent]** (award matrix rows ship inactive).

### B

- **BAFO (Best and Final Offer)** — a governed re-pricing round the Buyer may open on an award when ties/close results are detected (`beast.bafo.round`, open → closed) **[Current]**.
- **Band** — a value range (in SAR, ex-VAT) used by configuration: *approval bands* on matrix rows decide who approves at a stage; *route bands* under SOURCING.ROUTES decide the recommended sourcing route. Never quote a threshold from memory — say "the configured approval/sourcing threshold, resolved by the Approval Matrix / route policy" **[Configuration-dependent]**.
- **Bid opening ceremony** — the dual-control commercial opening: one [Bid Opener](08_bid_opener.md) records **Authorize Opening**, a **different** Bid Opener runs **Open Commercial Envelopes**; the tender preparer/releaser is barred (SOD-02); every opened envelope's seal hash is re-verified; only the recorded qualified set is opened; non-qualified envelopes stay sealed forever **[Current]**.
- **Bid submission** (`beast.bid.submission`) — a vendor's sealed envelope response. Sealed with a SHA-256 hash at close; sealed rows are immutable except to the opening ceremony **[Current]**.
- **Budget clearance** — the FP&A act of matching every PR line to exactly ONE budget line (exact signature match) and creating a reservation, all-or-nothing across the request. Requesters never pick among budget candidates **[Current]**.
- **Budget reservation** (`beast.budget.reservation`) — an earmark against a budget line: `cleared` holds budget, `consumed` on PO confirm, `released` on reject/cancel/closure. Kinds: `official` (internal budget) vs `provisional` (external mode) **[Current]**.
- **Budget transfer** (`beast.budget.transfer`) — moves budget authority between lines. Two classes: **standard** (same GL, FP&A authority) and **cross-GL** (a separately governed class: elevated authority key `budget.transfer.cross_gl`, mandatory evidence reference, guardian-flagged `BUD-TRANSFER-XGL`) **[Current]**. Transfers are **string-to-string** — execution never polices either side's dimensions; hygiene is enforced where budget-line signatures are born (materialization) or changed (reclassification) **[Current]**.
- **Budget verdict** — see §4. The clearance workspace shows per-row verdicts ("covers", "SHORT …", "no exact budget line…"); the Budget Validation Engine returns `pass / info / warning / rebudget / fail` — only `rebudget`/`fail` block **[Current]**.
- **Business Line** — the PR field choosing **corporate** or **event** context (`context_type`). Exactly one per request; event context makes the Event mandatory and activates event controls **[Current]**.
- **Business Unit (BU)** — the requesting organization unit; corporate PRs carry department/org keys, and matrix rows can be scoped by org unit/department **[Configuration-dependent]**.
- **Buy Something** — the requester intake surface: catalogue-first browse/search with a persistent cart, plus the free-text fallback ("Can't find it? Apply for a new item"). Reached from the Command Center tile **"Buy Something"** **[Current]**.

### C

- **Call-off** — streamlined execution under valid framework/MSA coverage (`beast.framework.calloff`). Skips competition, invitations, evaluation and award recommendation ONLY — never business approval, budget, DoA, vendor eligibility, PO authority or audit **[Current]**.
- **Catalogue item** (`beast.catalogue.item`) — an approved reusable purchasable specification under exactly one spend pool. Optional on a PR line (free-text lines are first-class). Classes: **standard** (reusable) vs **one-time** (buttons "Add as Standard / Reclassify", "Mark One-Time") **[Current]**; availability can be scoped corporate/event/both **[Configuration-dependent]**.
- **Catalogue request** (`beast.catalogue.request`) — the governed "new item" application (from free-text intake, vendor-added bid items, or workbook proposals), reviewed by the [Category Manager](05_category_manager.md) with an FP&A financial-mapping step **[Current]**.
- **Clarification (tender Q&A)** (`beast.tender.clarification`) — vendor questions during bidding; answers published to all invited vendors; the asker's identity is never exposed **[Current]**.
- **Closure Pack** — the frozen narrative document generated at procurement closure (and the committee closure pack at evaluation close), distributed by the [Committee Secretary](14_committee_secretary.md) / generated at **Close Procurement File** **[Current]**.
- **COI (Conflict of Interest)** — mandatory personal declaration by EVERY committee member before evaluation access; conflicted members are replaced by declared alternates and deactivated (membership is append-only). Only the member (or admin) can declare their own COI **[Current]**.
- **Command Center** — the role-aware landing page (`Command Center (ZHOME)`): search, workspace tiles (**Buy Something**, **My Work**, **My Requests**, **Procurement Cases**, **Suppliers & Contracts**) and KPI counters. The full five-workspace redesign beyond this pilot slice is **[Planned]**.
- **Committee (evaluation committee)** (`beast.committee`) — the constituted body that scores and/or approves an evaluation. Multiple weighted committees per tender are supported; `weight = 0` marks a non-scoring engagement committee. Roles: chair, secretary (non-voting), voting, observer **[Current]**.
- **Committee constitution** — **Constitute** validates: quorum ≥ 3 (hard THR-001), exactly one chair + one secretary, COI declared by all, PR requester excluded (SoD), external reviewers barred from any commercial committee **[Current]**. Composition can load from governed committee templates **[Configuration-dependent]**.
- **Cross-GL transfer** — see *Budget transfer*.

### D

- **Decision method** — evaluation configuration axis `weighted_auto / weighted_manual / manual`: changes how the committee records its conclusion, never which controls apply **[Current]**.
- **Delegation** — three distinct mechanisms: (1) **standing DoA delegate** (`beast.doa.delegate`): windowed, optionally department-scoped substitution for a resolved department head, managed by [Head of Procurement](06_head_of_procurement.md)/admin; self-delegation blocked; (2) **per-decision delegate wizard** ("Delegate this decision") on a single approval; (3) **delegated role assignment** (`beast.role.assignment`): requires a reason and end date **[Current]**.
- **DoA (Delegation of Authority)** — an approval-time **authority-resolution service**, NOT a workflow stage: the matrix resolves the principal (including department-head derivation up the parent chain), standing delegates substitute, and the requester is excluded from the resolved approver set (SoD). If exclusion empties the set, the decision escalates to configured pools (deadlock escalation) **[Current]**. `doa_approval` survives only as a band code **[Configuration-dependent]**.

### E

- **Envelope** — the compartment of a bid: **technical** (no prices allowed — published templates reject price tokens in technical fields), **commercial** (prices), **administrative**. Technical evaluators can never see commercial rows (record rules), and ranking lines stay hidden until technical lock **[Current]**.
- **ERR (Emergency Recovery Review)** (`beast.err`) — the post-event ratification review, opened automatically at event close for every event whose PRs carried emergency authorities; one reason line per EPA with a mandatory ex-post "why it happened". Closed only by the [Guardian](23_guardian_compliance.md); an EPA cannot close while its ERR is open **[Current]**. Note: ERR is *not* the emergency request itself (that is the EPA).
- **Evaluation** (`beast.evaluation`) — the scoring container per tender: assignments, scores, moderation, technical lock, qualified confirmation, commercial opening, ranking, completion, final lock **[Current]**.
- **Evaluation assignment** (`beast.evaluation.assignment`) — one evaluator × criterion × bidder scoring slot, auto-generated at evaluation start (every voting member scores every non-price criterion of their committee's kind); frozen once technical is locked **[Current]**.
- **Evaluation mode (policy strength)** — `full / passfail / commercial / none` (+ `inherit` as an instruction), resolved catalogue item → leaf pool → ancestor → L1, and bounded by the route policy floor (floors can raise rigor, never lower it) **[Current]**.
- **Event (festival event, `beast.event`)** vs **Tender** — `beast.event` is the business/festival event (name, venue, dates, Event dimension, Event Operational Pricelist); `beast.tender.event` is the sourcing exercise (invitations, sealed bids, deadlines). In user-facing text: say **Event** for the festival and **Tender / RFQ / RFP** for the sourcing exercise. Avoid the ambiguous term "sourcing event".
- **Event profile** — configuration describing an event's shape; with the spend pool it selects Operational-Addendum CONTENT (never whether one applies) **[Configuration-dependent]**.
- **Execution package** — a group of COMPATIBLE PR lines executed together (same company/event/route/currency/evaluation mode/addendum requirement…). One PR can yield an MSA call-off + an RFQ + a Tender package while the requester keeps one view with per-package progress **[Current]**. This is the live meaning of "package" — see *Supplier package* for the reserved term.
- **External budget confirmation** (`beast.external.budget.confirmation`) — in external budget mode, clearance produces a *provisional* reservation backed by an external reference + attestation; where evidence is required, an approver confirms (`pending → approved/rejected`) and the provisional amount is later reconciled in full **[Configuration-dependent]** (mode ships `external`).
- **External Reviewer** — an outside specialist with a login carrying only the reviewer group; works exclusively at the `/reviewer/beast` portal on own assignments, technical content only, never commercial data **[Current]**.

### F

- **Fast-track / EPA (Emergency Procurement Authority)** (`beast.fasttrack`) — the governed emergency exception (never a sourcing route): requester justification + declaration + evidence → [Head of Procurement](06_head_of_procurement.md) decision against a stamped deadline (late decision proceeds but is a guardian-flagged breach) → controlled stage-skips (`protected` stages can never be skipped) → post-use review closed by the named Guardian **[Current]**.
- **Financial dimensions (L1–L10)** — the dimension registry (`beast.fd.dimension`): one row per level 1–10 with stable codes (COST_CENTRE … EVENT/SUB_EVENT). The seed enables **L1–L3 plus L9 EVENT** (L9/L10 are the event-context dimensions) **[Configuration-dependent]**. Per-GL curated rows (GL Account Defaults + L2 layer) are "the GL's law" and override tree enablement; genuine deviations log `FD-L2-DEVIATION` (log-only) **[Current]**.
- **Formal tender** — the most rigorous competitive route (`tender`), with sealed envelopes, committees and the full award chain; see §3.
- **Framework / framework coverage** — an MSA-type agreement whose signed/active contract index upserts **coverage lines** (`beast.framework.coverage`). "Under MSA" is a **computed** status from a live coverage line (item, contracted supplier, UoM/price, validity, company/event applicability, quantity rules, remaining ceiling) — never a stale checkbox **[Current]**.

### G

- **GL / Effective GL** — the general-ledger account anchoring a line's financial signature. Effective GL resolves: explicit line GL → catalogue item GL → spend-pool L1 domain default GL. Changing it is governed (**Correct GL**, mandatory reason, audited) **[Current]**.
- **Guardian** — compliance oversight: the Guardian **group** grants access, but operational guardianship is per `beast.guardian.rule` (1–3 named users, all holding the group). Guardians are alerted on every fast-track and override; alerts escalate hourly if unacknowledged **[Current]**.

### M–N

- **MSA (Master Service Agreement)** — see *Framework*.
- **NCR (Non-Conformance Report)** (`beast.nonconformance`) — the rejection/defect loop on receipts; closing a major/critical NCR spawns a `serious_ncr` vendor scorecard. The system never auto-restricts a vendor — restriction is always a decided action (design D10) **[Current]**.
- **Notification rules** (`beast.notification.rule`) — the in-app notification catalogue (40 seeded rules, NTF-1xx; channel `inapp`, switchable to email per rule). Users read them under **"My Notifications"** **[Configuration-dependent]**.

### O

- **Operational Addendum** (`beast.operational.addendum` + typed responses) — the typed, versioned, event-context vendor form capturing operational FACTS (shipping, storage, crew, transport, catering, onsite, plant, insurance, HSE) across a 13-section navigator. It is **not** the commercial cost sheet; vendors never see internal rates. **Every event PR's tender requires one** — the event mandates it; the Event-Profile × Spend-Pool matrix and governed default (`OA-STD`) only pick the CONTENT **[Current]**. Submitting a typed response auto-creates the internal operational estimate **[Current]**.
- **Override log / governed override** (`beast.override.log`) — overriding a system-derived value (e.g. a derived financial dimension) requires the [Exception Authority](22_exception_authority_overrider.md) role + a documented reason, and writes an append-only, guardian-flagged OVERRIDE audit. Ordinary draft data entry is NOT an override **[Current]**.

### P–Q

- **Playbook (procurement playbook)** — closest-match configuration supplying evaluation/response template codes, committee flag, minimum qualified vendors and document types per context/category/amount band. Deliberately carries **no route** **[Configuration-dependent]**.
- **PO / PO control** (`beast.po.control` + `purchase.order`) — the order lane: readiness checklist → Create PO → **Issue PO**. There is **no PO approval cycle** (D9); the control is the readiness + contract gate + sole [PO Issuer](18_po_issuer.md) confirm authority **[Current]**.
- **PR (Procurement/Purchase Request)** (`beast.proc.request`) — the requester-facing hub document: ONE PR per business need, one shared business justification, multiple independently controlled requirement lines (each with mandatory spend pool, own financial signature, one budget line + one active reservation, one route). Requesters see "request" — model names and T-codes are for staff **[Current]**.
- **Procurement case** — the buyer-side sourcing record (`beast.sourcing.case`, "Sourcing Workbench") and the umbrella term for the buyer's execution view. Use only in buyer-facing material; requesters see their PR + packages.
- **Quorum** — minimum 3 committee members; enforced at constitution and again at vote close (non-abstaining votes ≥ quorum) **[Current]**.

### R–S

- **RFQ (Request for Quotation)** — the lighter competitive route; policy floor `passfail` evaluation. See §3.
- **RFP (Request for Proposal)** — the structured competitive route with sealed envelopes and full evaluation; policy floor `full`. See §3.
- **Ruling vote (weight-leader)** — the engagement verdict of an evaluation is the decision of the **highest-weight approving committee** (ties → lead committee). Always in force, not tie-triggered; lower-weight decisions are advisory; heavier score-only committees never rule. A `rejected` verdict blocks award recommendation and stage exit **[Current]**.
- **Sealed bid** — a submitted bid envelope locked with a SHA-256 hash at submissions close; immutable; the hash is re-verified at opening (mismatch aborts with a guardian alert) **[Current]**.
- **SoD (Segregation of Duties)** — the rule engine (`beast.sod.rule`) that consults the audit trail before allowing a second action (e.g. tender releaser cannot open bids) plus direct different-user guards (receiver ≠ certifier; requester never approves own PR; authorizer ≠ executor at opening). Blocks raise an error and log `SEC-SOD-HIT` **[Current]**; rules can be tuned but the engine always runs.
- **Sourcing case** — see *Procurement case*.
- **Sourcing route** — one of six execution methods (see §3), recommended by the route engine and confirmed by the Buyer; deviations need a reason + approval. Distinct from the **workflow route** (see W).
- **Spend pool / L1 spend domain** — the business classification tree. The **L1 spend domain** is the control anchor (default GL, hidden fallback product, category manager, sourcing/evaluation profiles); child **spend pools** are the mandatory classification on every PR line (they are not purchasable products). Budget-keyed levels default to L1–L3 **[Configuration-dependent]**.
- **Supplier package** — RESERVED term for the unbuilt "Requester Supplier-Package Headers" workstream **[Planned]**. Do not use it for execution packages.

### T–W

- **T-code** — transaction shortcut codes on menu/action names (ZPR01 Create PR, ZFUND01 FP&A Funding Clearance, ZHOME Command Center, ZWFD01 Workflow Designer, …), launchable from **"My Launchpad"** **[Current]**.
- **Tender (`beast.tender.event`)** — the sourcing exercise record: criteria, invitations, controlled documents, addenda, sealed submissions, deadlines, release hash. See *Event vs Tender* under E.
- **Vendor qualification / restriction** — profile lifecycle: qualification `unqualified → in_progress → qualified → expired` (QUO-001 gates invitations and awards); restriction `none / restricted / suspended` — imposed and lifted only by a [Head of Procurement](06_head_of_procurement.md) decision via the restriction wizard; never automatic **[Current]**.
- **Workflow route** (`beast.workflow.route`) — a submit-time precondition config choosing the workflow definition (e.g. BEAST.PR vs BEAST.PR-EVENT), required document types and dimension-override permission by department/context. Unrelated to the sourcing route **[Configuration-dependent]**.

---

## 2. Status reference — every state machine

Columns: internal code · meaning · who acts next (linked to guides). Status-bar labels follow these codes in plain English; codes are quoted so support and audit conversations are unambiguous.

### 2.1 Purchase Request (`beast.proc.request`) — 18 states

| Code | Meaning | Who acts |
|---|---|---|
| `draft` | Being built; header editable; deletable by its requester | [Requester](01_requester.md) |
| `submitted` | Workflow started; receipt confirmed | [Business Approver](02_business_approver_department_head.md) (task); Buyer/HoP hold the advance button |
| `business_review` | Business approval open (matrix-resolved) | [Business Approver / Dept Head](02_business_approver_department_head.md) |
| `budget_check` | Funding clearance + FP&A approval (+ DoA band follow-on) | [Budget Approver (FP&A)](03_budget_approver_fpa.md) |
| `doa_approval` | Retired stage — survives as an approval **band code** only; live records are repointed to `budget_check` **[Configuration-dependent]** | — |
| `approved` | Recorded milestone; auto-advances to sourcing | Automatic |
| `sourcing` | Execution packages / sourcing cases in progress | [Buyer](04_procurement_buyer.md) |
| `tendering` | Tender being authored/released (competitive routes) | [Tender Administrator](07_tender_administrator.md) |
| `bidding` | Vendors submitting sealed bids | [Vendor](21_vendor_portal_user.md) / [Tender Admin](07_tender_administrator.md) |
| `evaluation` | Scoring, ceremony, committee decision | [Committee Chair](13_committee_chair.md) + evaluation roles |
| `awarded` | Award approval stage open | [Award Approver](16_award_approver_committees.md) |
| `contracted` | Contract lane active; PO gate forming | [Legal / Contract Manager](17_legal_contract_manager.md) |
| `po_issued` | PO readiness/issue lane | [PO Issuer](18_po_issuer.md) / [Buyer](04_procurement_buyer.md) |
| `delivered` | Receipts, certification, NCR loop | [Goods Receiver](19_goods_receiver_closeout.md) |
| `closed` | Terminal; closure pack frozen; reservations released | — |
| `returned` | Sent back with flagged lines + instruction; same instance resumes on re-**Submit** | [Requester](01_requester.md) |
| `rejected` | Refused with reason (also where in-flight admin cancel lands); reservations released | [Requester](01_requester.md) (new PR if needed) |
| `cancelled` | Withdrawn before workflow start (draft only) | — |

### 2.2 Sourcing case (`beast.sourcing.case`)

| Code | Meaning | Who acts |
|---|---|---|
| `intake` | Package created; buyer assigned by category affinity | [Buyer](04_procurement_buyer.md) |
| `route_assessment` | Route engine ran; route to confirm (deviation needs reason + approver) | [Buyer](04_procurement_buyer.md); deviation → matrix/[HoP](06_head_of_procurement.md) |
| `strategy_approval` | Route confirmed; strategy to complete (spawns tender for competitive routes; executes call-offs) | [Buyer](04_procurement_buyer.md) |
| `completed` | Done; PR advances when no sibling package is open | — |
| `cancelled` | Withdrawn | — |

Framework coverage: `draft, active, expired, exhausted`. Call-off: `draft, confirmed, po_created, cancelled` (confirm = buyer authority, row-locked ceiling; cancel refused once `po_created`) **[Current]**.

### 2.3 Tender (`beast.tender.event`) — 9 states

| Code | Meaning | Who acts |
|---|---|---|
| `draft` | Authoring: criteria, invitations, documents | [Tender Administrator](07_tender_administrator.md) |
| `approved_release` | Release approved; goalposts snapshotted (min invitations, technical threshold, combined weights) | [Tender Administrator](07_tender_administrator.md) |
| `released` | Live to vendors; content hash frozen; SOD-02 anchor (`TND-RELEASE`) | [Vendor](21_vendor_portal_user.md) |
| `clarification` | Q&A window; **submissions refused** during this state | [Tender Admin](07_tender_administrator.md) (resume bidding) |
| `submission_closed` | Deadline passed (cron) or early close; bids sealed | [Bid Opener](08_bid_opener.md) (**Start Evaluation**) |
| `evaluation` | Evaluation running | Evaluation roles |
| `awarded` | Marked awarded (HoP authority) | — |
| `superseded` | Replaced by a governed **Retender** successor | [Head of Procurement](06_head_of_procurement.md) |
| `cancelled` | Cancelled with reason (guardian-flagged) | [Head of Procurement](06_head_of_procurement.md) |

No path back from `submission_closed`/`evaluation` to `released` — reopen = addendum deadline extension (pre-close) or governed retender **[Current]**.

### 2.4 Vendor invitation & bid submission

Invitation: `draft → invited → acknowledged / declined / cancelled`; qualification gate QUO-001 before invite; pre-bid vetting decisions `pending / approved / rejected` **[Current]**.

| Bid code | Meaning | Who acts |
|---|---|---|
| `draft` | Being prepared on the portal | [Vendor](21_vendor_portal_user.md) |
| `submitted` | Received; payload validated; supersedes prior version per envelope | System (seals at close) |
| `validated` | Declared but **no writer in code** — treat as reserved **[Not evidenced]** | — |
| `sealed` | Locked with SHA-256 hash; immutable; only the opening ceremony reads it | [Bid Opener](08_bid_opener.md) |
| `late` | Received after deadline; flagged; never sealed/opened | [Tender Admin](07_tender_administrator.md) (per policy) |
| `rejected` | Declared but **no writer in code** — treat as reserved **[Not evidenced]** | — |
| `withdrawn` | Vendor withdrew with mandatory reason before close; never seals | — |

### 2.5 Evaluation (`beast.evaluation`) — 5 states

| Code | Meaning | Who acts |
|---|---|---|
| `not_started` | Auto-created at strategy completion (competitive routes); template confirm pending | [Buyer](04_procurement_buyer.md) (Confirm Template), [Bid Opener](08_bid_opener.md) (Start) |
| `in_progress` | Assignments generated; scoring open; then technical lock → Confirm Qualified → ceremony → ranking | Evaluators, [Chair](13_committee_chair.md), [Tender Admin](07_tender_administrator.md), [Bid Opener](08_bid_opener.md) |
| `moderation` | A chair-requested moderation is open; resolved only by the ORIGINAL evaluator (append revision) | The original evaluator |
| `completed` | Ranking exists; evaluators' score blackout lifts | [Chair](13_committee_chair.md) (Lock) |
| `locked` | Final; feeds the award | [Buyer](04_procurement_buyer.md) |

Committee: `draft → constituted → closed`. Vote decisions: `approve, approve_conditions, return, reject, abstain_conflict` — one per member, immutable, mandatory reason; conditions/returns spawn evidence-required tasks that block award recommendation until done **[Current]**.

### 2.6 Award (`beast.award`) — 6 states

| Code | Meaning | Who acts |
|---|---|---|
| `draft` | Basis proposed (lowest-compliant or justified alternative); ties may suggest BAFO | [Buyer](04_procurement_buyer.md) |
| `recommended` | Buyer recommendation with blockers passed (budget, FD, qualification, allocations, verdict, subcontract gate) | [Committee Chair](13_committee_chair.md) |
| `endorsed` | Chair endorsement (or return to draft with note) | [Buyer](04_procurement_buyer.md)/Chair — **Submit for DoA Approval** |
| `approved` | Matrix approval locked it; record immutable | [Legal](17_legal_contract_manager.md) (contract lane) |
| `no_award` | Reasoned no-award (HoP authority; guardian-flagged) | [Buyer](04_procurement_buyer.md) (Re-Award possible) |
| `cancelled` | Admin cancel with mandatory reason (guardian-flagged) | — |

### 2.7 Contract (`beast.contract.index`) — 9 states

| Code | Meaning | Who acts |
|---|---|---|
| `assessment` | Formal-contract requirement assessed (configured triggers, default SAR 5M / 12 months) | [Legal](17_legal_contract_manager.md) |
| `drafting` / `negotiation` / `internal_approval` | Drafting cycle; review work items (legal/insurance/finance/tax/HSE/infosec) must complete before signature (CTR-001) | [Legal](17_legal_contract_manager.md) |
| `signature` | Out for signature (Juro sync or external) | [Legal](17_legal_contract_manager.md) / [Vendor](21_vendor_portal_user.md) |
| `signed` / `active` | Executed; PO gate passable; framework indexes upsert coverage | [PO Issuer](18_po_issuer.md)/[Buyer](04_procurement_buyer.md) |
| `expired` | Lifecycle cron expiry; renewal tasks opened | [Legal](17_legal_contract_manager.md) |
| `terminated` | Legal-only, guardian-flagged | — |

Operating modes `juro / internal / external / po_only` **[Configuration-dependent]** — note `beast_contract.juro_simulation` ships **True** and must be off in production.

### 2.8 PO control (`beast.po.control`) — 7 states

| Code | Meaning | Who acts |
|---|---|---|
| `draft` | Created from award/call-off flow | [Buyer](04_procurement_buyer.md) (**Run Readiness Checklist**) |
| `ready` | All readiness rows pass (award, contract gate, budget, vendor, dimensions, price drift, dates, tax, CAPEX, subcontract, blockers) | [Buyer](04_procurement_buyer.md) (**Create PO**) |
| `po_created` | purchase.order exists; cleared reservations consumed at confirm | [PO Issuer](18_po_issuer.md) (**Issue PO**) |
| `issued` | Confirmed + transmitted (`PO-ISSUED`); exceptions (clarify/reject) keep `issued` + a 16h buyer task | [Vendor](21_vendor_portal_user.md) (acknowledge) |
| `acknowledged` | Vendor acknowledged (NTF-112) | Delivery lane |
| `closed` | Completion confirmed (requester or business approver) then closed | — |
| `cancelled` | Cancelled | — |

PO change: `draft → assessed → executed / rejected`; a material executed change returns the PR to `business_review` **[Current]**.

### 2.9 Receipt, NCR, closure

Receipt (`beast.receipt`): `pending` (submit only from here; corrections = new receipt) → outcome `partial / accepted / rejected / conditional`; certify by receiver or buyer, **never the same person as the receiver** (`SOD-REC`); CAPEX lines need an asset reference **[Current]**.

NCR: `open → vendor_responded → correction_in_progress → ready_reinspection → accepted / rejected / escalated → closed` (close needs evidence; major/critical spawns a `serious_ncr` scorecard).

Closure (`beast.procurement.closure`): `draft → blocked / ready → closed` — checklist: deliveries complete, no open NCR, approved closure scorecard **[Configuration-dependent]** switch, invoice rule (default `fully_invoiced_or_none`) **[Configuration-dependent]**, contract obligations, no open tasks or PO changes. Close = [Closeout Approver](19_goods_receiver_closeout.md); releases remaining reservations.

### 2.10 Fast-track EPA (`beast.fasttrack`) — 8 states — and ERR

| Code | Meaning | Who acts |
|---|---|---|
| `draft` | Justification, declaration, evidence, guardian rule, expiry being assembled | [Fast-Track User](09_fasttrack_user.md)/[Requester](01_requester.md) |
| `pending_approval` | HoP task open against a stamped SLA deadline | [Head of Procurement](06_head_of_procurement.md) |
| `approved` | Transient hop — immediately becomes `active` | — |
| `active` | Skips executable (`protected` stages never skippable; vendor identified when skipping selection stages) | [Fast-Track User](09_fasttrack_user.md) |
| `expired` | Hourly cron or synchronous check at skip | — |
| `post_use_review` | Ex-post review open | Named [Guardian](23_guardian_compliance.md) |
| `closed` | Review closed (all residual actions done; the event's ERR must not be open) | — |
| `rejected` | HoP refusal with reason | — |

ERR: `open → closed` (Guardian; every "why it happened" filled; terminal, no reopen) **[Current]**.

### 2.11 Budget objects

| Object | States | Notes |
|---|---|---|
| Budget version | `draft, active, superseded, closed` | FP&A activates/closes |
| Reservation | `draft, cleared, released, consumed` | `cleared`+`consumed` hold budget; expiry configurable |
| Transfer | `draft, done, cancelled` | `done` is frozen — reversal = opposite transfer |
| External confirmation | `pending, approved, rejected` | External mode evidence chain |

### 2.12 Vendor & catalogue objects

| Object | States |
|---|---|
| Vendor scorecard | `draft, submitted, approved` (approve = Performance Owner, no self-score SoD) |
| Improvement plan | `draft, active, review, completed, failed` (outcomes only ever PROPOSE restriction) |
| Qualification status | `unqualified, in_progress, qualified, expired` |
| Restriction | `none, restricted, suspended` (HoP decision only) |
| Catalogue item | `draft, published` (+ archive) |
| Catalogue request | `new, in_review, financial_mapping, approved` (+ **Reject** action) |
| Vendor import batch | `uploaded, validated, imported` (atomic) |
| Operational addendum | `draft, published, archived` (versioned, append-only) |
| Formal (tender) addendum | `draft, issued` (+ mandatory vendor acknowledgement) |
| Response template | `draft, published` (published = immutable; legacy as bid driver) |

---

## 3. Route reference — the six sourcing routes

Route codes are canonical (`beast.sourcing.case`); there is **no "catalogue" route** — catalogue items are an input, never a route. Bands and floors live in the published **SOURCING.ROUTES** configuration **[Configuration-dependent]** — quote the policy bands as the governed intent and inspect the live config before certifying a boundary.

| Route code | When it applies (precedence order: framework → urgency → value band → condition rules) | Evaluation-policy floor | Key gates |
|---|---|---|---|
| `framework_calloff` | Active framework/MSA coverage validly covers the line — always wins first | `none` | Coverage validity + ceiling headroom; call-off confirm authority; never suppresses a required event addendum |
| `direct_low` | Low value (policy band: below the configured low-value threshold) | `none` | Anti-splitting watch (30-day window, band-jump audit; warn-only unless configured to block **[Configuration-dependent]**) |
| `direct_urgent` | Days-to-need below the configured lead time AND ≥1 qualified vendor | `none` | Justification; qualified vendor exists |
| `rfq` | Mid value band; simpler competitive quotes | `passfail` | ≥3 qualified invitees (below floor = formalized exception + notification); release gates |
| `rfp` | Higher value band; structured proposals | `full` | Sealed envelopes; both technical AND commercial criteria mandatory; committee per playbook |
| `tender` | Top band / by deviation per policy (>1M RFP with tender only by deviation) **[Configuration-dependent]** | `full` | Full ceremony chain: release hash, sealed bids, 70 floor, dual-control opening, award chain |

Cross-route floors: **minimum qualified vendors = 3** (competition floor; fewer is a formalized exception); **technical pass floor = 70/100** (raisable per template, never lowerable); **combined weighting = Technical 60% / Commercial 40%** (governed default; frozen per tender at release). Route deviation (selected ≠ recommended) requires a documented reason and the configured deviation approver (default [Head of Procurement](06_head_of_procurement.md)) **[Configuration-dependent]**.

---

## 4. Error & verdict reference

Every hard block names a seeded error code with reason, required action and owner ("BEAST PROC Error <code> — <Title> / Reason / Required Action / Owner") **[Current]**.

### 4.1 Error codes (seeded `beast.error.code`)

| Code | Symptom (what you see) | Meaning | Owner (default) |
|---|---|---|---|
| `FD-001` | "Mandatory financial dimension missing" at submit/readiness/award/PO/transfer | A required dimension is empty, out of domain, or the FD configuration is inconsistent (also reused for coverage/config conflicts) | [Requester](01_requester.md) (data) / FP&A-admin (config) |
| `BUD-001` | Budget block at clearance, validation, reconciliation or PO | The single budget error code — the call-site reason explains which check failed | [Budget Approver (FP&A)](03_budget_approver_fpa.md) |
| `APR-001` | "No active matrix row", unresolvable department head, state write refused, delegation without reason | Approval/authority/workflow-engine guard | Admin / [Head of Procurement](06_head_of_procurement.md) (configuration) |
| `TND-001` | Release blocked; sealed-row write refused; template/deadline/weights invalid | Tender lifecycle guard | [Tender Administrator](07_tender_administrator.md) |
| `QUO-001` | Vendor cannot be invited / awarded | Vendor qualification gate | [Buyer](04_procurement_buyer.md) / vendor onboarding |
| `THR-001` | Quorum, score bounds, non-lowest without justification, missing mandatory reason | Threshold/justification guard | Acting role |
| `ATT-001` | Submission payload invalid; attestation/evidence missing; ERR reasons unfilled | Attachment/attestation guard | Acting role |
| `CTR-001` | PO confirm refused; signature blocked by open review items | Contract gate | [Legal / Contract Manager](17_legal_contract_manager.md) |
| `COST-001` | Mandatory dimension enforcement at line snapshot | Cost-string/dimension enforcement | [Requester](01_requester.md) |
| `AA-001` / `DEPT-001` / `BP-SEC-001` | Analytic, department-context, security guards | Context/security validation | Acting role / admin |

### 4.2 Budget verdicts

- **Validation engine** (persisted on the PR as budget validation status/summary): `pass / info / warning / rebudget / fail` with reason labels `BVE-<CHECK>` over 9 checks (context completeness, mapping legality, budget line, availability, period, funding source, CAPEX/OPEX, duplicate reservation, reservation status). **Only `rebudget` and `fail` block** **[Current]**. Severities/tolerances are seeded policy **[Configuration-dependent]**.
- **Clearance workspace row verdicts** (exact strings): `already reserved` · `no GL — signature incomplete…` · `no active budget version` · `no exact budget line — correct dimensions or same-GL transfer` · `covers` · `SHORT <amount> — transfer into this line`. Five remedy actions per row: **Reserve** / **Correct GL** / **Correct Dims** / **Create Line** / **Transfer** **[Current]**.

### 4.3 SoD & escalation surfaces

| Surface | Symptom | Meaning | Owner |
|---|---|---|---|
| `SEC-SOD-HIT` (audit) | Action refused with an SoD message | The SoD engine matched a rule (e.g. SOD-01 requester approving own PR, SOD-02 preparer opening bids, SOD-08 requester clearing own budget) — high severity flags the Guardian | [Guardian](23_guardian_compliance.md) reviews; do NOT retry under another login |
| Deadlock escalation (`APR-DEADLOCK-ESCALATED`, guardian-flagged) | "Approval escalated" — the SoD exclusion emptied the approver set | The decision moves to the configured escalation pools (default admin + [Head of Procurement](06_head_of_procurement.md)); the requester stays excluded | Escalation pool |
| Guardian alert (`sent → acknowledged → escalated`) | Guardian to-do; hourly escalation to admins if unacknowledged | A fast-track, override, or flagged exception needs oversight acknowledgement | Named [Guardian](23_guardian_compliance.md) |
| `SUB-SEAL-MISMATCH` / `EVA-QUAL-DIVERGENCE` | Commercial opening aborts | Seal hash failed re-verification / opening set diverged from the confirmed qualified set | [Bid Opener](08_bid_opener.md) stops; [Guardian](23_guardian_compliance.md) reviews |

> **Control note:** none of these are bypassable by editing records, approving by email, or using admin access as a workaround. The correct recovery is always the governed path named in the error (correct the data, obtain the configured approval, or escalate to the owning ROLE).

---

## 5. Abbreviations

| Abbr. | Meaning |
|---|---|
| ATC | Anticipated True Cost |
| AVL | Approved Vendor List (qualification gate) |
| BAFO | Best and Final Offer |
| BU | Business Unit |
| CAPEX / OPEX | Capital / operating expenditure |
| COI | Conflict of Interest |
| DoA | Delegation of Authority |
| EPA | Emergency Procurement Authority (fast-track record) |
| ERR | Emergency Recovery Review |
| FD | Financial Dimension |
| FP&A | Financial Planning & Analysis (Budget Approver) |
| FX | Foreign exchange (rates frozen and audited at reservation/ranking) |
| GL | General Ledger (account) |
| GRN | Goods Receipt Note |
| HoP | Head of Procurement |
| KPI | Key Performance Indicator (vendor scorecards) |
| MSA | Master Service Agreement (framework) |
| NCR | Non-Conformance Report |
| NTF-1xx | Seeded notification rule codes |
| PO | Purchase Order |
| PR | Procurement/Purchase Request |
| RFQ / RFP | Request for Quotation / Request for Proposal |
| SAR | Saudi Riyal (all policy thresholds ex-VAT) |
| SCC | Service Completion Certificate |
| SLA | Service Level Agreement (stage timers, Sun–Thu calendar) |
| SoD | Segregation of Duties |
| T-code (Zxxx) | Transaction shortcut code (ZPR01, ZFUND01, ZHOME, ZWFD01, …) |
| UoM | Unit of Measure |
| VAT | Value Added Tax |

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
