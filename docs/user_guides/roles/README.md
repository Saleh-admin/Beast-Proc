# BEAST PROC — Role-Based User Guide Pack

**Audience:** every MDLBEAST user of BEAST PROC, from requesters to auditors.
**Current-state as of 2026-08-02.** These guides describe the system as it works today. Anything planned, decided by your site's settings, or policy-only is said so plainly. Examples are fictional.

BEAST PROC is MDLBEAST's procurement platform. It runs procurement as one governed journey: a need is requested, approved, funded, competed, evaluated, awarded, contracted, ordered, delivered and closed. The system itself enforces the rules — workflows, approval charts, and no-conflict rules (the system never lets one person hold both sides of a sensitive step) — so nothing depends on memory or e-mail. Each guide explains that journey from one role's seat: what reaches you, what you must do, what you may see, and what the system will refuse on your behalf.

![The BEAST PROC journey — one controlled record from need to closure](published/assets/figures/lifecycle_00.svg)

*Figure — the journey every guide is written against.*

![The Command Center — the home page tiles that take each role to its work](published/assets/screens/zhome_command_center.png)

*Screenshot — the Command Center home page. All screenshots in this pack come from a demonstration system: names, numbers and records are sample data.*


## How to use this pack

1. Find your role in the directory below. Read your guide end to end once; after that it works as a reference.
2. Use the [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) to see how your work connects to everyone else's.
3. Walk the [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) to watch complete procurements move through every hand.
4. Look up any term or status in the [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md).
5. If you need to know how a claim in these guides was verified, see the [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md).

A print-ready, branded version of every document is in the [published pages](published/index.html). Those pages carry identical content; the documents here are the governed source.

## Role directory

### Request, business and finance

| Guide | Role | You are this if… |
|---|---|---|
| [01](01_requester.md) | **Requester** | you raise needs for your Business Unit (BU) or an event |
| [02](02_business_approver_department_head.md) | **Business Approver & Department Head** | you approve requests on business merit or by approval authority |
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
| [22](22_exception_authority_overrider.md) | **Exception Authority (Overrider)** | you may record governed overrides with a documented reason |
| [23](23_guardian_compliance.md) | **Guardian (Compliance Oversight)** | you watch fast-tracks, overrides and no-conflict alerts |
| [24](24_auditor.md) | **Auditor (Read-Only Assurance)** | you trace what happened without touching it |
| [25](25_system_administrator.md) | **System / Configuration Administrator** | you configure and operate the platform |

## How access roles map to these guides

Administrators assign access roles to people in the role configuration screen. A few notes on how those roles line up with the guides:

- Every internal user holds a basic access level that lets them see, comment on and complete tasks on what concerns them. It is not an operational role and has no guide of its own — the system decides what each person actually sees.
- The administrator role is covered by guide [25](25_system_administrator.md).
- **Committee membership is not an access role.** Voting rights come from being placed on a constituted committee (guide [12](12_committee_member.md)); the chair and secretary roles only add the screens those duties need.
- **The department-head approver needs no access role of its own** — the system finds the right department head from the requesting department's management chain at decision time (guide [02](02_business_approver_department_head.md)).
- The two procurement committees (standard and executive) carry a single authority — approving subcontracting within their bands — and no general system access. They are covered in guide [16](16_award_approver_committees.md).
- The closeout approver is covered with the Goods Receiver in guide [19](19_goods_receiver_closeout.md); the external reviewer in guide [15](15_external_reviewer.md); the overrider in guide [22](22_exception_authority_overrider.md).
- The system defines 24 access roles in total. All 24 are accounted for in the guides above.

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
