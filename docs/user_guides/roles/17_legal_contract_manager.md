# BEAST PROC Role Guide — Legal / Contract Manager

## A. Guide identity

- **Role name:** Legal / Contract Manager.
- **System group mapping:** your access role in the system is called **Legal / Contract Manager**. An administrator assigns it. It includes the baseline access every internal BEAST user has.
- **Audience:** legal counsel and contract managers who decide whether an engagement needs a formal contract, run drafting, negotiation and signature, and hold the gate that no purchase order (PO) is confirmed before the required contract is signed.
- **Purpose:** explain the contract register, the contract lifecycle, the policy triggers (SAR 5,000,000 / 12 months), the review work items, the Juro and non-Juro signature paths, the PO gate, and how contract work interacts with PO change control.
- **Current-state as of 2026-08-02.** Some behavior depends on your site's settings, which an administrator can change. This guide says so wherever that matters.
- **Related roles/aliases:** "Legal", "Contract Manager". Neighbouring guides: [Award Approver & Procurement Committees](16_award_approver_committees.md) (upstream), [PO Issuer](18_po_issuer.md) (downstream), [Procurement Buyer](04_procurement_buyer.md), [Head of Procurement](06_head_of_procurement.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from first need to final closure as **one controlled record** — a Purchase Request (PR). Nothing is approved by email. Nothing is bought outside the system. Every decision leaves an audit trail. A requester states a need once. The system then routes the request through approvals, budget clearance, sourcing, tendering, evaluation, award, contract, PO, delivery and closeout.

The routing comes from configuration, not fixed code. A workflow decides the stages. An approval matrix decides who approves at each approval step, by value band, department and context. Approval authority — who is allowed to approve at this value — is worked out at the moment of each approval. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block dangerous combinations. Stage owners receive tasks with deadlines. Documents, comments, notifications and a tamper-proof audit trail hang off the same record.

The chain of documents matters. The **PR** captures the need. A **sourcing case** decides the route: framework call-off, direct, RFQ (request for quotation), RFP (request for proposal) or tender. A **tender** collects sealed bids. An **evaluation** scores them. An **award** records the winner. A **contract** — when policy requires one — is signed before the **PO** goes out. **Receipts** prove delivery, and a **closeout** ends the file. Requests carry a business context — corporate (a Business Unit) or event (a festival such as SoundStorm) — and the context changes which controls apply.

The full corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Legal / Contract Manager acts across the BEAST PROC journey](published/assets/figures/lifecycle_17.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

There is no separate approval-authority stage — the system works out who holds authority at the moment each approval is decided. Routes can skip stages, and requests can loop back through Returned, Rejected or Cancelled. Event requests may follow a different configured journey.

For you specifically: the Contract stage is **protected** — even fast-track routes can never skip it — and your role owns it. BEAST purchases are contracted **at award level** through the contract register, not per PO. The platform's hard rule is *contract signed before PO confirmation*, and the system re-checks your gate at the moment the PO is confirmed, not just once. Recording the assessment, the reviews and the signature evidence in-system is what makes that gate real, rather than a checklist on paper.

## C. Role definition

- **Mission:** decide whether each engagement needs a formal contract, drive required contracts to signature with all mandated reviews complete, and keep the contract register truthful — coverage, renewals, amendments, terminations — because the PO gate reads it.
- **Authority / decision rights:**
  - Create and progress **contract register entries** through their lifecycle, and manage **review work items** (the tracked review tasks). You can read, edit and create both.
  - Confirm an externally signed contract (**"Confirm External Signature"**). This is deliberately restricted to the Legal role by a strict check that site settings cannot redirect.
  - **"Terminate"** a contract — Legal-only, and the Guardian is alerted.
- **Required inputs:** the approved award (amount, vendor, duration), the policy triggers, review outcomes (legal, insurance, finance, tax, HSE, information security), the signed document, and the entity and vendor identity.
- **Outputs / evidence:** the register entry's state, review work items, the signed copy, coverage validation, contract-gate messages resolved, and an audit entry for every action.
- **Visibility:** menu **Contracts → "Contract Register (ZCTR01)"** (also visible to the buyer, category manager, Head of Procurement, Guardian and administrators); "Subcontracting"; Documents / Scope Packages. The **"Juro Status Map"** menu is administrator-only, but you can read the mapping data — you consult it, an administrator edits it.
- **Restricted info:** none special; you do not gain sealed-bid visibility.
- **Never-do actions:** mark a contract signed without the signed copy and completed reviews — the system blocks this with a message (it mentions CTR-001); confirm an external signature for the wrong legal entity; use the Juro **simulation** button outside development; bypass the PO gate "just this once".
- **No-conflict boundaries:** terminating a contract and confirming an external signature are strictly Legal-only actions (administrators excepted). The general rule that a requester cannot approve applies if you are ever an approver on your own request. No Legal-specific no-conflict rule exists beyond that.
- **Upstream handoff:** the award approval lands the request in Contract — the stage your role owns. The [Award Approver](16_award_approver_committees.md) hands you an approved, unchangeable award.
- **Downstream handoff:** the [PO Issuer](18_po_issuer.md) — your contract gate is one of their readiness checks and is re-checked when they confirm the PO.
- **Delegation/backup:** no Legal-specific delegation tool exists. Backup runs through role assignments: a delegated assignment needs a reason and an end date, and is audited.

## D. My work and navigation

1. **The Contract Register.** **BEAST PROC → Contracts → "Contract Register (ZCTR01)"** — your working list. Filter by state (Assessment through Signed / Active / Expired / Terminated) or by request or award reference.
2. **Tasks and notifications.** Stage tasks and review work items appear in **"My Role Workspace"**; notifications under **"My Notifications"**. Every day the system automatically expires lapsed contracts and opens **renewal tasks** for your role. PO change control can also open a task for you ("Contract consequences of PO cancellation — …", with a 24-working-hour deadline).
3. **Subcontracting.** **Contracts → "Subcontracting"** — you can see requests; approving them belongs to the resolved authority (Head of Procurement or the committees; see [Award Approver & Procurement Committees](16_award_approver_committees.md)).
4. **From the request.** Open the request in the Contract stage to see the whole file — award, documents, timeline. The register entry links to its request.
5. **Documents.** **Documents → "Document Log" / "Scope Packages"** for controlled documents. The signed copy is attached to the register entry.

> **Control note:** menus only control what you see. The system enforces your real authority itself, including the strict Legal-only checks on signature confirmation and termination.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Award | Watching — an award heading to approval may hit the 5M / 12-month triggers | Optionally pre-assess | Amount, duration, framework/recurring flags | Draft register entry | Award Approver decides | — | — |
| Contract (protected; stage owner: Legal) | An approved award needs a contract decision | **"Assess Requirement"**; if required: drive Drafting → Negotiation → Internal Approval → Signature → Signed; **"Validate Coverage"** | Triggers (SAR 5,000,000 / 12 months / flags); all review work items done; signed copy; entity match; coverage window and ceiling | Register entry state + audit; PO gate turns green | [PO Issuer](18_po_issuer.md) | Negotiation loops within the entry; a wrong requirement decision is corrected by re-assessing | No deadline set on the stage by default; renewal tasks open automatically every day |
| Purchase Order | PO change control interplay | Handle contract amendments opened by material PO changes; handle cancellation-consequence tasks | Amendment = a new register entry; obligations | Amendment entry; task closed | Buyer / PO Issuer | — | The cancellation task carries a 24-working-hour deadline |
| Delivery / Closed | Closeout checks contract obligations | Confirm obligations complete | Contract obligation checklist row | Closure unblocked | [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | — | — |

**Not applicable to this role:** Draft through Evaluation — intake, budget, sourcing, tendering and evaluation involve no Legal action. (Framework agreements you sign do, however, feed sourcing later — see F.6.)

## F. Step-by-step operating guide

### F.1 Assess whether a formal contract is required

1. **Trigger:** the request reaches the Contract stage (award approved), or you pre-assess during award review.
2. **Where:** open or create the register entry from **"Contract Register (ZCTR01)"** (it links to the request).
3. **Action:** click **"Assess Requirement"**. The assessment reads the policy triggers: over SAR 5,000,000, longer than 12 months, or flagged as multi-event, recurring or framework. The 5M and 12-month values are **frozen policy constants** — the setting is technically editable, but changing it is a policy change, not a configuration tweak.
4. **Result:**
   - **Formal contract required** → the entry proceeds through the lifecycle below. The PO gate will demand a signed contract, evidenced the right way for its mode, with valid coverage.
   - **Not required** → the PO gate **passes** on the strength of the recorded assessment. An engagement with *no register entry or assessment at all* fails the gate — so record the assessment either way.
5. **Done when** the entry shows the assessment outcome and the request file references it.

### F.2 Drive a required contract to signature

Contract register states and what they mean:

| State | Meaning |
|---|---|
| Assessment | Requirement decision being made (F.1) |
| Drafting | Contract text being produced |
| Negotiation | Terms under negotiation with the counterparty |
| Internal Approval | Internal sign-offs in progress |
| Signature | Out for signature — reachable only with all review work items done |
| Signed | Executed; the PO gate can pass |
| Active | In force |
| Expired | Lapsed — the system moves it automatically each day |
| Terminated | Ended early by the Legal-only **"Terminate"** action (Guardian alerted) |

Operating modes (the default ships as Juro; your site's settings decide):

| Mode | Signature evidence the gate accepts |
|---|---|
| Juro | Juro e-signature status, translated to register states via the Juro status map |
| Internal | An internally executed document recorded on the entry |
| External | **"Confirm External Signature"** — signed copy attached + entity match, Legal-only |
| PO-only | The engagement rides on PO terms (used with a "not required" assessment) |

1. **"Start Drafting"** → Drafting. Choose or confirm the **operating mode**: Juro (e-signature platform), Internal, External, or PO-only.
2. Create the **review work items** for the mandated review kinds — legal, insurance, finance, tax, HSE, information security — and route them to the reviewing functions. Track them on the entry.
3. **"Start Negotiation"** → Negotiation; **"Internal Approval"** → Internal Approval, as the deal firms up.
4. **"Send for Signature"** → Signature. **Control:** the system refuses to mark signature while any review work item is open, with a message (it mentions CTR-001).
5. Signature capture, by mode:
   - **Juro mode:** the contract's external status flows through the administrator-maintained **Juro status map** into the register state. **Warning:** the system ships with a Juro **simulation** setting turned ON, and the form shows a button **"Simulate Juro Signature (SIMULATED)"**. Simulation must be OFF in production. Never treat a simulated signature as evidence.
   - **Non-Juro modes:** click **"Confirm External Signature"** — a strict Legal-only action that requires the signed copy attached and the contracting entity to match.
6. **"Validate Coverage"**: coverage checks the vendor name, the validity window, and that the ceiling is at least the award amount. The name check is only an approximate match — a known weakness — so verify the vendor yourself. Coverage is a **stored** result, not recalculated live: re-validate after any change.
7. **System result + audit:** the entry moves to Signed (then Active). The PO gate for this request now passes.
8. **Next owner:** [PO Issuer](18_po_issuer.md).
9. **Correction/escalation:** negotiation loops freely before signature. After signature, changes are **amendments** — new register entries via **"Create Amendment"** — never edits to the signed record.
10. **Done when** the entry is Signed or Active with valid coverage, and the PO readiness gate row passes.

### F.3 The PO gate — what you are guaranteeing

The gate checks, in order:

| Condition | Gate outcome |
|---|---|
| No register entry / no assessment recorded | **FAIL** — "assess first" |
| Assessment says no formal contract required | **PASS** |
| Formal contract required | PASS only if signed (evidenced the right way for its mode) **and** coverage valid |

It is checked twice: in the PO readiness checklist, and **again at the moment the PO is confirmed** — because the contract may have changed in between. A failed confirmation shows the issuer a message (it mentions CTR-001) telling them to complete the contract requirements. For framework call-offs, the signed **framework agreement acts as the contract** (it anchors the coverage).

> **Control note:** never advise the buyer or PO issuer to work around a red gate row. The correct paths are: complete signature, fix coverage, or re-assess if the requirement decision was wrong. Re-assessment is itself audited.

### F.4 Review work items — running the six reviews

1. **Create** a review work item per mandated review kind — the recognized kinds are **legal, insurance, finance, tax, HSE and information security**.
2. **Assign and chase:** work items are your tracking instrument. The reviewing function does the substantive review; you record completion on the item. Items appear on the register entry and in the reviewers' worklists.
3. **The teeth:** **"Send for Signature"** stays blocked (the CTR-001 message) while any review item is open. This is what makes "all reviews before signature" real rather than aspirational.
4. **Scope discipline:** reviews must reflect the actual deal — for example, an approved subcontracting arrangement must be visible to the insurance and HSE reviewers.
5. **Done when** every item is closed with its outcome and the signature step no longer blocks.

### F.5 PO change control interplay

PO changes are classified and tracked as change records with states Draft, Assessed, Executed, Rejected.

- **Material change executed** → the request returns to Business Review for re-approval **and**, when a formal contract exists, the system automatically opens a **contract amendment** on your register (recorded in the audit trail). You own completing that amendment.
- **Fundamental change** → a new request is created; expect a fresh assessment on the new file.
- **Coordinated cancellation** → if a formal contract exists, the system opens a task for the Legal role — "Contract consequences of PO cancellation — <contract>", with a 24-working-hour deadline. You decide: terminate, amend, or let the contract continue.
- Amendments beyond the PO amendment tolerance alert the Guardian but are never blocked at the PO layer — the control is the change record plus your amendment.

### F.6 Register upkeep: renewal, expiry, termination, frameworks

1. Every day the system automatically expires lapsed contracts (Active → Expired) and opens renewal tasks. Run **"Start Renewal"** to open a renewal — a new register entry.
2. **"Record Notice"** captures contractual notices on the file.
3. **"Terminate"** (→ Terminated) — Legal-only, Guardian alerted, reason required. Terminating a framework kills downstream coverage: check open call-offs first.
4. **Framework bridge:** a signed or active framework-type entry automatically creates and updates a **framework coverage** record, which sourcing uses for call-offs (coverage states: Draft, Active, Expired, Exhausted). Keeping the ceiling, window and applicability correct on the entry is what keeps call-offs legitimate.
5. **Done when** the register shows only truthful states — the PO gate and closeout obligations read it directly.

## G. Decision guide

### G.1 Contract vs direct-to-PO

| Situation | Decision | Why |
|---|---|---|
| Engagement over SAR 5,000,000 | Formal contract before PO | Frozen policy trigger |
| Duration over 12 months | Formal contract before PO | Frozen policy trigger |
| Multi-event / recurring / framework engagement | Formal contract (flag triggers) | Policy; your site's settings carry the flags |
| Below all triggers | Record a "not required" assessment; the PO proceeds on PO terms | The recorded assessment is what makes the gate pass — a missing assessment FAILS |
| Framework call-off under valid coverage | No new contract — the signed framework is the contract | Coverage anchors the gate |

### G.2 Signature path

| Situation | Path |
|---|---|
| Standard e-signature | Juro mode; status flows via the Juro status map |
| Counterparty signs on paper / their own platform | External mode → **"Confirm External Signature"** with signed copy + entity match |
| Internally executed document | Internal mode; same evidence discipline |
| Simulation setting still on | Stop — have the administrator switch Juro simulation off before relying on any Juro state |

### G.3 Amendment vs new contract vs termination

| Situation | Decision |
|---|---|
| Scope or price change within the same engagement (e.g. a material PO change) | **"Create Amendment"** — a new register entry; the original stays intact |
| Genuinely new requirement (a fundamental PO change created a new request) | New assessment on the new request |
| Vendor default / engagement ends early | **"Terminate"** (Guardian alerted) + coordinate the PO cancellation consequences |
| Contract lapsing but work continues | **"Start Renewal"** before expiry; never back-date |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a corporate (Business Unit) purchase of office AV equipment, RFQ route, awarded to "Vendor Alfa" at SAR 380,000, one-off delivery within 3 months. **Starting state:** request in Contract, award approved.

**Your actions:**
1. Open the register entry from **"Contract Register (ZCTR01)"** (create it if none exists) and click **"Assess Requirement"**.
2. Triggers: 380,000 is under 5,000,000; 3 months is under 12; no framework, recurring or multi-event flags → **no formal contract required**. The assessment is recorded on the entry.
3. Nothing further — the PO gate passes on the recorded assessment. The [PO Issuer](18_po_issuer.md) proceeds on PO terms.

**BU/event context:** corporate; no event controls. **Route + why:** RFQ per your site's published value bands.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Award Approver | Award approved | **Legal** | request in Contract |
| **Legal** | Assess Requirement → "not required" recorded | PO Issuer | PO gate PASS |

**Exception loop:** the buyer later reports the vendor wants a 14-month staggered delivery. The duration now exceeds 12 months, so re-run **"Assess Requirement"**: a formal contract is now required, and the PO gate flips to FAIL until signature. This is correct behavior — do not "leave the old assessment".

> **Confidentiality & no-conflict:** nothing triggered; you touched only the contract file.

**Final result:** a clean gate decision either way. **Common mistake + recovery:** skipping the assessment because "it's obviously small" — an engagement with no assessment FAILS the gate and blocks the PO. Record the assessment.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm (event context). MDLBEAST holds a signed 2-year MSA (master services agreement) with "CleanCo 966" — a framework contract with a ceiling of SAR 8,000,000. An event request calls off SAR 600,000 of cleaning services under it.

**Starting state:** the MSA exists as a Signed/Active framework-type register entry you executed last year; its **framework coverage** record is Active.

**Your actions:**
1. Nothing per call-off — the signed framework **is** the contract; its coverage acts as the signature for the PO gate.
2. Your real work was upstream and continues around it:
   - At MSA signing: the full lifecycle (Assessment through Signed), all six review kinds done, coverage validated — that created the framework coverage that sourcing uses.
   - Ongoing: watch the ceiling headroom and validity window; the coverage record moves to Exhausted or Expired when spent or lapsed.
3. When CleanCo's 35% subcontracting request is approved by the Procurement Committee (see [Award Approver & Procurement Committees](16_award_approver_committees.md)), check whether the MSA requires a consent letter — record it via **"Record Notice"**.

**BU/event context:** the event mandates an operational addendum on the request; that is a tender-side document, not a contract-register item.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| **Legal** (past) | MSA signed + coverage validated | Sourcing | framework coverage Active |
| Buyer | Call-off confirmed under coverage | PO Issuer | draft PO control created |
| PO Issuer | Confirm — the gate reads the framework as the signed contract | Vendor | PO Issued |

**Exception loop:** a call-off attempted when the ceiling is nearly spent fails coverage ("exhausted") — the need routes to the normal competitive path ("MSA coverage exception — Procurement review required"). If the business case justifies it, you negotiate a ceiling amendment (**"Create Amendment"**) rather than anyone forcing the call-off.

> **Confidentiality & no-conflict:** internal event rate cards are confidential to Finance and estimation — a contract manager does not need, and does not get, the Event Operational Pricelist.

**Final result:** call-offs flow under a truthful register entry. **Common mistake + recovery:** editing the ceiling on the coverage record directly — coverage derives from the signed contract. Amend the contract and let the system update the coverage.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging structures, corporate, escalated to a formal tender; award approved to "SteelStage Co" at **SAR 6,200,000** over 9 months, with a Procurement-Committee-approved 35% subcontract to "NightWorks Ltd". **Starting state:** request in Contract.

**Your actions:**
1. **"Assess Requirement"** → 6,200,000 is over 5,000,000 → **formal contract required**.
2. **"Start Drafting"** in Juro mode; open the six review work items (legal, insurance, finance, tax, HSE, information security). The HSE review must reflect the approved subcontracting condition (NightWorks HSE induction).
3. **"Start Negotiation"** → agree damages and delivery milestones; **"Internal Approval"** once terms are final.
4. **"Send for Signature"** — blocked (the CTR-001 message) because the insurance review item is still open. Chase the reviewer, complete the item, resend. The block is the control working.
5. Juro returns "signed"; the status map moves the entry to Signed. Click **"Validate Coverage"** — the window covers the 9 months, the ceiling is at least 6,200,000, and the vendor name matches (verify it yourself — the automated name match is approximate).
6. The PO readiness gate row passes. The [PO Issuer](18_po_issuer.md) confirms — the gate is re-checked at that moment and passes again.
7. Months later a **material PO change** (about 8% added scope) is executed: the request returns to Business Review and the system opens a **contract amendment** on your register. You paper the amendment as a new register entry.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Award Approver | Award approved (SAR 6.2m) | **Legal** | request in Contract |
| **Legal** | Contract signed + coverage valid | PO Issuer | gate row PASS; PO Issued |
| Buyer (change control) | Material change executed | **Legal** + Business Approver | amendment opened; request back to Business Review |
| **Legal** | Amendment signed | PO Issuer | file consistent again |

**Exception loop:** the signature block on the open insurance review (step 4) is the built-in correction loop — resolve the work item, never delete it.

> **Confidentiality & no-conflict:** external-signature confirmation and termination are strictly Legal actions — do not lend them to the buyer under time pressure. You never see sealed bid content; you contract the approved outcome.

**Final result:** a 6.2m engagement papered before commitment, amendments tracked, gate honest throughout. **Common mistake + recovery:** using **"Simulate Juro Signature (SIMULATED)"** to unblock a PO in production — that is fabricating signature evidence. If it happened, escalate to the Guardian and Head of Procurement immediately and re-run the real signature.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| PO confirmation fails with the CTR-001 message | A formal contract is required but not signed, or coverage is invalid or stale | Complete signature; re-run **"Validate Coverage"** | **Legal** | Never mark signed without the signed copy |
| **"Send for Signature"** blocked (the CTR-001 message) | Open review work items (legal / insurance / finance / tax / HSE / information security) | Complete or formally close each review item | Legal + reviewing functions | Don't delete review items |
| Gate row fails with "no assessment" | No register entry or assessment recorded for the request | Run **"Assess Requirement"** — even when the answer is "not required" | Legal | — |
| Juro state never updates | Simulation on, or a status-map entry missing | The administrator checks the simulation setting and the **Juro Status Map** | [System Administrator](25_system_administrator.md) | Never hand-set the entry to Signed |
| Coverage shows valid but the vendor is wrong | The approximate vendor-name match (a known weakness) | Verify the counterparty identity yourself; correct the entry; re-validate | Legal | Don't rely on the auto-match alone |
| Call-off blocked: coverage Exhausted or Expired | Ceiling spent or window lapsed | Amend or renew the framework contract, or let the need go competitive | Legal + Buyer | Never inflate coverage directly |
| Contract lapsed mid-delivery | A renewal task was missed | **"Start Renewal"** immediately; assess exposure; inform the buyer and Head of Procurement | Legal | No back-dating |
| PO cancelled on a contracted engagement | Coordinated cancellation | Work the "Contract consequences…" task (24-working-hour deadline): amend, terminate or hold | Legal | — |
| Contract terms must change after signature | — | **"Create Amendment"** (a new entry); material PO changes open one automatically | Legal | Never edit a signed record |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Open the request and the approved award — amount, duration, vendor, subcontracting conditions.
- [ ] Check for an existing register entry (avoid duplicates; amendments and renewals are new entries on purpose).
- [ ] Confirm the operating mode (Juro / internal / external / PO-only) fits the counterparty.

### Before-signature checklist
- [ ] All six review kinds complete (the system enforces this — the CTR-001 message).
- [ ] Contracting entity matches; vendor identity verified by a person.
- [ ] Signed copy attached (non-Juro) / a real Juro status (simulation OFF).
- [ ] Coverage validated: window, and ceiling at least the award amount.
- [ ] Subcontracting approvals and conditions reflected in the terms.

### Handoff checklist
- [ ] Entry Signed or Active; the PO readiness gate row green.
- [ ] PO Issuer informed; framework coverage created for framework-type contracts.
- [ ] Renewal date understood; obligations listed for closeout.

### Confidentiality / no-conflict checklist
- [ ] External-signature confirmation and Terminate performed only by Legal role holders, in-system.
- [ ] No simulated signatures outside development.
- [ ] I did not approve any request I raised.

### Status glossary (role-relevant subset)
| Object | States |
|---|---|
| Contract register entry | Assessment, Drafting, Negotiation, Internal Approval, Signature, Signed, Active, Expired, Terminated |
| Framework coverage | Draft, Active, Expired, Exhausted |
| PO change | Draft, Assessed, Executed, Rejected |
| Request (relevant span) | Award → Contract → Purchase Order |
| Subcontracting request | Draft, Pending Approval, Approved, Rejected |

### Escalation contacts (by role)
- Gate disputes / commercial pressure to skip the contract → [Head of Procurement](06_head_of_procurement.md)
- Simulation setting, Juro map, site settings → [System Administrator](25_system_administrator.md)
- Suspected fabricated signature evidence → [Guardian](23_guardian_compliance.md)
- Subcontracting authority questions → [Award Approver & Procurement Committees](16_award_approver_committees.md)
- PO readiness and confirmation mechanics → [PO Issuer](18_po_issuer.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
