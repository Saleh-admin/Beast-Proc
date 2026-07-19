---
name: beast-proc-config-first-principle
description: Standing directive — NO hard-coded approvals/roles/stages; everything must be configurable
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 103fc53c-95ff-48ed-a474-eaca10134af6
---

Standing architectural directive from the user (2026-07-19): **"if these approvals can be configurations instead of hard coded it would be preferable — and if so, all approvals should also be configurable. Hard coding anything can kill the process."**

**Why:** The org's process changes; any approval, role gate, stage, or transition that is hard-coded in Python (e.g. `if not user.has_group('...group_role_head_procurement')`) becomes a blocker the business cannot self-service, and a wrong/renamed group can halt live procurement.

**How to apply:**
- New gates go through the existing config-driven engine: `beast.workflow.definition` + `beast.workflow.stage` (WHERE, `is_approval`) + `beast.approval.matrix` keyed by `stage_code` (WHO) + `beast.workflow.route` (preconditions) + `ir.config_parameter` for feature flags. Never a fresh hard-coded `has_group` check in an action method.
- Audit target: existing hard-coded role checks to migrate to config — e.g. `tender_event.action_mark_awarded` requires `group_role_head_procurement` (tender_event.py ~792); `beast.award` `action_no_award` (Head of Procurement), `action_cancel` (admin only). Convert these to matrix/config-resolved authority.
- Stages are DATA: adding a stage (e.g. "Bidding") = a workflow-definition/stage config addition + matrix rows, not code branches.

See [[beast-proc-reengineering-program]] for the active program this governs.
