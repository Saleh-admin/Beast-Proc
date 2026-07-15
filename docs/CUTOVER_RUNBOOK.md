# BEAST PROC — Cutover Runbook

*Authored in Phase 12. Placeholder tracking the mandatory contents:*

1. Pre-cutover checklist (config transport with checksums, seed verification, UAT sign-off evidence).
2. **Legacy PO-approval retirement** (D9/R-003): flip `beast_po.disable_legacy_approval` ON for BEAST-originated POs → transition window with legacy flow governing residual non-BEAST POs → retire `purchase_approvals_flow` PO linkage → post-retirement verification.
3. `hr.department.approver` → `beast.approval.matrix` seed migration run + mapping report sign-off.
4. Dimension registry activation (3 enabled dimensions mapped to live levels 1–3) + Finance label confirmation.
5. Guardian nomination (≤3 users/rule) and DoA confirmation (open item #1 in START_HERE §10).
6. New-transactions-only cutover rule (D10): no historic migration; open legacy POs continue on legacy flow.
7. Rollback plan per step.
