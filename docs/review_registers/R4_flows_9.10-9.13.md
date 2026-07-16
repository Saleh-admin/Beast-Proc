# Register — flows 9.10–9.13 (agent 4)

TOP GAPS (verbatim from reviewer):
1. [1808-1811 / 2002-2006] Conditions/returns do not create tracked blocking tasks (committee approve_conditions AND award approval conditions). committee_vote.py:34-37 stores text only; no beast.task with SLA/evidence. Flow-necessary. → Spawn evidence-required tasks that block progression.
2. [1967-1970] DoA approval decision set incomplete — only approve/refuse(+targeted return); missing conditions, clarification, no-award, delegate. approval_bridge.py:274-317. → Extend decision types.
3. [1923-1924 / 2002] No first-class "no-award" outcome — only admin cancel. beast_award.py:587-612. → Add controlled no_award decision/state.
4. [1936-1937 / 2000] Guardian not alerted on exceptional/non-lowest or Fast-Track award — guardian_flag=False at approval (beast_award.py:539). → Raise guardian flag + notification when non_lowest_applicable.
5. [2121-2127] Contract gate ignores "required review approvals" — check_po_gate checks only signed+coverage; Finance/Tax/HSE/InfoSec reviewer kinds don't exist (beast_contract.py:43-50). → Add reviewer kinds + gate on open reviews.
6. [1947-1951] Propose computes only highest_combined — other bases never auto-proposed (beast_award.py:300-352). → Extend propose logic per basis.
7. [2260-2263] Vendor acknowledgement lacks clarify/reject-with-reason/mobilization-date — only accept (po_control.py:490-515, portal :79-101). → Add ack decision + reason + start-date.
8. [1820-1823 / 1854] Closure-pack distribution to observers + per-recipient access/download/ack logging — only logs document opens (closure_pack.py:245-258). → Distribution list + per-recipient ack log.
9. [2101-2104] Coverage validation fuzzy, omits entity/scope/rates ("exact, not keyword-only") — beast_contract.py:278-290. → Exact entity match + scope/rates fields.
10. [2240-2243 / 1975-1982] PO readiness lacks scope/price/dates/tax/capex rows (po_control.py:59-66); award recommend lacks open-blocking-task guard. → Add checklist codes/guards.

PARTIAL/SECONDARY:
- [1804-1807] configurable attachment mandate on votes not enforced.
- [1816-1819] closure pack missing criteria-definition, tasks list, embedded audit sections.
- [1824-1830] role-based redaction of pack not enforced (confidentiality flag only).
- [1943-1946] award readiness: no independent quorum/COI/blocker re-verify (relies on committee-closed).
- [1963-1966] award endorsement lacks return/reject paths (endorse-only).
- [2097-2100] no Juro index fuzzy-search wizard (vendor/category/scope/dates).
- [2105-2108] work-item kinds missing Finance/Tax/HSE/InfoSec reviewers + Juro template link.
- [2113-2116] signed Juro doc not stored as controlled beast.document; dates/value not auto-pulled.
- [2244+] intentional DEVIATION (D9): PO approval consolidated at PR — confirm supersedes spec text.

IMPLEMENTED highlights: votes enum exact, vote immutability, chair endorsement, split-100%, BAFO preserve, award freeze/immutability, contract triggers (all 7), status map/sync, PO gate (CTR-001), PO generation without retyping, issuer-only transmit, revision preservation, framework-coverage derivation.
