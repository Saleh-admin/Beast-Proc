# BEAST PROC Role Guide — Fast-Track User (Emergency)

## A. Guide identity

- **Role:** Fast-Track User — the person authorized to raise and execute an Emergency Procurement Authorization (EPA) when a genuine emergency cannot wait for the normal competitive process.
- **System group:** `beast_proc_core.group_role_fasttrack_user` ("Emergency Fast Track User", implies `beast_proc_core.group_beast_user`). **[Current]**
- **Audience:** staff granted emergency authority (often senior requesters, buyers or operations leads), their backups, the Head of Procurement and Guardians who govern them.
- **Purpose:** how to request, activate and execute an EPA; what an emergency may skip and what it may NEVER skip; and the oversight (Guardian, registers, post-event Emergency Recovery Review) that follows every use.
- **Current-state as-of 2026-08-02** (branch `additional-changes`).
- **Related roles:** [Requester](01_requester.md) (raises the underlying PR and can press **Emergency request**), [Head of Procurement](06_head_of_procurement.md) (the only default approver of an EPA), [Guardian (Compliance Oversight)](23_guardian_compliance.md) (acknowledges alerts, closes reviews), [Auditor](24_auditor.md). The EPA record is `beast.fasttrack`; the post-event review is `beast.err` (Emergency Recovery Review — NOT the emergency request itself). **[Current]**

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. One controlled record — the Purchase Request (PR) — carries every business need from intake to closure: business and budget approvals, Delegation of Authority (DoA) resolved by the Approval Matrix at approval time, sourcing routes, tenders with sealed bids, committee evaluation, award, contract, purchase order, receipt and closeout. Routing and approvals are configuration, not code, and every action leaves an append-only audit trail. **[Configuration-dependent]**

The canonical corporate PR journey:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned` / `rejected` / `cancelled` loops. Which stages a given PR really visits depends on its route (call-off and direct packages pass through the competition stages ungated) and on the workflow configured for its context — event PRs can run a different, shorter workflow. **[Configuration-dependent]**

Two contexts matter: **corporate / Business Unit (BU)** procurement and **event** procurement (a PR tied to a `beast.event`, such as a festival, carrying event financial dimensions and an Operational Addendum requirement).

For the Fast-Track User, the essential idea is this: **an emergency is a governed exception, never a sourcing route**. **[Current]** BEAST PROC does not have a "skip everything" switch. It has an Emergency Procurement Authorization — a separate record with its own life cycle, its own approver (the Head of Procurement, on a 24-hour decision clock), its own Guardian oversight, an automatic entry in the Exception Register on every activation, and a mandatory Emergency Recovery Review after event close. What the EPA buys you is the right to jump the PR forward over the *competition* stages (sourcing, tendering, bidding, evaluation) — with an identified vendor and a documented justification. What it never buys you is a way around business approval, budget clearance, award approval, contract gates, PO issuance authority, segregation of duties, or the audit trail: the protected stages physically cannot be skipped, even by Fast Track. **[Current]** Acting in-system is what makes an emergency defensible afterwards; acting outside it is what turns an emergency into a finding.

## C. Role definition

- **Mission:** get a genuine emergency moving fast — inside the guardrails — and leave a complete record that survives the post-event review.
- **Authority / decision rights (server-side):**
  - Create and submit `beast.fasttrack` EPA records; maintain their residual actions. **[Current]**
  - Execute the approved skip (**Execute Redirect**) on the linked PR while the EPA is `active` and unexpired. **[Current]**
  - You do NOT approve EPAs (Head of Procurement, by default authority configuration **[Configuration-dependent]**) and you do NOT close post-use reviews (named Guardian only). **[Current]**
- **Required inputs (submit-time, enforced):** written justification, a business-continuity declaration, an evidence document, an applicable Guardian rule, a future expiry date. **[Current]**
- **Outputs / evidence:** the EPA record; guardian-flagged audits (`PR-EMERGENCY-INIT`, `FT-SKIP` per skipped stage); a high-severity Exception Register entry per activation; residual actions; the post-use review; reason lines in the event's Emergency Recovery Review (ERR). **[Current]**
- **Visibility:** the Fast Track & Oversight menus (Emergency Fast Track, Emergency Recovery Reviews, Exception/Breach Registers) plus normal baseline access. **[Current]**
- **Restricted info:** Guardian rules configuration is read-only oversight data; you cannot edit Guardian membership.
- **Never do:**
  - Never treat Fast Track as a route for "urgent but plannable" work — the Direct Urgent route exists for that and is decided by the sourcing engine. **[Current]**
  - Never execute a skip without an identified vendor when jumping the vendor-selection stages — the system blocks it. **[Current]**
  - Never attempt to skip a protected stage (business review, budget check, award approval, contracted) — the engine refuses, even for Fast Track. **[Current]**
  - Never proceed on an expired EPA (hourly expiry cron plus a synchronous check at skip time). **[Current]**
  - Never bypass the Guardian: activation requires an applicable Guardian rule and the skip requires the Guardian acknowledgement condition to be satisfied. **[Current]**
- **SoD boundaries:** SOD-06 — a Fast-Track User who is also the sole Guardian triggers a warning at the guardian review path; keep the roles in different hands. **[Current]** The Head of Procurement's approval runs its own SoD check (`FT-APPROVE`). **[Current]**
- **Handoffs:** upstream from the Requester (PR + **Emergency request** button); to the Head of Procurement (approval, 24-hour clock); to the Guardian (alert acknowledgement, post-use review closure, ERR closure); downstream the PR continues through whatever stages remain (award approval, contract, PO, delivery, closure) with their normal owners.
- **Delegation/backup:** role membership via effective-dated `beast.role.assignment`; Guardian rules name 1–3 guardians per rule, and fast-track flows can auto-create guardian role assignments. **[Current]**

## D. My work and navigation

1. **Menus** (exact labels; visibility per navigation gating — Fast Track menus show for fasttrack_user, head_procurement, guardian, auditor, admin):
   - **Fast Track & Oversight** ▸ **Emergency Fast Track** (the EPA records), **Emergency Recovery Reviews**, **Exception Register**, **Breach Register**. (**Guardian Center** and **Guardian Rules** are Guardian/admin surfaces.) **[Current]**
   - **My Role Workspace** / **My Notifications** — tasks and alerts (e.g., the HoP decision task, guardian alerts).
2. **From the PR:** the **Emergency request** button on the PR form starts everything — it validates eligibility and soft-creates the draft EPA plus the Head-of-Procurement task. **[Current]**
3. **EPA form buttons:** **Submit** · **Approve & Activate** / **Reject** (Head of Procurement) · **Execute Redirect** · **Start Post-Use Review** · **Close Review** (Guardian) · **Simulate Route**. Status bar shows `draft → pending_approval → active → post_use_review → closed` (the `expired` and `rejected` states exist but sit outside the main bar). **[Current]**
4. **Finding a record:** Emergency Fast Track list, filtered by state; ERRs under **Emergency Recovery Reviews** (reference `ERR/<year>/…`).

## E. Role stage map

The EPA has its own life cycle that runs alongside the PR. PR-stage view first:

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| PR `draft`–`submitted` (act) | Emergency identified | **Emergency request** on the PR; complete + **Submit** the EPA | Eligibility window (event window or lead-days); reason + need date; submit-time requirements | Draft EPA, `PR-EMERGENCY-INIT` (guardian-flagged), HoP task | Head of Procurement | HoP **Reject** (mandatory reason) | HoP decision clock: 24 hours **[Current]**; approval task SLA 8h **[Configuration-dependent]** |
| PR `business_review`, `budget_check` (observe) | Protected approval stages — CANNOT be skipped | None; approvals run normally | Budget clearance + DoA as usual | — | Business/Budget Approvers | Normal return/refuse loops | — |
| PR `sourcing` / `tendering` / `bidding` / `evaluation` (act) | EPA `active`: these are the skippable competition stages | **Execute Redirect** to the target stage | EPA active + unexpired; guardian ack satisfied; ≥1 identified vendor | `FT-SKIP` audits per skipped stage; Exception Register entry | Owner of the landing stage (e.g., Award Approver) | Engine refuses protected/non-skippable targets; forward-only | Guardian alert ack SLA (default 4h) then hourly escalation **[Configuration-dependent]** |
| PR `awarded` → `closed` (observe) | Post-award — no new EPA possible; remaining controls run normally | Track residual actions | Award approval, contract gate, PO issuer, receipt SoD all unchanged | — | Award Approver / Legal / PO Issuer / Receiver | — | — |
| Post-use (act) | EPA served its purpose or expired | **Start Post-Use Review**; complete residual actions | All residuals done; event ERR closed first | Post-use review record | Guardian (**Close Review**) | Guardian refuses closure until conditions met | — |

EPA life cycle (8 states): `draft → pending_approval → approved → active → expired / post_use_review → closed`, with `rejected` as the refusal exit. `approved` is a transient hop — approval immediately activates. **[Current]**

Not applicable to this role: routine stage duties (sourcing decisions, tender administration, evaluation, receipt) — you touch them only by skipping past them.

## F. Step-by-step operating guide

### F1. Raise the emergency (PR side)

1. **Trigger:** a genuine emergency — safety, business continuity, or an unforeseeable failure that the need date proves cannot wait.
2. **Open:** the PR (create it first if none exists — one business need, one PR).
3. **Action:** **Emergency request**. Provide the emergency reason and need date.
4. **Control checks (server-side):**
   - Blocked in post-award and terminal states — emergencies are pre-award instruments. **[Current]**
   - **Eligibility window:** for an event PR, the need date must fall inside the event's emergency window (its operational period extended by the event's configured emergency lead days); for a corporate PR, within the configured lead-days horizon (default 7 days from today). **[Configuration-dependent]**
5. **System result:** `business_continuity` flagged; the Head-of-Procurement decision deadline stamped (default **24 hours** — the frozen policy constant M1 **[Current]**, the exact hours being a parameter **[Configuration-dependent]**); guardian-flagged `PR-EMERGENCY-INIT` audit; a draft EPA and an HoP task created. **[Current]**
6. **Done when:** the draft EPA exists and is linked to the PR.

### F2. Complete and submit the EPA

1. **Open:** **Fast Track & Oversight ▸ Emergency Fast Track** → your draft EPA.
2. **Complete:** written justification (what happened, why it could not be foreseen, what breaks if we wait); the business-continuity declaration; attach the evidence document; set a realistic **future expiry**; identify the vendor if you already know who will perform.
3. **Control check:** an applicable Guardian rule must exist — no guardian coverage, no emergency. **[Current]** Optionally press **Simulate Route** to preview the skip.
4. **Action:** **Submit** (`draft → pending_approval`). An HoP approval task opens (SLA default 8 hours). **[Configuration-dependent]**
5. **Next owner:** Head of Procurement — **Approve & Activate** or **Reject** (both SoD-checked, reason mandatory on reject). A decision after the 24-hour deadline still proceeds, but it is recorded as a guardian-flagged breach (`FT-APPROVE-LATE`) with a high-severity Breach Register entry — the policy design is "breach, not block". **[Current]**
6. **System result on approval:** `pending_approval → approved → active` (the `approved` state is momentary); a high-severity **Exception Register** entry is written for the activation; Guardians are alerted. **[Current]**
7. **Done when:** the EPA shows `active` with an unexpired window.

### F3. Execute the skip (Execute Redirect)

1. **Trigger:** EPA `active`; the PR sits in (or has reached) a skippable stretch of its workflow.
2. **Open:** the EPA form.
3. **Control checks (all enforced):**
   - EPA `active` and not expired (checked synchronously at skip; an hourly cron also expires stale EPAs). **[Current]**
   - Guardian acknowledgement condition satisfied (per the rule's acknowledgement mode; alerts escalate hourly to administrators after the acknowledgement SLA, default 4 hours). **[Configuration-dependent]**
   - **At least one identified vendor** when the skip crosses any of `sourcing` / `tendering` / `bidding` / `evaluation`. **[Current]**
   - Engine invariants: forward-only; refuses to jump **over** a `protected` stage (business review, budget check, award approval, contracted in the seeded workflow **[Configuration-dependent]** — the protected flag itself cannot be bypassed by Fast Track **[Current]**) and over any stage marked non-skippable.
4. **Action:** **Execute Redirect** to the target stage.
5. **System result:** each skipped stage is timelined `skipped_fast_track` with a guardian-flagged `FT-SKIP` audit; the PR lands on the target stage and its normal owner takes over. **[Current]**
6. **Next owner:** the landing stage's owner — typically the award approval chain, then Legal (contract gate), then the PO Issuer. None of their controls are weakened: budget signature and contract gates are re-checked at PO confirm, and only the PO Issuer confirms a BEAST PO. **[Current]**
7. **Done when:** the PR shows the target stage and the skip audits exist.

### F4. Post-use review and closure

1. **Trigger:** the emergency is resolved, or the EPA expired.
2. **Action:** **Start Post-Use Review** (`active`/`expired → post_use_review`).
3. **Complete residual actions** on the EPA (the clean-up commitments recorded during the emergency — e.g., regularize documentation, complete a retrospective quotation). Closure is blocked until all are done. **[Current]**
4. **Guardian closes:** **Close Review** is reserved for a **named guardian of the applicable rule** — not you, not any guardian-group member at large. A mandatory outcome is recorded. If the EPA belongs to an event whose Emergency Recovery Review (ERR) is still open, EPA closure is blocked until the ERR closes. **[Current]**
5. **Done when:** EPA `closed`.

### F5. The Emergency Recovery Review (ERR) — what you owe it

1. **Trigger (automatic):** when an event closes and any of its PRs carried EPAs in active-family states, the system opens ONE ERR for the event (`ERR-OPEN`, guardian-flagged). The ERR has exactly two states: `open → closed`. **[Current]**
2. **Your part:** each EPA gets a reason line pairing your declared justification with a mandatory ex-post **"why it happened"**, plus root cause (planning / scope change / vendor failure / external / safety / other), whether it was preventable, and the corrective action. Fill yours honestly and promptly — the Guardian cannot close the ERR until every "why it happened" is filled. **[Current]**
3. **Closure:** the Guardian records the outcome and closes (`ERR-CLOSE`, guardian-flagged). Terminal — no reopen. **[Current]**

> **Control note:** the ERR is the post-event ratification-and-learning record, not an approval. It exists so that every emergency is explained after the fact by the people who invoked it.

## G. Decision guide

**Is this an emergency at all?**

| Situation | Decision |
|---|---|
| Unforeseeable failure threatening safety, the event, or business continuity; need date inside the emergency window | EPA — **Emergency request** |
| Urgent but foreseeable (short lead time, known date) | Normal PR — the route engine can resolve **Direct Urgent** on its own **[Current]** |
| Active MSA/framework covers the need | **Framework call-off** — already fast, no EPA needed **[Current]** |
| Post-award problem (PO, delivery) | Not an EPA — use PO change control / NCR paths |

**What can be skipped vs never**

| Element | Skippable? |
|---|---|
| Sourcing / tendering / bidding / evaluation stages | Yes, with an identified vendor + active EPA **[Current]** |
| Business review, budget check (protected approval stages) | **Never** — protected stages resist Fast Track **[Current]** |
| Award approval (`awarded` is_approval stage), contract gate, PO Issuer authority | **Never** — they run when the PR arrives there **[Current]** |
| Budget clearance / financial-dimension signature | **Never** — re-asserted at award and PO confirm **[Current]** |
| Guardian alert, Exception Register entry, audit trail | **Never** — automatic on every activation **[Current]** |
| SoD rules (requester-can't-approve, receiver ≠ certifier, …) | **Never** |

**Vendor identified vs not**

| Situation | Decision |
|---|---|
| Vendor known and workable | Record it on the EPA before **Execute Redirect** |
| No vendor yet | You cannot skip the vendor-selection stages; either identify one or let sourcing run (possibly Direct Urgent) |

**Corporate vs event window**

| Situation | Decision |
|---|---|
| Event PR, need date inside event window ± emergency lead days | Eligible **[Configuration-dependent]** |
| Event PR, need date outside that window | Not eligible as an event emergency — challenge the premise or plan normally |
| Corporate PR, need date within the lead-days horizon (default 7) | Eligible **[Configuration-dependent]** |

## H. Worked examples

*All names, values and records below are fictional examples.*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Saturday night, the head-office server-room cooling unit fails; replacement needed within 5 days or systems shut down. Corporate context. A normal RFQ would take weeks. A qualified HVAC vendor is known.

**Starting state:** no PR yet.

**Actions (Fast-Track User):**
1. Create the PR (one line, spend pool set, justification once on the header); press **Emergency request** with reason and need date (+5 days — inside the corporate lead-days horizon). Draft EPA + HoP task created; `PR-EMERGENCY-INIT` audited. **[Current]**
2. Complete the EPA: justification, business-continuity declaration, evidence (incident report), vendor identified, expiry +7 days. **Submit**.
3. HoP presses **Approve & Activate** within the 24-hour deadline → EPA `active`; Exception Register entry written; Guardian alerted and acknowledges.
4. The PR passes `business_review` and `budget_check` normally — protected stages, no skip possible; FP&A clears the budget as usual. **[Current]**
5. From `sourcing`, press **Execute Redirect** targeting the award stage: `sourcing`, `tendering`, `bidding`, `evaluation` are skipped with `FT-SKIP` audits; vendor-identified check passes.
6. Award approval, then PO: the PO Issuer runs readiness and issues; budget commitment happens at PO confirm as always.
7. After installation: **Start Post-Use Review**; residual action "obtain two retrospective comparative quotes" completed; the named Guardian records the outcome and presses **Close Review**.

**Context & route:** corporate BU; the EPA replaced what would have been an `rfq` competition — nothing else.

**Artifacts:** EPA record, `FT-SKIP` ×4, Exception Register entry, post-use review.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Fast-Track User | **Emergency request** + EPA **Submit** | Head of Procurement | EPA `pending_approval` |
| Head of Procurement | **Approve & Activate** (within 24h) | Fast-Track User / Guardian | EPA `active`; exception registered |
| Fast-Track User | **Execute Redirect** (vendor identified) | Award Approver | PR jumps to award; `FT-SKIP` audits |
| PO Issuer | Readiness + Issue PO | Vendor | PO issued; budget committed |
| Guardian (named) | **Close Review** | — | EPA `closed` |

**Exception loop:** first skip attempt fails — the Guardian had not yet acknowledged the alert. Wait for acknowledgement (alerts escalate hourly past the SLA), then re-run. **[Current]**

> **Confidentiality & SoD:** the HoP approval is SoD-checked; you never approve your own EPA; the Guardian who closes the review is a named guardian, and if you were the sole guardian yourself SOD-06 would flag it. **[Current]**

**Final result:** cooling restored in 4 days with a complete, defensible record.

**Common mistake + recovery:** trying to **Execute Redirect** past `budget_check` before FP&A clearance. The engine refuses protected stages; recovery is simply to let the approval stages finish — they are hours, not weeks — then skip the competition stretch.

### Example 2 — Event framework call-off

**Scenario facts:** fictional festival "Desert Lights 2026", three days before gates open (inside the event's emergency window). A storm damages a generator compound. Power distribution is covered by an active MSA (call-off — no EPA needed); the replacement heavy-lift crane scope is NOT covered by any framework.

**Starting state:** event PR raised with two lines: covered power scope, uncovered crane scope. Execution splits: package 1 = Framework Call-off, package 2 would be competitive.

**Actions (Fast-Track User):**
1. Recognize what needs the EPA: **only package 2**. The call-off is already the fast lane for covered scope — competition is skipped by coverage, while budget, DoA and PO authority still run. **[Current]**
2. Press **Emergency request** on the PR: need date is inside the event window (event operational period ± its configured emergency lead days). **[Configuration-dependent]**
3. Complete + **Submit** the EPA with an identified crane vendor (qualified, known from a prior event); evidence = storm damage report.
4. HoP approves within the deadline; Guardian acknowledges; **Execute Redirect** jumps package 2's competition stages; `FT-SKIP` audits written.
5. Award approval, contract check and PO issuance run normally for both packages; the event Operational Addendum requirement is unaffected by the emergency.
6. Weeks later the event closes → the system opens **ERR/2026/00003** for Desert Lights because EPAs were used. Your reason line: declared justification vs "why it happened" (external weather event), preventable = no, corrective action = pre-event standby crane framework for future editions. **[Current]**
7. The named Guardian closes the ERR; only then can the EPA's post-use review close. **[Current]**

**Context & route:** event context; framework call-off + emergency skip side by side — coverage and emergency are different instruments.

**Artifacts:** call-off record (package 1), EPA + skips (package 2), ERR reason line.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Fast-Track User | EPA submit (event window eligibility) | Head of Procurement | `pending_approval` |
| Head of Procurement | Approve & Activate | Fast-Track User | `active`; exception registered |
| Fast-Track User | Execute Redirect (crane vendor identified) | Award Approver | Package 2 at award |
| System (event close) | ERR opened (`ERR-OPEN`) | Guardian + Fast-Track User | ERR `open` |
| Fast-Track User | "Why it happened" + corrective action filled | Guardian | ERR closeable |
| Guardian (named) | ERR **Close Review**, then EPA **Close Review** | — | ERR `closed`, EPA `closed` |

**Exception loop:** you initially raised the EPA for BOTH lines; the covered power line did not need one — the call-off path handled it. Recovery: scope the EPA narrative to the uncovered scope; the Guardian's review notes the over-broad initial request.

> **Confidentiality & SoD:** guardian oversight is per named rule (1–3 named guardians); keep Fast-Track and Guardian duties in separate hands — SOD-06 warns when the fast-track user is the sole guardian. **[Current]**

**Final result:** event opened on time; both the shortcut and its justification are on the record.

**Common mistake + recovery:** using an EPA where MSA coverage exists. Coverage is computed, not assumed — check the covered-item status first; if coverage is valid, call off instead.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** SAR 3.4M stage-production RFP for "Desert Lights 2026" is in `evaluation` when, ten days before load-in, the leading bidder withdraws and the second-ranked bid lapses. Re-tendering would miss the event. The committee's evaluation record identifies a compliant, qualified vendor able to mobilize.

**Starting state:** PR in `evaluation`; tender opened and scored; award chain not yet started; event emergency window open.

**Actions (Fast-Track User):**
1. **Emergency request** on the PR (need date inside the event window); complete the EPA citing the withdrawal evidence and identifying the mobilizable vendor; **Submit**. HoP task opens with the stamped 24-hour deadline.
2. The HoP is traveling and decides at hour 30 — the approval still proceeds, but the system writes a guardian-flagged `FT-APPROVE-LATE` audit and a high-severity **Breach Register** entry. This is the designed behavior: a late decision is a recorded breach, never a silent pass. **[Current]**
3. Guardian acknowledges (after one hourly escalation to administrators — the ack SLA had lapsed). **[Configuration-dependent]**
4. **Execute Redirect** from `evaluation` to the award stage: only `evaluation` is skipped; `FT-SKIP` audited; vendor-identified check passes.
5. Downstream controls run at full strength: award approval per the matrix (the requester is excluded from approving), the SAR 5M/12-month contract trigger is assessed, the PO Issuer alone confirms the PO. **[Current]**
6. Residual actions recorded on the EPA: complete a retrospective evaluation memo; brief the committee; feed lessons into the ERR.
7. Event closes → ERR opens; your reason line records root cause `vendor_failure`, preventable = partially, corrective action = bid-validity extensions on event-critical tenders. Guardian closes the ERR, then the EPA review.

**Context & route:** event, high value, formal RFP interrupted — the EPA rescued the timeline without touching award, contract or PO controls.

**Artifacts:** EPA, `FT-APPROVE-LATE` breach entry, `FT-SKIP` audit, Exception Register entry, ERR reason line.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Fast-Track User | EPA submit (withdrawal evidence) | Head of Procurement | `pending_approval`, 24h clock |
| Head of Procurement | Approve at hour 30 → `FT-APPROVE-LATE` + Breach Register | Guardian | EPA `active`; breach recorded |
| Fast-Track User | Execute Redirect (evaluation skipped) | Award Approver | PR at award stage |
| Award Approver / Legal / PO Issuer | Normal award, contract, PO controls | Vendor | Contracted, PO issued |
| Guardian (named) | ERR close, then EPA close | — | Both `closed` |

**Exception loop:** the late HoP approval above — nothing for you to "fix", but everything to disclose: the breach entry is part of the file and the ERR narrative must address it.

> **Confidentiality & SoD:** the sealed-bid record of the interrupted tender remains intact — the EPA never reopens envelopes or alters evaluation data; the withdrawn and lapsed bids stay exactly as audited.

**Final result:** the event was staged; the emergency, the late decision, and the lessons are all on the permanent record.

**Common mistake + recovery:** expecting the EPA to shorten the award approval. It cannot — `awarded` is a protected approval stage. Recovery: prepare the award file in parallel so the approvers can decide quickly on complete information.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Emergency request** refused | PR post-award/terminal, or need date outside the emergency window | Use post-award instruments (PO change/NCR); or challenge the timeline — if it fits normal lead days, it is not an emergency | Fast-Track User | Eligibility window |
| EPA **Submit** blocked | Missing justification / declaration / evidence doc / future expiry / no applicable Guardian rule | Supply the missing element; if no Guardian rule covers the scope, escalate to the Guardian owner — do not proceed uncovered | Fast-Track User / Guardian | Guardian coverage |
| **Execute Redirect** blocked — vendor | Skip crosses sourcing/tendering/bidding/evaluation without an identified vendor | Identify the vendor on the EPA, or let sourcing run | Fast-Track User | Vendor-identification gate |
| **Execute Redirect** blocked — protected stage | Target requires jumping business review / budget check / award / contracted | Let the protected stage complete; skip only the competition stretch | Stage owners | Protected-stage invariant |
| **Execute Redirect** blocked — guardian ack | Alert not yet acknowledged per the rule's mode | Wait; alerts escalate hourly past the SLA | Guardian | Acknowledgement condition |
| EPA shows `expired` | Expiry passed (hourly cron or synchronous check) | Do not act on it; if the emergency persists, a fresh EPA with fresh justification | Fast-Track User → HoP | Expiry |
| HoP decision late | 24-hour deadline passed | Decision still proceeds; `FT-APPROVE-LATE` + Breach Register entry are automatic — disclose it in the review, never dispute the record | HoP / Guardian | Breach recording |
| Cannot close the post-use review | Residual actions open, or the event's ERR is still open, or you are not the named guardian | Finish residuals; Guardian closes the ERR first; only the named guardian closes | Fast-Track User / Guardian | Named-guardian closure |
| ERR won't close | A reason line's "why it happened" is empty (error ATT-001) | Every EPA holder fills their line | Fast-Track Users / Guardian | Mandatory ex-post reasons |
| Emergency ratification by committee | Policy constant M2 (Procurement Committee ratification) | **[Not evidenced]** — no ratification step is implemented in the system today; do not describe or rely on one | — | — |

## J. Checklists and quick reference

**Before requesting an emergency**
- [ ] Genuinely unforeseeable, and the need date proves normal routes cannot serve
- [ ] Not covered by an active MSA/framework (coverage is computed — check)
- [ ] Inside the eligibility window (event window or corporate lead days)
- [ ] Evidence document in hand

**Before Execute Redirect**
- [ ] EPA `active`, expiry in the future
- [ ] Guardian acknowledgement satisfied
- [ ] Vendor identified (if skipping vendor-selection stages)
- [ ] Target stage is forward and does not jump a protected stage

**Handoff / aftermath**
- [ ] Landing-stage owner informed (award chain, Legal, PO Issuer)
- [ ] Residual actions recorded and tracked to completion
- [ ] Post-use review started; named Guardian engaged
- [ ] ERR reason line filled at event close ("why it happened", root cause, corrective action)

**Confidentiality / SoD**
- [ ] I never approve my own EPA (HoP approves, SoD-checked)
- [ ] Fast-Track and sole-Guardian duties not combined (SOD-06 warns)
- [ ] Only the named Guardian closes reviews; only Guardians close ERRs
- [ ] Every skip, breach and exception stays on the record — no tidying up

**Status glossary (EPA):** `draft` → being prepared · `pending_approval` → with HoP (24h clock) · `approved` → momentary hop on approval · `active` → skips executable until expiry · `expired` → window lapsed, unusable · `post_use_review` → accountability phase · `closed` → done (guardian-closed) · `rejected` → refused with reason. **ERR:** `open` → reasons being gathered · `closed` → guardian-ratified, terminal. **[Current]**

**Escalation (by role):** EPA approval and emergencies policy → Head of Procurement · guardian coverage, alerts, review/ERR closure → Guardian · register questions and audit → Auditor · budget clearance during the emergency → Budget Approver (FP&A) · landing-stage execution → Award Approver / Legal / PO Issuer as applicable.

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
