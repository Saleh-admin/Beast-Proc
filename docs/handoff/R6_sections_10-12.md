# Register — sections 10–12 (agent 6)

TOP GAPS:
1. [3073/3078] Configuration SIMULATOR missing — action_simulate is a status flip; build resolver TransientModel (sample entity/BU/category/value/risk/user → resolved fields, stages, owners, approvals, SoD conflicts, SLAs, notifications, report access).
2. [3223-3273] Report catalogue: only 10 of 24 named reports seeded (spec talks 70+) — missing ZREP-PR-002/005, BUD-001, SRC-004, TND-004, EVL-001/003, AWD-004, CTR-003, DEL-001, VND-004, FT-002, TASK-001, MGT-001/002 + delivery/task/management datasets + category taxonomy.
3. [2951-2965] Exception/Guardian register unstructured — model the 6 field groups (identification/authority/stage impact/control impact/timing/outcome) or computed reporting view.
4. [3058-3059] Fast Track / override CONFIG surface missing — beast.fasttrack.policy (authorized roles, permitted stages, target levels, residual controls, deviation approval).
5. [2928-2930] FT stage skip not user-selectable; parallelize entirely absent (+dependency validation).
6. [2948/3056] Guardian ack_mode (any/lead/all) + Lead Guardian + per-rule SLA/escalation missing.
7. [3205-3222] Report Builder thin — parameters, calculated fields (governed formulas), per-field seq/format/drill, layout, RECURRING schedule missing.
8. [3071/3079] Compare-Version, Export Configuration, Transport missing (checksum exists).
9. [3280] Query-size/perf limits not enforced; async never auto-triggers.
10. [3279] Restricted-field strip not audited.

SECONDARY:
- [2925] FT original-route read-only snapshot missing.
- [2939] residual actions lack owner + blocking flag.
- [2941] policy-deviation second approval missing.
- [2950] guardian independence not enforced at assignment.
- [2970] controls dataset lacks value/reason/skipped/residual/outcome; ZREP-FT-002 not seeded.
- [3036] ZRPTC01 tcode missing (ZREP01/ZRPTB01 instead) — alias.
- [3044] access to sensitive config not logged.
- [3048] role assignment lacks is_primary flag.
- [3152] shared variant approval workflow missing.
- [3158] F8 doesn't surface execution metadata; dataset version missing.
- [3160-3173] calc fields, scheduled delivery, metadata footer missing (native ALV otherwise).

IMPLEMENTED highlights: FT gates (reason/evidence/expiry/declaration/guardian rule), guardian fan-out + per-guardian ack/task/escalation cron, protected stages unskippable, exception register auto-created + delete-protected, config lifecycle + maker-checker + immutability + effective dating, ZPOL01/ZSLA01/matrix config surfaces, semantic layer single-door + field-strip + RLS + audits, 11+ datasets, odoo_status read-only.
