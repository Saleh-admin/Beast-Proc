# BEAST PROC Role Guide — Business Approver & Department Head (DoA)

## A. Guide identity

- **Role:** Business Approver — the person who confirms a purchase request is a legitimate, correctly scoped business need — and the **Department Head acting under the Delegation of Authority (DoA)**.
- **System group mapping:** `beast_proc_core.group_role_business_approver` (implies `beast_proc_core.group_beast_user`). **Department heads have no group of their own** — they are resolved per transaction by the Approval Matrix (`approver_source = 'department_head'`) from the HR department manager chain. **[Current]**
- **Audience:** budget-holding managers, department heads, and anyone named or pooled as a business-side approver.
- **Purpose:** how approval work reaches you, how to decide (approve / return / refuse / delegate), and what the engine enforces regardless of what the screen shows.
- **Current-state:** as of **2026-08-02**, `additional-changes` branch build. Behavior tags: **[Current]** / **[Configuration-dependent]** / **[Planned]** / **[Not evidenced]**.
- **Related roles / aliases:** "DoA approver", "business owner" (endorser of master-data and access requests; confirmer of PO completion), "line manager". Award-stage approval belongs to the [Award Approver](16_award_approver_committees.md); budget clearance to [FP&A](03_budget_approver_fpa.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform, built on Odoo. Its founding idea: **one controlled record carries a business need from request to closure** — through business approval, budget clearance, sourcing, tendering (RFQ/RFP/Tender), evaluation, award, contract, purchase order (PO), delivery and closeout. Every decision is taken in-system, validated server-side, and written to an append-only audit trail; nothing binding happens by email.

The hub record is the **Purchase Request (PR)** — one per business need, one shared justification, multiple requirement lines each carrying a mandatory spend pool and its own financial coding. Around it hang the buyer's sourcing case, tenders and sealed bids, committee evaluations, the award, the contract, the PO, receipts and the closure file. Requests come in two contexts — **corporate / Business Unit (BU)** and **event** (tied to a festival or event record) — and the context changes intake requirements and can change the stage chain. **[Current]**

What makes the platform governable is that **routing and authority are configuration, not code**: a workflow definition sets the stages; the **Approval Matrix** decides *who* must approve at each approval stage; **Segregation of Duties (SoD)** rules block conflicts; sourcing route bands pick the method. Tasks with SLAs and in-app notifications move the work; the timeline and audit trail record it.

For you specifically, two design decisions define the job. First, **DoA is not a stage** — there is no "DoA approval" box on the status bar. Authority is resolved *at approval time*: when a PR enters an approval stage, the matrix resolves the right approver(s) for that stage, value band, context and organisation unit — which may be a role pool, a named approver, or *the requester's department head*, discovered by walking up the department tree. **[Current]** Second, **the app is UX; the engine re-validates**: seeing an Approve button proves nothing — at the moment you decide, the engine re-checks your authority against the matrix and re-runs SoD (including "requesters never approve their own request"). A decision that fails re-validation is refused server-side. **[Current]**

Your approval is the first protected gate: nothing you approve can have been seen by no one — and nothing gets funded, sourced or ordered unless business review passed. The stages `business_review`, `budget_check` and `awarded` are **protected** — even the governed emergency fast-track cannot skip them. **[Current]**

Typical corporate lifecycle strip **[Current]** (`returned`, `rejected`, `cancelled` are loop/exit states):

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

Route-dependent skips apply (direct/framework routes pass through the tender stages), and event-context PRs can run a shorter configured chain. **[Configuration-dependent]**

## C. Role definition

- **Mission:** confirm the need is real, correctly scoped, correctly classified and correctly justified — before any money or market activity happens; exercise delegated authority honestly and only within your resolved scope.
- **Authority / decision rights:**
  - **Approve** or **Refuse** (return for correction) the approval requests resolved to you at `business_review` — and at any other stage/band the matrix routes to you, including DoA band follow-on approvals. **[Configuration-dependent]** (which stages/bands reach you is entirely matrix configuration)
  - **Claim** a decision from a pool when the matrix row runs in single (claimable) mode. **[Current]**
  - **Delegate a single decision** via the per-decision wizard. **[Current]**
  - Endorse master-data requests (**"Business Owner: Endorse"**) and grant/revoke access requests. **[Current]**
  - Confirm PO completion (**"Confirm Completion"** on the PO control — Business Approver or the requester as business owner). **[Current]**
- **Required inputs:** the PR content (justification, lines, documents), the return instructions history, budget context shown on the form, the resolved chain (who else approves).
- **Outputs / evidence:** approval/refusal decisions with reasons; targeted-return instructions with flagged lines; endorsements; every decision audited.
- **Visibility:** Business Approver is a staff role — you see PRs across the platform (staff record rule), and approval requests fronted to BEAST are readable by any internal BEAST user. **[Current]** Sealed bid content, evaluation scores and internal rate cards remain outside your reach unless you also hold those roles.
- **Restricted info / never-do:**
  - **Never approve your own request.** SOD-01 and the `SOD-REQ-APPROVE` guard block it at decision time; the resolver also removes you from the approver set of your own PRs in advance (defence in depth). **[Current]**
  - Never approve on the basis of an email or verbal assurance — the evidence must be on the record.
  - Never share your login or decide "on behalf of" someone without a recorded delegation.
  - Never use returns to renegotiate scope informally — a return states named, correctable defects.
- **SoD boundaries:** requester ≠ approver (blocked); if excluding the requester empties the approver set, the decision **escalates automatically** to configured escalation pools (default: administrators + Head of Procurement) with a guardian-flagged audit — the requester stays excluded even then. **[Current]**
- **Handoffs:** upstream — Requester (submission, corrections). Downstream — Budget Approver/FP&A (`budget_check`), then the Buyer. Refusals hand back to the Requester with instructions.
- **Delegation / backup — two distinct mechanisms:**
  1. **Standing DoA delegate** (`beast.doa.delegate`): a windowed, optionally department-scoped substitution applied when the matrix resolves a *department head* — set up in advance under Configuration → **"Standing DoA Delegates"**. Managed **only by the Head of Procurement or admin**; self-delegation is blocked; department-scoped rows beat global ones; the PR shows the delegation basis in plain text. **[Current]**
  2. **Per-decision delegation**: the *"Delegate this decision"* wizard on a specific approval — you hand one pending decision to a colleague. **[Current]**
  (Delegated *role assignments* also exist platform-wide and require a reason and end date. **[Current]**)

## D. My work and navigation

How work reaches you:

1. **Approval requests** — when a PR enters an approval stage, an approval request ("PR …" or *"DoA Authority — …"* for band follow-ons) is created for the resolved approvers. On the **PR form** you see **"Claim Approval"**, **"Approve"** and **"Refuse"** buttons when a decision is claimable by you or pending on you. **[Current]**
2. **Command Center** (menu "Command Center (ZHOME)") — KPI button **"Waiting for My Approval"** opens your pending decisions; **"My Open Tasks"** the rest. **[Current]**
3. **"My Role Workspace"** — stage tasks for the owner group (the seeded `submitted` and `business_review` stages are owned by the Business Approver group, with 16-hour SLAs) with **"Claim"** / **"Complete"**. **[Configuration-dependent]** (stage ownership and SLAs are workflow data)
4. **"My Notifications"** — NTF-102 *"Approval request opened — notify approvers"*, SLA warnings/escalations (NTF-120/121). In-app by default; email is a site configuration. **[Configuration-dependent]**
5. **Menus:** "Purchase Requests (ZPR04)" for lookup. Department heads who hold **no** BEAST role group receive the approval through the approvals layer; their BEAST menu surface is minimal — how a group-less department head experiences the UI end-to-end is **[Not evidenced]**; sites typically also grant Business Approver.

Finding a record: search ZPR04 by PR reference; or open the record straight from the notification/task. The PR's approval-chain tracker shows every step live (✓ approved / ⏳ waiting / · upcoming).

> **Control note:** one seeded quirk — the hand-off button **"Start Business Review"** on the PR form is view-gated to Buyer/Head of Procurement/admin, even though the `submitted` stage task is owned by Business Approvers. If you cannot press it, the stage task or one of those roles moves the PR into `business_review`; your Approve/Refuse work is unaffected. **[Current]** (finding — see coverage report)

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `submitted` | Stage owned by Business Approver group; intake triage | Move to review (stage task; button gating caveat above) | PR is complete enough to review | Stage advance | Business Approver (review) | — | 16h seeded **[Configuration-dependent]** |
| `business_review` | **Approval stage (protected)** — matrix resolves me (role pool, named, or department head) | **Claim** (single mode) → **Approve** or **Refuse** | Need real? scope right? justification honest? classification/pools right? duplicates/splitting? correct context (BU vs event)? | Decision + reason; targeted return instruction if refused | FP&A (`budget_check`) | Refuse → `returned` to Requester with flagged lines | 16h seeded; overdue → SLA escalation notices |
| `budget_check` | Only if the matrix routes a **DoA band follow-on** to me (e.g. department head by value band) — opens *within* the stage after FP&A's approval | Decide the DoA Authority request | Amount within my authority? funding cleared? | Decision | Buyer (via `approved`) | Refusal returns per configuration | matrix-driven |
| `sourcing` → `evaluation` | Observation only (unless matrix adds me) | — | — | — | Buyer/Tender Admin | — | — |
| `awarded` | Only if the matrix names me for award-band approval (normally the Award Approver's guide) | Decide | Award basis + justification | Decision | Legal / PO | Return to buyer | matrix-driven |
| `po_issued`/`delivered` | PO completion confirmation (business owner side) | **"Confirm Completion"** when the engagement is done | Delivered = ordered; requester agrees | Completion confirmation | Closeout Approver | NCR loops are the receiver's | — |
| `returned` | I triggered it | Re-review on resubmission | Only flagged items changed? | Re-decision | — | — | — |
| Master/access requests | Endorsement queue | **"Business Owner: Endorse"** / **"Grant"** / **"Reject"** / **"Revoke"** | Legitimacy of the data/access change | Endorsement | FP&A (master data) / — | Reject | — |

Not applicable: budget clearance mechanics (FP&A), sourcing/tender/evaluation operations, PO issuance, receipts, closure. **Which approval stages and value bands reach you is 100% Approval Matrix configuration — all shipped matrix template rows are inactive until a site activates them; an approval stage with no active row blocks with APR-001 until configured. [Configuration-dependent]**

## F. Step-by-step operating guide

### F1. Decide a business-review approval (`business_review`)

1. **Trigger:** NTF-102 notification, "Waiting for My Approval" KPI, or a claimable decision visible on the PR.
2. **Where:** open the PR (from the notification, Command Center or ZPR04).
3. **Claim if pooled:** in single (claimable) mode the matrix resolved a pool — press **"Claim Approval"** so exactly one person owns the decision. In sequential mode you decide when your turn arrives; in parallel/quorum mode all resolved approvers decide independently. **[Current]** (quorum is enforced as parallel — a documented engine limitation)
4. **Review:** the business justification (once, on the header — reject "see lines" justifications); every line's spend pool and description; quantities vs the stated need; context correctness (BU vs event — event PRs must carry the Event and event documents); attached evidence; the return history; any vendor recommendations (these are suggestions only, never selections).
5. **Control checks before approving:**
   - Not your own request (the engine enforces this — if it is yours, you will not be in the chain).
   - No sign of need-splitting to dodge a band (multiple related small PRs).
   - Scope matches what the department actually intends to buy.
6. **Act:** **"Approve"** — the engine re-validates your matrix authority and SoD **at this moment**, then advances the PR; or **"Refuse"** → wizard *"Refuse — return for correction"* → write the instruction, flag the specific lines, press **"Refuse and Return"**. **[Current]**
7. **System result:** Approve → PR advances to `budget_check`; NTF-103 to the parties. Refuse → PR state `returned`, requester gets NTF-104/NTF-105 with your flagged lines and instruction; on resubmission the same instance resumes and the approval re-opens.
8. **Next owner:** FP&A (approve) or Requester (refuse).
9. **Done when:** your decision and reason appear in the chain tracker and audit trail.

### F2. Decide a DoA band follow-on (department head)

1. **Trigger:** after the `budget_check` stage approval, the matrix opens a second request titled *"DoA Authority — …"* **within the same stage** for the configured band — resolved to you either as a named/pooled approver or because you are the requester's **department head**. **[Configuration-dependent]** (band rows are matrix data; none are active out of the box)
2. **How department-head resolution works:** the engine takes the requesting PR's department and reads its manager; if that manager has no login, it **walks up parent departments** until it finds one; a standing DoA delegate in a matching window/department substitutes automatically and the PR displays the delegation basis. No resolvable head → the approval blocks with APR-001 until configuration is fixed. **[Current]**
3. **Review:** amount vs your authority band; funding already cleared by FP&A; the business case still holds.
4. **Act:** **"Approve"** / **"Refuse"** exactly as F1; re-validation applies.
5. **Done when:** the band decision is recorded; with no further band rows the PR advances to `approved` (a pass-through milestone) and on to `sourcing`.

### F3. Delegate

1. **One decision:** on the pending approval, open *"Delegate this decision"*, pick the delegate, press **"Delegate"**. Use when you are conflicted or briefly unavailable. **[Current]**
2. **A period (department heads):** ask the **Head of Procurement** to create a **Standing DoA Delegate** (Configuration → "Standing DoA Delegates"): delegator → delegate, optional department scope, date window. Self-delegation is refused; the substitution is automatic and visible on affected PRs. **[Current]**
3. **Done when:** the delegate sees the decision; the audit shows the basis.

> **SoD:** delegation never launders a conflict — a delegate approving is still subject to every SoD rule, and delegating *to the requester* of the PR would simply produce a blocked decision.

### F4. Handle a deadlock (requester-exclusion)

1. **Trigger:** the only resolvable approver for a PR *is* its requester (e.g. a department head submitting their own request with a single-row chain).
2. **What happens:** the engine drops the requester, finds the set empty, and **escalates automatically** to the configured escalation pools (default administrators + Head of Procurement), guardian-flagged. **[Current]**
3. **Your action:** if you are in the escalation pool, decide it like any approval (F1 checks). If you *are* the requester, do nothing — wait for the escalated decision.
4. **Done when:** the escalated approver decides; the audit shows the escalation event.

### F5. Re-review a resubmission

1. **Trigger:** a PR you returned comes back — the requester pressed **Submit** on the `returned` record and the same workflow instance resumed at your stage; the approval re-opens.
2. **Where:** the same PR (reference unchanged); the timeline shows the return and resume events.
3. **Review the delta:** check the flagged lines against your instruction — the requester should have changed *only* what was flagged. Broader changes mid-correction are a scope change and belong in an amendment, not a correction.
4. **Act:** **"Approve"** if the instruction is satisfied; **"Refuse and Return"** again, citing the original flagged lines, if it is not — do not approve "to move it along".
5. **Done when:** the resumed instance advances (or returns again with a clear, cumulative instruction).

### F6. Endorse master-data and access requests

1. **Where:** "Master Data Requests" / "Access Requests" menus.
2. Master data: review, press **"Business Owner: Endorse"** → moves to FP&A mapping (**"FP&A: Approve Mapping"** → **"Publish Value"** happen on the finance side). Access: **"Grant"** / **"Reject"** / **"Revoke"** with the business justification for the access. **[Current]**
3. **Control checks:** the requested value/access serves a real business purpose; access requests follow least-privilege (grant the narrowest role that does the job); revoke promptly when the need ends.
4. **Done when:** the request shows the next state (`fpa_review` / `granted`), or `rejected` with a standalone reason.

### F7. Confirm PO completion

1. **Trigger:** deliveries are complete; the business owner must confirm before closure.
2. **Where:** the PO control form → **"Confirm Completion"** (Business Approver or the PR's requester are authorized server-side). **[Current]**
3. **Check:** the requester agrees the engagement is genuinely complete; open non-conformances belong to the receiver's loop, not yours.
4. **Done when:** completion confirmation is recorded; the Closeout Approver can close the file.

## G. Decision guide

**Approve / Return / Refuse at business review**

| Finding | Decision |
|---|---|
| Need real, scope and classification right, justification honest | **Approve** |
| Correctable defect (wrong qty, missing doc, vague justification, wrong pool) | **Refuse and Return** with flagged lines + precise instruction |
| Need not legitimate / duplicate / policy-contrary | **Refuse** with a reason that stands on its own (the request will land `returned`; the requester should not simply resubmit) |
| Suspected threshold-splitting | Return asking for consolidation; mention it explicitly — patterns are audited |
| I know the vendor personally / conflict of interest | Delegate the decision; never decide conflicted |

**Corporate vs event sanity check**

| Signal | Expect |
|---|---|
| Event context | Event set and locked; event documents attached; event dimension present |
| Corporate context | Department/org key present; no event controls |
| Mixed (one PR, two events) | Invalid — return: one PR = one Event |

**Budget interplay (what is yours vs FP&A's)**

| Situation | Owner |
|---|---|
| Justification/scope/classification doubt | You (business review) |
| No exact budget line / shortfall / signature issues | FP&A — approve on merit; funding gates independently at `budget_check` |
| Requester asks you to "pre-clear budget" | Refuse — budget clearance is FP&A's exact-signature process, and SOD-08 bars requesters from self-clearing regardless |

**Claim vs sequential vs parallel** — you don't choose: the matrix row's mode decides. If you see **"Claim Approval"**, claim before working the record so no one duplicates the review. If you claim and cannot finish, delegate the decision rather than sitting on it past SLA.

**Master-data / access endorsement**

| Request | Endorse/Grant when | Reject when |
|---|---|---|
| New master-data value | The value is genuinely missing (not a near-duplicate) and business-justified | A published value already covers it; the naming would fragment reporting |
| Access grant | Narrowest role that does the job; time-bounded where possible | Convenience-driven breadth ("give me everything"); the requester's role already covers it |
| Access revoke | The need ended (role change, project end) — act promptly | — |

**SLA discipline** — the seeded approval stages carry 16-hour SLAs on a Sunday–Thursday working calendar; overdue decisions trigger SLA warning and escalation notifications (NTF-120/121). **[Configuration-dependent]** Treat an SLA breach as a signal to claim, decide or delegate — never to shortcut the review.

## H. Worked examples

*(All examples are fictional.)*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a Marketing requester submits a corporate PR for 40 branded jackets (fictional value in a mid RFQ band). You are the Marketing department head, resolved by the matrix as the business-review approver via `department_head`. **Starting state:** PR in `business_review`, decision pending on you.

1. NTF-102 arrives; "Waiting for My Approval" shows 1.
2. Open the PR: one justification, one catalogue line under the Merchandising pool, spec attached.
3. Checks: quantity 40 vs headcount — plausible after the requester's earlier correction; no related PRs suggesting splitting; corporate context with department key set.
4. **"Approve"** — the engine re-validates your authority for this stage/band/context and confirms you are not the requester, then advances the PR to `budget_check`.
5. FP&A clears funding; a configured DoA band row for this value resolves your department chain again — this time your standing delegate decides (you are on leave; the Head of Procurement set a two-week standing delegate scoped to Marketing). The PR displays the delegation basis. **[Configuration-dependent]** (band rows)
6. The PR passes `approved` automatically and proceeds to sourcing (RFQ).

**Exception loop:** on first pass you found the justification said only "needed for Q4" — you pressed **"Refuse and Return"**, flagged the line, wrote "state business purpose and headcount basis"; the requester corrected and resubmitted; the same approval re-opened.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Submit | Business Approver (you) | `business_review` |
| You | Refuse and Return (instruction) | Requester | `returned` |
| Requester | Corrected justification | You | `business_review` |
| You | Approve | FP&A | `budget_check` |
| Standing delegate | DoA band approval | Buyer | `approved` → `sourcing` |

**Confidentiality & SoD:** you never see the eventual RFQ quotes; your delegate could not have been the requester. **Common mistake:** approving with a private note "reduce to 30 later" — approvals are unconditional; correct recovery is a return stating the required quantity change.

### Example 2 — Event framework call-off

**Scenario facts:** an ops coordinator on the fictional "Desert Lights" festival submits an event PR for cleaning services under an active cleaning MSA. You are the Events department Business Approver. **Starting state:** `business_review`, claimable pool decision.

1. Press **"Claim Approval"** — the pool decision becomes yours alone.
2. Review event specifics: Event set and locked (started from the Event page); four sourcing-pack documents attached; the covered line shows computed MSA coverage; quantities match the event run-of-show.
3. Check that the call-off shortcut changes nothing about *your* gate: a framework call-off skips **competition only** — business approval, budget, DoA, vendor eligibility, PO authority and audit all still run. **[Current]**
4. **"Approve"**; FP&A clears the event-dimensioned lines; the buyer executes the call-off.
5. The event workflow on your site runs a shorter stage chain (no tendering stages) — the status bar differs from corporate PRs. **[Configuration-dependent]**
6. After the event, you (or the requester) record **"Confirm Completion"** on the PO control; closure follows.

**Exception loop:** one line exceeds the MSA ceiling headroom → flagged *MSA coverage exception — Procurement review required*; the buyer splits it into a competitive package. The changed execution does **not** reopen your approval — your gate covered the need, not the route; had the requester changed scope, an amendment would have returned it to you.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Event PR + event docs | You (claimed) | `business_review` |
| You | Approve | FP&A | `budget_check` |
| FP&A | Per-line clearance | Buyer | funded |
| Buyer | Call-off + split package for excess line | PO Issuer | executing |
| You / Requester | Confirm Completion | Closeout Approver | toward `closed` |

**Confidentiality & SoD:** internal event rate cards are confidential — your role gives no access to Event Operational Pricelists. Claiming prevents duplicate decisions but does not widen your authority. **Common mistake:** treating "it's under MSA" as a reason to rubber-stamp — coverage is computed and can be wrong for the *need*; you still validate quantities and legitimacy.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a high-value multi-line AV production PR (fictional SAR multi-million band) from the Production department. The department manager position is vacant. You are the *parent* division head. **Starting state:** `business_review` pending.

1. The matrix row for this band uses `approver_source='department_head'`. The Production department's manager slot is empty, so the resolver **walks up to your division** — the decision lands on you with the walk shown in the chain. **[Current]**
2. Review the multi-line scope: three lines across staging/audio/lighting pools; one free-text line with a proper brief; justification once. You return once for a missing technical brief on the free-text line (flagged, instructed); it comes back corrected.
3. **"Approve"**. FP&A clears per line (one governed transfer on their side). A configured high-band DoA follow-on then opens *within* `budget_check` — resolved to a senior authority pool per the matrix. **[Configuration-dependent]**
4. Sourcing escalates the route to RFP/Tender; execution splits into packages. Tender, sealed bids, committee evaluation and dual-control opening run without you.
5. The award is endorsed and goes to the `awarded` approval stage — the **Award Approver** band decides there (not you, unless the matrix names you; see [16_award_approver_committees.md](16_award_approver_committees.md)).
6. Contract signature (Legal), PO issuance, delivery milestones; at the end the business owner confirms completion.

**Exception loop (deadlock):** midway, the *requester himself* is promoted into your vacant division-head seat while his own PR is in flight. On the next approval resolution, he is excluded (requester ≠ approver), the set is empty, and the decision **auto-escalates** to the escalation pool (Head of Procurement + administrators), guardian-flagged. The escalated approver decides; nobody overrides the exclusion. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Multi-line PR + briefs | You (via dept-head walk-up) | `business_review` |
| You | Return (missing brief) → Approve | FP&A | `budget_check` |
| Matrix | DoA band follow-on | Senior authority pool | within `budget_check` |
| Engine | Requester-exclusion deadlock | Escalation pool (guardian-flagged) | decision escalated |
| Buyer → Committees → Award Approver | RFP → award chain | Legal → PO Issuer | `contracted` → `po_issued` |

**Confidentiality & SoD:** you never see bid prices or scores; the promoted requester never regains approval power over his own PR at any step. **Common mistake:** "I'll just approve it from his account since he's my report" — never; recovery for a wrongly-entered decision is escalation to the Head of Procurement/admin with the audit trail intact, not account sharing.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| PR stuck entering `business_review` with **APR-001** | No active Approval Matrix row for this stage/band/context (all templates ship inactive) | Admin/Head of Procurement activates or adds the matrix row | Head of Procurement / Admin | Never advance the state manually |
| Approve refused with an SoD error | You are the requester (or the decision resolved to the requester) | Let the auto-escalation route it; a different authority decides | Approval engine | Second accounts, "on-behalf" approvals |
| Approve refused despite the visible button | Decision-time re-validation failed (matrix authority changed, delegation expired) | Re-check your resolved authority; ask HoP to fix matrix/delegation | You / HoP | Asking admin to force the state |
| **APR-001** "no resolvable department head" | Department manager chain empty / manager has no login | HR/admin fixes `hr.department` manager or a standing delegate is set | Admin / HoP | Guessing an approver |
| Decision sat past SLA | Unclaimed pool decision or absence | Claim or delegate; standing delegate for planned absence | You | Ignoring SLA escalations |
| Requester resubmitted without fixing | Return instruction unread | Refuse again citing the original flagged lines | You | Approving "to move it along" |
| I can't press "Start Business Review" | View gating (buyer/HoP/admin) despite the stage task | Work via the stage task; flag the gating to the admin | Admin | — |
| Delegation to a conflicted person | Delegate is the requester or conflicted | The engine blocks the requester case; otherwise revoke and re-delegate | You / HoP | — |
| Asked to approve by email "urgently" | Process bypass attempt | Decline; point to the PR; emergencies go through the governed fast-track (which still cannot skip your protected stage) | You | Email approvals |

## J. Checklists and quick reference

**Start-of-task**
- [ ] Decision claimed (single mode) or my turn confirmed (sequential)
- [ ] I am not the requester and have no undeclared conflict
- [ ] Return history read

**Before Approve**
- [ ] Justification stands alone, once, on the header
- [ ] Every line: correct spend pool, sane quantity, need date
- [ ] Context correct (BU key vs Event + event docs)
- [ ] No splitting pattern across related PRs
- [ ] Evidence attached where claimed

**Before Refuse/Return**
- [ ] Instruction states exactly what to fix
- [ ] Defective lines flagged individually
- [ ] Reason recorded (mandatory)

**Handoff**
- [ ] Decision visible in the chain tracker
- [ ] Requester notified (return) or FP&A next (approve)

**Confidentiality / SoD**
- [ ] No decision on my own or a conflicted request
- [ ] Delegation recorded in-system (wizard or standing delegate)
- [ ] Nothing decided or promised outside the system

**Status glossary (approver subset):** `submitted` intake · `business_review` **my protected gate** · `budget_check` FP&A + possible DoA band follow-on · `approved` auto milestone · `awarded` award-band approval (matrix) · `returned` requester correcting · `rejected` refused terminally.

**Escalation (by role):** matrix/config gaps → Head of Procurement, then System Administrator. Deadlocks → automatic (escalation pool). Conflicts of interest → delegate + inform Head of Procurement. Suspected fraud/splitting → Guardian.

**Links:** [01_requester.md](01_requester.md) · [03_budget_approver_fpa.md](03_budget_approver_fpa.md) · [06_head_of_procurement.md](06_head_of_procurement.md) · [16_award_approver_committees.md](16_award_approver_committees.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
