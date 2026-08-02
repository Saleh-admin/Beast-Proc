# BEAST PROC Role Guide — Legal / Contract Manager

## A. Guide identity

- **Role name:** Legal / Contract Manager.
- **System group mapping:** `beast_proc_core.group_role_legal_contract_manager` — "Legal / Contract Manager". Implies `group_beast_user` (baseline BEAST access). **[Current]**
- **Audience:** legal counsel and contract managers who assess whether an engagement needs a formal contract, run drafting/negotiation/signature, and hold the gate that no purchase order (PO) is confirmed before the required contract is signed.
- **Purpose:** explain the contract register, the contract lifecycle states, the policy triggers (SAR 5,000,000 / 12 months), the review work items, the Juro and non-Juro signature paths, the PO gate, and how contract work interacts with PO change control.
- **Current-state as-of 2026-08-02.** Behavior marked **[Configuration-dependent]** is driven by seeded configuration an administrator can change.
- **Related roles/aliases:** "Legal", "Contract Manager". Neighbouring guides: [Award Approver & Procurement Committees](16_award_approver_committees.md) (upstream), [PO Issuer](18_po_issuer.md) (downstream), [Procurement Buyer](04_procurement_buyer.md), [Head of Procurement](06_head_of_procurement.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from the first business need to final closure as **one controlled record** — a Purchase Request (PR) — so that nothing is approved by email, nothing is bought outside the system, and every decision leaves an audit trail. A requester states a need once; the system then routes the request through configured approvals, budget clearance, sourcing, tendering, evaluation, award, contract, PO, delivery and closeout.

The routing is **configuration-driven, not hard-coded**: a workflow definition decides the stages; an approval matrix decides who approves at each approval stage by value band, department and context; Delegation of Authority (DoA) is resolved at approval time; Segregation of Duties (SoD) rules block dangerous combinations; stage owners receive tasks with SLAs; and documents, comments, notifications and an append-only audit trail hang off the same record.

The chain of documents matters: the **PR** captures the need; a **sourcing case** decides the route (framework call-off, direct, RFQ, RFP or tender); a **tender** collects sealed bids; an **evaluation** scores them; an **award** records the winner; a **contract** — when policy requires one — is signed before the **PO** is issued; **receipts** evidence delivery; a **closeout** ends the file. Requests carry a business context — corporate (Business Unit (BU)) or event (a festival such as SoundStorm) — and the context changes which controls apply.

The canonical corporate lifecycle is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

(There is no separate DoA stage: `doa_approval` survives only as an approval band code — DoA authority resolves at approval time. **[Current]**) Routes can skip stages, and `returned` / `rejected` / `cancelled` loops exist. Event PRs may run a different configured workflow. **[Configuration-dependent]**

For you specifically: the `contracted` stage is **protected** — Fast Track can never skip it — and it is owned by your role. BEAST-originated purchases are contracted **at award level** through the contract index, not per-PO: the platform's hard rule is *contract signed before PO confirm*, and the system re-checks your gate at the moment of PO confirmation, not just once. Acting in-system — recording the assessment, the review work items and the signature evidence on the contract index — is what makes that gate real rather than a checklist on paper.

## C. Role definition

- **Mission:** decide whether each engagement requires a formal contract, drive required contracts to signature with all mandated reviews complete, and keep the contract register (coverage, renewals, amendments, terminations) truthful — because the PO gate reads it.
- **Authority / decision rights:**
  - Create and progress **contract index** records (`beast.contract.index`) through their lifecycle, and manage **contract work items** (review tasks). Server-side you hold read/write/create on both. **[Current]**
  - Confirm an externally signed contract (**"Confirm External Signature"**) — deliberately restricted to the Legal group by a strict group check, *not* reconfigurable through the authority-parameter layer. **[Current]**
  - **"Terminate"** a contract — Legal-only, guardian-flagged. **[Current]**
- **Required inputs:** the approved award (amount, vendor, duration), policy triggers, review outcomes (legal/insurance/finance/tax/HSE/infosec), the signed document, entity and vendor identity.
- **Outputs / evidence:** the contract index state, review work items, the signed copy, coverage validation, `CTR-*` errors resolved, audit events on every action.
- **Visibility:** menu **Contracts → "Contract Register (ZCTR01)"** (also visible to buyer, category manager, Head of Procurement, guardian, admin); "Subcontracting"; Documents / Scope Packages. The **"Juro Status Map"** menu is administrator-only, but the mapping data itself is readable to staff — you consult it, an administrator edits it. **[Current]**
- **Restricted info:** none special; you do not gain sealed-bid visibility.
- **Never-do actions:** mark a contract signed without the signed copy and completed reviews (the system blocks — CTR-001); confirm an external signature for a different legal entity; use the Juro **simulation** button outside development; bypass the PO gate "just this once".
- **SoD boundaries:** terminate and external-signature confirmation are strict Legal-group checks (admin excepted); the generic requester-SoD applies if you are ever an approver on your own PR. No dedicated Legal SoD seed rule exists. **[Current]**
- **Upstream handoff:** the award approval lands the PR in `contracted` — the stage your role owns; the [Award Approver](16_award_approver_committees.md) hands you an immutable approved award.
- **Downstream handoff:** the [PO Issuer](18_po_issuer.md) — your gate (`check_po_gate`) is one of their readiness rows and is re-checked at PO confirm.
- **Delegation/backup:** no Legal-specific delegation mechanism exists; group membership via role assignments is the backup path (delegated assignments require a reason and end date, audited). **[Current]**

## D. My work and navigation

1. **The Contract Register.** **BEAST PROC → Contracts → "Contract Register (ZCTR01)"** — your working list. Filter by state (`assessment … signed/active/expired/terminated`) or by PR/award reference.
2. **Tasks and notifications.** Stage tasks and review work items surface in **"My Role Workspace"**; notifications under **"My Notifications"**. The daily lifecycle cron expires lapsed contracts and opens **renewal tasks** for your role. PO change control can create a task for you ("Contract consequences of PO cancellation — …", 24-working-hour SLA). **[Current]**
3. **Subcontracting.** **Contracts → "Subcontracting"** — you can see requests; approval belongs to the resolved authority (HoP / committees; see [Award Approver & Procurement Committees](16_award_approver_committees.md)).
4. **From the PR.** Open the PR in `contracted` to see the whole file (award, documents, timeline). The contract index links to its PR.
5. **Documents.** **Documents → "Document Log" / "Scope Packages"** for controlled documents; the signed copy is attached to the contract index.

> **Control note:** menu visibility is presentation only; your authority is the server-side ACL on the contract models plus the strict group checks on signature confirmation and termination. **[Current]**

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `awarded` | Observation — an award heading to approval may carry the 5M/12-month triggers | Optionally pre-assess | Amount, duration, framework/recurring flags | Draft contract index | Award Approver decides | — | — |
| `contracted` (protected; stage owner: Legal) | Approved award needs a contract decision | **"Assess Requirement"**; if required: drive `drafting -> negotiation -> internal_approval -> signature -> signed`; **"Validate Coverage"** | Triggers (SAR 5,000,000 / 12 months / booleans); review work items complete; signed copy; entity match; coverage window & ceiling | Contract index state + audits; PO gate turns green | [PO Issuer](18_po_issuer.md) | Negotiation loops within the index; a failed requirement decision is corrected by re-assessment | Stage has no seeded SLA; renewal tasks via daily cron **[Current]** |
| `po_issued` | PO change control interplay | Handle contract amendments opened by material PO changes; handle cancellation-consequence tasks | Amendment = new index row; obligations | Amendment row; task closure | Buyer / PO Issuer | — | Cancellation task ships a 24h SLA **[Current]** |
| `delivered`/`closed` | Closeout checks contract obligations | Confirm obligations complete | Contract obligation checklist row | Closure unblocked | [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | — | — |

**Not applicable to this role:** `draft` through `evaluation` — intake, budget, sourcing, tendering and evaluation involve no Legal action (framework agreements you sign do, however, feed sourcing later — see F.6).

## F. Step-by-step operating guide

### F.1 Assess whether a formal contract is required

1. **Trigger:** the PR reaches `contracted` (award approved), or you pre-assess during award review.
2. **Where:** open/create the contract index from **"Contract Register (ZCTR01)"** (linked to the PR).
3. **Action:** click **"Assess Requirement"**. The assessment reads the policy triggers: JSON parameter `beast_contract.formal_triggers`, default `{"amount_sar": 5000000, "duration_months": 12}`, plus boolean triggers (multi-event / recurring / framework). **[Current]** The 5M / 12-month values are **frozen policy constants** — changing them is a policy change, not a configuration tweak, even though the parameter is technically editable. **[Configuration-dependent]** (enforcement location)
4. **Result:**
   - **Formal contract required** → the index proceeds through the lifecycle below; the PO gate will demand a signed, mode-appropriate contract with valid coverage.
   - **Not required** → the PO gate **passes** on the strength of the recorded assessment. An engagement with *no index/assessment at all* fails the gate — so record the assessment either way. **[Current]**
5. **Done when** the index shows the assessment outcome and the PR file references it.

### F.2 Drive a required contract to signature

Contract index states and what they mean **[Current]**:

| State | Meaning |
|---|---|
| `assessment` | Requirement decision being made (F.1) |
| `drafting` | Contract text being produced |
| `negotiation` | Terms under negotiation with the counterparty |
| `internal_approval` | Internal sign-offs in progress |
| `signature` | Out for signature — reachable only with all review work items done |
| `signed` | Executed; the PO gate can pass |
| `active` | In force |
| `expired` | Lapsed (moved by the daily lifecycle cron) |
| `terminated` | Ended early by the Legal-only, guardian-flagged **"Terminate"** action |

Operating modes **[Current]** (default mode ships as `juro` via parameter — **[Configuration-dependent]**):

| Mode | Signature evidence the gate accepts |
|---|---|
| `juro` | Juro e-signature status, mapped to index states via the Juro status map |
| `internal` | Internally executed document recorded on the index |
| `external` | **"Confirm External Signature"** — signed copy attached + entity match, Legal-group only |
| `po_only` | The engagement rides on PO terms (used with a "not required" assessment) |

1. **"Start Drafting"** → `drafting`. Choose/confirm the **operating mode**: `juro` (e-signature platform), `internal`, `external`, or `po_only`. The default ships as `juro` via parameter. **[Configuration-dependent]**
2. Create the **review work items** for the mandated review kinds — legal, insurance, finance, tax, HSE, infosec — and route them to the reviewing functions. Track them on the index.
3. **"Start Negotiation"** → `negotiation`; **"Internal Approval"** → `internal_approval` as the deal firms up.
4. **"Send for Signature"** → `signature`. **Control:** marking signature requires all review work items done — otherwise the system blocks with **CTR-001**. **[Current]**
5. Signature capture, by mode:
   - **Juro mode:** the contract's external status syncs through the admin-maintained **Juro status map** (`beast.juro.status.map`) to the index state. **Warning:** the simulation switch `beast_contract.juro_simulation` ships **True** and the form exposes **"Simulate Juro Signature (SIMULATED)"** — simulation must be OFF in production; never treat a simulated signature as evidence. **[Configuration-dependent]**
   - **Non-Juro modes:** click **"Confirm External Signature"** — strict Legal-group action requiring the signed copy attached and the contracting entity to match. **[Current]**
6. **"Validate Coverage"**: coverage checks the vendor name (a fuzzy substring match — a known code-flagged weakness, so verify the vendor yourself), the validity window, and ceiling ≥ award amount. Coverage is a **stored** result, not live-recomputed — re-validate after any change. **[Current]**
7. **System result + audit:** state `signed` (then `active`); the PO gate for this PR now passes.
8. **Next owner:** [PO Issuer](18_po_issuer.md).
9. **Correction/escalation:** negotiation loops freely before signature; after signature, changes are **amendments** (new index rows via **"Create Amendment"**) — never edits to the signed record.
10. **Done when** the index is `signed`/`active` with valid coverage and the PO readiness GATE row passes.

### F.3 The PO gate — what you are guaranteeing

The gate (`check_po_gate`) evaluates, in order: **[Current]**

| Condition | Gate outcome |
|---|---|
| No contract index / no assessment recorded | **FAIL** — "assess first" |
| Assessment says no formal contract required | **PASS** |
| Formal contract required | PASS only if signed (mode-appropriate) **and** coverage valid |

It is checked twice: in the PO readiness checklist (GATE row) and **again at the moment of PO confirmation** (`button_confirm`) — because the contract state may have changed in between. A failed confirm raises **CTR-001** telling the issuer to complete the contract requirements. For framework call-offs, the signed **framework agreement acts as the contract** (coverage anchor). **[Current]**

> **Control note:** never advise the buyer or PO issuer to work around a red GATE row. The correct paths are: complete signature, fix coverage, or re-assess if the requirement decision was wrong (re-assessment is itself audited).

### F.4 Review work items — running the six reviews

1. **Create** a contract work item per mandated review kind — the recognized kinds are **legal, insurance, finance, tax, HSE, infosec**. **[Current]**
2. **Assign and chase:** work items are your tracking instrument; the reviewing function does the substantive review, you record completion on the item. Items appear on the contract index and in the reviewers' worklists.
3. **The teeth:** **"Send for Signature"** is blocked (CTR-001) while any review work item is open — this is the mechanism that makes "all reviews before signature" real rather than aspirational. **[Current]**
4. **Scope discipline:** reviews reflect the actual deal — for example, an approved subcontracting arrangement must be visible to the insurance and HSE reviewers.
5. **Done when** every item is closed with its outcome and the signature mark no longer blocks.

### F.5 PO change control interplay

`beast.po.change` classifies changes; states `draft, assessed, executed, rejected`. **[Current]**

- **Material change executed** → the PR is returned to `business_review` for re-approval **and**, when a formal contract exists, the system automatically opens a **contract amendment** on your index (audit `PO-CHANGE-CTR-AMEND`). You own completing that amendment. **[Current]**
- **Fundamental change** → a new PR is spawned; expect a fresh assessment on the new file. **[Current]**
- **Coordinated cancellation** → if a formal contract exists, a task is created for the Legal role — "Contract consequences of PO cancellation — <contract>", 24-working-hour SLA. You decide termination, amendment or continuation of the contract. **[Current]**
- Amendments beyond the PO amendment tolerance are guardian-flagged but never blocked at the PO layer — the control is the change record plus your amendment. **[Current]**

### F.6 Register upkeep: renewal, expiry, termination, frameworks

1. A daily cron expires lapsed contracts (`active -> expired`) and opens renewal tasks. Run **"Start Renewal"** to open a renewal (a new index row). **[Current]**
2. **"Record Notice"** captures contractual notices on the file.
3. **"Terminate"** (`-> terminated`) — Legal-only, guardian-flagged, reason required. Termination of a framework kills downstream coverage: check open call-offs first.
4. **Framework bridge:** a signed/active framework-type index automatically upserts a **framework coverage** record that sourcing consumes for call-offs (coverage states `draft, active, expired, exhausted`). Keeping ceiling, window and applicability correct on the index is what keeps call-offs legitimate. **[Current]**
5. **Done when** the register shows only truthful states — the PO gate and closeout obligations read it directly.

## G. Decision guide

### G.1 Contract vs direct-to-PO

| Situation | Decision | Why |
|---|---|---|
| Engagement > SAR 5,000,000 | Formal contract before PO | Frozen policy trigger V3 **[Current]** |
| Duration > 12 months | Formal contract before PO | Frozen policy trigger V4 **[Current]** |
| Multi-event / recurring / framework engagement | Formal contract (boolean triggers) | Policy V4 family **[Current]** / **[Configuration-dependent]** |
| Below all triggers | Record "not required" assessment; PO proceeds on PO terms | The recorded assessment is what makes the gate pass — absence of an assessment FAILS |
| Framework call-off under valid coverage | No new contract — the signed framework is the contract | Coverage anchor **[Current]** |

### G.2 Signature path

| Situation | Path |
|---|---|
| Standard e-signature | Juro mode; status flows via the Juro status map |
| Counterparty signs on paper / their own platform | `external` mode → **"Confirm External Signature"** with signed copy + entity match |
| Internally executed document | `internal` mode; same evidence discipline |
| Simulation flag still on | Stop — have the administrator set `beast_contract.juro_simulation` to False before relying on any Juro state **[Configuration-dependent]** |

### G.3 Amendment vs new contract vs termination

| Situation | Decision |
|---|---|
| Scope/price change within the same engagement (e.g. material PO change) | **"Create Amendment"** — new index row; original stays intact |
| Genuinely new requirement (fundamental PO change spawned a new PR) | New assessment on the new PR |
| Vendor default / engagement ends early | **"Terminate"** (guardian-flagged) + coordinate PO cancellation consequences |
| Contract lapsing but work continues | **"Start Renewal"** before expiry; never back-date |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** corporate (BU) purchase of office AV equipment, RFQ route, awarded to "Vendor Alfa" at SAR 380,000, one-off delivery within 3 months. **Starting state:** PR `contracted`, award approved.

**Your actions:**
1. Open the contract index from **"Contract Register (ZCTR01)"** (create if none) and click **"Assess Requirement"**.
2. Triggers: 380,000 < 5,000,000; 3 months < 12; no framework/recurring/multi-event flags → **no formal contract required**. The assessment is recorded on the index.
3. Nothing further — the PO gate passes on the recorded assessment; the [PO Issuer](18_po_issuer.md) proceeds on PO terms.

**BU/event context:** corporate; no event controls. **Route + why:** RFQ per the published value bands. **[Configuration-dependent]**

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Award Approver | Award approved | **Legal** | PR `contracted` |
| **Legal** | Assess Requirement → "not required" recorded | PO Issuer | PO gate PASS |

**Exception loop:** the buyer later reports the vendor wants a 14-month staggered delivery. Duration now exceeds 12 months → re-run **"Assess Requirement"**: formal contract now required; the PO gate flips to FAIL until signature. This is correct behavior — do not "leave the old assessment".

> **Confidentiality & SoD:** none triggered; you touched only the contract file.

**Final result:** a clean gate decision either way. **Common mistake + recovery:** skipping the assessment because "it's obviously small" — an engagement with no assessment FAILS the gate and blocks the PO; record the assessment.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm (event context). MDLBEAST holds a signed 2-year MSA with "CleanCo 966" (framework contract, ceiling SAR 8,000,000). An event PR calls off SAR 600,000 of cleaning services under it.

**Starting state:** the MSA exists as a `signed`/`active` framework-type contract index you executed last year; its **framework coverage** record is `active`.

**Your actions:**
1. Nothing per call-off — the signed framework **is** the contract; coverage acts as the signature for the PO gate. **[Current]**
2. Your real work was upstream and continues around it:
   - At MSA signing: full lifecycle (`assessment -> … -> signed`), all six review kinds done, coverage validated — that created the framework coverage sourcing consumes.
   - Ongoing: watch ceiling headroom and validity window; the coverage record moves to `exhausted`/`expired` when spent or lapsed.
3. When CleanCo's 35% subcontracting request is approved by the Procurement Committee (see [Award Approver & Procurement Committees](16_award_approver_committees.md)), check whether the MSA requires a consent letter — record it via **"Record Notice"**.

**BU/event context:** the event mandates an operational addendum on the PR; that is a tender-side document, not a contract-register item.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| **Legal** (past) | MSA signed + coverage validated | Sourcing | framework coverage `active` |
| Buyer | Call-off confirmed under coverage | PO Issuer | PO control `draft` created |
| PO Issuer | Confirm — gate reads the framework as signed contract | Vendor | PO `issued` |

**Exception loop:** a call-off attempt after the ceiling is nearly consumed fails coverage ("exhausted") — the request routes to the normal competitive path ("MSA coverage exception — Procurement review required"); if the business case justifies it, you negotiate a ceiling amendment (**"Create Amendment"**) rather than anyone forcing the call-off.

> **Confidentiality & SoD:** internal event rate cards are confidential to Finance/estimation — a contract manager does not need and does not get the Event Operational Pricelist.

**Final result:** call-offs flow under a truthful register entry. **Common mistake + recovery:** editing the ceiling on the coverage record directly — coverage derives from the signed contract; amend the contract, let the bridge update coverage.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging structures, corporate, escalated to a formal tender; award approved to "SteelStage Co" at **SAR 6,200,000** over 9 months, with a Procurement-Committee-approved 35% subcontract to "NightWorks Ltd". **Starting state:** PR `contracted`.

**Your actions:**
1. **"Assess Requirement"** → 6,200,000 > 5,000,000 → **formal contract required**. (This mirrors the platform's own tested scenario at SAR 6.2m. **[Current]**)
2. **"Start Drafting"** in `juro` mode; open the six review work items (legal, insurance, finance, tax, HSE, infosec). HSE review must reflect the approved subcontracting condition (NightWorks HSE induction).
3. **"Start Negotiation"** → agree LDs and delivery milestones; **"Internal Approval"** once terms are final.
4. **"Send for Signature"** — blocked (CTR-001) because the insurance review item is still open; chase the reviewer, complete the item, resend. The block is the control working.
5. Juro returns "signed"; the status map moves the index to `signed`. Click **"Validate Coverage"** — window covers the 9 months, ceiling ≥ 6,200,000, vendor name matches (verify manually — the automated name match is fuzzy).
6. The PO readiness GATE row passes; the [PO Issuer](18_po_issuer.md) confirms — the gate is re-checked at that moment and passes again.
7. Months later a **material PO change** (scope addition ~8%) executes: the PR returns to `business_review` and the system opens a **contract amendment** on your index (`PO-CHANGE-CTR-AMEND`). You paper the amendment as a new index row.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Award Approver | Award approved (SAR 6.2m) | **Legal** | PR `contracted` |
| **Legal** | Contract signed + coverage valid | PO Issuer | GATE row PASS; PO `issued` |
| Buyer (change control) | Material change executed | **Legal** + Business Approver | amendment opened; PR back to `business_review` |
| **Legal** | Amendment signed | PO Issuer | file consistent again |

**Exception loop:** the signature-mark block on the open insurance review (step 4) is the built-in correction loop — resolve the work item, never delete it.

> **Confidentiality & SoD:** external-signature confirmation and termination are strictly Legal-group actions; do not lend them to the buyer under time pressure. You never see sealed bid content — you contract the approved outcome.

**Final result:** a 6.2m engagement papered before commitment, amendments tracked, gate honest throughout. **Common mistake + recovery:** using **"Simulate Juro Signature (SIMULATED)"** to unblock a PO in production — that is fabricating signature evidence; if it happened, escalate to the Guardian and Head of Procurement immediately and re-run the real signature.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| PO confirm fails with **CTR-001** | Formal contract required but not signed, or coverage invalid/stale | Complete signature; re-run **"Validate Coverage"** | **Legal** | Never mark signed without the signed copy |
| **"Send for Signature"** blocked (CTR-001) | Open review work items (legal/insurance/finance/tax/HSE/infosec) | Complete or formally close each review item | Legal + reviewing functions | Don't delete review items |
| GATE row fails with "no assessment" | No contract index / assessment recorded for the PR | Run **"Assess Requirement"** — even when the answer is "not required" | Legal | — |
| Juro state never updates | Simulation on, or status-map entry missing | Administrator checks `beast_contract.juro_simulation` and the **Juro Status Map** | [System Administrator](25_system_administrator.md) | Never hand-set the index to `signed` |
| Coverage shows valid but the vendor is wrong | Fuzzy vendor-name substring match (known weakness) | Manually verify counterparty identity; correct the index; re-validate | Legal | Don't rely on the auto-match alone |
| Call-off blocked: coverage `exhausted`/`expired` | Ceiling consumed or window lapsed | Amend/renew the framework contract, or let the need go competitive | Legal + Buyer | Never inflate coverage directly |
| Contract lapsed mid-delivery | Renewal task missed | **"Start Renewal"** immediately; assess exposure; inform buyer/HoP | Legal | No back-dating |
| PO cancelled on a contracted engagement | Coordinated cancellation | Work the "Contract consequences…" task (24h SLA): amend, terminate or hold | Legal | — |
| Contract terms must change after signature | — | **"Create Amendment"** (new row); material PO changes open one automatically | Legal | Never edit a signed record |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Open the PR and the approved award — amount, duration, vendor, subcontracting conditions.
- [ ] Check for an existing contract index (avoid duplicates; amendments/renewals are new rows on purpose).
- [ ] Confirm the operating mode (Juro / internal / external / po_only) fits the counterparty.

### Before-signature checklist
- [ ] All six review kinds complete (system enforces — CTR-001).
- [ ] Contracting entity matches; vendor identity manually verified.
- [ ] Signed copy attached (non-Juro) / real Juro status (simulation OFF).
- [ ] Coverage validated: window, ceiling ≥ award.
- [ ] Subcontracting approvals/conditions reflected in the terms.

### Handoff checklist
- [ ] Index `signed`/`active`; PO readiness GATE row green.
- [ ] PO Issuer informed; framework coverage created for framework-type contracts.
- [ ] Renewal date understood; obligations listed for closeout.

### Confidentiality / SoD checklist
- [ ] External-signature confirm and Terminate performed only by Legal group members, in-system.
- [ ] No simulated signatures outside development.
- [ ] I did not approve any request I raised.

### Status glossary (role-relevant subset)
| Object | States |
|---|---|
| Contract index | `assessment, drafting, negotiation, internal_approval, signature, signed, active, expired, terminated` |
| Framework coverage | `draft, active, expired, exhausted` |
| PO change | `draft, assessed, executed, rejected` |
| PR (relevant span) | `awarded -> contracted -> po_issued` |
| Subcontracting request | `draft, pending_approval, approved, rejected` |

### Escalation contacts (by role)
- Gate disputes / commercial pressure to skip the contract → [Head of Procurement](06_head_of_procurement.md)
- Simulation flag, Juro map, parameters → [System Administrator](25_system_administrator.md)
- Suspected fabricated signature evidence → [Guardian](23_guardian_compliance.md)
- Subcontracting authority questions → [Award Approver & Procurement Committees](16_award_approver_committees.md)
- PO readiness and confirmation mechanics → [PO Issuer](18_po_issuer.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
