# BEAST PROC Role Guide — Tender Administrator

## A. Guide identity

- **Role:** Tender Administrator — you write, release and look after the formal sourcing exercise (RFQ, RFP or tender).
- **System group:** your access role in the system is called **Tender Administrator**. An administrator assigns it. It includes the standard staff access everyone gets.
- **Audience:** procurement staff who prepare, release and administer tenders; their backups; and anyone auditing a tender file.
- **Purpose:** everything you do from "a competitive package arrived from Sourcing" to "the tender is closed and handed to the Bid Opener", including the rules that bind you.
- **Current-state as of 2026-08-02.** This guide describes the system as it works today.
- **Related roles:** [Procurement Buyer](04_procurement_buyer.md) (runs the sourcing case that creates your tender), [Bid Opener](08_bid_opener.md) (opens sealed bids — deliberately not you), [Head of Procurement](06_head_of_procurement.md) (cancels or retenders), [Committee Chair](13_committee_chair.md) and the evaluators (score after hand-off), [Vendor / Supplier Portal User](21_vendor_portal_user.md) (bids). Documents sometimes say "tender admin" or "tender preparer" — same role.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's end-to-end procurement platform. It carries one controlled record — the Purchase Request (PR) — from the moment somebody needs something to the moment the file is closed. It refuses to let any step happen outside the record. Who approves, which stages run and how work is routed are all settings your administrators configure, so what you see on your site reflects your site's setup.

The journey is a single spine. A Requester raises a request with one shared business justification and one or more requirement lines. Business and budget approvals run as configured stages. Approval authority — who is allowed to approve at each value — is worked out at approval time, not as a separate stage. Once approved, the Buyer's sourcing case picks a route for each execution package: framework call-off, direct low-value, direct urgent, RFQ, RFP or tender. Only the competitive routes (RFQ, RFP, tender) create a tender record — and that is where you come in. The tender collects sealed vendor bids in separate envelopes. An evaluation scores them under committee governance. An award is recommended and approved, a contract is required where policy says so, a purchase order is issued, goods or services are received and certified, and the file is closed.

The full journey of a corporate request is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Tender Administrator acts across the BEAST PROC journey](published/assets/figures/lifecycle_07.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the loop and exit states. Which stages a specific request actually visits depends on its route — direct and call-off packages pass straight through the competition stages — and on the workflow your site configured for its context. Event requests can run a different, shorter workflow; check with your administrator.

Two contexts matter everywhere: **corporate / Business Unit (BU)** procurement and **event** procurement (a request tied to an event such as a festival). Event requests carry event financial codes and always need an Operational Addendum — a typed vendor form describing operational facts. Your site's event settings decide what that form contains.

For you specifically, BEAST PROC is the guarantee that a tender is a sealed, frozen, equally-communicated exercise. Content freezes at release. Every change after that is a formal addendum sent to all bidders. Questions are answered publicly with the asker kept anonymous. And the person who released the tender can never open its sealed bids — a built-in no-conflict rule (the system never lets one person hold both sides of a sensitive step). Working in-system is not optional: the audit trail, the seals and the release fingerprint are what make an award defensible.

## C. Role definition

- **Mission:** turn a completed competitive sourcing package into a released, controlled tender; run the bid window; and hand a clean, closed set of sealed bids to the evaluation.
- **Authority / decision rights (enforced by the system, not just by menus):**
  - Create and edit tender content: the tender itself, its criteria, vendor invitations, response templates and their fields, formal addenda, RFP lines and vendor recommendations.
  - Move the tender forward: **Approve Release**, **Release**, **Open Clarification Window** / **Resume Bidding**, and **Close Submissions** (early close).
  - Publish clarification answers. Issue formal addenda — the only way to move the submission deadline, and only to a later date.
  - Support the evaluation: **Confirm Template** (with the Buyer), **Confirm Qualified** (recording the qualified bidders after the technical lock), **Lock Technical** (with the Chair), and **Constitute** the committee (with the Chair).
  - Edit bid submission records where needed — but never create one. Only vendors create bids.
- **Required inputs:** a completed sourcing case on a competitive route; the document requirements for the category; an evaluation template; a pool of qualified vendors; and, for event tenders, a published Operational Addendum definition.
- **Outputs / evidence:** a released tender with a frozen digital fingerprint of its content and frozen goalposts (minimum invitations, technical pass mark, combined weights); the invitation log; published clarifications; issued addenda with acknowledgements; sealed bids; and the automatic release record in the audit trail.
- **Visibility:** you can see all three envelopes of every bid — technical, commercial and administrative. The rule that hides commercial content applies to technical evaluators, not to you.
- **Restricted info you must protect:** bidder identities from each other where relevant, question askers' identities (never revealed), commercial content from technical evaluators, and internal event rates (never shared with vendors).
- **Never do:**
  - Never open — or try to view as "opened" — a sealed bid on a tender you released. A no-conflict rule blocks the person who released a tender from opening its bids, and any attempt to reach envelope content is flagged to the compliance Guardian.
  - Never change released content outside a formal addendum. The deadline fields are frozen; only an addendum can extend the deadline.
  - Never invite an unqualified vendor "to be fixed later". The qualification check is built into the system and will refuse.
  - Never accept a bid by e-mail or upload one on a vendor's behalf.
- **SoD boundaries:** the guides call these **no-conflict rules** — the system never lets one person hold both sides of a sensitive step. The rule that matters most here: the tender's preparer cannot open its bids, and the system blocks it. The opening ceremony also needs two different Bid Openers (see [Bid Opener](08_bid_opener.md)). Cancelling or retendering belongs to the [Head of Procurement](06_head_of_procurement.md), not to you.
- **Handoffs:** upstream from the Buyer — when a competitive sourcing strategy completes, the system creates a draft tender and a task for you automatically. Downstream to the **Bid Opener**, who presses **Start Evaluation** on the closed tender. That hand-off button is theirs, not yours.
- **Delegation/backup:** an administrator manages role membership through dated role assignments (a delegated assignment needs a reason). There is no tender-specific delegation wizard.

## D. My work and navigation

How work reaches you:

1. **Task:** when a Buyer completes a competitive sourcing strategy, the system creates the draft tender and a task for the Tender Administrator group. Tasks appear in **My Role Workspace** (with **Claim** / **Complete** buttons) and as alerts under **My Notifications**.
2. **Menus** (labels exactly as shown; menus only control what you see — the real permissions sit behind them):
   - **Tendering** ▸ **Tender Monitor**, **Bid Management**, **Addendum Applicability**, **Event Profiles**. (**Template Builder** and **Field & Template Simulator** are frozen legacy screens, now admin-only — do not use them.)
   - **Operational Addenda (ZTND)** — the versioned Operational Addendum definitions (Publish / New Version / Archive).
   - **Evaluation** ▸ **Evaluation Center** — where you Confirm Template, Confirm Qualified and help constitute the committee.
   - **Events**, **Documents** ▸ **Scope Packages** / **Document Log**, and **Category Packages (Required Docs)** for the document sets that apply to your tender.
3. **From the request:** the request form links to the tender once it exists. The **Open Bidding** / **Close Bidding** buttons on the request belong to the Buyer and Head of Procurement — your controls live on the tender form itself.
4. **Finding a record:** Tender Monitor lists tenders (references look like TND/2026/…). Filter by status (Draft, Approved for Release, Released, …) or by sourcing case or request.


### What it looks like

![A tender — the stage bar and the release controls](published/assets/screens/tender_form.png)

*Screenshot — A tender — the stage bar and the release controls.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Sourcing (watch) | The Buyer is deciding routes; a competitive route will create my tender | None yet; optionally advise on documents and templates | — | — | Buyer | — | — |
| Tendering (act) | Draft tender and my task are created when the strategy completes | Write the content, invite vendors, **Approve Release**, **Release** | Release-readiness checks (see F); policy floor; one active tender per case | Released tender, content fingerprint, release audit record | Vendors — the request moves on to Bidding automatically | Head of Procurement can **Cancel** or **Retender** (reason required) | Stage deadline set by your site's workflow settings |
| Bidding (act) | The bid window is open on my tender | Run Q&A, issue addenda, watch submissions, close (early or automatically at the deadline) | Clarification window rules; addendum acknowledgements; catalogue-response check if your site enables it | Published clarifications, issued addenda with acknowledgements, sealed bids | Bid Opener (**Start Evaluation**) | Addendum can extend the deadline (before close only) | The system closes expired tenders automatically, roughly every 15 minutes |
| Evaluation (act, supporting) | The qualified set must be recorded; template and committee support | **Confirm Qualified** after the technical lock; **Confirm Template** and **Constitute** as needed | Technical lock done; committee conflict-of-interest and quorum rules | Recorded qualification confirmation; constituted committee | Bid Opener (ceremony), Chair (scoring and closure) | The Chair may reopen the technical phase as an approved correction — but never once opening is authorized | — |
| Award → Closed (watch) | The outcome of my tender | None (read-only interest) | — | — | Buyer / Award Approver / Legal / PO Issuer | — | — |

Not applicable to this role: Draft, Submitted, Business Review, Budget Check and Approved (intake and approvals happen before any tender exists), and Contract, Purchase Order, Delivery and Closed beyond watching.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control](published/assets/figures/fig_envelopes.svg)

*Figure — Sealed envelopes: technical is judged blind; commercial opens only after the technical lock, under dual control.*

![The vendor journey through the portal](published/assets/figures/fig_vendor_journey.svg)

*Figure — The vendor journey through the portal.*


### F1. Take over the draft tender (stage: Tendering)

1. **Trigger:** a "tender preparation" task appears in **My Role Workspace** after the Buyer approves a competitive sourcing strategy. The draft tender already exists.
2. **Open:** **Tendering ▸ Tender Monitor** → the draft tender.
3. **Review:** the source request and sourcing case, the route (RFQ, RFP or tender — the tender mirrors the case's chosen route), the context (corporate or event), the estimated value and the need date.
4. **Control check:** confirm there is exactly one active tender for the case. The system enforces this and refuses a duplicate.
5. **Done when:** you have claimed the task and you understand the tender's scope.

### F2. Author the tender content (stage: Tendering)

1. On the tender form, complete: the evaluation criteria (technical and commercial), the response template, the controlled documents, and — for event tenders — check the Operational Addendum applies correctly.
2. **Criteria:** weights must total 100 for each kind. For RFP and tender routes, both a technical AND a commercial kind are mandatory. The governed policy defaults are the Standard Tender Scorecard (nine technical and five commercial criteria), a technical pass mark of **70/100**, and a combined weighting of **60% technical / 40% commercial**. If you set different weights, the compliance Guardian is alerted at release approval. The exact values live in your site's evaluation template settings — check with your administrator.
3. **Response template / envelopes:** the template defines fields in three envelopes — **technical**, **commercial** and **administrative**. Once published, a template cannot change; to change it you create a **New Version**. Publishing refuses any pricing field in the technical envelope, so the technical envelope is price-blind by construction. Buttons: **Publish**, **New Version**, **Preview Form**, **Archive**. Note: vendors now mainly bid through the structured cost sheet, RFP line pricing and the typed Operational Addendum — but a published template is still required before release.
4. **Documents:** attach at least one controlled document. Your site's **Category Packages (Required Docs)** settings decide which document set the tender must carry, by context and department.
5. **RFP lines** (RFP and tender routes): sealed requester lines that vendors price but cannot change. The system seals a snapshot of them at release.
6. **Event tenders:** the event itself makes an Operational Addendum mandatory. The applicability settings only shape its CONTENT; if nothing specific is configured, the standard default addendum applies. Release is blocked if no published addendum applies.
7. **Done when:** criteria total 100 per kind, the template is published, documents are attached, and the addendum check is done.

### F3. Invite vendors (stage: Tendering)

1. Add an invitation row for each bidder, or use **Invite Vendor by E-mail** (**Invite / Onboard**) for a vendor not yet onboarded.
2. **Control check — qualified only:** the system refuses to invite a vendor who is not qualified in the vendor master. It shows a message (it mentions QUO-001) explaining this. The block is real, not just hidden from the screen.
3. You can record a pre-bid vetting decision (pending / approved / rejected) on each invitation.
4. **Competition floor:** the governed minimum is **3 qualified invitees**. Releasing below the minimum needs a documented exception and alerts the compliance Guardian. Your site's settings hold the exact minimum — check with your administrator.
5. **Done when:** every intended bidder has a valid invitation and the count meets the minimum (or a documented exception covers the shortfall).

### F4. Approve release and release (stage: Tendering → the request moves to Bidding)

1. **Approve Release** moves the tender from Draft to Approved for Release. The system takes a snapshot of the frozen goalposts — minimum invitations, technical pass mark, combined weights — and folds them into the tender's digital content fingerprint. If the weights differ from 60/40, the compliance Guardian is alerted.
2. **Release** moves it from Approved for Release to Released. The system checks all of these first, and refuses with a clear message if any fails:
   - a published response template; a submission deadline in the future; at least one valid invitation; complete criteria weights; the minimum invitations met (or a documented exception); and at least one controlled document (the message mentions TND-001).
   - **Policy-floor check:** the evaluation mode must be strong enough for the route — RFP and tender need full evaluation, RFQ needs at least pass/fail. A weaker configured mode blocks release (the message mentions APR-001). Your remedies: split the package, change the route, or get an authorized deviation. You never lower the floor.
   - Event tenders: a published Operational Addendum must apply.
3. **What the system does:** it freezes the content fingerprint; locks the frozen fields (template, submission deadline, clarification deadline); seals the RFP lines; notifies the invited vendors automatically; moves the request from Tendering to Bidding; and records YOU as the releaser in the audit trail. That record is what will bar you from the bid opening later.
4. **Next owner:** the vendors (bid window). You administer.
5. **Correction path:** before release, edit freely. After release, content changes only through a formal addendum. For a structural failure, ask the Head of Procurement to **Cancel** or **Retender** (reason required; the Guardian is alerted).
6. **Done when:** the tender shows Released and the release record exists.

### F5. Administer the bid window (stage: Bidding)

1. **Bidder Q&A (clarifications):** vendors ask questions from the portal; you publish the answers. (By default the Tender Administrator publishes — your site's settings decide this.) Published answers go to all invited vendors; the asker's identity is never revealed. Publishing is blocked after close. Use **Open Clarification Window** / **Resume Bidding** to pause and resume bidding — vendors cannot submit while bidding is paused.
2. **Formal addenda:** for any change to released content, create an addendum and **issue** it (the tender must be Released or paused for clarification). An addendum may carry a new submission deadline — this is the ONLY way to move the deadline, and only to a later date. The system messages all invited vendors. Each must acknowledge; a vendor who has not acknowledged cannot submit a bid.
3. **Watch submissions:** vendors submit sealed multi-envelope bids. The system fingerprints each one, keeps versions, and flags late arrivals by its own clock. Late bids are stored and flagged but never sealed. Vendors may withdraw before close, with a reason. You can see the submission rows, but sealed content is not yours to act on.
4. **Close:** the system closes the tender automatically when the deadline passes. An early close (**Close Submissions**) is your action. Closing seals every submitted bid. If your site enables the "require vendor catalogue response before close" option, close waits until vendors confirm or you record an audited waiver.
5. **Done when:** the tender shows Submissions Closed and every on-time bid is sealed.

### F6. Confirm the qualified set (stage: Evaluation, after the technical lock)

1. **Trigger:** the Committee Chair (or you) has pressed **Lock Technical** — all technical scores are in and moderation is clean.
2. **Open:** the evaluation record (**Evaluation ▸ Evaluation Center**, or **Open Evaluation Workspace** from the tender).
3. **Action:** press **Confirm Qualified** — record which bidders met the technical pass mark. This confirmation is a mandated step in the envelope order (administrative → technical → recorded Procurement confirmation → commercial). The opening ceremony uses exactly this recorded set: if anything has changed by opening time, the system blocks the ceremony and alerts the Guardian.
4. **What the system does:** records the confirmation in the audit trail. Bidders below the pass mark are out; their commercial envelopes stay sealed forever.
5. **Next owner:** the **Bid Opener** — two different Bid Openers run **Authorize Opening** and **Open Commercial Envelopes**. The **Start Evaluation** hand-off button is also the Bid Opener's, not yours.
6. **Done when:** the confirmed set is recorded and matches the technical results.

> **No-conflict rule:** you prepared and released this tender, so the system blocks you from every opening act. It checks who actually released the tender in the audit trail — not your job title.

## G. Decision guide

**Clarification vs formal addendum**

| Situation | Decision |
|---|---|
| A vendor asks what a requirement means; no released content changes | Publish a clarification (answer visible to all, asker anonymous) |
| Released content must change (scope, documents, template version, deadline) | Issue a formal addendum; acknowledgement is mandatory |
| Vendors ask for more time | An addendum with a later deadline — the only legal deadline change |
| A question arrives after close | Do not answer through the tender — the window is closed; escalate to the Buyer or Head of Procurement if it matters |

**Enough vendors vs exception**

| Situation | Decision |
|---|---|
| Invitations meet the configured minimum (default 3) | Release normally |
| Fewer qualified vendors exist in the market | Document a minimum-invitation exception before release; the Guardian is alerted and the Head of Procurement is notified automatically |
| A vendor is not qualified | Do NOT invite them; send them to qualification (Buyer / vendor team) — the system blocks the invitation anyway |

**Compliant bid vs clarification vs exclusion**

| Situation | Decision |
|---|---|
| Bid submitted on time, addenda acknowledged, content valid | Sealed at close — goes to evaluation |
| Bid content fails validation | The system records what failed; the vendor corrects and resubmits before the deadline (the new version replaces the old) |
| Bid arrives after the deadline | Stored and flagged as late, never sealed — excluded per policy; the vendor is notified automatically |
| A vendor wants out | Withdrawal with a reason, before close only; refused after close |

**Technical vs commercial boundary (authoring)**

| Situation | Decision |
|---|---|
| A field asks for pricing, rates or totals | Commercial envelope only — publishing refuses price fields in the technical envelope |
| A field asks for methodology, staffing, HSE | Technical envelope |
| Compliance documents (licenses, declarations) | Administrative envelope |

**Escalate to the Head of Procurement when:** the tender must be cancelled or retendered; a below-minimum market needs a decision; a cost-sheet correction is needed after the window closed; or the weights must deviate from the governed 60/40.

## H. Worked examples

*All names, values and records below are fictional examples.*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Facilities BU needs 40 office chairs, estimated SAR 180,000, corporate context, no framework coverage. The sourcing case confirms the RFQ route; strategy completion creates tender TND/2026/00101 and your task.

**Starting state:** the request is in Tendering; the tender is in Draft; 4 qualified furniture vendors exist in the master.

**Actions (Tender Administrator):**
1. Claim the task in **My Role Workspace**; open TND/2026/00101 from **Tender Monitor**.
2. Confirm the criteria per the template. An RFQ's policy floor is pass/fail evaluation, so the configured mode must be at least that.
3. Publish the response template (specifications in the technical envelope; pricing fields in the commercial envelope).
4. Attach the requirement document; invite the 4 qualified vendors (the system would block any unqualified one).
5. **Approve Release** (goalposts frozen) → **Release**. The request moves to Bidding; vendors are notified.
6. During the window, one vendor asks about delivery floors — publish the clarification to all.
7. The deadline passes; the system closes the tender automatically; 3 bids are sealed, 1 vendor declined.

**Context & route:** corporate BU purchase; RFQ because of the value band and no coverage or urgency — your site's route settings decide this.

**Artifacts:** released tender with its content fingerprint, invitation log, 1 published clarification, 3 sealed bids.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Approve Strategy — tender auto-created + task | Tender Administrator | Tender Draft, request in Tendering |
| Tender Administrator | Approve Release → Release (recorded in the audit trail) | Vendors | Tender Released, request in Bidding |
| Vendors | Sealed submissions | System (automatic close) | Tender Submissions Closed |
| Bid Opener | **Start Evaluation** | Evaluation / committee | Tender in Evaluation |

**Exception loop:** one vendor's first submission fails validation — a mandatory attachment is missing, and the system keeps a report of what failed. The vendor corrects and resubmits before the deadline; the new version replaces the old.

> **Confidentiality & no-conflict:** you released TND/2026/00101, so you cannot authorize or perform its bid opening. Commercial content is never discussed with technical evaluators.

**Final result:** a clean sealed set handed to the Bid Opener.

**Common mistake + recovery:** editing the submission deadline directly after release — the field is frozen and the change fails. Recovery: issue a formal addendum carrying the new (later) deadline; vendors acknowledge it.

### Example 2 — Event framework call-off

**Scenario facts:** a SoundStorm-style event. The Requester's event request covers site cleaning (under an active cleaning framework agreement) plus a fenced-off VIP deep-clean scope the agreement does not cover. The system splits execution: package 1 = framework call-off (cleaning), package 2 = RFQ (VIP scope). Event financial codes and an Operational Addendum apply because the request is event-context.

**Starting state:** package 1 completes as a call-off with **no tender and no Tender Administrator action** — call-offs skip competition only, never approvals, budget or audit. Package 2 creates tender TND/2026/00102 and your task.

**Actions (Tender Administrator):**
1. Open TND/2026/00102; note the event context. Check that a published Operational Addendum applies for this event and spend pool — if nothing specific is configured, the standard default applies. Release is blocked without one.
2. If the content set looks wrong, check **Addendum Applicability** / **Event Profiles**. Those settings shape CONTENT only; the event itself makes an addendum mandatory.
3. Write the criteria and template; invite 3 qualified cleaning vendors; attach the scope document from the category package.
4. **Approve Release** → **Release**. The vendors fill the typed Operational Addendum sections (shipping, crew, onsite, HSE, …) and their commercial cost sheets in the portal.
5. A vendor cannot meet the original deadline due to event-site access. You issue a formal addendum extending the deadline by 3 days. All vendors acknowledge.
6. Close at the (extended) deadline; bids are sealed.

**Context & route:** event context; the package split into call-off plus RFQ — coverage decides, not preference.

**Artifacts:** released event tender, the applied Operational Addendum, addendum #1 (deadline extension) with acknowledgements, sealed bids.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Strategy completion (2 packages) | Tender Administrator (pkg 2 only) | Tender Draft |
| Tender Administrator | Release (event addendum applies) | Vendors | Tender Released |
| Tender Administrator | Formal addendum — deadline extension | Vendors (acknowledgement mandatory) | Deadline moved later |
| System (automatic close) | Deadline close | Bid Opener | Tender Submissions Closed |

**Exception loop:** one vendor tries to submit without acknowledging the addendum — the system refuses until they acknowledge.

> **Confidentiality & no-conflict:** internal event rates are confidential — never shared with vendors or technical evaluators; the vendor's addendum captures facts, not internal costs. As the releaser, you stay out of the opening.

**Final result:** the call-off proceeds on package 1; competitive package 2 delivers sealed bids to evaluation.

**Common mistake + recovery:** assuming the spend pool decides WHETHER an addendum is needed. It only shapes the content — every event request needs one. If the wrong content set applied, fix the applicability settings (or accept the standard default). Never waive the addendum.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** stage production services estimated at SAR 3.4M, multi-package request. The value band resolves to RFP, and your site's route settings escalate governance (a committee is mandatory per the playbook). Tender TND/2026/00103, 5 invited vendors, technical and commercial committees, sealed envelopes, full award chain downstream.

**Starting state:** the request is in Tendering; the draft tender carries RFP lines generated from the requester lines.

**Actions (Tender Administrator):**
1. Write the full RFP: Standard Tender Scorecard criteria (technical and commercial both mandatory for RFP — release blocks otherwise), controlled documents from the category package, and a response template with strict envelope separation.
2. Check the RFP lines (sealed at release; vendors price them but cannot change them).
3. Invite 5 qualified vendors. One prospective bidder is unqualified — the system blocks the invitation; you ask the Buyer to run qualification instead.
4. **Approve Release**: goalposts frozen (minimum invitations, technical pass mark 70, weights 60/40). **Release**: the policy-floor check passes (RFP → full evaluation). The request moves to Bidding.
5. Bid window: 9 clarification questions published; 1 formal addendum (revised scope document plus a deadline extension); all 5 vendors acknowledge.
6. Support the committee constitution (**Constitute**, with the Chair): at least 3 voting members, conflict of interest declared by all, and the request's Requester barred from membership.
7. Close at the deadline: 4 sealed bids, 1 declined.
8. After the Chair's **Lock Technical**: 3 of 4 bidders score 70 or above. You press **Confirm Qualified** recording those 3 — the fourth bidder's commercial envelope will never be opened.

**Context & route:** corporate, high value, RFP by value band; the escalation comes from your site's settings, not personal discretion.

**Artifacts:** release fingerprint, sealed RFP lines, clarification log, addendum with acknowledgements, constituted committees, the recorded qualification confirmation.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Tender Administrator | Release (fingerprint, goalposts frozen) | Vendors | Released; request in Bidding |
| System / Tender Administrator | Close submissions | Committee (via Bid Opener) | Submissions Closed |
| Bid Opener | **Start Evaluation** | Evaluators | Tender in Evaluation |
| Committee Chair | Lock Technical | Tender Administrator | Technical locked |
| Tender Administrator | **Confirm Qualified** (3 of 4) | Bid Opener | Qualified set recorded |
| Bid Openers (two, different) | Authorize + Open Commercial | Committee / Buyer | Ranking → award chain |

**Exception loop:** mid-window, a material scope error is found. You do NOT edit released content; you issue a formal addendum with the corrected document and a deadline extension. Had the error been structural, the Head of Procurement's **Retender** would replace the tender with a governed successor.

> **Confidentiality & no-conflict:** four sealed commercial envelopes exist. You can see the submission rows but must never act on commercial content. Technical evaluators cannot see commercial content at all — the system hides it from them. As the releaser you are barred from the opening ceremony, and the two Bid Openers must be different people from each other and from you.

**Final result:** a ranked, governed evaluation feeding the award chain (propose → recommend → endorse → authority approval).

**Common mistake + recovery:** trying to press **Start Evaluation** yourself after close. That button is the Bid Opener's hand-off. The correct action is to confirm the file is complete and tell the Bid Opener; the system blocks you regardless.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Release blocked (message mentions TND-001) | Template not published / deadline in the past / no valid invitation / criteria weights not 100 / an envelope kind missing / no controlled document | Fix the named item; the message names the reason, the required action and the owner | Tender Administrator | Do not release "provisionally" via an admin |
| Release blocked (message mentions APR-001, "evaluation mode conflicts with mandatory policy controls") | The configured evaluation mode is weaker than the route's policy floor | Split the package, change the route, or get an authorized deviation; floors can be raised, never lowered | Tender Administrator + Buyer / Head of Procurement | Never lower the floor |
| Below minimum invitations | The market has fewer qualified vendors than the frozen minimum | Record the documented minimum-invitation exception (the Guardian is alerted); the Head of Procurement is notified | Tender Administrator → Head of Procurement | Never invite unqualified vendors to pad the count |
| Cannot invite a vendor (message mentions QUO-001) | The vendor is not qualified | Send the vendor to qualification (Buyer / vendor team); invite once qualified | Buyer | The qualification check |
| Cannot change the deadline or template after release | Those fields are frozen | Formal addendum (deadline extension only, later date); a template change means an addendum with a new version | Tender Administrator | Direct field edits |
| Duplicate tender refused | Only one active tender is allowed per case | Use the existing tender; for a fresh start, ask the Head of Procurement to **Retender** (replaces it with a successor) | Head of Procurement | Never cancel-and-recreate informally |
| A vendor cannot submit | Bidding is paused for clarification, or the vendor has not acknowledged an addendum | **Resume Bidding**; or the vendor acknowledges the addendum first | Tender Administrator / Vendor | Submission preconditions |
| Cannot close submissions | The catalogue-response option is on and vendors have not confirmed | Vendors confirm, or you record the audited waiver | Tender Administrator | Silent waivers |
| Weights deviation warning at release approval | Criteria weights differ from the governed 60/40 | Confirm your intent; the deviation alerts the Guardian — justify it or correct the weights | Tender Administrator | — |
| You are blocked from an opening action | You are recorded as this tender's releaser | Hand to the Bid Openers; never seek an admin workaround | Bid Opener | The no-conflict rule |

## J. Checklists and quick reference

**Start of task**
- [ ] Task claimed in My Role Workspace; tender opened from Tender Monitor
- [ ] Route, context (corporate/event) and value understood
- [ ] One active tender per case confirmed

**Before Release**
- [ ] Criteria: 100 per kind; technical and commercial both present (RFP/tender)
- [ ] Response template published; no price fields in the technical envelope
- [ ] Invitations meet the qualified minimum (or a documented exception)
- [ ] At least 1 controlled document; category package documents in place
- [ ] Event tender: an Operational Addendum applies (or the standard default)
- [ ] Deadline in the future; goalposts reviewed (pass mark 70, weights 60/40)

**Bid-window handoff**
- [ ] All clarifications answered and published (askers anonymous)
- [ ] All addenda issued and acknowledged
- [ ] Late and withdrawn bids correctly flagged; on-time bids sealed
- [ ] Confirm Qualified recorded after the technical lock
- [ ] Bid Opener notified — Start Evaluation is theirs

**Confidentiality / no-conflict**
- [ ] I never open bids on tenders I released
- [ ] Commercial content never shown or described to technical evaluators
- [ ] Question askers never identified
- [ ] Internal event rates never shared externally

**Status glossary (tender):** Draft → being written · Approved for Release → goalposts frozen · Released → bid window open · Clarification → submissions paused · Submissions Closed → bids sealed · Evaluation → with the committee · Awarded → outcome recorded · Superseded → replaced by a retender · Cancelled → terminated (Head of Procurement, with reason).

**Escalation (by role):** structural change / cancel / retender / restricted-vendor questions → Head of Procurement · sourcing-package or route questions → Procurement Buyer · scoring or committee questions → Committee Chair · opening ceremony → Bid Opener · suspected tampering or attempts to reach envelope content → Guardian.

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
