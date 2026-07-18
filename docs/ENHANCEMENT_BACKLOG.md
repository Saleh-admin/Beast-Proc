# Procurement Enhancement Backlog (queued)

Companion to `FIT_ASSESSMENT.md`. These are **not** part of the current
implementation. Each records: business value · dependency · suggested phase ·
likely models affected · existing partial support · architectural complexity.
Priority-1 *foundations* from the request (Playbook readiness, recommendation
"why", dynamic required fields, stage checklists, RFQ health) are **not** here —
they are being built now.

---

## Bucket list — requested 2026-07-19

### AI assistant / chatbot — create records from a prompt
- **Business value:** conversational record creation ("draft a PR for 5 laptops
  for Marketing") from natural language; the bot fills a **draft** record, shows
  a **preview**, the user confirms, then the normal rules run (catalogue-only
  lines, FD resolution, budget/DOA matrix, workflow, audit). A UI over the
  existing engines — never a bypass.
- **Route decision:** on-prem deterministic (no data egress, guided phrasing) vs
  Claude-API-backed (true NL, multi-step; PR content leaves the network — a
  MDLBEAST data-governance call) vs self-hosted model. Make the provider
  pluggable.
- **Grounding (key to usefulness):** `catalogue.search_catalogue`, spend
  taxonomy, dept/event lookups, `beast.fd.rule` — all already built; the bot
  proposes, the platform validates.
- **Likely models:** new `beast.assistant.session` / `.message` + an extensible
  intent dispatcher mirroring Action HQ (`_assistant_intents` / `assistant_run`,
  each module contributes). Reuses the catalogue-search + scope-package + vendor
  wizards.
- **Guardrails:** preview-before-create, acting-user ACLs respected, never
  auto-submit (leave draft for the requester), every bot-created record audited.
- **Complexity:** Medium (deterministic) / Medium-High (LLM + guardrails).

### ✅ DONE (bf14060) — Duplicate a workflow build + auto-generate its code
- **Business value:** clone an existing `beast.workflow.definition` (stages,
  approvers, rules) as a starting point instead of rebuilding; auto-generate a
  unique code, appending a suffix/increment when it would collide (plus "an
  extra something if necessary").
- **Likely models:** `beast.workflow.definition` (copy() override for code
  auto-gen + deep-copy of stages/rules) + a **Duplicate** action in the
  workflow-designer client action (ZWFD01).
- **Existing partial support:** the designer already loads/saves definitions and
  Odoo `copy()` exists — the gap is unique-code generation + a designer button.
- **Complexity:** Low.

### ✅ DONE (bf14060) — Consolidate workflow ROUTES into the workflow builder
- **Business value:** configure route preconditions (Context + Department →
  workflow/path + allowed sourcing routes + required scope packages) INSIDE the
  visual builder, not a separate Configuration menu — "configure it all in the
  builder." (They are separate today only as a sequencing artifact: the designer
  ZWFD01 predates the batch-2D route engine.)
- **Likely models:** surface/edit `beast.workflow.route` within the workflow
  designer; extend `designer_load` / `designer_save` to include the definition's
  routes.
- **Existing partial support:** both exist and work separately — just not
  unified in one authoring surface.
- **Complexity:** Low-Medium (designer JS + load/save extension + a routes panel).

---

## Phase 2 — natural extensions of this iteration

### Full Procurement Playbook engine
- **Business value:** configure one reusable strategy that drives route, approval,
  survey, evaluation, committee, docs, governance, competition/negotiation/award
  rules — "configure strategy once, platform executes."
- **Dependency:** Spend Pool + Evaluation Template + routing extension (this iteration).
- **Phase:** 2.
- **Likely models:** new `beast.procurement.playbook` subsuming `beast.spend.pool`;
  references to matrix, evaluation.template, response.template, committee template.
- **Existing partial support:** `beast.spend.pool` (this iteration) already bundles
  the same keys at small scale — the playbook is its superset.
- **Complexity:** High (orchestration + config-version lifecycle).

### Full Approval-Route object
- **Business value:** one record describing assessment→strategy→sourcing→evaluation
  →award→PO→emergency authority as a route, overridable where permitted.
- **Dependency:** Playbook engine.
- **Phase:** 2.
- **Likely models:** `beast.approval.route` orchestrating `beast.approval.matrix`
  resolutions (never a second approval engine).
- **Existing partial support:** matrix + workflow already walk the lifecycle; Config
  Simulator already previews the full resolution.
- **Complexity:** Medium-High.

### Committee Templates (reusable structures)
- **Business value:** reusable committee compositions (e.g. Technical = Technical+
  Commercial+Finance) instead of rebuilding per tender.
- **Dependency:** committee weighting + evaluation template (this iteration).
- **Phase:** 2.
- **Likely models:** `beast.committee.template`(+member lines); referenced by
  evaluation template.
- **Existing partial support:** evaluation template's committee structure (this
  iteration) is the seed shape.
- **Complexity:** Low-Medium.

### Evaluation locking (post-submit)
- **Business value:** lock a committee's submission, require a Procurement Manager
  to reopen — stronger governance/auditability.
- **Dependency:** committee-based evaluation (this iteration).
- **Phase:** 2.
- **Likely models:** `beast.committee` (+lock fields), `beast.audit.event`.
- **Existing partial support:** scores/votes are already immutable; the *committee-
  level* lock+reopen is the gap.
- **Complexity:** Low.

### Custom drag-and-drop Survey Builder (Owl)
- **Business value:** in-app visual survey authoring beyond Odoo's native builder.
- **Dependency:** Odoo 14→Owl component work (or accept native survey builder).
- **Phase:** 2–3.
- **Likely models:** `beast.response.template` + a new Owl client action.
- **Existing partial support:** field types extended this iteration; Odoo survey
  builder already exists as the interim authoring surface.
- **Complexity:** High (legacy-JS stack).

---

## Phase 3 — later platform intelligence

### Vendor recommendation engine
- **Value:** auto-suggest suppliers (category, past awards, performance, geography,
  framework, Saudi content, prior spend, participation history).
- **Dependency:** scorecard + framework + award history (all exist).
- **Phase:** 3. **Models:** `beast.vendor.profile`, `beast.vendor.scorecard`,
  `beast.framework.coverage`, `beast.award`. **Partial support:** scoring, framework,
  award history all exist — needs a ranking service. **Complexity:** Medium-High.

### Vendor clarification portal
- **Value:** suppliers raise clarifications against the sourcing event; all Q/A/
  attachments stay in the record (replaces email).
- **Dependency:** portal auth + `beast.tender.clarification` (exists). **Phase:** 3.
- **Models:** `beast.tender.clarification`, portal controllers. **Partial support:**
  clarification model exists internally; portal exposure is the gap. **Complexity:** Medium.

### Negotiation workspace
- **Value:** structured negotiation rounds (R1→R2→final→award) with value movement,
  comments, approvals.
- **Dependency:** evaluation/award (exist). **Phase:** 3. **Models:** new
  `beast.negotiation`(+round lines). **Partial support:** BAFO round exists on
  evaluation. **Complexity:** Medium-High.

### Recommendation transparency (award)
- **Value:** show *why* a supplier is recommended (tech/commercial/Saudi content/
  risk/performance/negotiation), not just the ranking.
- **Dependency:** vendor recommendation + negotiation. **Phase:** 3.
- **Models:** `beast.ranking.line`, `beast.award`. **Partial support:**
  `calculation_basis` already explains scores. **Complexity:** Medium.

### Procurement SLA engine
- **Value:** planned vs actual vs delay vs owner vs SLA status per stage.
- **Dependency:** timeline events (exist). **Phase:** 3. **Models:**
  `beast.timeline.event`, `beast.task`, new SLA record. **Partial support:** SLA
  hours on stages + task escalation exist. **Complexity:** Medium.

### Award risk assessment
- **Value:** pre-award risk score (competition, single-source, budget variance,
  supplier history, missing compliance, governance exceptions).
- **Dependency:** award + registers + scorecard. **Phase:** 3. **Models:**
  `beast.award`, `beast.exception.register`. **Partial support:** non-lowest/
  single-source flags + guardian audit exist. **Complexity:** Medium.

### Procurement timeline (operational)
- **Value:** single lifecycle timeline PR→…→closure.
- **Dependency:** none new. **Phase:** 3. **Models:** `beast.timeline.event`
  (exists). **Partial support:** per-record journey rail already renders this;
  needs a cross-record view. **Complexity:** Low-Medium.

### Knowledge capture (lessons learned)
- **Value:** capture supplier insights/process improvements at event close to enrich
  future sourcing. **Dependency:** event model (this iteration). **Phase:** 3.
- **Models:** new `beast.sourcing.lesson`. **Partial support:** none.
  **Complexity:** Low.

### Similar-procurement discovery
- **Value:** surface prior similar sourcing (suppliers, winner, duration, values,
  lessons) before starting a new event. **Dependency:** knowledge capture +
  catalogue keywords (this iteration). **Phase:** 3. **Models:** `beast.tender.event`,
  `beast.award`, lessons. **Partial support:** catalogue keywords (this iteration)
  enable the matching. **Complexity:** Medium.

### Procurement analytics (operational metrics)
- **Value:** cycle by category, competition ratio, EPA frequency, committee response
  time, negotiation savings, framework utilisation, catalogue adoption, single-source
  trend, response rates, buyer workload, award variance.
- **Dependency:** report catalogue (exists). **Phase:** 3. **Models:**
  `beast.report.definition`/dataset (exist). **Partial support:** 24-report
  catalogue + execution log exist; these are new definitions. **Complexity:** Medium.
