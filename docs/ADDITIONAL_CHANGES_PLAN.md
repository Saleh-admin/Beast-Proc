# Additional Changes + Policy Weave — Staged Plan

**Status:** PLANNING · **Date:** 2026-07-20 · **Author decisions captured below**
**Depends on:** GL-first redesign Stage 1 (shipped, suite 542 green — `docs/MOF_GL_FIRST_REDESIGN.md`)
**Policy source:** `docs/PROCUREMENT_POLICY_FIT.md` (this plan *weaves* the policy into the same config surfaces rather than re-deriving it)

## Confirmed decisions (2026-07-20)
1. **GL-first (P1):** committed on `main` (`7f11352`, `c1329f8`) + deployed beast_dev. Stage 2 (unified config UI + retire *Rules L1/L3* menu) still pending.
2. **Security (P2 #5):** **requester-first**, then stage the other roles.
3. **GL reverse-engineer (P2 PR#4):** **auto-write-back + audit** — FP&A-set GL/dimensions push onto the linked catalogue item preset (fill-empty only), audited.
4. **Evaluation model (P2 #6A):** **committee = department envelope, survey-driven** — one department survey + a total weight per committee; a committee with no survey contributes no evaluation input; retire section-based criteria entry.

## Guiding principle
Config-first ([[beast-proc-config-first-principle]]): prefer seeding/wiring over new code. The maps below show the engines mostly exist; most items are **wire-up + a thin new surface**, not greenfield.

---

## Priority 2 — Additional changes

Each batch: build → full suite green → deploy beast_dev → short report. Ordered low-risk-first so the security and config foundations land before the heavier PR/tender work.

### Batch A — Approvals visibility (Approvals #3)  · CONFIGURE+thin code · LOW risk
**Goal:** the PR *Approvals* tab shows **all** approvers per stage (sequential included), each with status.
**Exists:** per-approver rows already on `approval.request.approver_ids` (stock `approval.approver`): `user_id`, `status` (new/pending/waiting/approved/refused), `sequence`, `required`; `request.approver_sequence` marks a sequential chain; `request.claimed_by_id` marks a claimed pool. Matrix builds the ordered chain (`beast_approval_matrix.py`, `approval_bridge.create_request_for`).
**Gap:** the tab (`beast_proc_pr/views/beast_pr_views.xml:395`) renders request-level rows only (`name`/stage/owner/`request_status`); `_compute_approvals` (`beast_pr.py:527`) stops at request level.
**Work:**
- Extend the Approvals page to expose `approver_ids` — nested/inner tree per request showing `user_id`, `status`, `sequence`, `required`; or a small computed per-approver summary line.
- Show chain semantics: sequential order + who is *pending now* vs *waiting* vs *done* (reuse the pending filter at `beast_pr.py:616`).
- No engine change.

### Batch B — Requester least-privilege (Approvals #5, requester-first)  · DEVELOP · MEDIUM risk
**Goal:** a requester sees only **their own PRs** + **browse the published catalogue**; nothing config-related.
**Gap (critical):** `beast.proc.request`/`.line` granted `1,1,1,1` to `group_beast_user` with **no `ir.rule`** → any user reads/edits/deletes *all* PRs. ~25 config models are read-granted to `group_beast_user` (config.rule, approval.matrix, sod.rule, workflow.definition/route, spend.pool, playbook, evaluation/committee templates, budget.policy, fd.rule/dimension, notification.rule, …) → requesters can read the whole config layer despite admin-gated menus (menu gating ≠ data gating).
**Work:**
- Add owner-scoped `ir.rule` on `beast.proc.request` (+ line) for `group_role_requester`: read/write own (`requester_id`/`create_uid`), no unlink after submit. Keep privileged roles (buyer/CM/approver/admin) unrestricted via broader rules.
- Move the ~25 config-model **read** grants off the `group_beast_user` baseline onto the roles that actually need them (buyer/CM/FP&A/admin), so requesters lose config read. Do this incrementally, re-running the suite after each model group.
- Catalogue browse: keep requester read on **published** `beast.catalogue.item` only (record rule `state = published`).
- **Risk control:** the suite exercises many roles as uid1/`su=False` ([[beast-proc-odoo14-test-env-record-rules]]) — record rules apply in tests. Expect fixture churn; adjust tests to create PRs as the right user. Requester-first keeps blast radius contained.

### Batch C — Config reorg into role-based sections (Approvals #4)  · CONFIGURE (menus) · LOW–MEDIUM risk
**Goal:** one coherent, role-scoped Configuration home instead of config scattered across Configuration + *Advanced* + Budget/Tendering/Vendors/Catalogue/Contracts/Fast Track/Reporting/MoF.
**Proposed structure (role sections under one Configuration root):**
- **Procurement setup (Buyer/CM):** Spend Classification, Playbooks, Catalogue Admin/Approval Queue, Vendor KPI templates, Evaluation/Committee/Tender-response templates.
- **Finance setup (FP&A):** Budget Period/Version, Budget Policy, Budget Mode Rules, Dimension Registry + GL Account Defaults (the unified MoF surface), Dimension Reconciliation.
- **Governance (Admin/HoP):** Workflows + Designer + Routes (merge the 3 workflow entries), Approval Matrix, SoD, Policy & Thresholds, Role Assignments, Config Versions/Simulator.
- **Platform (Admin):** Error Codes, T-Codes, Integration Monitor, SLA & Notifications, Juro map, Semantic datasets.
- Fold Stage 2 of the GL-first redesign here: retire the standalone *Rules L1/L3* menu; the unified surface = GL Account Defaults + Dimension Registry.
- Each section gated to the owning role group so it composes with Batch B.

### Batch D — PR intake + catalogue/FP&A/GL (PR #1–#4)  · mixed · MEDIUM risk
**D1 — Wizard-first intake (PR#2):** make `beast.catalogue.search.wizard` the entry point on a new PR / add-line; "Can't find your item?" → `action_create_new` path → free line + auto `beast.catalogue.request`. (Wizard + create-new already exist; this is UX ordering + a button.)
**D2 — New item → specific category manager (PR#1):** route the new-item/provisional submission to the node's `beast.spend.pool.category_manager_id` (not the whole `group_role_category_manager`); auto-submit for approval (closes documented gap [965]). Falls back to the group when no owner is set.
**D3 — FP&A gate before publish (PR#3):** already built — `beast.catalogue.request` `financial_mapping` state, `action_complete_mapping` requires GL, `action_merge` skips FP&A. Confirm + polish; ensure "no publish without FP&A after classification" is enforced on every non-merge path.
**D4 — FP&A flag + GL auto-write-back (PR#4, per decision #3):**
- Add a per-line/per-level **"filled by FP&A"** boolean on `beast.proc.request.line` (distinct from the existing `dimension_conflict_note`), set when the budget clear wizard / item-request mapping fills a GL/AA.
- **Auto-write-back:** when FP&A sets GL/dimensions and the line is catalogue-linked, push those onto the `beast.catalogue.item` preset (fill-empty only), audited (new action code, e.g. `CAT-GL-BACKFILL`). Bumps item `version`.
- The three GL entry points stay (item preset / FP&A item-request / budget clear wizard) — write-back unifies them so a value set once propagates forward.

### Batch E — Tender template A/B (Approvals #6)  · DEVELOP · MEDIUM–HIGH risk
**E0 — Template timing:** optionally add a hook so the suggested tender template is confirmed/locked at **sourcing-stage entry** (today it's applied at strategy approval = end of sourcing). Decide during build whether a hard lock is wanted or the current suggest-then-confirm suffices.
**E1 — Evaluation section (A), per decision #4:** reframe `beast.committee`/`beast.evaluation.template.committee` as the **department envelope**: one department `survey_id` + a **total weight per committee**; committee-with-no-survey = no evaluation input (conditional envelope). Retire section-based criteria entry (`criterion.section`) as the primary input; keep survey-driven scoring (`committee._compute_committee_score`). Preserve the weight-leader ruling vote (`evaluation.py:98`).
**E2 — Qualified vendors (A):** allow manual add (exists); add a **requester "recommend vendor by email"** option surfaced **both** in template config **and** on the PR, capturing a **reason + attached documents stored on the request** (today the recommend wizard stores the reason on the vendor profile, no attachments, no PR link). Relax nothing on QUO-001 — invitation still gated by `assert_invitable`.
**E3 — Engagement section (B):** add a **non-scoring engagement mode** — committees **without weights**; relax `_check_weight_positive` (`beast_survey.py:50/80`) for engagement-kind surveys so they capture info, not scores; add a **Buyer per-vendor approve/reject with reason before bidding** gate (new step; today only committee-chair verdict during evaluation exists).

---

## Priority 3 — Policy weave

The policy is already mapped section-by-section in `docs/PROCUREMENT_POLICY_FIT.md` (~80% ALIGNED/CONFIGURE). It threads into the batches above rather than standing alone:

| Policy area | Weaves into |
|---|---|
| §3.4 Standard Tender Scorecard, committees, 70 pass, 60/40 | **Batch E** (evaluation/committee model) + Policy Pack seed |
| §4.2/§8.4 approval matrix DoA bands, route deviation, CEO/committee roles | **Batch C** (governance config home) + Policy Pack roles batch |
| §8.2 exempt categories, §8.3 emergency thresholds | Config seeds surfaced in **Batch C** |
| §3.1 vendor qualification / AVL / recommend-by-email | **Batch E2** (vendor add) + M1–M5 gate (policy dev) |
| §5.3 subcontracting, §5.4 5-band ratings, §3.1.2 vendor tiers | Standalone policy dev batches (unchanged from fit doc §5) |
| Requester/role least-privilege (implicit governance) | **Batch B** |

**Policy delivery order** (from fit doc §5, unchanged): Policy Pack v1 (config) → roles/escalation → vendor gaps (M1–M5, tiers, 5-band, critical-failure alert D10) → subcontracting + exception seeds → optional sourcing-method richness.

---

## Recommended overall sequence
1. **P1 Stage 2** — GL-first unified config UI + retire *Rules L1/L3* (small; also feeds Batch C).
2. **Batch A** (approvals visibility) — quick win, low risk.
3. **Batch B** (requester least-privilege) — security foundation.
4. **Batch C** (config reorg) — composes with B; absorbs P1 Stage 2 menu work.
5. **Batch D** (PR intake + catalogue/FP&A/GL).
6. **Batch E** (tender A/B).
7. **Priority 3** policy batches per fit doc §5.

Open sub-decisions deferred to their batch: E0 template hard-lock vs suggest-confirm; Batch B exact per-model grant moves; whether the FP&A "filled" flag is per-level or per-line.
