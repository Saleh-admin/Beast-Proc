# BEAST PROC — Consolidated Program Plan (single source of truth)

Prepared 2026-07-21. This is the one document to ship/track the whole program. It folds
in the audit remediation, the Track-E cost-sheet redesign, the policy-fit review, the
emergency path, and the SoD/DoA findings. Detailed specs live in the referenced docs; this
is the master index + sequencing + the rules every batch obeys.

## 0. How to use this / forking

Two **self-contained workstreams** so work can run in parallel terminals without colliding:
- **Workstream I — IMPLEMENTATION** (§3): sequenced code batches. Touches `addons/`.
- **Workstream II — ANALYSIS & DECISIONS** (§4): non-code — policy deep-dives, design
  decisions, config seeds to specify. Touches `docs/` + produces decisions that unblock I.

The seam: II produces **decisions/specs**; I **builds** them. A fork of I must not start a
batch whose blocking decision (owned by II) is still open (see each batch's `needs`).

## 1. Current state — shipped & validated (ALL UNCOMMITTED on `additional-changes`)

Validated by full-suite DIFF (`-u beast_proc_core`): change-tree failures ⊆ the clean
baseline's ~45 nondeterministic demo-drift failures; all new tests green.
- **Track A** (correctness) — A1 award-chair SoD + ruling-verdict gate · A2 PO close/completion
  wired · A3 frozen goalposts / quorum label / DoA seed stage-code / fast-track guardian gate.
- **Track E** — E1a operational-addendum config · E1b cost-line model (Sheet-2 `Qty×Duration×Unit`)
  + true-cost rollups · **E2** weighted commercial scorer (C1–C5, `is_price` criterion) +
  anticipated-true-cost→C1 + lead-time criterion (commit `6800920`, zero-regression DIFF).
  E2 follow-ups OPEN: default-scorecard wiring (`PP-TENDER-STD` vs `EVT-HIGH/MEDIUM` — policy
  call) and seeding lead-time into the standard card (needs a TEC reweight).
- **Batch F** — emergency path: procurement Raise-Emergency-Request wizard + ERR event-period
  link + auto-seeded fillable root-cause records.

13 files (Track A) + new tender/pr/fasttrack models. Commit checkpoint recommended before
more work (one commit per completed batch is the plan; nothing committed yet per policy).

## 2. Standing constraints (every batch obeys)

1. **PR hub contract / blast-radius** (`docs/PR_HUB_BLAST_RADIUS.md`): keep the 14-stage
   graph frozen; express new controls as **gate conditions**, not new PR stages; `pr_ext`
   additive-only; a stage-graph edit is the only HIGH-blast op → isolated batch + in-flight
   migration + full PR-spanning regression. Group A (all Track E + most policy) is
   PR-transparent; only B1 DoA / B2 category-package / B3 SOW / B4 thresholds touch the hub.
2. **Engine is the sole state-mutator**; no direct `pr.state` writes.
3. **Config-first**: no hard-coded roles/stages/approvals — route through
   `_beast_user_in_authority` + `beast_authority.*` / the matrix.
4. **Validate by DIFF, not absolute green** (beast_test carries ~45 nondeterministic
   demo-drift failures): compare change-tree failure SETS to the clean baseline; new tests
   must pass; the drift set churns run-to-run (`portal.vendor`, e2e journeys, GL/rule).
5. **Commit only when the user asks**; one commit per completed batch; branch `additional-changes`.

## 3. Workstream I — IMPLEMENTATION (sequenced)

Spec: `docs/TENDER_EVAL_REDESIGN.md` (Track E), `docs/POLICY_FIT_REVIEW_2026-07.md` (P0–P3).

### Track E — tender/bid/eval cost-sheet redesign
- **E1a ✓ / E1b ✓** (done).
- **E2 — true-cost + commercial scorer + policy scorecard** `needs: nothing` (D3/D4 resolved).
  Wire `anticipated_true_cost` → **C1 Price** (normalized_price hook); add **Lead-Time**
  criterion; **ADD a commercial-criteria scorer for C2–C5** (today `evaluation.py:1529` is
  price-only — the seeded scorecard is otherwise ignored); seed policy §3.4 scorecard and
  **wire `PP-TENDER-STD` as the default route template**. Migration test: re-point
  `_commercial_price`/comparison grid off `response.template`.
- **E3 — bidding page redesign + vendor-fed catalogue** `needs: E1b`. Three-part portal
  form (questions · cost sheet by classification with add/create catalogue item · docs);
  provisional items → category-manager merge (reuse `create_provisional`/`action_merge`).
- **E4 — category package (required docs)** `needs: nothing`. New record model, resolved by
  context/department; replaces PR `SUBMISSION_DOC_SLOTS` (B2 — PR-moving, additive+flag).
- **E5 — external reviewers + reviewer portal** `needs: D2 (scope of external access)`.
  Committee `member_kind` internal/external + reviewer portal exposing PR key fields +
  scope-package docs.
- **E6 — remove surveys from the vendor bid path** `needs: E3`. Remove `response_template.survey_id`,
  engagement distribution + portal engagement pages + workspace tile + `survey` manifest dep.
  KEEP committee-survey scoring (it is the technical scorer).
- **E7 — seed the SoundStorm Cleaning demo record** `needs: E1–E6`. From the workbook's
  `Cheat Sheet Example` + `Department Code` sheets.

### Policy-fit remediation (interleave with Track E)
- **P0 (cheap, high-value):** commercial scorer C2–C5 (**= E2**); wire `PP-TENDER-STD`
  default (**= E2**); re-seed bands **100k/500k/1M**; fix PO **VAT-inclusive** total +
  `payment_term_id`.
- **P1 (authorities & DoA & SoD):** executive/committee role groups + **>1M→CEO** band;
  **PR DoA** dept-head/delegate resolution + de-dup `business_review`/`doa_approval`
  (`needs: DoA decision` — B1, potentially HIGH-blast); dual-head (Finance+Procurement)
  budget-exception; **SoD invariant** (requester ≠ approver/scorer/endorser on own PR);
  **emergency §8.3 24h HoP hard-approval gate** (F follow-up).
- **P2 (new engines):** subcontracting (§5.3); vendor Tier 1–4; M1–M5 gate; critical-failure
  register; LOI + unsuccessful-vendor notifications.
- **P3 (vendor-perf completeness):** 5-band rating + PIN/dispute clocks; annual-eval +
  renewal gate; post-event 30-day/SAR-500k; contracting review trio; PO scope-change sign-off
  + tiered amendment re-approval; closure invoice-processed check; record-completeness KPI.

### Audit remediation (deprioritised under E; still open)
- **Track B — config-first cleanup**: ~25 hard-coded `has_group()`/role/stage sites →
  `_beast_user_in_authority`. **Track C — de-duplication** (scoring-validation mixin,
  committed-spend/aging helpers, immutability guard, converge committee-template +
  vendor-recommendation onto the PR). **Track D — dead-code** (MoF rule shell, unused
  template/award/report fields, `quorum_count`, dead PR `approved` handoff).

## 4. Workstream II — ANALYSIS & DECISIONS (parallel, non-code)

- **DoA design decision — LOCKED (policy-aligned, resolution-only).** See
  `docs/WORKSTREAM_II_DECISIONS.md` §1. Keep stages; matrix `approver_source='department_head'`
  (→ `pr.department_id.manager_id`) + standing `beast.doa.delegate` + requester-can't-approve
  SoD invariant (V2608 line 358). Queued as the **P1-DoA batch**.
- Full analysis specs (DoA, D2 external reviewers, methods/thresholds, SoD, deep-dives):
  **`docs/WORKSTREAM_II_DECISIONS.md`**.
- **D2 — external-reviewer access scope** (what external reviewers may see). **Unblocks E5.**
- **D6 — ops-cost rate-catalog home** (festival `beast.event` vs addendum). Minor; unblocks
  the seeding detail of E-cost.
- **Threshold/method taxonomy design** — method decomposition (Open/Restricted/Limited/
  Reverse/ECI/Two-Stage; Single vs Sole) + band breakpoints; below-3-invitees HoP approval.
- **Deep-dives to finish**: vendor-COI-at-invite + BU endorsement of selection; consolidated
  bid-opening register; SCC issuer authority.

## 5. Reference docs
- `docs/TENDER_EVAL_REDESIGN.md` — Track E full design + worked SoundStorm example.
- `docs/POLICY_FIT_REVIEW_2026-07.md` — consolidated policy discrepancies + P0–P3.
- `docs/PR_HUB_BLAST_RADIUS.md` — the PR-hub invariant + change classification.
- `C:\Users\User\.claude\plans\playful-fluttering-wirth.md` — audit findings + progress log.
- Scratchpad `cheat_sheet_model.md` — parsed workbook model.

## 6. Suggested fork split
- **Terminal A (implementation):** own Workstream I from **E2** onward (E2→E3→E4→E6→E7,
  P0 config fixes), committing per batch, validating by DIFF. Does NOT touch B1/DoA until II
  delivers the decision.
- **Terminal B (analysis/decisions):** own Workstream II — resolve DoA (B1), D2, thresholds/
  method taxonomy, and the remaining policy deep-dives; hand specs back to Terminal A.
- Shared: this doc is the contract; each terminal updates its own section + the progress log.
