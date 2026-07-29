# BEAST PROC — The Guide (Business & Technical)

One document, two halves. **Part I** explains the platform the way you would
explain it to a colleague — the journey and the ideas behind it. **Part II**
is for the developer/administrator who has to run, extend and deploy it.

---

# PART I — THE BUSINESS GUIDE

## 1. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement control platform on Odoo 14. It turns
procurement into **one governed journey**: from the moment someone needs
something to the moment a purchase order exists, every step happens on one
path, every control lives on that path, and nothing moves outside it.

The spine (owners in parentheses):

```
01 Request (Requester) → 02 Approve (Business · DoA) → 03 Fund (FP&A)
→ 04 Source (Buyer) → 05 Tender (Tender Admin · Vendors)
→ 06 Evaluate (Committees) → 07 Award (Award Authority) → 08 PO (Procurement)
```

Small purchases take the short road — same spine, fewer stops. High-value
needs walk every stage. **Which road applies is decided by configuration,
never by preference.**

## 2. The journey, stage by stage

### Stage 1 — Request: buying starts like shopping
The requester opens **Buy Something**: a browsable catalogue (cards, search,
classification filters) with a persistent cart. Can't find the item? Describe
it in plain words — the request proceeds, and a governed *catalogue request*
goes to the Category Manager in parallel; the requester never waits on master
data. The business justification is stated **once** for the whole request.
The checkout's review step shows everything that will be created — lines,
classification, financial coding, and *what happens next* — before anything
exists.

### Stage 2 — Approvals: the chain is visible
The Delegation of Authority is configuration: value bands and departments
resolve who approves. Approvers work a claimable worklist; a requester can
never approve their own request (dead-ends escalate instead of stalling); and
the requester sees the **whole chain live** on their PR — who approved (✓),
who it waits on (⏳), who comes next (·).

### Stage 3 — Fund: no money, no movement
Every line carries an exact **budget signature** (GL account × analytic
dimensions) that must match a budget line exactly; clearance reserves the
amount all-or-nothing. Shortfalls are handled by governed transfers —
approved, evidenced, audited. If a line's financial signature changes after
clearance, the clearance is flagged stale and re-checked, never silently
trusted.

### Stage 4 — Source: value and risk pick the road
Route floors (Direct / RFQ / RFP / Open Tender) come from the spend-pool tree
and item controls; **the strongest floor of any line governs the package**.
Frameworks are earned shortcuts — a valid, previously competed agreement lets
covered items call off directly, every condition checked. Emergency is a
governed exception with a Head-of-Procurement deadline, never a route.

### Stage 5 — Tender: released means frozen
Release hashes the content — template, criteria, deadlines. The only change
path is a **formal addendum**, notified to every bidder equally and requiring
acknowledgement. Clarifications are published to all, askers anonymous.
Vendors work a guided portal: acknowledge → clarify → fill the validated
**catalogue workbook** (an Excel round-trip generated from the tender's sealed
requested lines, grouped by spend pool, data-validated against product
configuration) → submit the sealed bid — with a live required-actions list so
nothing is missed. Vendors may withdraw (with a reason) any time before close.

### Stage 6 — Evaluate: judged blind, computed openly
Each bid is two **sealed envelopes**: technical (the how) and commercial (the
price). Committees constitute before anyone sees anything — quorum, one chair,
one secretary, a conflict-of-interest declaration from every member.
Reviewers score independently (own scores only until completion; every score
carries a reason; saved scores are immutable — changes only via moderation).
The math is transparent:

```
avg(reviewers) × criterion weight  →  Technical /100
Technical ≥ 70  →  qualified (below 70 = eliminated, price NEVER opened)
60% × Technical + 40% × Commercial  →  ranking
```

The commercial opening is a dual-control ceremony — one authorized opener
authorizes, a *different* one executes, never the tender's preparer — with
every envelope checksum reconciled against its seal.

### Stages 7–8 — Award and PO: decision, then consequence
The committee recommends; the award authority decides (deciding against the
computed outcome demands a documented reason). Once the award chain is
approved, the PO needs no second chain — it inherits the approved identity,
splitting lines by financial signature so the ledger stays clean. Amendments
walk back through control.

## 3. Key concepts

**Spend domains & pools.** One company-wide tree (Domain → Category →
Subcategory) classifies every riyal. The pool is a switchboard, not a label:
it drives the sourcing route floor, the budget identity, the GL inheritance,
and who owns the master data.

**GL-first financial coding.** The GL account's *GL Account Defaults* derive
the analytic dimensions for every line (up to ten levels). Requesters never
see finance jargon; Finance never sees a blank. A value a human set is never
silently changed; derived values follow configuration; conflicts are flagged
for a governed override, never rewritten.

**Sealed envelopes.** Technical and commercial content are sealed separately
and fingerprinted (SHA-256) at close. Technical evaluators can never see
money; a vendor that fails the 70-point technical floor has its commercial
envelope stay sealed **forever** — hard-coded, no configuration can bypass it.

**The control fabric** (present at every stage):
- *Segregation of duties* — requester ≠ approver; preparer ≠ opener;
  authorizer ≠ executor; chairs never rewrite another's score.
- *Audit* — who/when/what/why on every decision; bypass attempts are
  guardian-flagged.
- *Config-first* — matrices, floors, thresholds, committees, dimensions are
  configuration: versioned, previewable, able to strengthen policy but never
  weaken it.
- *Least privilege* — vendors see their own invitations; externals see only
  their assignments; everyone sees exactly enough.

**The Dimension Reconciliation (Finance's safety net).** Compares confirmed
PO lines' dimension levels against their posted vendor-bill journal lines; a
clean run returns zero rows; each divergence names the level, both documents
and both values, and the run is audited (guardian-flagged when drift exists).

---

# PART II — THE TECHNICAL GUIDE

## 1. Architecture at a glance

Odoo 14 (Windows-native dev landscape), 21 `beast_proc_*` addons over a
legacy substrate (`odoo-infra-staging-v2`, notably
`multilevel_analytic_accounting` — the 10-level analytic engine BEAST's MoF
layer depends on and governs).

| Module | Owns |
|---|---|
| `beast_proc_core` | Spend pools, roles/groups, error codes (`beast.error.code`), audit events, SoD rules, workflow engine, playbooks, tasks/SLA, category packages, notifications |
| `beast_proc_mof` | FD dimension registry, per-GL curated L2 lines (`beast.fd.gl.dimension`), THE resolution service (`beast.fd.rule.resolve_line/resolve_schema`) |
| `beast_proc_pr` | Purchase request hub (Buy Something cart/checkout, submission, approval surfaces, DoA preview/live chain, dimension apply/refresh) |
| `beast_proc_approvals` | Bridge to Odoo Approvals (stage requests, claimable role tickets, BEAST read rules) |
| `beast_proc_budget` | Budget lines/versions, signature matching, clearance workspace, reservations, transfers, reclassification |
| `beast_proc_sourcing` | Sourcing cases, route engine, execution packages |
| `beast_proc_catalogue` | Governed catalogue items, synonyms, catalogue requests (Category Manager flow) |
| `beast_proc_vendor` | Vendor profiles, qualification, restriction |
| `beast_proc_tender` | Tender lifecycle (freeze/release/addenda/clarifications), vendor portal, sealed submissions, typed operational addendum, RFP parent lines, catalogue workbook |
| `beast_proc_evaluation` | Committees (+templates/standing), COI, assignments, sealed scoring, My Scoring, moderation, ranking, reviewer portal, closure packs |
| `beast_proc_estimation` | Internal operational estimates (resources, drivers, confidential event pricelists, Arkaz reconciliation) |
| `beast_proc_award` / `beast_proc_po` / `beast_proc_contract` / `beast_proc_delivery` | Award decision, PO control/readiness/amendments, contracts, delivery |
| `beast_proc_fasttrack` | Emergency procurement + exception register (ZEXC01) |
| `beast_proc_policy_pack` | Policy constants as data: Standard Tender Scorecard (T1–T9/C1–C5, 70 floor, 60/40), vendor KPIs |
| `beast_proc_reporting` | Report catalogue, navigation gating, dimension reconciliation, e2e journey tests |
| `beast_proc_workflow_designer` | ZWFD01 drag-drop designer over workflow definitions + matrices |

**Non-negotiable invariants (hard-coded, no config bypass):** sealed envelope
separation; preparer-never-opens (SoD-02); commercial envelopes of
non-qualified vendors stay sealed forever; quorum + COI before evaluation
access; score immutability (moderation is the only change path); route/
evaluation policy floors can be raised by config, never lowered.

## 2. Running it

```bat
:: dev server (DB beast_dev, port 8069)
venv\Scripts\python.exe odoo\odoo-bin -c odoo.conf -d beast_dev

:: full test suite (beast_test; core cascades to all dependents)
venv\Scripts\python.exe odoo\odoo-bin -c odoo.conf -d beast_test ^
  -u beast_proc_core --test-enable --test-tags=+beast_proc ^
  --stop-after-init --http-port=8070

:: one test class
... --test-tags=/beast_proc_tender:TestTenderPortal ...
```

Rules that save hours:
- **Always `--http-port=8070` for tests** while the dev server holds 8069
  (Windows lets both bind; portal HttpCases then hit the wrong instance).
- **Validate green-by-diff, not absolute green**: `beast_test` (restored from
  a demo-carrying dump) holds a fixed pre-existing failure baseline
  (67 names, console stream — see `docs/RELEASE_GATE_EVIDENCE.md`). A change
  is regression-free when the failing set is IDENTICAL and new tests pass.
  Capture the CONSOLE (`> run.log 2>&1`), not `--logfile` — setUp errors
  don't reliably reach the logfile.
- Ad-hoc ORM probes: pipe a script into
  `odoo-bin shell -c odoo.conf -d beast_dev --no-http` with
  `PYTHONIOENCODING=utf-8`; end with `env.cr.rollback()` (or `commit()` when
  seeding deliberately).
- From Git Bash, guard Odoo's `/module:Class` test tags with
  `MSYS_NO_PATHCONV=1` (MSYS rewrites them into Windows paths).

## 3. Data seeding — policy as code (standing directive)

Policy data must be **auto-seeded by module install** (localization-style).
Current matrix:

| Data | Ships as code today | Where |
|---|---|---|
| Spend domain/pool tree | ✅ | `beast_proc_core/data/beast.spend.pool.csv` + `beast_spend_pool_data.xml` |
| Approval matrix templates | ✅ | `beast_proc_core/data/beast_matrix_template_data.xml` |
| Routes / playbooks | ✅ | `beast_proc_core/data/beast_procurement_playbook_data.xml` |
| SoD rules, error codes, T-codes, sequences, crons, notifications | ✅ | `beast_proc_core/data/*` |
| Standard Tender Scorecard + vendor KPIs | ✅ | `beast_proc_policy_pack/data/*` |
| Standard operational addendum (OA-STD, 13 sections) + event-profile applicability | ✅ | `beast_proc_tender/data/addendum_std_seed.xml` |
| Catalogue sample items | ✅ | `beast_proc_catalogue/data/*` |
| **Estimation resources + quantity drivers** | ⚠️ script-only | `tools/seed_estimation_pricelist.py` → **move the generic catalogue + drivers into `beast_proc_estimation/data/`** (per-event pricelists stay operational data) |
| **Branding** (company favicon) | ⚠️ set by hand on dev | add noupdate data (e.g. in `beast_proc_theme`) |
| **Role demo users** (openers, reviewers) | demo scripts | fine for demo DBs; staging users come from real user management |
| Demo scenarios (PRs, tenders, vendors) | demo scripts | `tools/seed_beast_dev_demo.py`, `tools/seed_sourcing_scenarios.py` — never for staging |

**Acceptance for staging:** a fresh DB with `-i` of all 21 modules (plus the
legacy substrate) must produce a working policy configuration with no manual
steps beyond user/role assignment. Known fresh-install landmines of the
legacy landscape are documented in the dev-environment memory notes
(`sale_renting` two-phase install; `wt_analytic_lock.nec_event` required
selection; install order).

## 4. Roles & demo accounts (beast_dev)

| Login | Password | Role |
|---|---|---|
| `admin` | (yours) | System admin — released the demo tender, so SoD-02 blocks it from the opening ceremony (by design) |
| `beast_demo_approver`, `beast_demo_approver2` | `Demo!2026` | Business/budget approvers |
| `Tech_rev1..3` | (set at creation) | Technical evaluators (committee) |
| `com_rev1..3` | (set at creation) | Commercial evaluators |
| `bid_opener1`, `bid_opener2` | `Demo!2026` | Bid Openers — dual-control ceremony pair |
| `requester_test`, `e2e_requester_ui` | (set at creation) | Plain requesters (no accounting/approvals groups — the personas that surface ACL gaps) |
| Vendor portal | via invitation | e.g. E2E Vendor 1 (`/vendor/beast/invitations`) |

## 5. Where things are (quick nav)

- Requester: **BEAST → Buy Something** (catalogue-first) → checkout → PR form
  (live approval chain, Approvals tab, budget workspace).
- Vendor: `/vendor/beast/invitations` (required actions, workbook at
  `/vendor/beast/invitation/<id>/pricing`, sealed submit).
- Evaluation: **BEAST → Evaluation → Evaluation Center / My Scoring /
  Committee Reviews**; external reviewers: `/reviewer/beast`.
- Finance: budget clearance workspace on the PR; **Reporting → Dimension
  Reconciliation (Finance)** (worked example: PO `P00023`).
- Config: **BEAST → Configuration** (role-based sections); workflow designer
  ZWFD01; spend pools; GL Account Defaults + FD registry (MoF).

## 6. Troubleshooting the classics

| Symptom | Cause / fix |
|---|---|
| Portal HttpCase tests randomly see login pages | Both servers bound 8069 — use `--http-port=8070` |
| "No active workflow definition BEAST.PR-EVENT" | Route resolution vs retired workflow definitions — fixed `28d6b78`; check definitions active |
| Requester AccessError on accounting models at submit | Sudo stripped by recordset union — pattern fixed in `55be62a`; keep accumulators sudo |
| A group sees "everything" on a model | Odoo record rules are permissive-OR **per group with a rule**; a group with NO rule is unrestricted — mirror the rule (see `3176eed`) |
| Web dialog "mandatory field not set" on prefilled fields | The web client strips model-readonly fields from save payloads (see `4e4e1a9`) |
| Module JS silently missing / client actions never mount | Machine under load (gaming): >1.5MB asset transfers reset — verify server-side, not in the browser |
