# BEAST PROC Role Guide — Tender Administrator

## A. Guide identity

- **Role:** Tender Administrator — the author and custodian of the formal sourcing exercise (RFQ / RFP / Tender).
- **System group:** `beast_proc_core.group_role_tender_admin` (implies `beast_proc_core.group_beast_user`). **[Current]**
- **Audience:** procurement staff who prepare, release and administer tenders; their backups; and anyone auditing a tender file.
- **Purpose:** everything a Tender Administrator does from "a competitive package arrived from Sourcing" to "the tender is closed and handed to the Bid Opener", including the controls that bind the role.
- **Current-state as of 2026-08-02.** Behavior described reflects the `additional-changes` branch of the BEAST PROC system.
- **Related roles:** [Procurement Buyer](04_procurement_buyer.md) (runs the sourcing case that spawns the tender), [Bid Opener](08_bid_opener.md) (opens sealed bids — deliberately not you), [Head of Procurement](06_head_of_procurement.md) (cancels/retenders), [Committee Chair](13_committee_chair.md) and evaluators (score after hand-off), [Vendor / Supplier Portal User](21_vendor_portal_user.md) (bids). Alias sometimes seen in documents: "tender admin", "tender preparer".

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's end-to-end procurement platform. It carries one controlled record — the Purchase Request (PR) — from the moment somebody needs something to the moment the file is closed, and it refuses to let any step happen outside the record. Routing, approvals and stage ownership are configuration (workflow definitions, the Approval Matrix, Delegation of Authority rules), not hard-coded behavior, so what you see on a given site reflects what its administrators have configured. **[Configuration-dependent]**

The journey is a single spine. A Requester raises a PR with one shared business justification and one or more requirement lines. Business and budget approvals run as configured approval stages; DoA (Delegation of Authority) is resolved at approval time by the matrix — it is not a separate stage. **[Current]** Once approved, the Buyer's sourcing case decides the route for each execution package: Framework Call-off, Direct Low-Value, Direct Urgent, RFQ, RFP or Tender. Only the competitive routes (RFQ / RFP / Tender) create a tender record — and that is where you come in. The tender collects sealed vendor bids in separate envelopes, an evaluation scores them under committee governance, an award is recommended and approved, a contract is gated where policy requires one, a purchase order is issued by the PO Issuer, goods or services are received and certified, and the file is closed.

The canonical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as the loop/exit states. **[Current]** DoA approval opens inside `budget_check` as a follow-on approval band rather than a `doa_approval` stage. **[Current]** Which stages a specific PR actually visits depends on route (direct and call-off packages pass through tendering/bidding/evaluation ungated) and on the workflow configured for its context — event-context PRs can run a different workflow with fewer stages. **[Configuration-dependent]**

Two contexts matter everywhere: **corporate / Business Unit (BU)** procurement and **event** procurement (a PR tied to a `beast.event` such as a festival). Event PRs carry event financial dimensions and always require an Operational Addendum — the typed vendor form describing operational facts — whose content is shaped by the Event Profile × Spend Pool matrix. **[Current]**

For a Tender Administrator specifically, BEAST PROC is the guarantee that a tender is a sealed, hash-frozen, equally-communicated exercise: content freezes at release, every change is a formal addendum notified to all bidders, questions are answered publicly with the asker anonymous, and the person who released the tender can never open its sealed bids (SoD rule SOD-02). Acting in-system is not optional: the audit trail, the seals and the release hash are what make an award defensible.

## C. Role definition

- **Mission:** turn a completed competitive sourcing package into a released, controlled tender; administer the bid window; and deliver a clean, closed set of sealed submissions to the evaluation.
- **Authority / decision rights (server-side, not just menus):**
  - Create and edit tender content: `beast.tender.event`, criteria, vendor invitations, response templates and their fields, formal addenda, RFP parent lines, vendor recommendations. **[Current]**
  - Move the tender: **Approve Release**, **Release**, **Open Clarification Window** / **Resume Bidding**, **Close Submissions** (early close). **[Current]**
  - Publish clarification answers; issue formal addenda (the only path that can move the submission deadline — and only to a later date). **[Current]**
  - Evaluation-side supporting acts: **Confirm Template** (with the Buyer), **Confirm Qualified** (recording the qualified set after technical lock), **Lock Technical** (with the Chair), **Constitute** the committee (with the Chair). **[Current]**
  - Write (never create) bid submissions — bids are created by vendors only. **[Current]**
- **Required inputs:** completed sourcing case on a competitive route; playbook/category document requirements; evaluation template; qualified vendor pool; for event tenders, a published Operational Addendum definition.
- **Outputs / evidence:** released tender with SHA-256 content hash and frozen goalposts (minimum invitations, technical pass threshold, combined weights); invitation log; published clarifications; issued addenda with acknowledgements; sealed submissions; `TND-RELEASE` and related audit events.
- **Visibility:** full-envelope visibility on bid submissions (technical, commercial and administrative) — the record rule that hides commercial rows applies to technical evaluators, not to you. **[Current]**
- **Restricted info you must protect:** bidder identities vs. each other where relevant, question askers' identities (never exposed), commercial content vs. technical evaluators, internal Event Operational Pricelist rates (never shared with vendors).
- **Never do:**
  - Never open, or attempt to view as "opened", a sealed bid of a tender you released — SOD-02 blocks the `TND-RELEASE` author from `OPEN-BID`, and envelope-access attempts are guardian-audited (`SEC-ENVELOPE-ATTEMPT`). **[Current]**
  - Never change released content outside a formal addendum; the deadline fields are frozen and only an addendum can extend the deadline. **[Current]**
  - Never invite an unqualified vendor "to be fixed later" — the QUO-001 qualification gate is server-side. **[Current]**
  - Never accept a bid by e-mail or upload one on a vendor's behalf.
- **SoD boundaries:** SOD-02 (preparer cannot open bids) is a blocking seed rule; the opening ceremony additionally requires two different Bid Openers (see [Bid Opener](08_bid_opener.md)). Cancellation and retender belong to the [Head of Procurement](06_head_of_procurement.md), not to you. **[Current]**
- **Handoffs:** upstream from the Buyer (sourcing strategy completion auto-creates a draft tender and a Tender Administrator task **[Current]**); downstream to the **Bid Opener**, who presses **Start Evaluation** on the closed tender — that hand-off button is theirs, not yours. **[Current]**
- **Delegation/backup:** role membership is managed through effective-dated `beast.role.assignment` records (delegated assignments require a reason); there is no tender-specific delegation wizard. **[Current]**

## D. My work and navigation

How work reaches you:

1. **Task:** when a Buyer completes a competitive sourcing strategy, the system creates the draft tender and a task for the Tender Administrator group. Tasks appear in **My Role Workspace** (with **Claim** / **Complete** buttons) and as notifications under **My Notifications**. **[Current]**
2. **Menus** (labels exactly as shown; effective visibility is set by navigation gating — menu visibility is presentation only, authorization is server-side):
   - **Tendering** ▸ **Tender Monitor**, **Bid Management**, **Addendum Applicability**, **Event Profiles**. (**Template Builder** and **Field & Template Simulator** are frozen legacy surfaces, now admin-only — do not use them.) **[Current]**
   - **Operational Addenda (ZTND)** — the versioned Operational Addendum definitions (Publish / New Version / Archive).
   - **Evaluation** ▸ **Evaluation Center** (you appear here for Confirm Template / Confirm Qualified / committee constitution).
   - **Events**, **Documents** ▸ **Scope Packages** / **Document Log**, and **Category Packages (Required Docs)** for the document sets that resolve onto your tender.
3. **From the PR:** the PR form shows the tender via its evaluation/tender links once created; the PR's **Open Bidding** / **Close Bidding** next-action buttons are Buyer/Head-of-Procurement surfaces on the PR spine — your controls live on the tender form itself. **[Current]**
4. **Finding a record:** Tender Monitor lists `beast.tender.event` records (reference pattern `TND/<year>/…`); filter by state (`draft`, `approved_release`, `released`, …) or by sourcing case / PR.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `sourcing` (observe) | Buyer is deciding routes; competitive routes will spawn my tender | None yet; optionally advise on documents/templates | — | — | Buyer | — | — |
| `tendering` (act) | Draft tender + task auto-created at strategy completion | Author content, invite vendors, **Approve Release**, **Release** | Release-readiness gates (see F); policy floor; one active tender per case | Released tender, content hash, `TND-RELEASE` audit | Vendors (bidding) — PR auto-advances to `bidding` | HoP **Cancel** / **Retender** (reason mandatory) | Stage SLA per workflow config **[Configuration-dependent]** |
| `bidding` (act) | Bid window is open on my tender | Run Q&A, issue addenda, monitor submissions, close (early or by deadline cron) | Clarification window rules; addendum acknowledgement; catalogue-response gate if enabled | Published clarifications, issued addenda + acks, sealed submissions | Bid Opener (**Start Evaluation**) | Addendum deadline extension (pre-close only) | Cron closes expired tenders every ~15 min **[Current]** |
| `evaluation` (act, supporting) | Qualified set must be recorded; template/committee support | **Confirm Qualified** after technical lock; **Confirm Template**, **Constitute** as needed | Technical lock done; committee COI/quorum rules | `EVA-QUAL-CONFIRM` audit; constituted committee | Bid Opener (ceremony), Chair (scoring/closure) | Chair may **Reopen Technical (Approved Correction)** before opening is authorized | — |
| `awarded` → `closed` (observe) | Outcome of my tender | None (read-only interest) | — | — | Buyer / Award Approver / Legal / PO Issuer | — | — |

Not applicable to this role: `draft`, `submitted`, `business_review`, `budget_check`, `approved` (intake and approvals happen before any tender exists), and `contracted` / `po_issued` / `delivered` / `closed` beyond observation.

## F. Step-by-step operating guide

### F1. Take over the draft tender (stage: tendering)

1. **Trigger:** task "tender preparation" in **My Role Workspace** after the Buyer approves a competitive sourcing strategy; the draft `beast.tender.event` already exists. **[Current]**
2. **Open:** **Tendering ▸ Tender Monitor** → the draft tender.
3. **Review:** source PR and sourcing case, route (`rfq` / `rfp` / `tender` — the tender's method mirrors the case's selected route), context (corporate vs event), estimated value, need date.
4. **Control check:** confirm there is exactly one active tender for the case — the system enforces one non-cancelled/non-superseded tender per sourcing case and will refuse a duplicate. **[Current]**
5. **Done when:** you have claimed the task and the tender's scope is understood.

### F2. Author the tender content (stage: tendering)

1. On the tender form, complete: evaluation criteria (technical and commercial kinds), the response template, controlled documents, and — for event tenders — verify the Operational Addendum resolution.
2. **Criteria:** weights must total 100 per kind; for `rfp`/`tender` routes both a technical AND a commercial kind are mandatory. **[Current]** The governed policy defaults are the Standard Tender Scorecard (T1–T9 technical, C1–C5 commercial), technical pass floor **70/100** and combined weighting **60% technical / 40% commercial**; deviating weights trigger a guardian-flagged `EVA-WEIGHTS-DEVIATION` audit at release approval. **[Current]** Exact values live in the evaluation template configuration. **[Configuration-dependent]**
3. **Response template / envelopes:** the template defines fields in three envelopes — **technical**, **commercial** and **administrative**. A published template is immutable (change = **New Version**), and publishing enforces that no price token appears in technical fields — the price-blindness of the technical envelope is structural. **[Current]** Buttons: **Publish**, **New Version**, **Preview Form**, **Archive**. Note the response-template layer is no longer the primary bid vehicle — vendors bid through the structured cost sheet, RFP line pricing and the typed Operational Addendum — but a published template remains a release precondition. **[Current]**
4. **Documents:** attach at least one controlled document; the **Category Packages (Required Docs)** configuration resolves the required document set by context/department onto the tender/addendum. **[Configuration-dependent]**
5. **RFP parent lines** (rfp/tender): sealed requester lines (source PR/line, pool, classification, scope, envelope identity) that vendors price but cannot change; they are snapshot-sealed at release (`TND-RFP-LINES-SEAL`). **[Current]**
6. **Event tenders:** the event mandates an Operational Addendum; the Event Profile × Spend Pool applicability matrix only shapes its CONTENT, and if nothing specific is configured the governed default (`OA-STD`) applies. Release blocks if no published Operational Addendum resolves. **[Current]**
7. **Done when:** criteria sum to 100 per kind, template published, documents attached, addendum resolution confirmed.

### F3. Invite vendors (stage: tendering)

1. Add `beast.vendor.invitation` rows for each bidder, or use **Invite Vendor by E-mail** (**Invite / Onboard**) for a vendor not yet onboarded.
2. **Control check — qualified only:** the qualification gate (error QUO-001) blocks inviting vendors who are not qualified in the vendor master. This is enforced in the model, not the view. **[Current]**
3. Pre-bid vetting decisions (pending / approved / rejected) can be recorded per invitation. **[Current]**
4. **Competition floor:** the governed minimum is **3 qualified invitees**; releasing below the snapshot minimum requires a documented minimum-invitation exception and is guardian-flagged. **[Current]** The exact minimum is configuration (`min_qualified_vendors`). **[Configuration-dependent]**
5. **Done when:** every intended bidder has a releasable invitation and the count meets (or a documented exception covers) the minimum.

### F4. Approve release and release (stage: tendering → PR advances to bidding)

1. **Approve Release** (`draft → approved_release`): snapshots the frozen goalposts — minimum invitations, technical pass threshold, combined weights — which become part of the SHA-256 release content hash. If the weights deviate from 60/40 a guardian audit fires. **[Current]**
2. **Release** (`approved_release → released`). Server-side release gates, all raising named errors if unmet:
   - published response template; submission deadline in the future; at least one releasable invitation; criteria weights complete; minimum invitations met or documented exception; at least one controlled document (TND-001). **[Current]**
   - **Policy-floor gate:** the resolved evaluation mode for the lines must satisfy the route's policy floor (`rfp`/`tender` → full evaluation, `rfq` → pass/fail). A weaker configured mode blocks release with APR-001 — the remedies are split, route change, or an authorized deviation; you never lower the floor. **[Current]**
   - Event tenders: a published Operational Addendum must resolve. **[Current]**
3. **System result:** content hash frozen; frozen fields (`template`, submission deadline, clarification deadline) locked; RFP lines sealed; vendors notified (rule NTF-114 "Vendors invited — tender released"); the PR auto-advances `tendering → bidding`; the `TND-RELEASE` audit records YOU as the releaser — this is the SoD anchor that will bar you from the bid opening. **[Current]**
4. **Next owner:** vendors (bid window); you administer.
5. **Correction path:** before release, edit freely in `draft`/`approved_release`. After release, content changes only via formal addendum; structural failure → ask the Head of Procurement to **Cancel** or **Retender** (reason mandatory, guardian-flagged). **[Current]**
6. **Done when:** tender state is `released` and the release audit exists.

### F5. Administer the bid window (stage: bidding)

1. **Bidder Q&A (clarifications):** vendors submit questions from the portal; you publish answers (**Tendering** surfaces; publish authority is the Tender Administrator by default **[Configuration-dependent]**). Published answers are visible to all invited vendors of the tender; the asker's identity is never exposed. Publishing is blocked after close. **[Current]** Use **Open Clarification Window** / **Resume Bidding** to pause and resume bidding — vendors cannot submit while the tender is in `clarification`. **[Current]**
2. **Formal addenda:** for any change to released content, create a `beast.tender.addendum` and **issue** it (tender must be `released` or `clarification`). An addendum may carry a new submission deadline — this is the ONLY way to move the deadline, and it can only be extended to a future date. All invited vendors are messaged; each must acknowledge, and unacknowledged addenda block that vendor's bid submission. **[Current]**
3. **Monitor submissions:** vendors submit sealed multi-envelope bids (SHA-256 hashed, versioned, late-flagged by server clock). Late bids are stored and flagged but never sealed; vendors may withdraw with a mandatory reason before close. You can see submission rows across envelopes but content of sealed bids is not yours to act on. **[Current]**
4. **Close:** the cron closes the tender automatically when the deadline passes; an early close (**Close Submissions**) is a Tender Administrator action. Closing seals all `submitted` bids. If the per-tender toggle "require vendor catalogue response before bid close" is enabled, close is gated until vendors confirm or you record an audited waiver. **[Configuration-dependent]**
5. **Done when:** tender state is `submission_closed` and every timely bid is sealed.

### F6. Confirm the qualified set (stage: evaluation, after technical lock)

1. **Trigger:** the Committee Chair (or you) has pressed **Lock Technical** — all technical scores are in and moderation is clean. **[Current]**
2. **Open:** the evaluation record (**Evaluation ▸ Evaluation Center** or **Open Evaluation Workspace** from the tender).
3. **Action:** **Confirm Qualified** — record the set of invitations whose technical score meets the pass threshold. This recorded confirmation is a mandated step of the envelope order (administrative → technical → recorded Procurement confirmation → commercial), and the opening ceremony consumes exactly this set: any divergence at opening blocks with a guardian audit. **[Current]**
4. **System result:** `EVA-QUAL-CONFIRM` audit. Bidders below the technical floor are eliminated; their commercial envelopes will remain sealed forever. **[Current]**
5. **Next owner:** the **Bid Opener** — two different Bid Openers run **Authorize Opening** and **Open Commercial Envelopes**. The tender-side **Start Evaluation** hand-off button is also the Bid Opener's, not yours. **[Current]**
6. **Done when:** the confirmed set is recorded and matches the technical results.

> **SoD:** you prepared and released this tender. SOD-02 blocks you from every opening act, and the system checks it against the recorded `TND-RELEASE` author — not against your job title.

## G. Decision guide

**Clarification vs formal addendum**

| Situation | Decision |
|---|---|
| Vendor asks what a requirement means; no released content changes | Publish a clarification (answer visible to all, asker anonymous) |
| Released content must change (scope, documents, template version, deadline) | Issue a formal addendum; acknowledgement mandatory |
| Deadline pressure from vendors | Addendum with extended (future) deadline — the only legal deadline change **[Current]** |
| Question arrives after close | Do not answer through the tender — window closed; escalate to the Buyer/HoP if material |

**Enough vendors vs exception**

| Situation | Decision |
|---|---|
| Invitations ≥ configured minimum (default 3) | Release normally |
| Fewer qualified vendors exist in the market | Document a minimum-invitation exception (guardian-flagged) before release; expect notification NTF-131 to the Head of Procurement **[Current]** |
| Vendor is not qualified | Do NOT invite; route them to qualification (Buyer/Vendor team) — QUO-001 blocks you anyway |

**Compliant bid vs clarification vs exclusion**

| Situation | Decision |
|---|---|
| Bid submitted on time, addenda acknowledged, payload valid | Sealed at close — proceeds to evaluation |
| Bid payload fails validation | The system records the violation report; the vendor corrects and resubmits before the deadline (versions supersede) **[Current]** |
| Bid arrives after the deadline | Stored, flagged `late`, never sealed — excluded per policy; the vendor is notified **[Current]** |
| Vendor wants out | Withdrawal with mandatory reason before close; refused after close **[Current]** |

**Technical vs commercial boundary (authoring)**

| Situation | Decision |
|---|---|
| Field asks for pricing, rates, totals | Commercial envelope only — publishing blocks price tokens in technical fields **[Current]** |
| Field asks for methodology, staffing, HSE | Technical envelope |
| Compliance documents (licenses, declarations) | Administrative envelope |

**Escalate to Head of Procurement when:** the tender must be cancelled or retendered; a below-minimum market requires a decision; a cost-sheet correction is needed after the window (HoP authority, guardian-flagged); weights must deviate from the governed 60/40.

## H. Worked examples

*All names, values and records below are fictional examples.*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Facilities BU needs 40 office chairs, estimated SAR 180,000, corporate context, no framework coverage. The sourcing case recommends and confirms the `rfq` route; strategy completion spawns tender TND/2026/00101 and your task.

**Starting state:** PR in `tendering`; tender `draft`; 4 qualified furniture vendors in the master.

**Actions (Tender Administrator):**
1. Claim the task in **My Role Workspace**; open TND/2026/00101 from **Tender Monitor**.
2. Confirm criteria per the resolved template — RFQ's policy floor is pass/fail evaluation, so the configured mode must be at least `passfail`. **[Current]**
3. Publish the response template (specifications in the technical envelope; pricing fields in the commercial envelope).
4. Attach the requirement document; invite the 4 qualified vendors (QUO-001 would block any unqualified one).
5. **Approve Release** (goalposts snapshot) → **Release**. PR advances to `bidding`; vendors notified.
6. During the window, one vendor asks about delivery floors — publish the clarification to all.
7. Deadline passes; the cron closes the tender; 3 bids sealed, 1 vendor declined.

**Context & route:** corporate BU purchase; `rfq` because the value band and no coverage/urgency applied. **[Configuration-dependent]**

**Artifacts:** released tender + hash, invitation log, 1 published clarification, 3 sealed bids.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Approve Strategy — tender auto-created + task | Tender Administrator | Tender `draft`, PR `tendering` |
| Tender Administrator | Approve Release → Release (`TND-RELEASE`) | Vendors | Tender `released`, PR `bidding` |
| Vendors | Sealed submissions | System (deadline cron) | Tender `submission_closed` |
| Bid Opener | **Start Evaluation** | Evaluation/committee | Tender `evaluation` |

**Exception loop:** one vendor's first submission fails payload validation (missing mandatory attachment — ATT-001 report persisted); the vendor corrects and resubmits before the deadline; the new version supersedes the old. **[Current]**

> **Confidentiality & SoD:** you released TND/2026/00101, so you cannot authorize or execute its bid opening (SOD-02). Commercial content is never discussed with technical evaluators.

**Final result:** clean sealed set handed to the Bid Opener.

**Common mistake + recovery:** editing the submission deadline directly after release — the field is frozen and the write fails. Recovery: issue a formal addendum carrying the new (later) deadline; vendors acknowledge. **[Current]**

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm-style event; the Requester's event PR covers site cleaning (under an active cleaning MSA) plus a fenced-off VIP deep-clean scope the MSA does not cover. The system splits execution: package 1 = Framework Call-off (cleaning), package 2 = `rfq` (VIP scope). Event dimensions and an Operational Addendum apply because the PR is event-context. **[Current]**

**Starting state:** package 1 completes as a call-off with **no tender and no Tender Administrator action** — call-offs skip competition only, never approvals, budget, or audit. Package 2 spawns tender TND/2026/00102 and your task.

**Actions (Tender Administrator):**
1. Open TND/2026/00102; note event context. Verify a published Operational Addendum resolves for this event/pool combination — if nothing specific is configured the governed default (`OA-STD`) applies; release blocks without one. **[Current]**
2. Check **Addendum Applicability** / **Event Profiles** if the content set looks wrong — the matrix shapes CONTENT only; the event itself mandates that an addendum exists. **[Current]**
3. Author criteria and template; invite 3 qualified cleaning vendors; attach the scope document from the resolved category package.
4. **Approve Release** → **Release**; the vendors fill the typed Operational Addendum sections (shipping, crew, onsite, HSE, …) and their commercial cost sheets in the portal.
5. A vendor cannot meet the original deadline due to event-site access; you issue a formal addendum extending the deadline by 3 days. All vendors acknowledge.
6. Close at the (extended) deadline; bids sealed.

**Context & route:** event context; package split framework_calloff + rfq — coverage decides, not preference. **[Current]**

**Artifacts:** released event tender, resolved Operational Addendum, addendum #1 (deadline extension) + acknowledgements, sealed bids.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Strategy completion (2 packages) | Tender Administrator (pkg 2 only) | Tender `draft` |
| Tender Administrator | Release (event addendum resolved) | Vendors | Tender `released` |
| Tender Administrator | Formal addendum — deadline extension | Vendors (ack mandatory) | Deadline moved later |
| System cron | Deadline close | Bid Opener | Tender `submission_closed` |

**Exception loop:** one vendor submits without acknowledging the addendum — submission is refused until they acknowledge. **[Current]**

> **Confidentiality & SoD:** internal event rates (Event Operational Pricelist) are confidential — never shared with vendors or technical evaluators; the vendor's addendum captures facts, not internal costs. SOD-02 applies to you as releaser.

**Final result:** call-off proceeds on package 1; competitive package 2 delivers sealed bids to evaluation.

**Common mistake + recovery:** assuming the spend pool decides WHETHER an addendum is needed. It only shapes content — every event PR requires one. If the wrong content set resolved, fix the applicability matrix entry (or accept the governed default), don't waive the addendum. **[Current]**

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** stage production services estimated SAR 3.4M, multi-package PR. The route engine's value band resolves `rfp`; a route condition escalates governance (committee mandatory per the playbook). **[Configuration-dependent]** Tender TND/2026/00103, 5 invited vendors, technical + commercial committees, sealed envelopes, full award chain downstream.

**Starting state:** PR `tendering`; draft tender with RFP parent lines generated from the requester lines.

**Actions (Tender Administrator):**
1. Author the full RFP: Standard Tender Scorecard criteria (technical and commercial kinds both mandatory for `rfp` — release blocks otherwise **[Current]**), controlled documents from the resolved **Category Package**, response template with strict envelope separation.
2. Verify RFP parent lines (sealed at release; vendors price them but cannot change them). **[Current]**
3. Invite 5 qualified vendors; one prospective bidder is unqualified — QUO-001 blocks the invitation; you notify the Buyer to run qualification instead.
4. **Approve Release**: goalposts snapshot (min invitations, technical floor 70, weights 60/40). **Release**: policy-floor gate passes (`rfp` → full evaluation mode). PR → `bidding`.
5. Bid window: 9 clarification questions published; 1 formal addendum (revised scope document + deadline extension); all 5 acknowledge.
6. Support committee constitution (**Constitute**, with the Chair): quorum ≥ 3, COI declared by all, the PR requester barred from membership. **[Current]**
7. Close at deadline: 4 sealed bids, 1 declined.
8. After the Chair's **Lock Technical**: 3 of 4 bidders score ≥ 70. You press **Confirm Qualified** recording those 3 — the fourth bidder's commercial envelope will never be opened. **[Current]**

**Context & route:** corporate, high-value, `rfp` by value band; escalation is configuration, not discretion.

**Artifacts:** release hash, sealed RFP lines, clarification log, addendum + acks, constituted committees, `EVA-QUAL-CONFIRM` audit.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Release (hash, goalposts frozen) | Vendors | `released`, PR `bidding` |
| System / Tender Administrator | Close submissions | Committee (via Bid Opener) | `submission_closed` |
| Bid Opener | **Start Evaluation** | Evaluators | Tender `evaluation` |
| Committee Chair | Lock Technical | Tender Administrator | technical locked |
| Tender Administrator | **Confirm Qualified** (3 of 4) | Bid Opener | Qualified set recorded |
| Bid Openers (two, different) | Authorize + Open Commercial | Committee / Buyer | Ranking → award chain |

**Exception loop:** mid-window, a material scope error is found. You do NOT edit released content; you issue a formal addendum with the corrected document and a deadline extension. Had the error been structural, the Head of Procurement's **Retender** would supersede the tender and open a governed successor. **[Current]**

> **Confidentiality & SoD:** four sealed commercial envelopes exist; you can see submission rows but must never act on commercial content; technical evaluators cannot see commercial rows at all (record-rule enforced). As releaser you are barred from the opening ceremony (SOD-02), and the two Bid Openers must be different people from each other and from you.

**Final result:** ranked, governed evaluation feeding the award chain (propose → recommend → endorse → DoA approval).

**Common mistake + recovery:** trying to press **Start Evaluation** yourself after close. That button is the Bid Opener's hand-off — the correct action is to confirm the file is complete and notify the Bid Opener; the system blocks you regardless. **[Current]**

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Release blocked (TND-001) | Template not published / deadline in past / no releasable invitation / criteria weights ≠ 100 / missing envelope kind / no controlled document | Fix the named item; the error names reason, required action and owner | Tender Administrator | Do not release "provisionally" via admin |
| Release blocked (APR-001) "evaluation mode conflicts with mandatory policy controls" | Configured evaluation mode weaker than the route's policy floor | Split the package, change route, or obtain an authorized deviation; floors can be raised, never lowered | Tender Administrator + Buyer/HoP | Never lower the floor |
| Below minimum invitations | Market has fewer qualified vendors than the snapshot minimum | Record the documented minimum-invitation exception (guardian-flagged); HoP is notified | Tender Administrator → HoP | Never invite unqualified vendors to pad the count |
| Cannot invite a vendor (QUO-001) | Vendor not qualified | Route vendor to qualification (Buyer/vendor team); invite once qualified | Buyer | Qualification gate |
| Cannot change deadline/template after release | Frozen fields | Formal addendum (deadline extension only, future date); template change = addendum with new version context | Tender Administrator | Direct field edits |
| Duplicate tender refused | One-active-tender-per-case constraint | Use the existing tender; for a fresh start ask HoP to **Retender** (supersedes + successor) | HoP | Never cancel-and-recreate informally |
| Vendor cannot submit | Tender in `clarification`, or unacknowledged addendum | **Resume Bidding**; or vendor acknowledges the addendum first | Tender Administrator / Vendor | Submission preconditions |
| Cannot close submissions | Catalogue-response gate enabled and vendors unconfirmed | Vendors confirm, or record the audited waiver | Tender Administrator | Silent waivers |
| Weights deviation warning at release approval | Criteria weights ≠ governed 60/40 | Confirm intent; deviation is guardian-audited (`EVA-WEIGHTS-DEVIATION`) — justify or correct | Tender Administrator | — |
| You are blocked from an opening action | SOD-02 — you are the `TND-RELEASE` author | Hand to the Bid Openers; never seek an admin workaround | Bid Opener | SOD-02 |

## J. Checklists and quick reference

**Start of task**
- [ ] Task claimed in My Role Workspace; tender opened from Tender Monitor
- [ ] Route, context (corporate/event) and value understood
- [ ] One active tender per case confirmed

**Before Release**
- [ ] Criteria: 100 per kind; technical + commercial kinds present (rfp/tender)
- [ ] Response template published; no price fields in the technical envelope
- [ ] ≥ minimum qualified invitations (or documented exception)
- [ ] ≥ 1 controlled document; category package documents resolved
- [ ] Event tender: Operational Addendum resolves (or governed default)
- [ ] Deadline in the future; goalposts reviewed (floor 70, weights 60/40)

**Bid-window handoff**
- [ ] All clarifications answered and published (askers anonymous)
- [ ] All addenda issued + acknowledged
- [ ] Late/withdrawn bids correctly flagged; timely bids sealed
- [ ] Confirm Qualified recorded after technical lock
- [ ] Bid Opener notified — Start Evaluation is theirs

**Confidentiality / SoD**
- [ ] I never open bids on tenders I released (SOD-02)
- [ ] Commercial content never shown/described to technical evaluators
- [ ] Question askers never identified
- [ ] Internal event rates never shared externally

**Status glossary (tender):** `draft` → authoring · `approved_release` → goalposts frozen · `released` → bid window open · `clarification` → submissions paused · `submission_closed` → bids sealed · `evaluation` → with the committee · `awarded` → outcome recorded · `superseded` → replaced by retender · `cancelled` → terminated (HoP, reason). **[Current]**

**Escalation (by role):** structural change / cancel / retender / restricted-vendor questions → Head of Procurement · sourcing-package or route questions → Procurement Buyer · scoring/committee questions → Committee Chair · opening ceremony → Bid Opener · suspected tampering or envelope-access attempts → Guardian.

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
