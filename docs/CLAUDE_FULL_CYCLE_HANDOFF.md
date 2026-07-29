# CLAUDE — BEAST PROC Full-Cycle Handoff (2026-07-29)

This is the developer-handoff master file for branch **`additional-changes`**
(177 commits ahead of `main`, pushed to
`https://github.com/Saleh-admin/Beast-Proc`). It contains the merge runbook,
the complete commit ledger, the validation evidence, the seeding directive,
the demo credentials, and the index of every companion artifact — in that
order, because **item 1 is the goal: code review and merge to the actual
staging server.** Everything else serves it. Only after §1 is done does §7
ask whether further changes should be developed.

---

## 1. THE GOAL — code review → merge → staging

1. **Open the pull request** (no `gh` CLI on this machine — use the web):
   `https://github.com/Saleh-admin/Beast-Proc/compare/main...additional-changes`
   - PR body: use `docs/PR_DESCRIPTION.md` (the earlier config→award era)
     **plus** `docs/ADDITIONAL_CHANGES_LIVE_CYCLE_2026-07.md` (the live
     full-cycle testing era). Together they describe every commit on the
     branch.
2. **Review scope** — the branch touches all 21 `beast_proc_*` addons.
   Highest-risk areas for the reviewer, in order:
   - security artifacts: record rules + ACL rows added/changed
     (`3176eed`, `9b9b63e`, `704ba94`, `af22131`, and
     `beast_proc_approvals/security/approval_rules.xml`);
   - sudo usage: every `sudo()` added carries a justification comment —
     verify the pattern (identity asserted first, model guard is the
     control), esp. `55be62a`;
   - protected invariants unchanged: sealed envelopes, SoD-02 ceremony,
     score immutability, 70-floor validation;
   - the vendor workbook import (`676ff06`, `af8751b`) — parsing user files.
3. **Validation evidence** (how to re-run): green-by-diff on `beast_test`
   against the fixed pre-existing baseline — method, baseline names and
   disposition in `docs/RELEASE_GATE_EVIDENCE.md`; commands in
   `docs/BEAST_PROC_GUIDE.md` Part II §2. Every commit in the live cycle
   shipped with its own tests (see the ledger in §4 — test counts named
   per change in `docs/ADDITIONAL_CHANGES_LIVE_CYCLE_2026-07.md`).
4. **Staging deployment gates** (do these as part of the merge, not after):
   - **Policy-as-code seeding (standing directive, 2026-07-29):** staging
     must come up correct from module install alone — spend domains,
     matrices, routes, scorecard, OA-STD addendum are already module data;
     BEFORE go-live move the estimation **resources + quantity drivers**
     from `tools/seed_estimation_pricelist.py` into
     `beast_proc_estimation/data/`, and company branding (favicon) into
     noupdate data. Full matrix: `docs/BEAST_PROC_GUIDE.md` Part II §3.
   - Fresh-install landmines of the legacy substrate (install order,
     `wt_analytic_lock.nec_event`, `sale_renting` two-phase) are documented
     in the guide; staging installs must respect them.
   - Post-install smoke: the Playwright gate
     (`tools/ui_flow_validation.py`, 15 checks) and the full-cycle probe
     (`tools/ui_full_cycle.py`) — latest results embedded in §5.
5. **Do NOT deploy demo scripts to staging** (`tools/seed_beast_dev_demo.py`,
   `tools/seed_sourcing_scenarios.py`, `tools/seed_estimation_pricelist.py`
   pricelist portion): demo PRs/tenders/vendors and per-event confidential
   rates are operational/demo data, not policy.

## 2. Branch state

- Branch: `additional-changes` · merge-base with `main`: `c1329f8`
- 177 commits, all validated green-by-diff at their time of landing.
- Working tree at handoff: clean except deliberately untracked local
  runtime (`.claude/`, `.tmp/` — now gitignored).
- Live dev DB (`beast_dev`) additionally carries demo state produced during
  the cycle (seeded pricelists, demo users, the reconciliation example
  PO `P00023`) — none of it is required by the code.

## 3. Companion artifacts (all in-repo — this handoff's full set)

| File | What it is |
|---|---|
| `docs/PR_DESCRIPTION.md` | PR body, era 1: config→award redesign + audit remediation + emergency redesign (63 commits) |
| `docs/ADDITIONAL_CHANGES_LIVE_CYCLE_2026-07.md` | PR body, era 2: the live full-cycle testing ledger — every fix/feature with commit ids, plus open policy questions and the seeding directive |
| `docs/BEAST_PROC_GUIDE.md` | The business + technical guide (journey & concepts; architecture, run/test commands, seeding matrix, roles, troubleshooting) |
| `docs/RELEASE_GATE_EVIDENCE.md` | The test-baseline method and disposition (green-by-diff) |
| `docs/CLAUDE_HANDOFF_CONTEXTUAL_GUIDANCE_KNOWLEDGE_CENTER.md` | NEXT-work spec 1 (not started): Knowledge Center + contextual guidance |
| `docs/CLAUDE_HANDOFF_REQUESTER_SUPPLIER_PACKAGE_HEADERS.md` | NEXT-work spec 2 (not started): requester supplier packages |
| `docs/uiux/full_cycle/FINDINGS.md` | Playwright full-cycle probe results (embedded in §5) |
| `tools/ui_walkthrough.py`, `tools/ui_portal_record.py`, `tools/ui_full_cycle.py`, `tools/e2e_*.py` | UI walkthrough / recording / e2e harnesses |
| `tools/seed_*.py` | Demo/dev seeds (see §1.5 for what must NOT reach staging) |
| `BEAST-PROC-Journey.html` (Desktop) + `BeastProc-fav.png` | Presentation deck + the brand logo now used as the app icon |

## 4. The complete commit ledger (`main..additional-changes`)

```
40b54c3 Evaluation start accepts the tender-side hand-off (live finding)
55be62a FD: dimension resolution keeps sudo — requester submit AccessError (live)
780ab0b Branding: BEAST PROC logo as the app icon across all modules
544a07f Committee reviews load a standing committee + workspace crash fix
7ae7eec FD: changed GL Account Defaults re-apply on refresh (live finding)
ee02b67 PR: the approval chain stays visible to the requester after submission
027f3de Buy Something review step: structured summary page (live finding)
59379a0 Buy cart: unclassified catalogue items add without crashing (live finding)
9b9b63e ACL: bid opener reads moderation records (live finding)
704ba94 Nav gating: Bid Opener reaches the Evaluation Center (live finding)
3176eed Sealed scoring is symmetric: commercial evaluators own-only rule (user-caught)
efa7fd0 Command Centre: per-reviewer donuts grouped by committee + refresh
4e4e1a9 My Scoring: web client strips readonly m2o — keep assignment writable (live finding)
abbbd29 Evaluation: My Scoring on the form + reviewer package context
2e8eef3 Evaluation: My Scoring worklist — evaluators just type score + reason
ff444e7 Evaluation: auto-generate scoring assignments at start (live finding)
af8751b Workbook: cross-tender import named + catalogue response confirmable (live findings)
665120d Workbook requested lines carry the cart identity (catalogue item or pool)
676ff06 Vendor catalogue workbook: validated Excel round-trip replaces the web grid
3bf5f4c Portal: vendor required-actions dashboard + RFP line pricing page
61d2a1d Vendor withdrawal: decline participation with reason after acknowledging
570209d Portal: submit-bid page 500 — t-as="env" shadowed the qweb Environment (live finding)
e1ccdfe Committee COI: audited declare buttons on the member rows (live finding)
975c37e Estimation: submitted addendum responses auto-open their estimate
8c4d7c8 Estimation seed: SS24 Arkaz rate card as per-event operational pricelists
70f0b3a Portal: typed cost-sheet lands on the section navigator (live finding)
393d2c0 Pending tender invites: park visibly, auto-invite once qualified (live finding)
7e95440 Deadlock escalation + sourcing package-hold visibility (live findings)
28d6b78 FD: route resolution skips routes whose workflow definition is retired (user-caught: "No active workflow definition BEAST.PR-EVENT")
af22131 FD: B2 dual-role fix — governance ALLOW rules alongside the requester deny rules (user-caught: admin saw an EMPTY approval matrix)
cd9b35f FD: ZAPR01 surfaces CODE-keyed matrix rows (user-caught — invisible DoA)
28eccbd FD-B3h: Clear Budget stays visible until EVERY line is reserved (user-caught on PR/26/00293)
662d8dc FD-B3g: reclassify coverage = mandated dims FILLED — never domain policing (user-caught on PR/26/00293)
1ef0553 FD-B3f: transfers are STRING TO STRING — no dimensional policing at execution (user ruling, final form)
1255927 FD-B3e: reclassify = mandated coverage + values-only; transfers move between self-contained strings (user rulings 2026-07-27)
c709cf2 FD-B3d: reclassification screen — pick EXISTING GL signatures or edit all dimensions; transfer "Fix Destination Dimensions" (user asks)
5b7dada FD-B3c: the governed override passes the post-submission freeze (user-caught)
5ce34d5 FD-B3b: clearance workspace opens SAVED + full-screen (user feedback)
a7a0577 FD-B6c: requester PR creation must not demand accounting ACLs (user-caught)
4732d95 docs: console-captured drift baseline (67 names) + logfile blind spot
549fa1f FD-B6b: coverage-hint crash fix + MULTI supplier recommendations at intake
3671d77 FD-B7: full-suite + live validation evidence (00291/00239), session handoff
632f1e2 FD-B4: universal signature enforcement + identity propagation + §5 transfers
f638d04 FD-B6: catalogue-FIRST Buy Something — browse, cart, mixed checkout
c44c7ec FD-B3: version-first, ACTIONABLE per-line clearance workspace
2ee54c2 FD-B5: tender idempotency at the MODEL layer + harness fixture isolation
3669f99 FD-B1+B2: canonical schema/effective-GL resolver + PR 00291 correction
dcbdd7e FD-B0: blast-radius report for the corrective handoff (diagnosis step 1)
72e92a0 docs: session handoff 2026-07-26 (S1f/S1g shipped, live-test loop state, next threads)
3ac89ad S1f+S1g: the wizard clears visibly PER LINE; cross-GL transfers re-form under the destination GL's rules (user review findings)
08d64a3 UI-R1: requester form cleanup (user page-by-page review)
245198d Scenario 30: governed dimension-correction audit — old/new/user/reason
32266c9 P3-d: vendor portal pages — catalogue home, template, upload, preview, receipt
e3bc6af P0.2: spend pool mandatory on every PR line — the default flips ON
d61dbd1 E2E joint-test fixes: per-line recheck audit, sibling reservations, split-award scoping, consumed-reservation readiness — + the cycle driver
9bf8d54 S1e: clearance wizard + line materializer span the full budget key (L3)
2a11a8e S1d: per-line budget clearance — one account can never fund the rest
9cb60f4 docs: release-gate evidence — §17 scenario disposition + baseline classification
a6ccf96 P3-c: 'Require vendor catalogue response before bid close' toggle
bd72b00 P3-b: structured Excel catalogue import — staged, atomic, immutably receipted
23f383f P3-a: the complete vendor catalogue — isolated items + immutable price versions
582ddae P2-b: requested PR lines auto-populate the estimate (Requested Scope)
0aa4b6c P2-a: responsibility-aware estimation — the hardcoded 'mdlbeast' retires
a6e7b03 P1-e: the cart — lines grouped visually by spend pool with live chips
f0c5904 P1-d: free-text lines are first-class — catalogue-only becomes the opt-in
6f8ef3f P1-c: package-true route assessment — categories and coverage scope to the package
55a7789 P1-b: in-context transfer tracking on the line budget chip
d5972d1 P1-a: cart line-status chips — exact budget, MSA coverage, route per line
fdca6dc P0.3c: Execution Packages view — per-package progress + lineage on the PR
eaa82fd P0.3b: intake grouping — one execution package per compatible line group
fe65c78 P0.3a: execution-package foundation — line ownership + multi-case
5573ac3 S4: awarded-content PO generation — the proportional factor is retired
dc18a42 S3: DoA de-staging — approval-time authority + standing delegates
5fbc8e4 S2: addendum applicability inversion — the event mandates, the matrix shapes content
f47e860 S1c: in-context same-GL transfer with atomic recheck and reservation
5dd61d5 S1b: exact schema-driven budget resolution replaces GL-first scoring
2f492d0 S1a: exactly one active budget allocation per PR line
ab9466c TA-P0a: five confirmed P0 fixes + the TOTAL_AGREED governing docs
924a3e7 R10c: gates drive REQUIREDNESS, not just visibility
a6d6896 R10b: plant rows un-gated + two version-machinery bugs fixed
deabc5d R10a: vendor addendum navigator — cards, live gating, real attachments
5359a5d R9.2: the four subcontracting control points — R9 engine complete
a1a99fd R9.1: the subcontracting policy engine — cumulative 30/50 thresholds
e7af421 R8: the grand financial reconciliation — end-to-end totals reconcile
99182f1 R7: the policy reseed — 70 floor, 60/40, Procurement confirmation
8f5d392 R6.2: vendor-defined items route to governed catalogue requests
1780f8e R6.1: sealed RFP parent lines + vendor Commercial sub-items
7a5cdae R5.2+R5.3: the estimation engine — Arkaz reconciles to SAR 910,465.60
ee59d07 R5.1: estimation module — resource catalogue + confidential pricelist
f8a2fd2 R4.4: Event Essentials prefill + the typed-addendum portal navigator
aa7e18d R4.3: typed addendum responses + release-time schema snapshot
37874f5 R4.2: the day-one canonical typed addendum + Cleaning package
7aece2d R4.1: the typed Operational-Addendum layer (schema v2)
5e12ef2 R3.3: Event Profile × Spend Pool addendum applicability — R3 closes
10ba5a9 R3.2b: the call-off drives the SAME PO lifecycle — R3 exit gate proven
67147cc R3.2a: the framework call-off engine — consolidate, split, consume, except
4f530a2 R3.1: computed per-item MSA coverage — never a stale checkbox
054973e R2.5: My Work tabs + My Requests tracker — the R2 pilot slice closes
402fd28 R2.4: Buy Something — guided intake over the R1 line model
67176ba R2.3b: MRO-proof CC landing via the native Home Action
b9c40bc R2.3: role-aware Command Center shell + BEAST design tokens + CC landing
34377d4 R2.2: navigation gating — the requester surface collapses to its five destinations
8b0286d R2.1: current-state reconciliation + role-correct login landing
e84dca3 R1.9/10: allocation-ledger UI + the R1 exit-gate reconciliation proof
f4e2953 R1.8: evaluation-mode inheritance bounded by the route policy floor
4f1421f R1.7: the ledger follows the money; the PO deviation retires for classified lines
8a33758 R1.6: historic ledger adoption — reservations migrate, classifications backfill deterministically
1e043ec R1.5: atomic reservation + the ledger balancing gate
2432c19 R1.4: the budget allocation ledger
77cde24 R1.3: event/BU context gating + the Event freezes with submission
14b5050 R1.2: classification-first PR lines with server-side resolution
5b74816 R1.1: L1 spend-domain financial control + requester selectability
cc270f5 R0: release guards — frozen policy constants, decision log, baseline disposition, characterization fixtures, committee roles
6116399 Hardening round 2: the cost sheet gets the sealed-envelope treatment
1f52bdc Hardening: enforce at the model boundary what the UI merely displayed
81cea36 Emergency redesign 2/2: skippable stages, vendor floor, config-first gates
d87535c Emergency redesign 1/2: Event Essentials + the red Emergency-request button
6f81b17 Track C final batch: frozen-child mixin, tender-gate helper, states dedup
3f3fc29 Track C batch 6: one DoA resolution for the real request AND the preview
7b7b3d7 Track C batch 5: change-control owns the PO re-approval
2b07502 Track C batches 3+4: one definition of committed spend and PO aging
fa67f84 Track C batch 2: one shared home for the scoring rules
794d940 Track C batch 1: retire the parallel committee-survey scoring engine
7709f9c Track D batch c: retire the fd.rule config layer and inert reporting fields
4a46ca2 Track D batch b: retire unread template/award/scorecard fields
ad26db7 Track D batch a: remove write-only field, unreachable handoff, inert route config
0766071 Track B batch 6: envelope full-access set resolves config-first
a4acf8f Track B batches 5+7: authority mixin for master-data gates + shared constants
df7b2b3 docs: handoff for Tracks B/C/D + parked emergency redesign
9e308b5 Track B batch 3: route non-mixin authority gates via a model-hop
6e0cac4 Track B batch 2: route multi-group / identity+role authority gates through the resolver
c621d3d Track B batch 1: route single-group authority gates through the config-first resolver
949c02b Hide the retired committee-survey layer from the committee form
15f959f Fix: closure-pack compute crashes on an evaluation with no main committee
b4a69c0 tools: enrich sourcing/tendering scenario seed (varied + fully populated)
c16ea46 tools: seed sourcing/tendering test scenarios (bands + multi-vendor tender)
e5e8eb2 chore: ignore Playwright browser profiles + screenshots (keep reports)
bf4e00f Playwright full-cycle test + fix 3 reviewer-portal bugs it caught
39efd11 Batch E7 fix: publish the demo addendum via a state-only record update
e0fdf7b Batch E7: SoundStorm Cleaning demo seed (full-cycle starting point)
79fada8 Batch E6: remove vendor-filled surveys from the bid path (surgical)
8ec9b50 Batch E5b: external-reviewer scoring portal (least-exposure)
0630b96 Batch E3: vendor bidding-page cost-sheet (portal + testable ingestion)
da17269 E-event follow-up: drop the event->RFP route override (sourcing stays the sole route trigger)
5a77ddc Batch E5a: external committee reviewers (member_kind) + commercial-committee bar
0de4b96 Batch E-event: operational addendum on the festival event + auto-route by context
9fae924 Batch E4: category package (required documents) + operational-addendum wiring
18489e9 Batch E1c: wire the operational addendum onto the tender event (set at event level)
958fcaf Fix test_spend_pool regression from the E2 scorecard repoint
d24e300 Batch G (policy §4.3.2): PO carries VAT (config-first) + payment terms; WHT reference
dafa01f Batch E2 follow-up (recover): bump beast_proc_core 14.0.1.0.2 so the PP-TENDER-STD migration fires; drop lead-time test + doc refs
5a06a52 Batch E2 follow-up: default competitive scorecard = PP-TENDER-STD; drop lead-time criterion
afc247b Batch P1-DoA: department-head resolution + standing delegate + requester SoD invariant
4d79d40 docs: integrate Workstream II decision specs + lock DoA (policy-aligned) + E2 status
6800920 Batch E2: weighted commercial scorer (C1-C5) + anticipated true cost -> C1 price
a3c7513 docs: consolidated program plan + policy-fit review + PR blast-radius + tender/eval redesign
e8167be BEAST PROC: Track A correctness fixes + Track E1 cost-sheet foundation + Batch F emergency path
9d50592 Budget matching is GL-primary: analytic accounts record actuals, don't gate
fcd0466 Clear-Budget wizard: selectable candidate-line cards (click to pick)
f3dd015 Revert clear-wizard AA auto-fill on GL pick (kept dynamic labels)
f8d43ea Fix L2 resolver: match the GL rule regardless of is_default_domain
b599cf5 Clear-Budget wizard: dynamic dimension labels + static-on-GL-pick
a4cd384 Dynamic dimension labels + per-dimension value domains across surfaces
77772b1 Fix L2 resolver fallback: legacy GL rule (no curated lines) now derives its native per-level static value + group-type domain
3875244 MoF GL-first Stage 2: L1 tree invariant + governed L2 per-GL dimension layer
c8a9f17 Fix PR Approvers-by-stage list crash: load request_id used by default_order
fe4ad74 Batch E3: non-scoring engagement mode + buyer per-vendor pre-bid gate
3c55338 Batch D1 refinement: multi-select catalogue picker + UoM + auto-set dimensions
00cc600 Fix beast_proc_fasttrack fresh-install ordering: move ERR submenu into menu.xml
f2ea2b8 Batch E2: requester recommend-vendor with reason + docs on the PR (template/PR toggle)
ec32abb Batch D1: prominent catalogue-first intake ("Browse Catalogue") (suite 551)
840a078 Batch D2: route new-item/provisional tasks to the specific category manager (suite 550)
175cd80 Batch D4: reverse-engineer FP&A late-GL mapping onto the catalogue item (suite 548)
a7fbcbc Batch C (part 2): config reorg into role-based sections (suite 546)
4a30442 Batch C (part 1) / P1 Stage 2: retire the Rules L1/L3 menu (suite 546)
a7d2a1e Batch B2 group 2: hide back-office config from requesters (suite 546)
3ad47ca Additional changes Batches A + B1 + B2-g1 (approvals visibility + requester least-privilege)
```

## 5. Playwright full-cycle probe — latest results (verbatim)

| Area | Result | Note |
|---|---|---|
| A-backend form compiles: PR | PASS | |
| A-backend form compiles: addendum | PASS | |
| A-backend form compiles: tender | PASS | |
| A-backend form compiles: evaluation | PASS | |
| A-backend form compiles: category package | PASS | |
| A-backend form compiles: invitation | PASS | |
| A-backend form compiles: score | PASS | |
| D-emergency wizard view compiles | PASS | 1 action(s) |
| B-costsheet render | PASS | |
| B-costsheet submit | PASS | 8 lines |
| B-costsheet totals recompute | PASS | quoted=24000.0 true=24000.0 |
| C-reviewer home | PASS | |
| C-reviewer eval page | PASS | |
| C-reviewer score submit | PASS | scores=1 |

_No console / JS / HTTP-500 / render findings captured on the last run._
(The live-cycle findings that DID exist were each fixed and committed —
they are the ledger in `docs/ADDITIONAL_CHANGES_LIVE_CYCLE_2026-07.md`.)

## 6. Demo credentials & live fixtures (beast_dev only)

| Login | Password | Purpose |
|---|---|---|
| `beast_demo_approver` / `beast_demo_approver2` | `Demo!2026` | Approvers (SoD: admin can't approve own PRs) |
| `bid_opener1` / `bid_opener2` | `Demo!2026` | Dual-control opening ceremony pair |
| `Tech_rev1..3`, `com_rev1..3` | set at creation | Committee evaluators |
| `requester_test`, `e2e_requester_ui` | set at creation | Plain requesters (ACL-gap personas) |

Live worked examples on `beast_dev`:
- Full tender cycle: `PR/26/00307` → `TND/2026/00024` (27 technical scores,
  weighted 75.53 → qualified; ceremony pending user's next step).
- Dimension reconciliation: PO `P00023` — one compliant bill, one
  level-2-recoded bill → exactly 1 divergence, `FD-RECONCILE` audited.
- Estimation: approved "Event Operational Pricelist (SS24 rate card)" on
  SS25 / SS26 / the demo event; estimate auto-derivation live.

## 7. ONLY AFTER THE MERGE — should additional changes be developed?

Once §1 is done (reviewed, merged, staging seeded and smoke-tested), the
question to the product owner is: **which of the queued workstreams, if any,
should be developed next?** Candidates, with their ready specs:

1. **Requester Supplier-Package Headers**
   (`docs/CLAUDE_HANDOFF_REQUESTER_SUPPLIER_PACKAGE_HEADERS.md`) — new
   product layer; both specs require a pre-coding design/blast-radius report
   first. Recommended first of the two (it gates the other's biggest
   content section).
2. **Contextual Guidance & Knowledge Center**
   (`docs/CLAUDE_HANDOFF_CONTEXTUAL_GUIDANCE_KNOWLEDGE_CENTER.md`) —
   self-explaining pages, "Help with this step", governed article library.
   Package-related articles stay draft until (1) ships.
3. **Seeding hardening** — execute the §1.4 directive as code
   (estimation resources/drivers + branding into module data; fresh-install
   CI check that `-i` of all modules yields a working policy config).
4. **Open policy rulings** (decisions, then small code/config):
   D02 `passfail` evaluation mode; `is_price` on the Standard Scorecard's
   C1; workbook proposals' governance timing (import vs close); hard-block
   typed submissions on unanswered RFP lines.

Nothing in this list should start before the merge is done — a moving branch
makes both the review and the specs' pre-coding reports stale.
