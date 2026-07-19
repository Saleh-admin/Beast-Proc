---
name: beast-proc-odoo14-test-env-record-rules
description: "Odoo 14 record rules apply in TransactionCase (uid 1, su=False) — Approvals requests created in other users' envs are invisible; also stale-vs-fresh One2many cache masks it intermittently"
metadata: 
  node_type: memory
  type: project
  originSessionId: 5a2abadd-b5ca-445b-bbc8-229b62e77707
---

Root cause of the Part D E2E/award failures (fixed 2026-07-16, commit 86564f0):

Odoo 14 `TransactionCase.env` is uid 1 (OdooBot) with `su=False`, so ir.rules apply. The Enterprise Approvals app scopes `approval.request` read to owner/approvers (Internal User rules) — a request opened inside another user's decision callback (`request_owner_id` = that user) is **invisible to the test env**.

**Why it looked intermittent:** `Many2one._update_inverses` patches a parent's cached One2many on create, so a stale-but-patched cache shows the new request; when something invalidates the cache (e.g. `action_confirm`'s activity machinery), the fresh search is rule-filtered and the request vanishes. Raw `cr.execute` sees the row while the ORM doesn't — that divergence is the tell.

**Why:** apply the fixes at both levels — the engine's idempotency check must see all live requests or it duplicates them; tests must not rely on rule-filtered reads.

**How to apply:**
- Engine reads that enforce invariants over Approvals requests go through `sudo()` (done in `beast_proc_approvals/models/workflow_ext.py::_open_stage_approval`).
- Test helpers read `instance.sudo().approval_request_ids`; the decision itself still runs `with_user(<approver>)`.
- Sanctioned system hooks called via `.sudo()` (e.g. `tender.action_mark_awarded()` from the award lock) need their role asserts to honor `env.su` (done in `tender_event._assert_group`).
- `beast.evaluation.qualified_invitation_ids` is a **non-stored compute** — writes are silently discarded; fixtures must create sealed technical `beast.bid.submission` rows (+ `technical_pass_threshold=0`) so the set derives.

Related: [[beast-proc-dev-environment]]
