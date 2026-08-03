# BEAST PROC Role Guide — Business Approver & Department Head (DoA)

## A. Guide identity

- **Role:** Business Approver — the person who confirms a purchase request is a legitimate, correctly scoped business need — and the **Department Head acting under delegated approval authority** (who is allowed to approve at this value).
- **System group mapping:** your access role in the system is called **Business Approver**. An administrator assigns it. **Department heads have no access role of their own** — the system finds them per transaction from the HR department manager chain, when the approval rules say the department head must decide.
- **Audience:** budget-holding managers, department heads, and anyone named or pooled as a business-side approver.
- **Purpose:** how approval work reaches you, how to decide (approve / return / refuse / delegate), and what the system enforces regardless of what the screen shows.
- **Current-state:** as of **2026-08-02**. Where behavior depends on your site's settings, or is only planned, the guide says so in plain words.
- **Related roles / aliases:** "DoA approver", "business owner" (endorser of master-data and access requests; confirmer of PO completion), "line manager". Award-stage approval belongs to the [Award Approver](16_award_approver_committees.md); budget clearance to [FP&A](03_budget_approver_fpa.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. Its founding idea: **one controlled record carries a business need from request to closure** — through business approval, budget clearance, sourcing, tendering (RFQ for quotes, RFP for proposals, or a formal tender), evaluation, award, contract, purchase order (PO), delivery and closure. Every decision is taken in the system, checked by the system, and written to a permanent audit trail. Nothing binding happens by email.

The hub record is the **Purchase Request (PR)** — one per business need, one shared justification, multiple requirement lines, each with a mandatory spend pool and its own financial coding. Around it hang the buyer's sourcing case, tenders and sealed bids, committee evaluations, the award, the contract, the PO, receipts and the closure file. Requests come in two contexts — **corporate / Business Unit (BU)** and **event** (tied to a festival or event record) — and the context changes the intake requirements and can change the stage chain.

What makes the platform governable is that **routing and authority are settings, not code**: a workflow sets the stages; the **Approval Matrix** decides *who* must approve at each stage; **no-conflict rules** — the system never lets one person hold both sides of a sensitive step — block conflicts; route bands pick the buying method. Tasks with deadlines and in-app notifications move the work; the timeline and audit trail record it.

For you specifically, two design decisions define the job. First, **approval authority is not a stage** — there is no "DoA approval" box on the status bar. Authority is worked out *at approval time*: when a request enters an approval stage, the matrix finds the right approver(s) for that stage, value band, context and organisation unit — which may be a role pool, a named approver, or *the requester's department head*, discovered by walking up the department tree. Second, **the screen is only presentation; the system re-checks everything**: seeing an Approve button proves nothing — at the moment you decide, the system re-checks your authority against the matrix and re-runs the no-conflict rules (including "requesters never approve their own request"). A decision that fails these checks is refused.

Your approval is the first protected gate: nothing you approve can have been seen by no one — and nothing gets funded, sourced or ordered unless business review passed. Business Review, Budget Check and Award are **protected stages** — even the governed emergency fast-track cannot skip them.

Typical corporate lifecycle (Returned, Rejected and Cancelled are loop or exit states):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Business Approver & Department Head acts across the BEAST PROC journey](published/assets/figures/lifecycle_02.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Some routes skip steps (direct and framework routes pass through the tender stages without tender activity), and event requests can run a shorter chain if your site is set up that way.

## C. Role definition

- **Mission:** confirm the need is real, correctly scoped, correctly classified and correctly justified — before any money or market activity happens; exercise delegated authority honestly and only within your resolved scope.
- **Authority / decision rights:**
  - **Approve** or **Refuse** (return for correction) the approval requests routed to you at Business Review — and at any other stage or value band your site's Approval Matrix routes to you, including follow-on authority approvals by value band. Which stages and bands reach you is entirely a matter of your site's settings.
  - **Claim** a decision from a pool when the rule runs in single (claimable) mode.
  - **Delegate a single decision** via the per-decision wizard.
  - Endorse master-data requests (**"Business Owner: Endorse"**) and grant or revoke access requests.
  - Confirm PO completion (**"Confirm Completion"** on the PO record — a Business Approver or the requester, as business owner).
- **Required inputs:** the request's content (justification, lines, documents), the history of return instructions, the budget context shown on the form, the resolved chain (who else approves).
- **Outputs / evidence:** approval or refusal decisions with reasons; targeted-return instructions with flagged lines; endorsements; every decision audited.
- **Visibility:** Business Approver is a staff role — you see requests across the platform, and approval requests are readable by any internal user. Sealed bid content, evaluation scores and internal rate cards stay out of your reach unless you also hold those roles.
- **Restricted info / never-do:**
  - **Never approve your own request.** A built-in no-conflict rule blocks it at decision time, and the system also removes you from the approver list of your own requests in advance — two layers of the same protection.
  - Never approve on the basis of an email or verbal assurance — the evidence must be on the record.
  - Never share your login or decide "on behalf of" someone without a recorded delegation.
  - Never use returns to renegotiate scope informally — a return states named, correctable defects.
- **No-conflict boundaries:** the requester can never be the approver (blocked). If excluding the requester leaves nobody to decide, the decision **escalates automatically** to the configured escalation pools (default: administrators plus the Head of Procurement), with a Guardian-flagged audit entry — the requester stays excluded even then.
- **Handoffs:** upstream — Requester (submission, corrections). Downstream — Budget Approver / FP&A (Budget Check), then the Buyer. Refusals hand back to the Requester with instructions.
- **Delegation / backup — two distinct mechanisms:**
  1. **Standing DoA delegate:** a substitution with a date window, optionally limited to one department, applied whenever the rules resolve a *department head*. Set up in advance under Configuration → **"Standing DoA Delegates"**. Managed **only by the Head of Procurement or an admin**; you cannot delegate to yourself; a department-scoped delegate beats a global one; the request shows the delegation basis in plain text.
  2. **Per-decision delegation:** the *"Delegate this decision"* wizard on a specific approval — you hand one pending decision to a colleague.
  (Delegated *role assignments* also exist platform-wide and require a reason and an end date.)

## D. My work and navigation

How work reaches you:

1. **Approval requests** — when a request enters an approval stage, an approval request ("PR …" or *"DoA Authority — …"* for value-band follow-ons) is created for the resolved approvers. On the **request form** you see **"Claim Approval"**, **"Approve"** and **"Refuse"** buttons when a decision is claimable by you or waiting on you.
2. **Command Center** (menu "Command Center (ZHOME)") — the **"Waiting for My Approval"** button opens your pending decisions; **"My Open Tasks"** the rest.
3. **"My Role Workspace"** — stage tasks for your group, with **"Claim"** / **"Complete"** buttons. As seeded, the Submitted and Business Review stages are owned by the Business Approver group, with 16-hour deadlines — stage ownership and deadlines are your site's settings.
4. **"My Notifications"** — notices such as "Approval request opened", plus deadline warnings and escalations. Notices arrive in-app; whether they also go by email is a site setting.
5. **Menus:** "Purchase Requests (ZPR04)" for lookup. A department head who holds **no** access role at all receives the approval through the approvals layer, but their menu surface is minimal — we could not confirm the full end-to-end experience for such a user in the current system; sites typically also grant them the Business Approver role.

Finding a record: search "Purchase Requests (ZPR04)" by the request reference, or open the record straight from the notification or task. The request's approval-chain tracker shows every step live (✓ approved / ⏳ waiting / · upcoming).

> **Control note:** one seeded quirk — the hand-off button **"Start Business Review"** on the request form is only shown to the Buyer, Head of Procurement and admins, even though the Submitted stage task is owned by Business Approvers. If you cannot press it, the stage task or one of those roles moves the request into Business Review; your Approve/Refuse work is unaffected.


### What it looks like

![A request under way — the stage bar shows where it is; the journey panel shows each approval already given, by whom and when](published/assets/screens/pr_form.png)

*Screenshot — A request under way — the stage bar shows where it is; the journey panel shows each approval already given, by whom and when.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Submitted | Stage owned by the Business Approver group; intake triage | Move it to review (stage task; button caveat above) | Request complete enough to review | Stage advance | Business Approver (review) | — | 16 hours as seeded — a site setting |
| Business Review | **Approval stage (protected)** — the rules resolve me (role pool, named, or department head) | **Claim** (single mode) → **Approve** or **Refuse** | Need real? Scope right? Justification honest? Classification and pools right? Duplicates or splitting? Correct context (BU vs event)? | Decision + reason; targeted return instruction if refused | FP&A (Budget Check) | Refuse → Returned to the Requester with flagged lines | 16 hours as seeded; overdue decisions trigger escalation notices |
| Budget Check | Only if the rules route a **value-band follow-on** to me (for example, department head by value band) — it opens *within* the stage after FP&A's approval | Decide the authority request | Amount within my authority? Funding cleared? | Decision | Buyer (via Approved) | Refusal returns per your site's settings | Rule-driven |
| Sourcing → Evaluation | Observation only (unless the rules add me) | — | — | — | Buyer / Tender Admin | — | — |
| Award | Only if the rules name me for award-band approval (normally the Award Approver's guide) | Decide | Award basis + justification | Decision | Legal / PO | Return to the buyer | Rule-driven |
| Purchase Order / Delivery | PO completion confirmation (business-owner side) | **"Confirm Completion"** when the engagement is done | Delivered = ordered; the requester agrees | Completion confirmation | Closeout Approver | Non-conformance loops belong to the receiver | — |
| Returned | I triggered it | Re-review on resubmission | Only the flagged items changed? | Re-decision | — | — | — |
| Master/access requests | Endorsement queue | **"Business Owner: Endorse"** / **"Grant"** / **"Reject"** / **"Revoke"** | Legitimacy of the data or access change | Endorsement | FP&A (master data) / — | Reject | — |

Not applicable: budget clearance mechanics (FP&A), sourcing/tender/evaluation operations, PO issuance, receipts, closure. **Which approval stages and value bands reach you is entirely your site's Approval Matrix. All shipped rule templates start switched off; an approval stage with no active rule blocks — the system shows a message (it mentions APR-001) meaning no approver is configured yet.**

## F. Step-by-step operating guide

The controls in this section, at a glance:

![How the system finds the right approver from configuration at decision time](published/assets/figures/fig_approval_resolution.svg)

*Figure — How the system finds the right approver from configuration at decision time.*


### F1. Decide a business-review approval (Business Review)

1. **Trigger:** an "Approval request opened" notice, the "Waiting for My Approval" button, or a claimable decision visible on the request.
2. **Where:** open the request (from the notification, Command Center or the "Purchase Requests (ZPR04)" list).
3. **Claim if pooled:** in single (claimable) mode the rules resolved a pool — press **"Claim Approval"** so exactly one person owns the decision. In sequential mode you decide when your turn arrives. In parallel mode all resolved approvers decide independently. (Where a quorum is configured, the system currently runs it as parallel — a known limitation.)
4. **Review:** the business justification (once, at the top — reject "see lines" justifications); every line's spend pool and description; quantities against the stated need; context correctness (BU vs event — event requests must carry the Event and event documents); attached evidence; the return history; any vendor recommendations (suggestions only, never selections).
5. **Control checks before approving:**
   - Not your own request (the system enforces this — if it is yours, you will not be in the chain).
   - No sign of need-splitting to dodge a value band (several related small requests).
   - The scope matches what the department actually intends to buy.
6. **Act:** press **"Approve"** — the system re-checks your authority and the no-conflict rules **at this moment**, then advances the request. Or press **"Refuse"** → the wizard *"Refuse — return for correction"* → write the instruction, flag the specific lines, press **"Refuse and Return"**.
7. **System result:** Approve → the request advances to Budget Check and the parties are notified. Refuse → the request goes to Returned; the requester gets your flagged lines and instruction; on resubmission the same request resumes and the approval re-opens.
8. **Next owner:** FP&A (approve) or the Requester (refuse).
9. **Done when:** your decision and reason appear in the chain tracker and the audit trail.

### F2. Decide a value-band follow-on (department head)

1. **Trigger:** after the Budget Check stage approval, the rules open a second request titled *"DoA Authority — …"* **within the same stage** for the configured value band — resolved to you either as a named or pooled approver, or because you are the requester's **department head**. Band rules are your site's settings; none are active out of the box.
2. **How department-head resolution works:** the system takes the request's department and reads its manager. If that manager has no login, it **walks up the parent departments** until it finds one. A standing delegate in a matching window and department substitutes automatically, and the request displays the delegation basis. If no head can be found, the approval blocks with the no-approver-configured message (APR-001) until an administrator fixes the setup.
3. **Review:** the amount against your authority band; funding already cleared by FP&A; the business case still holds.
4. **Act:** **"Approve"** or **"Refuse"** exactly as in F1; the same re-checks apply.
5. **Done when:** the band decision is recorded; with no further band rules the request passes Approved (an automatic milestone) and moves on to Sourcing.

### F3. Delegate

1. **One decision:** on the pending approval, open *"Delegate this decision"*, pick the delegate, press **"Delegate"**. Use this when you are conflicted or briefly unavailable.
2. **A period (department heads):** ask the **Head of Procurement** to create a **Standing DoA Delegate** (Configuration → "Standing DoA Delegates"): delegator → delegate, optional department scope, date window. Delegating to yourself is refused; the substitution is automatic and visible on affected requests.
3. **Done when:** the delegate sees the decision; the audit shows the basis.

> **No-conflict note:** delegation never launders a conflict — a delegate who approves is still subject to every no-conflict rule, and delegating *to the requester* of the request would simply produce a blocked decision.

### F4. Handle a deadlock (requester exclusion)

1. **Trigger:** the only person the rules can resolve for a request *is* its requester (for example, a department head submitting their own request with a single-rule chain).
2. **What happens:** the system drops the requester, finds nobody left, and **escalates automatically** to the configured escalation pools (default: administrators plus the Head of Procurement), flagged to the Guardian.
3. **Your action:** if you are in the escalation pool, decide it like any approval (F1 checks). If you *are* the requester, do nothing — wait for the escalated decision.
4. **Done when:** the escalated approver decides; the audit shows the escalation.

### F5. Re-review a resubmission

1. **Trigger:** a request you returned comes back — the requester pressed **Submit** on the Returned record and the same request resumed at your stage; the approval re-opens.
2. **Where:** the same request (reference unchanged); the timeline shows the return and resume events.
3. **Review the delta:** check the flagged lines against your instruction — the requester should have changed *only* what was flagged. Broader changes mid-correction are a scope change and belong in an amendment, not a correction.
4. **Act:** **"Approve"** if the instruction is satisfied; **"Refuse and Return"** again, citing the original flagged lines, if it is not — do not approve "to move it along".
5. **Done when:** the resumed request advances (or returns again with a clear, cumulative instruction).

### F6. Endorse master-data and access requests

1. **Where:** the "Master Data Requests" / "Access Requests" menus.
2. Master data: review, press **"Business Owner: Endorse"** → it moves to FP&A mapping (**"FP&A: Approve Mapping"** → **"Publish Value"** happen on the finance side). Access: **"Grant"** / **"Reject"** / **"Revoke"**, with the business justification for the access.
3. **Control checks:** the requested value or access serves a real business purpose; access requests follow least privilege (grant the narrowest role that does the job); revoke promptly when the need ends.
4. **Done when:** the request shows its next state (FP&A review / granted), or rejected with a standalone reason.

### F7. Confirm PO completion

1. **Trigger:** deliveries are complete; the business owner must confirm before closure.
2. **Where:** the PO record → **"Confirm Completion"** (the system accepts it from a Business Approver or the request's requester).
3. **Check:** the requester agrees the engagement is genuinely complete; open non-conformances belong to the receiver's loop, not yours.
4. **Done when:** the completion confirmation is recorded; the Closeout Approver can close the file.

## G. Decision guide

**Approve / Return / Refuse at business review**

| Finding | Decision |
|---|---|
| Need real, scope and classification right, justification honest | **Approve** |
| Correctable defect (wrong quantity, missing document, vague justification, wrong pool) | **Refuse and Return** with flagged lines + a precise instruction |
| Need not legitimate / duplicate / against policy | **Refuse** with a reason that stands on its own (the request will land in Returned; the requester should not simply resubmit) |
| Suspected threshold-splitting | Return asking for consolidation; say so explicitly — patterns are audited |
| I know the vendor personally / conflict of interest | Delegate the decision; never decide while conflicted |

**Corporate vs event sanity check**

| Signal | Expect |
|---|---|
| Event context | Event set and locked; event documents attached; event coding present |
| Corporate context | Department key present; no event controls |
| Mixed (one request, two events) | Invalid — return it: one request = one Event |

**Budget interplay (what is yours vs FP&A's)**

| Situation | Owner |
|---|---|
| Justification, scope or classification doubt | You (business review) |
| No exact budget line / shortfall / coding issues | FP&A — approve on merit; funding gates separately at Budget Check |
| The requester asks you to "pre-clear budget" | Refuse — budget clearance is FP&A's exact-match process, and a no-conflict rule bars requesters from clearing their own budget regardless |

**Claim vs sequential vs parallel** — you don't choose: the rule's mode decides. If you see **"Claim Approval"**, claim before working the record so no one duplicates the review. If you claim and cannot finish, delegate the decision rather than sitting on it past the deadline.

**Master-data / access endorsement**

| Request | Endorse/Grant when | Reject when |
|---|---|---|
| New master-data value | The value is genuinely missing (not a near-duplicate) and business-justified | A published value already covers it; the naming would fragment reporting |
| Access grant | Narrowest role that does the job; time-bounded where possible | Convenience-driven breadth ("give me everything"); the requester's role already covers it |
| Access revoke | The need ended (role change, project end) — act promptly | — |

**Deadline discipline** — the seeded approval stages carry 16-hour deadlines on a Sunday–Thursday working calendar; overdue decisions trigger warning and escalation notices. Your site's settings decide the exact deadlines. Treat a breach as a signal to claim, decide or delegate — never to shortcut the review.

## H. Worked examples

*(All examples are fictional.)*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a Marketing requester submits a corporate request for 40 branded jackets (fictional value in a mid RFQ band). You are the Marketing department head, resolved by the rules as the business-review approver because you head the requester's department. **Starting state:** request in Business Review, decision pending on you.

1. The notice arrives; "Waiting for My Approval" shows 1.
2. Open the request: one justification, one catalogue line under the Merchandising pool, spec attached.
3. Checks: quantity 40 vs headcount — plausible after the requester's earlier correction; no related requests suggesting splitting; corporate context with the department key set.
4. **"Approve"** — the system re-checks your authority for this stage, band and context, confirms you are not the requester, then advances the request to Budget Check.
5. FP&A clears funding; a configured value-band rule resolves your department chain again — this time your standing delegate decides (you are on leave; the Head of Procurement set a two-week standing delegate scoped to Marketing). The request displays the delegation basis. (Band rules are your site's settings.)
6. The request passes Approved automatically and proceeds to Sourcing (RFQ — a request for quotes).

**Exception loop:** on the first pass you found the justification said only "needed for Q4" — you pressed **"Refuse and Return"**, flagged the line, wrote "state business purpose and headcount basis"; the requester corrected and resubmitted; the same approval re-opened.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Submit | Business Approver (you) | Business Review |
| You | Refuse and Return (instruction) | Requester | Returned |
| Requester | Corrected justification | You | Business Review |
| You | Approve | FP&A | Budget Check |
| Standing delegate | Value-band approval | Buyer | Approved → Sourcing |

**Confidentiality and no-conflict rules:** you never see the eventual RFQ quotes; your delegate could not have been the requester. **Common mistake:** approving with a private note "reduce to 30 later" — approvals are unconditional; the correct move is a return stating the required quantity change.

### Example 2 — Event framework call-off

**Scenario facts:** an ops coordinator on the fictional "Desert Lights" festival submits an event request for cleaning services under an active cleaning framework agreement (MSA — a standing contract ordered against by call-offs). You are the Events department Business Approver. **Starting state:** Business Review, claimable pool decision.

1. Press **"Claim Approval"** — the pool decision becomes yours alone.
2. Review the event specifics: Event set and locked (started from the Event page); four sourcing-pack documents attached; the covered line shows its coverage status worked out by the system; quantities match the event run-of-show.
3. Check that the call-off shortcut changes nothing about *your* gate: a framework call-off skips **competition only** — business approval, budget, approval authority, vendor eligibility, PO authority and audit all still run.
4. **"Approve"**; FP&A clears the event-coded lines; the buyer executes the call-off.
5. The event workflow on your site runs a shorter stage chain (no tendering stages) — so the status bar differs from corporate requests. Your site's settings decide this.
6. After the event, you (or the requester) record **"Confirm Completion"** on the PO record; closure follows.

**Exception loop:** one line exceeds the framework's remaining headroom → it is flagged *MSA coverage exception — Procurement review required*; the buyer splits it into a competitive package. The changed execution does **not** reopen your approval — your gate covered the need, not the route. Had the requester changed scope, an amendment would have returned it to you.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Event request + event documents | You (claimed) | Business Review |
| You | Approve | FP&A | Budget Check |
| FP&A | Per-line clearance | Buyer | Funded |
| Buyer | Call-off + split package for the excess line | PO Issuer | Executing |
| You / Requester | Confirm Completion | Closeout Approver | Toward Closed |

**Confidentiality and no-conflict rules:** internal event rate cards are confidential — your role gives no access to them. Claiming prevents duplicate decisions but does not widen your authority. **Common mistake:** treating "it's under MSA" as a reason to rubber-stamp — coverage is worked out by the system and can still be wrong for the *need*; you still validate quantities and legitimacy.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a high-value multi-line AV production request (fictional multi-million SAR band) from the Production department. The department manager position is vacant. You are the *parent* division head. **Starting state:** Business Review pending.

1. The rule for this band asks for the requester's department head. The Production department's manager slot is empty, so the system **walks up to your division** — the decision lands on you, with the walk-up shown in the chain.
2. Review the multi-line scope: three lines across staging, audio and lighting pools; one free-text line with a proper brief; one justification. You return it once for a missing technical brief on the free-text line (flagged, instructed); it comes back corrected.
3. **"Approve"**. FP&A clears line by line (one governed transfer on their side). A configured high-band follow-on approval then opens *within* Budget Check — resolved to a senior authority pool per your site's rules.
4. Sourcing escalates the route to RFP/Tender; execution splits into packages. Tender, sealed bids, committee evaluation and dual-control opening run without you.
5. The award is endorsed and goes to the Award approval stage — the **Award Approver** band decides there (not you, unless the rules name you; see the [Award Approver guide](16_award_approver_committees.md)).
6. Contract signature (Legal), PO issuance, delivery milestones; at the end the business owner confirms completion.

**Exception loop (deadlock):** midway, the *requester himself* is promoted into your vacant division-head seat while his own request is in flight. On the next resolution, he is excluded (a requester can never approve their own request), nobody is left, and the decision **escalates automatically** to the escalation pool (Head of Procurement plus administrators), flagged to the Guardian. The escalated approver decides; nobody overrides the exclusion.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Multi-line request + briefs | You (via department-head walk-up) | Business Review |
| You | Return (missing brief) → Approve | FP&A | Budget Check |
| Rules | Value-band follow-on | Senior authority pool | Within Budget Check |
| System | Requester-exclusion deadlock | Escalation pool (Guardian-flagged) | Decision escalated |
| Buyer → Committees → Award Approver | RFP → award chain | Legal → PO Issuer | Contract → Purchase Order |

**Confidentiality and no-conflict rules:** you never see bid prices or scores; the promoted requester never regains approval power over his own request at any step. **Common mistake:** "I'll just approve it from his account since he's my report" — never; the recovery for a wrongly entered decision is escalation to the Head of Procurement or admin with the audit trail intact, not account sharing.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Request stuck entering Business Review with a message mentioning APR-001 | No active approval rule for this stage, band and context (all templates ship switched off) | An admin or the Head of Procurement activates or adds the rule | Head of Procurement / Admin | Never advance the stage manually |
| Approve refused with a no-conflict error | You are the requester (or the decision resolved to the requester) | Let the automatic escalation route it; a different authority decides | Approval engine | Second accounts, "on-behalf" approvals |
| Approve refused despite the visible button | The decision-time re-check failed (your authority changed, a delegation expired) | Re-check your resolved authority; ask the Head of Procurement to fix the rule or delegation | You / Head of Procurement | Asking an admin to force the stage |
| APR-001 "no resolvable department head" | The department manager chain is empty, or the manager has no login | HR or an admin fixes the department's manager, or a standing delegate is set | Admin / Head of Procurement | Guessing an approver |
| Decision sat past the deadline | Unclaimed pool decision or absence | Claim or delegate; use a standing delegate for planned absence | You | Ignoring escalation notices |
| Requester resubmitted without fixing | Return instruction unread | Refuse again, citing the original flagged lines | You | Approving "to move it along" |
| I can't press "Start Business Review" | The button is shown only to Buyer/Head of Procurement/admin, despite the stage task | Work via the stage task; flag the gating to the admin | Admin | — |
| Delegation to a conflicted person | The delegate is the requester or conflicted | The system blocks the requester case; otherwise revoke and re-delegate | You / Head of Procurement | — |
| Asked to approve by email "urgently" | A bypass attempt | Decline; point to the request; emergencies go through the governed fast-track (which still cannot skip your protected stage) | You | Email approvals |

## J. Checklists and quick reference

**Start-of-task**
- [ ] Decision claimed (single mode) or my turn confirmed (sequential)
- [ ] I am not the requester and have no undeclared conflict
- [ ] Return history read

**Before Approve**
- [ ] Justification stands alone, once, at the top
- [ ] Every line: correct spend pool, sane quantity, need date
- [ ] Context correct (BU key vs Event + event documents)
- [ ] No splitting pattern across related requests
- [ ] Evidence attached where claimed

**Before Refuse/Return**
- [ ] Instruction states exactly what to fix
- [ ] Defective lines flagged individually
- [ ] Reason recorded (mandatory)

**Handoff**
- [ ] Decision visible in the chain tracker
- [ ] Requester notified (return) or FP&A next (approve)

**Confidentiality / no-conflict**
- [ ] No decision on my own or a conflicted request
- [ ] Delegation recorded in the system (wizard or standing delegate)
- [ ] Nothing decided or promised outside the system

**Status glossary (approver subset):** Submitted — intake · Business Review — **my protected gate** · Budget Check — FP&A, plus a possible value-band follow-on · Approved — automatic milestone · Award — award-band approval (per your site's rules) · Returned — requester correcting · Rejected — refused terminally.

**Escalation (by role):** rule or configuration gaps → the Head of Procurement, then the System Administrator. Deadlocks → automatic (escalation pool). Conflicts of interest → delegate and inform the Head of Procurement. Suspected fraud or splitting → the Guardian.

**Links:** [Requester](01_requester.md) · [Budget Approver (FP&A)](03_budget_approver_fpa.md) · [Head of Procurement](06_head_of_procurement.md) · [Award Approver & Committees](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
