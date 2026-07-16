# Register — PART 1B atlas SA.1–SA.66 (+PART 2A) (agent 8)

FLOW-CRITICAL MISSING SCREENS:
- SA.11–SA.15 Master-Data Request family (beast.master.request, beast.access.request, dedupe/reactivation, approve→publish workbench) — HIGHEST blast radius.
- SA.1/SA.2 Notification Center + delivery model (inbox/recipient/unread/attempts) — R4.2; also starves SA.105 failure queue.
- SA.51 Bid Opening ceremony (dual control, checksum verify, opening log, commercial gate) — sealing exists, opening deferred.
- SA.22 Targeted Return field/line targeting + materiality (generic refuse only).
- SA.23 PR Amendment & Version Comparison (controlled post-approval amendment + reapproval).
- SA.64 Contract coverage review (full/partial/none + ceiling gate to PO).
- SA.62 Award conditions tracker (blocking gates) + re-award workflow.
- SA.40 Envelope configuration + leakage validation (per-field flag only today).

TOP 10 (agent ranking): 1. SA.11-15 master data family; 2. SA.1/2 notification center+delivery; 3. SA.51 bid opening; 4. SA.22/23 PR return/amendment; 5. SA.64 coverage review gate; 6. SA.62 award conditions/re-award; 7. SA.40 envelope config; 8. SA.24/27/28/32 budget mode-config/Excel import/adjustments; 9. SA.6 beast.comment/mention (spec bans stock chatter); 10. SA.30/33 match-score transparency + reconciliation register.

SECONDARY PARTIAL: SA.4/5 assign wizard + assignment history/extension; SA.9 F4 search-help; SA.10 reason codes + grouped validation screen; SA.18 bundles; SA.19 catalogue import; SA.21 duplicate-PR review workbench (control exists at sourcing); SA.29 budget simulate/approve/publish separation; SA.35/36 deviation screen + route change lifecycle; SA.38 tender milestones; SA.39 tender doc library; SA.42 Excel template builder; SA.46 provisional vendor dedupe; SA.47 threshold-exception model; SA.54 COI declaration screen; SA.57 committee condition tracker; SA.59 pack distribution log; SA.63 coverage search; SA.66 contract template/clause library.

PART 2A CONTRADICTIONS:
- 46-role catalogue + per-screen role/SoD gating vs build's 22 groups and mostly-open T-codes.
- 105 fine-grained ZBP_* screen codes vs ~40 coarse workbench codes registered.
- Namespace beast.proc.* vs beast.* (audit/reporting mapping nuisance, not flow-blocking).
- 16 canonical BP_* notification templates not seeded.
