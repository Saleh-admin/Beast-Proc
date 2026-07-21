# Workstream II — Analysis & Decision Specs

Decision specs produced by the analysis stream (read-only), for the implementation stream.
Blast-radius classified per `docs/PR_HUB_BLAST_RADIUS.md`. Companion to
`docs/BEAST_PROC_PROGRAM_PLAN.md` §4.

## 1. DoA design — DECISION LOCKED (2026-07-21): policy-aligned, resolution-only

**Locked by the user** after checking the V2608 master ticket + Procurement Policy §4.2.2.
V2608: DoA = fully-configurable `beast.approval.matrix` (entity/context/category/value_from-to/
risk/stage → approver_role + approval_mode + delegation + effective date); hard acceptance
criterion (ticket line 358) **"Requester cannot approve own PR"**; the "delegate" is an
approver ACTION at the approval, not a delegate-only stage. Policy §4.2.2: the PR DoA
authority is the **requesting Department Head, or their delegate**, routed by department +
value. **No stage-graph change** (keep `business_review`(20) + `doa_approval`(35)).

**Build (P1-DoA batch, after E2):**
- New matrix field `approver_source ∈ {named, role, department_head}` (default = current
  behaviour; additive, config-first). `department_head` resolves `pr.department_id.manager_id`
  (standard `hr.department.manager_id`; PR carries `department_id`, `beast_pr.py:101`),
  escalating to the parent department's manager for higher value bands. Resolver in
  `approval_bridge` approver assembly (~`:490-520`) + `beast.approval.matrix.get_approver_users`
  (`:182-203`).
- New standing **`beast.doa.delegate`** (delegator_user_id, delegate_user_id, department_id
  optional, date_from/date_to, active) — validity-dated standing delegation, distinct from the
  per-decision `beast.approval.delegate.wizard`. The resolver substitutes an active standing
  delegate for the department head.
- Distinct gate roles: `business_review` = need/completeness endorsement; `doa_approval` =
  Department-Head spend sign-off (`approver_source='department_head'`).
- **Requester-can't-approve-own-PR SoD invariant** (see §4) — V2608-mandated, currently a gap.
- PO/award stay value-band (§4.3.3/§4.3.4). The Batch-A3 `doa_seed_migration` target 'awarded'
  stays correct for the PO/award side.

Blast = MEDIUM (resolution-only). Regression: `test_pr`, `test_next_action`, `test_route_gates`,
`test_award` fixture walk (approves at `doa_approval`), e2e journeys.

## 2. D2 — external-reviewer access scope (unblocks E5)

External reviewers = **portal users**, read-only, committee-scoped — never internal logins.
- **May see** (scoped to committees they're a member of): PR key fields (`reference`,
  `context_type`, `department_id`, `description`, `need_date`, `spend_pool_id`, category) +
  the **scope-package documents** (`beast.scope.package.document_ids`); the evaluation criteria
  (kind/section/weight) and their OWN `beast.evaluation.score` rows.
- **May NOT see:** other reviewers' scores until locked (mirror `evaluation_security.xml:13-29`);
  commercial/price (sealed envelope); vendor identities beyond scoring need; other PRs.
- **Shape:** `member_kind ∈ {internal, external}` on `beast.committee.member`
  (+ template member); new `group_role_external_reviewer`; a `/reviewer/beast/...` portal
  (auth='user', pattern per `beast_proc_tender/controllers/portal.py`) + record rules keyed to
  `committee.member_ids.user_id == user`. COI declared (`committee.action_declare_coi`);
  external reviewer barred from the commercial committee (policy §3.3.3). Blast = group A.

## 3. Threshold / method taxonomy

- **3a Methods** — decompose as a `tender_method` **sub-type** on the sourcing case
  (open/restricted/limited/reverse/eci/two_stage), orthogonal to the route; split direct into
  `single_source` vs `sole_source` (distinct justification/approval, §3.2.2). NOT new PR stages
  (group A). Current 6 routes (`sourcing_case.py:40-47`) stay as the gate contract.
- **3b Bands** — re-seed to **100k / 500k / 1M + >1M→CEO** (`sourcing_data.xml:60-94` currently
  100k/500k/**2M**; `beast_matrix_template_data.xml`). Needs the CEO role (§5/P1). Config/data.
- **3c Below-3 invitees → HoP approval** — route the below-minimum exception through a matrix
  approval (`stage_code='below_min_invitations'`, HoP fallback) instead of the free-text
  `min_invitation_exception` at `tender_event.py:555`. Policy §3.2.3. Group A.

## 4. SoD invariant — requester ≠ approver / scorer / endorser on own PR's tender

V2608 line 358 mandates it; policy §442/§478 reinforce. Confirmed gaps:
`beast.approval.matrix.get_approver_users` (`:182-203`) doesn't exclude the requester;
committee constitution (`committee.py:219-257`) has no requester check.
**Enforce (config-first, hard invariant):**
- Approval decision: `approval_bridge._beast_assert_can_decide` (~`:160-201`) + approver
  assembly (`create_request_for`) — deny the governed record's `requester_id`/`create_uid`.
  Back with a `beast.sod.rule` (`beast_role.py:108`) via `assert_different_user` (`:169`).
- Committee scoring: `committee.action_constitute` (`:219-257`) — block/hard-COI any member
  whose `user_id == evaluation.tender_id.pr_id.requester_id`.
- Award: `beast_award.action_endorse`/`action_submit_for_approval` + the `awarded` matrix —
  deny if actor == requester. Blast = MEDIUM; PR-transparent.

## 5. Deep-dives

- **Vendor COI-at-invite + BU endorsement of selection** (§3.2.3): disclosure/COI flag on
  `beast.vendor.invitation` (HoP review before release) + a BU-endorsement step on the
  shortlist before `action_release`. Group A.
- **Consolidated bid-opening register** (§3.3.2): a report/QWeb over the `OPEN-BID` /
  `EVA-COMM-OPEN` audit events (vendor · value · compliance · timestamp). Low effort.
- **SCC issuer authority** (§7): restrict Service-Completion-Certificate issuance to Procurement
  (`receipt.py:252-256` currently allows Goods-Receiver OR Buyer). Minor.
- **Contracting review trio** (§5.2): enforce mandatory business+legal+finance review before
  `action_mark_signature` (`beast_contract.py:449-466` gate exists but a zero-review contract
  passes). P3.

## Ordering for the implementation stream
P0 (E2 already did the commercial scorer): 3b bands + PO VAT/payment. → P1: CEO/committee roles
→ SoD invariant (§4) → DoA resolution (§1) → emergency 24h gate. E5 uses §2. Method
decomposition (3a) + below-3 gate (3c) with sourcing. Deep-dives (§5) as P2/P3.
