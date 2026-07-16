# Register — PART 1B atlas SA.67–SA.105 (agent 9)

FLOW-CRITICAL MISSING:
- SA.105 Integration Monitor + Notification Delivery Failure Queue (no beast.integration.event, correlation/idempotency/payload-hash/retry/health).
- SA.71 External Contract Confirmation — check_po_gate is Juro-only; external-mode signed contracts have NO path past the protected gate.
- SA.97/SA.98 360 reporting (engagement 360 + domain 360 selector, role-filtered).
- (high) SA.80 PO amendment impact engine (admin/material/fundamental + routing); SA.81 PO cancellation coordination workbench (impact/legal/budget release/residuals before close); SA.70 contract lifecycle/renewal/notice/ceiling-usage cron; SA.83 vendor improvement plan model.

TOP 10 (agent ranking): 1. SA.105 integration monitor/notif failure queue; 2. SA.71 external contract confirmation; 3. SA.80 amendment impact engine; 4. SA.81 PO cancellation workbench; 5. SA.70 contract lifecycle/renewal; 6. SA.97/98 360 reports; 7. SA.83 improvement plan; 8. SA.102 report execution/export audit viewer model; 9. SA.93 SLA calendar + versioned template builder + send-test; 10. SA.104 config version diff screen.

SECONDARY PARTIAL: SA.67 clause review lines (or document Juro deviation); SA.68 redline compare (Juro deviation); SA.69 signatory route (Juro deviation); SA.72 gate dashboard view; SA.89 field/help/conditional-mandate builder (ties to beast.field.definition gap); SA.91/92 config-family screens + validations; SA.94 integration endpoint config + transport packages; SA.100 calc fields + layout designer; SA.101 recurring report schedule/distribution.

EXISTS (clean): SA.73 PO workbench, SA.75 ack, SA.76-79 delivery/receipt/service/NCR, SA.82 closure pack, SA.84-86 fasttrack/guardian/registers, SA.87/88 roles/workflow/matrix, SA.90 MoF, SA.95/96/99 reporting core, SA.103 audit viewer.
SA.74 = documented D9 deviation (no PO approval cycle).
