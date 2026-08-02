# BEAST PROC — Role-Based User Guide Pack

**Audience:** every MDLBEAST user of BEAST PROC, from requesters to auditors.
**Current-state as of 2026-08-02.** These guides describe the system as it is implemented today; anything planned, configuration-dependent, or policy-only is labelled as such. Examples are fictional.

BEAST PROC is MDLBEAST's procurement platform. It runs procurement as one governed journey — a need is requested, approved, funded, competed, evaluated, awarded, contracted, ordered, delivered and closed — with the rules enforced by configuration (workflows, approval matrices, segregation of duties) rather than by memory or e-mail. Each guide in this pack explains that journey from one role's seat: what reaches you, what you must do, what you may see, and what the system will refuse on your behalf.

## How to use this pack

1. Find your role in the directory below and read your guide end to end once; afterwards it works as a reference.
2. Use the [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) to see how your work connects to everyone else's.
3. Walk the [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) to watch complete procurements move through every hand.
4. Look up any term or status in the [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md).
5. If you need to know how a claim in these guides was verified, see the [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md).

A print-ready, branded version of every document is in [`published/`](published/index.html) (HTML, shared BEAST PROC theme). Markdown is the governed source; the published pages carry identical content.

## Role directory

### Request, business and finance

| Guide | Role | You are this if… |
|---|---|---|
| [01](01_requester.md) | **Requester** | you raise needs for your Business Unit (BU) or an event |
| [02](02_business_approver_department_head.md) | **Business Approver & Department Head (DoA)** | you approve requests on business merit or by delegated authority |
| [03](03_budget_approver_fpa.md) | **Budget Approver (FP&A)** | you clear funding, manage budget lines and transfers |

### Procurement and sourcing

| Guide | Role | You are this if… |
|---|---|---|
| [04](04_procurement_buyer.md) | **Procurement Buyer** | you choose sourcing routes and run RFQs |
| [05](05_category_manager.md) | **Category Manager** | you own catalogue items and spend-pool master data |
| [06](06_head_of_procurement.md) | **Head of Procurement** | you own procurement governance and exceptions |
| [07](07_tender_administrator.md) | **Tender Administrator** | you author and run formal tenders/RFPs |
| [08](08_bid_opener.md) | **Bid Opener** | you perform the sealed-bid opening ceremony |
| [09](09_fasttrack_user.md) | **Fast-Track User** | you handle genuine emergencies under guardian oversight |

### Evaluation and award

| Guide | Role | You are this if… |
|---|---|---|
| [10](10_technical_evaluator.md) | **Technical Evaluator** | you score quality — never prices |
| [11](11_commercial_evaluator.md) | **Commercial Evaluator** | you score price and terms after the technical lock |
| [12](12_committee_member.md) | **Committee Member (Voting)** | you sit and vote on an evaluation committee |
| [13](13_committee_chair.md) | **Committee Chair** | you chair a committee and endorse its outcome |
| [14](14_committee_secretary.md) | **Committee Secretary** | you organise the committee and its closure pack |
| [15](15_external_reviewer.md) | **External Reviewer** | you are an outside expert scoring technical criteria via the portal |
| [16](16_award_approver_committees.md) | **Award Approver & Procurement Committees** | you approve awards, or sit on the (Executive) Procurement Committee |

### Contracting and execution

| Guide | Role | You are this if… |
|---|---|---|
| [17](17_legal_contract_manager.md) | **Legal / Contract Manager** | you review and execute contracts |
| [18](18_po_issuer.md) | **PO Issuer** | you confirm and issue purchase orders |
| [19](19_goods_receiver_closeout.md) | **Goods Receiver & Closeout** | you receive, certify and close deliveries |
| [20](20_vendor_performance_owner.md) | **Vendor Performance Owner** | you run vendor scorecards and performance |

### Supplier and assurance

| Guide | Role | You are this if… |
|---|---|---|
| [21](21_vendor_portal_user.md) | **Vendor / Supplier Portal User** | you bid and transact as a supplier |
| [22](22_exception_authority_overrider.md) | **Exception Authority (Overrider)** | you may record governed overrides with documented reason |
| [23](23_guardian_compliance.md) | **Guardian (Compliance Oversight)** | you watch fast-tracks, overrides and SoD flags |
| [24](24_auditor.md) | **Auditor (Read-Only Assurance)** | you trace what happened without touching it |
| [25](25_system_administrator.md) | **System / Configuration Administrator** | you configure and operate the platform |

## Group-to-guide mapping notes

- **`group_beast_user`** is the technical baseline every internal BEAST PROC user holds (read-mostly access, tasks, comments). It is not an operational persona and has no guide; record rules scope what each holder actually sees.
- **`group_beast_admin`** is covered by guide [25](25_system_administrator.md).
- **Committee membership is not a security group.** Voting rights come from being constituted onto a committee (guide [12](12_committee_member.md)); the chair/secretary groups only add screen access for those duties.
- **The Department-Head / DoA approver has no group of its own** — the approval matrix derives it from the requesting department's manager chain at decision time (guide [02](02_business_approver_department_head.md)).
- **`group_role_procurement_committee` / `group_role_executive_procurement_committee`** carry a single authority (subcontracting approval bands) and no general system access; they are covered in guide [16](16_award_approver_committees.md).
- **`group_role_closeout_approver`** is covered with the Goods Receiver in guide [19](19_goods_receiver_closeout.md); **`group_role_external_reviewer`** in guide [15](15_external_reviewer.md); **`group_role_overrider`** in guide [22](22_exception_authority_overrider.md).
- The role seed file's comment says "22 canonical roles" while 24 role groups are declared — the committee pair, external reviewer and closeout approver were added by later policy decisions. All 24 are accounted for above.

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
