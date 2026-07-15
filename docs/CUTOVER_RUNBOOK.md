# BEAST PROC — Cutover Runbook

**Scope:** promoting the 17 `beast_proc_*` add-ons into MDLBEAST's Odoo 14 Enterprise environment (staging first, then production), including the **legacy PO-approval retirement** (D9/R-003). Cutover admits **new transactions only** (D10): nothing historic migrates; open legacy POs finish on the legacy flow.

## 0. Preconditions (all must be ✅ before a production window is booked)

| # | Item | Owner |
|---|---|---|
| P1 | Full test suite green on staging (`--test-enable`, tags `beast_proc` + `beast_e2e`) incl. regression over the touched existing modules | Dev |
| P2 | UAT evidence for the 6 route journeys + Fast Track + NCR + closure-blocker scenarios appended to PROGRESS.md | PM / business |
| P3 | Guardian users nominated (≤3 per rule) and created in `beast.guardian.rule` (START_HERE open item 1) | MDLBEAST |
| P4 | Day-1 sourcing thresholds confirmed or revised in the published `SOURCING.ROUTES` config version (open item 2) | Procurement |
| P5 | Catalogue master data + Finance's authoritative dimension labels loaded (open item 3; replace the 3 seeded placeholder labels) | Finance/Procurement |
| P6 | DoA matrix reviewed: `hr.department.approver` migration output signed off (mapping report from the ZAPR01 wizard) | Finance/Procurement |
| P7 | Juro credentials confirmed on the target DB; `beast_contract.juro_simulation` = **False** | IT |
| P8 | Codebase snapshot current: `odoo-infra-staging-v2` == production custom addons (re-verify register entries if drifted, START_HERE open item 6) | IT |
| P9 | Full DB backup + filestore backup taken and restore-tested | IT |

## 1. Install sequence (staging, then production)

1. Deploy `addons/` to the server addons path (keep the existing custom addons path unchanged).
2. `-u base` not required; install: `odoo-bin -d <db> -i beast_proc_core,beast_proc_theme,beast_proc_mof,beast_proc_approvals,beast_proc_catalogue,beast_proc_pr,beast_proc_budget,beast_proc_vendor,beast_proc_sourcing,beast_proc_tender,beast_proc_evaluation,beast_proc_award,beast_proc_contract,beast_proc_po,beast_proc_delivery,beast_proc_fasttrack,beast_proc_reporting --stop-after-init` (dependency resolution orders the rest).
3. Verify installability log: zero errors; all crons registered (audit-chain verify, SLA, role sync, framework expiry, tender close, FT expiry, guardian escalation, quarterly aging).
4. Smoke: open ZHOME via the T-code palette; run one draft PR through submit on a test record; delete it.

## 2. Configuration activation

1. **Roles**: assign the 22 canonical roles via `beast.role.assignment` (effective-dated). Verify SoD seeds active (ZSOD01).
2. **DoA seed migration**: run "Migrate Legacy DoA" wizard (dry-run → review mapping report → live). Confirm every `hr.department.approver` row reproduced (T-APR-3 fidelity check runs as part of the suite).
3. **Dimensions**: confirm the 3 enabled registry rows map to the live levels 1–3 analytic groups; set Finance labels; leave 4–10 disabled. Run ZMOF01 Simulate on a sample line — no mandatory+hidden conflicts.
4. **Sourcing thresholds**: confirm/republish `SOURCING.ROUTES` (maker-checker path for any change).
5. **Juro status map**: review `beast.juro.status.map` rows against actual Juro workspace statuses; adjust mappings (`is_signed` flags) to the workspace's vocabulary.
6. **Notifications**: activate the NTF rules needed Day-1 (in-app + email; Teams stays off per D10).
7. **Feature flags** (all default OFF/safe): `beast_po.disable_legacy_approval=False`, `beast_mof.enable_layer3=False`, `beast_contract.juro_simulation=False`.

## 3. Legacy PO-approval retirement (D9/R-003) — phased

**Stage A — coexistence (go-live day):** flag OFF. Every PO (BEAST-originated or not) still satisfies `purchase_approvals_flow`'s requirement. BEAST-originated POs additionally run the merged guard (issuer-only + contract gate). Nothing changes for in-flight legacy POs.

**Stage B — BEAST POs released (after first clean week):** set `beast_po.disable_legacy_approval=True`. BEAST-originated POs confirm through the merged guard alone (an approved shim satisfies the legacy check; audit `PO-LEGACY-SHIM` documents each). Non-BEAST POs keep the legacy approval flow untouched — verified by the T-APR-2 test matrix.

**Stage C — retirement (cutover completion, once no open legacy POs remain):**
1. Verify: `purchase.order` records with `state in ('draft','sent','to approve')` and no `beast_po_control_id` → zero (or business-accepted list).
2. Uninstall is NOT performed (the module carries `hr.department.approver` history and department requirements); instead the PO-approval linkage is retired: archive the legacy `approval.category` used by `purchase_approvals_flow` PO requests, communicate that new POs originate only from BEAST controls, and restrict `purchase.order` create to the BEAST path (record rule/ACL adjustment, prepared as a small server action in this repo at Stage C time).
3. Keep the shim path active for the transition tail; remove the shim category after one clean quarter (config action, reversible).

**Rollback:** each stage is a config flag / data action — flip `beast_po.disable_legacy_approval=False` to return to Stage A instantly. No code rollback required below Stage C.

## 4. Config transport & checksums

- Export the published `beast.config.version` rows (with `checksum`) from staging; import into production; verify checksums match (`_compute_checksum` equality) before activation. Any mismatch = re-review, never force.

## 5. Verification (production, before opening to users)

1. `beast.audit.event._cron_verify_chains()` manual run → zero failures.
2. One synthetic PR journey end-to-end in a rehearsal company/context, then cancelled (audit retained by design).
3. Portal: one test vendor invitation → acknowledge → (no live tender) — pages render, counters correct.
4. Dimension reconciliation wizard on the empty landscape → clean.
5. ZHOME KPIs render for a requester, buyer and auditor test user (field security check).

## 6. Hypercare (first two weeks)

- Daily: audit-chain cron result, guardian alert queue, SLA breach report, exception register review.
- The Guardian ack SLA (4h default) and FT post-use reviews are live from day one — brief the nominated Guardians before Stage A.
- Weekly: dimension reconciliation report to Finance; open-PO aging to Procurement.

## 7. Deferred/parked items (tracked, not blocking)

- Dimension enforcement beyond PR level — parked by design ("until we want to do that", D4).
- Teams notification channel (D10) — post-go-live.
- Arabic localization — platform is AR-ready; translation files scheduled post-go-live.
- Layer-3 AA-group-sequence rules — behind `beast_mof.enable_layer3`, business decision pending.
