---
name: beast-proc-automation-program
description: "Standing directives + delivery order for the procurement-automation program (spend pools, routing, auto-evaluation, catalogue, event/EPA, scope package, UI redesign)"
metadata: 
  node_type: memory
  type: project
  originSessionId: 103fc53c-95ff-48ed-a474-eaca10134af6
---

Procurement Automation & Sourcing Improvements program (started 2026-07-17).
Governing docs in repo: `docs/FIT_ASSESSMENT.md` (fit table + Option-A/B
decisions) and `docs/ENHANCEMENT_BACKLOG.md` (queued items). See also
[[beast-proc-dev-environment]].

**User-confirmed execution decisions:**
1. **Autonomous, report per batch.** Run straight through the batches; after
   each: full suite + Playwright gate + commit + a concise summary (what was
   built, architectural decisions, deviations+justification, blockers/risks).
   Stop ONLY if a significant architectural decision would materially affect
   later batches.
2. **Survey: reuse Odoo survey builder + extend** (weighted questions/matrices,
   committee assignment, eval templates, procurement question types, survey
   propagation, auto-evaluation). Keep models drag-drop-ready for later. NO
   bespoke drag-drop builder this iteration.
3. **UI redesign = one dedicated pass AFTER all functional work** (design pack:
   Odoo-native workspaces, teal primary / muted-purple accents, decision-first
   layout, status bars preserved). NOT interleaved.
4. **Migrate the PR's 4 loose Binary slots** (scope/spec/schedule/cost) into
   governed `beast.document` rows inside a `beast.scope.package` — one-time
   idempotent backfill preserving files/ownership/relationships/references.
   Single doc approach going forward.

**Delivery order — STATUS (functional program COMPLETE, suite 456 green):**
1. ✅ Spend Pool + routing inputs + Evaluation Template (96bd2f8)
2. ✅ Automatic evaluation/survey/committee/reviewer generation (e65e985)
3. ✅ Committee weighting + sections + weighted-score hierarchy + drill-down (bf7e5c3)
4. ✅ Evaluation command-centre dashboard (ca7ff58)
5. ✅ Catalogue search + synonyms + proposal + merge (b2a30a1)
6. ✅ Event model + EPA recommendation + ERR (18a5e2f)
7. ✅ Scope Package + document consolidation/migration (406ee5f)
8. ✅ Super-admin override service + RFQ Health foundation (a6a47af)
   Final report: docs/FINAL_IMPLEMENTATION_REPORT.md (96b6d49).
**PHASE 2 (started 2026-07-18) — user directions + decisions:**
- **PR = central hub**: every stage surfaces as a TAB on the PR (like Sourcing
  does via sourcing/pr_ext.py) — Tendering, Evaluation, Award, Contract, PO —
  each showing the stage section + computed route + proxy actions. Build ALL
  stages at once (user chose).
- **Auto-advance on completion**: stages move forward automatically when
  complete (submissions closed → evaluation; evaluation+committee done →
  awarded; etc.), not just gated against early advance.
- **Tender tab**: pick tender path from a template (create if none); buyer can
  prompt requester to build a WEIGHTED survey via drag-drop; template holds 1+
  surveys with weights; shareable to external users.
- **Survey builder decision**: build a custom DRAG-DROP UI on top of Odoo's
  EXISTING survey app (native survey.survey/survey.question data + BEAST weights
  layered on) — only build from scratch if wrapping the native app proves too
  tangled. (This refines the earlier 'reuse + defer drag-drop' choice.)
- **Workflow builder = full authoring** (user chose build-this-phase): set
  preconditions (Context, Department) that COMPUTE which stages/path a requester
  takes; closest-rule match (context+dept beats context-only, defaults from
  requester input); per-flow specify allowed sourcing paths + required scope
  packages.
- **UI**: palette retune deployed but too subtle — user wants CRISP, non-generic,
  key-info-popping structural redesign (verify by screenshotting beast_dev; the
  PR hub is the centerpiece). User's last message was truncated at 'As for the'.
- Phase-2 batch order: A) PR hub all-stage tabs + crisp UI [DONE adc25dc]
  B) auto-advance  C) tender tab + drag-drop weighted survey on survey.survey
  D) workflow precondition/route engine. Same rhythm: suite + Playwright gate +
  commit each.
- **Inline catalogue create [DONE, follow-up batch]**: 'Find / Add Item' wizard
  on the PR line → tokenised keyword search (KEEP IT — user loves it); can't
  find → 'Create New Item' auto-creates a USABLE provisional item inline
  (published immediately, never blocks the requester), one_time flag optional;
  submitted wording becomes a keyword. CM classifies after the fact via
  action_classify_standard (add/reclassify) / action_mark_one_time. New fields:
  beast.catalogue.item.item_class (standard/provisional/one_time),
  provisional_origin; create_provisional() helper.
- **VENDOR SURVEY clarification (for batch 2C) — user 2026-07-18:** the tender
  templates hold surveys for BOTH sides: a buyer/committee 'self' evaluation
  survey AND a vendor-facing 'vendor survey'. The VENDOR SURVEY can only be
  filled by vendors whose portal.vendor.state == 'approved' (portal.vendor is
  the qualification system of record, R-002; beast.vendor.profile is the BEAST
  control record). After the vendor survey they may fill an ENGAGEMENT survey.
  A vendor NOT approved on portal.vendor must FIRST complete the existing
  portal.vendor qualification/onboarding survey before the vendor/engagement
  surveys. ENGAGEMENTS must be STORED per vendor (persistent engagement record
  on the vendor). Build all this into 2C. (Open Q to confirm: is 'engagement'
  a survey TYPE + a stored engagement record per tender participation?)
  CONFIRMED + deepened (user 2026-07-18): 'engagement' IS a survey type + a
  stored per-vendor engagement record. Surveys attach PER COMMITTEE — every
  committee level (Technical, Commercial, Procurement, …) can add its OWN list
  of surveys (each of the vendor/self/engagement kinds). So the survey model in
  2C is: committee → many surveys, each tagged kind = self|vendor|engagement,
  each weighted; vendor/engagement surveys gated on portal.vendor approval;
  the weighted-score hierarchy (batch 3) rolls survey → committee → overall.
  TEMPLATE FLOW (user 2026-07-18): the 'tender template' IS a full tender
  configuration = beast.evaluation.template (batch 1: committees + weights +
  criteria) EXTENDED with the per-committee surveys. During tendering the
  buyer picks: (a) an existing template (leave selection open — any template
  that fits), or (b) build from scratch (new template + choose/build surveys
  via drag-drop). The REQUESTER may SUGGEST a template; the BUYER CONFIRMS it
  during the tendering stage. Auto-generation (batch 2) already spawns
  evaluation+committees from the spend pool's evaluation_template; 2C wires the
  buyer's confirm-template-during-tendering step + per-committee surveys +
  requester suggestion.
- **'+ Scope Package' button on the PR (user 2026-07-18):** requester can add
  ADDITIONAL required documents on the request via a '+ Scope Package' button
  (below the docs area) — a small wizard: context/name (Char) + description
  (Text) + optional file (Binary) → creates a beast.document in the PR's scope
  package (get_or_create_for). Small standalone batch built on batch-7 scope
  package.
- **Config-gated VENDOR RECOMMENDATION (user 2026-07-18):** if enabled in
  configuration (a param/flag), a requester can RECOMMEND a vendor — must fill
  a reasonable amount of seed info so the vendor can complete the vendor
  onboarding form on portal.vendor. Effect: the vendor becomes CONSIDERED only
  (a candidate/invited onboarding) — NOT chosen, let alone accepted; still goes
  through qualification/approval. Implement: config flag
  (beast_vendor.allow_requester_recommendation) + a recommend-vendor wizard on
  the PR/sourcing that seeds a portal.vendor (state 'new'/invited) + a
  beast.vendor.profile (unqualified/in_progress). Standalone batch.

9. UI redesign pass (design pack) — IN PROGRESS. Foundation done (086ee89):
   beast_proc_theme retuned to teal primary + muted-purple accent (all
   screens at once). Per-screen polish pending — best steered interactively
   against rendered beast_dev with the user's eyes (design judgment).
   NOTE: Playwright S4 claim-pool checks are occasionally flaky (timing) —
   clears on re-run; not a regression.

**Key architecture rules (from the fit report):** ONE engine per concept — extend/
orchestrate, never duplicate. Routing stays `action_assess_route`; approvals stay
`beast.approval.matrix` (spend-pool/playbook = scoping input, no 2nd approval
engine); EPA stays `beast.fasttrack`; documents consolidate into `beast.document`.
Four NEW authoritative models only: `beast.spend.pool` (core), `beast.evaluation.template`
(evaluation), `beast.event` (links to analytic L9, doesn't replace it),
`beast.scope.package` (groups beast.document). Override service finally wires the
orphan `group_role_overrider` with audited old/new-value overrides. pg_trgm may be
absent → fuzzy search degrades to tokenized keyword/synonym ilike (log which mode).
