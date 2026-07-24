# Command Center — Current-State Reconciliation (R2 Deliverable 1)

**Date:** 2026-07-24 · **Source:** live `beast_dev` menu enumeration at commit
`e84dca3` (79 BEAST menus, 64 actionable) reconciled against
`docs/CLAUDE_DESIGN_PROMPT_88_TO_5_COMMAND_CENTER.md` §H.
The referenced `UI_EVERY_PAGE_ONE_WEEK_REPORT_2026-07-23.md` 88-page register
is **absent from the repo** (decision N5); the live 64 actionable actions plus
the standard Odoo apps a user also sees account for the "88" order of
magnitude. This document is the authoritative register until N5 resolves.

## Runtime verification (design prompt "known environment issues")

| Check | Result |
|---|---|
| Repo/commit the server runs | this repo, `additional-changes` @ `e84dca3` (HEAD) — no `Beast Proc Copy` mismatch; `odoo.conf` paths all point here |
| `/web/login` availability | HTTP 200, 14 KB in 0.24 s |
| Asset-bundle resets | historic, machine-load-induced (documented in the dev-environment notes), not a code defect; re-verify with the Playwright gate per UX batch |
| Internal login → `/vendor` | **REAL BUG, fixed in R2.1**: `custom_vendor_portal.NewAuthSignupHome._login_redirect` ends `return super()._login_redirect(uid, redirect='/vendor')` unconditionally — every login, internal admins included, landed on the vendor portal. BEAST override in `beast_proc_reporting/controllers/main.py` keeps `/vendor` only for share users with a `portal.vendor` profile; landing paths are config-first (`beast_home.landing_internal/portal/vendor`). |

## Load-bearing findings

1. **Zero menu-level group gating.** None of the 79 BEAST menus carries
   `groups_id`; only 2 of 93 window actions are gated (both catalogue).
   Visibility today = ACL/record-rule side effects only. The R2
   **navigation-gating batch** is genuinely needed, and the design prompt's
   rule 8 (server-side authorization is mandatory) is already satisfied by
   ACLs — the work is presentational grouping, not new security.
2. A **Command Center already exists** (`beast.home.dashboard`, ZHOME, under
   Reporting) — R2 grows it into the role-aware shell rather than adding a
   second landing surface.
3. The five-workspace mapping below is orchestration only — every row keeps
   its existing model/action (design-prompt rules 4–6).

## Register — disposition per design prompt §H

Levels: **P** primary workspace · **E** embed contextually ·
**A** admin/restricted utility · **L** legacy/frozen.

### → Buy Something (P)
| Menu | Model | Disposition |
|---|---|---|
| Purchase Requests / Create PR (ZPR01) | beast.proc.request | P — becomes the guided intake entry |
| Catalogue / New Item Requests | beast.catalogue.request | E — "Request a new catalogue item" entry choice |

### → My Work (P)
| Menu | Model | Disposition |
|---|---|---|
| My Role Workspace | beast.task | P — the aggregation source for the My Work inbox |
| My Notifications | beast.notification | E — folds into the CC header |
| Comments | beast.comment | E — contextual panel, not a menu |

### → My Requests (P)
| Menu | Model | Disposition |
|---|---|---|
| Purchase Requests / Purchase Requests (ZPR04) | beast.proc.request | P — requester tracker list |
| Purchase Requests / PR Monitoring (ZPR05) | beast.proc.request | P — buyer/monitor variant; requester never needs it |

### → Procurement Cases (P)
| Menu | Model | Disposition |
|---|---|---|
| Sourcing / Sourcing Workbench | beast.sourcing.case | P — the case portfolio |
| Sourcing / Framework Coverage | beast.framework.coverage | E — Strategy section of a case (also feeds R3) |
| Tendering / Tender Monitor | beast.tender.event | P — Tender section |
| Tendering / Bid Management | beast.bid.submission | E — Bids section (confidentiality gates already server-side) |
| Evaluation / Evaluation Center | beast.evaluation | P — Evaluation section |
| Evaluation / Committee Reviews | beast.committee | E — Evaluation section |
| Award / Award Center (ZAWD01) | beast.award | P — Recommendation & Award section |
| Operational Addenda (ZTND) | beast.operational.addendum | E — Tender section (typed layer lands in R4) |
| Events | beast.event | E — case/PR context selector + Event Essentials |
| Category Packages (Required Docs) | beast.category.package | A — configuration of document requirements |

### → Suppliers & Contracts (P)
| Menu | Model | Disposition |
|---|---|---|
| Vendors / Vendor Master & Qualification | beast.vendor.profile | P |
| Vendors / Vendor Scorecards | beast.vendor.scorecard | P — Performance section |
| Vendors / Improvement Plans | beast.vendor.improvement.plan | E — Performance section |
| Vendors / KPI Templates | beast.vendor.kpi.template | A — configuration |
| Vendors / Recommend a Vendor | beast.vendor.recommendation.wizard | E — case Shortlist + Buy Something supplier context |
| Contracts / Contract Register (ZCTR01) | beast.contract.index | P |
| Purchase Orders / PO Readiness & Issuance (ZPO01) | beast.po.control | P — Contract & PO Readiness section |
| PO Change Control | beast.po.change | E — PO context |
| Delivery & Closure / Delivery Tracking (ZDEL01) | beast.delivery.plan | P — Delivery section |
| Delivery & Closure / Goods Receipt (ZGRN01) | beast.receipt | E — Delivery section |
| Delivery & Closure / Service Completion (ZSCC01) | beast.receipt | E — Delivery section |
| Delivery & Closure / Non-Conformance | beast.nonconformance | E — Delivery section |
| Delivery & Closure / Procurement Closure | beast.procurement.closure | E — case Record/closure section |

### → Finance embeds (owned by My Work / case context; Finance role focus)
| Menu | Model | Disposition |
|---|---|---|
| Budget / FP&A Funding Clearance (ZFUND01) | beast.budget.reservation | P for Finance landing; E elsewhere |
| Budget / Clear Budget | beast.budget.clear.wizard | E — always record-contextual |
| Budget / Budget Lines & Availability | beast.budget.line | A — Finance utility |
| Budget / Budget Reservations | beast.budget.reservation | A — Finance utility |
| Budget / Allocations (Ledger) | beast.budget.allocation | A — Finance utility (R1.9) |
| Budget / External Budget Confirmations | beast.external.budget.confirmation | E — clearance context |

### → Restricted utilities (A)
Reporting Center (ZREP01), My Reports, Command Center (ZHOME — becomes the CC
shell), Documents/Document Log, Documents/Scope Packages (E on the case),
Access Requests, Master Data Requests, Catalogue Workbench (ZCAT01 —
buyer/category-manager tool), and the whole **Configuration** tree
(Approval Matrix, Workflows, Role Assignments, SoD, Standing DoA Delegates,
Policy & Thresholds, Configuration Versions, Configuration Simulator, MoF
dimension registry/defaults/simulate, Error Codes, SLA & Notifications,
T-Code Registry) — all stay, role-gated out of ordinary navigation.

### → Oversight utilities (A — Guardian/HoP)
Fast Track & Oversight: Breach Register, Exception Register, Emergency Fast
Track, Emergency Recovery Reviews.

### → Legacy / frozen (L)
| Menu | Evidence |
|---|---|
| Tendering / Template Builder | retired response-template layer (C-track); freeze pending R4 typed addendum |
| Tendering / Field & Template Simulator | tied to the same legacy layer |

## Roles observed (for the R2 access matrix)
Shipped BEAST role groups (config-first resolver on top): requester(all
internal), department head via DoA, buyer, category manager, budget approver
(FP&A), tender admin, bid opener, technical/commercial evaluator, committee
member/chair, legal, PO issuer, receiver, vendor performance owner,
procurement committee + executive procurement committee (R0), HoP, guardian/
auditor, system administrator, vendor (portal), external reviewer (portal).

## Consequences for the R2 batches
- **R2.1 (this batch):** runtime verification + landing fix + this register.
- **R2.2:** design tokens + CC shell client action (grow ZHOME), role-aware
  landing via `beast_home.landing_internal` → CC action; navigation gating of
  the Configuration/oversight trees.
- **R2.3:** Buy Something guided intake over the R1 line model.
- **R2.4:** My Work aggregation + task drawer; My Requests tracker tabs.
Deeper case sections keep opening existing forms (pilot boundary).
