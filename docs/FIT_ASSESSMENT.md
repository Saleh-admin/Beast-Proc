# Infrastructure Fit & Architecture Decision Report
### Procurement Automation & Sourcing Improvements — Beast Proc (Odoo 14)

**Status:** pre-implementation gate (mandatory per the request's governance section).
**Source of truth:** the installed codebase, not the prompt. Every row below was
verified against `addons/beast_proc_*` (file:line evidence held in the working
notes). Classifications use the required preference order **Reuse → Extend →
Refactor → Replace → Defer**; an inferior implementation is not preserved merely
because it exists, but nothing working is silently replaced.

The single most important finding: **Beast Proc already contains one authoritative
engine for every major concept this request touches** — routing
(`beast.sourcing.case.action_assess_route`, already multi-factor:
framework→urgency→value-bands→market-validation→anti-splitting), approvals
(`beast.approval.matrix` + the workflow engine), evaluation
(`beast.evaluation`/`beast.committee`/`beast.ranking.line`), catalogue
(`beast.catalogue.item`, **not** `product.template`), emergency
(`beast.fasttrack` = EPA), documents (`beast.document`, versioned, referenced,
`ir.attachment`-backed), and audit (`beast.audit.event`, hash-chained, append-only,
already carries `old_value`/`new_value`). **The work is therefore overwhelmingly
Extend/orchestrate, not build-new.** Only four genuinely new authoritative objects
are justified (Spend Pool, Evaluation Template, Event, Scope Package); each owns a
business concept no existing model owns.

---

## A. Requirement-by-requirement fit table

| # | Requirement | Existing implementation | Fit | Proposed approach | Data impact | Migration | Risk | Priority |
|---|---|---|---|---|---|---|---|---|
| 1 | **Automatic evaluation generation** | `beast.evaluation` created manually; sourcing→tender handoff already auto-creates the draft tender + tender-admin task (shipped `db9fddd`) | **Extend** | Extend the same `action_complete_strategy`/tender-spawn path to also create `beast.evaluation`, resolve + attach the survey(s), create `beast.committee`(s), assign reviewers, from the route-resolved **Evaluation Template**. Block manual creation (create-guard → must come from the engine). | New links only (evaluation.template_id, committee.template_id) | none | Med (touches the live handoff) | **P1** |
| 2 | **Evaluation Templates** | none for methodology; `beast.vendor.kpi.template` exists only for scorecards; criteria are per-tender, `combined_weights` is a param | **New model** `beast.evaluation.template` (+`.criterion`,`.committee`) | Owns "procurement methodology": criteria+weights, section structure, survey link, committee structure, min score, mandatory reviewers, approval requirement. No existing object owns this. | New models + seed 8 templates | none | Low | **P1** |
| 3 | **Spend Pool** | none; `category` (Char) drives rules today | **New model** `beast.spend.pool` | Configurable pool (not hardcoded low/med/high); m2o on PR; suggested-pool m2o on `beast.catalogue.item`. Becomes a routing input and a **playbook-ready** config key. | New model + 2 m2o fields + seed | none | Low | **P1** |
| 4 | **Catalogue search (fuzzy/keyword/similar)** | `ilike` on name/code only; **no keywords/synonyms/tags**, no pg_trgm | **Extend** | Add `keyword_ids`/`synonym_ids` (searchable metadata) + `name_search` override doing tokenized keyword/synonym match + "similar items" by shared category/keywords. Trigram fuzziness gated on pg_trgm availability (see Constraints). | New fields + child model | none | Low–Med | **P1** |
| 5 | **Catalogue growth / merge / synonyms** | `beast.catalogue.request` **creates** items on approval; **no merge** | **Extend** | Add `action_merge(target_item)` to the request (Category-Manager) that files the submitted description as a **synonym/keyword** on the existing item instead of creating a duplicate; keep approve-as-new and reject. | New action + synonym rows | none | Low | **P1** |
| 6 | **Procurement routing (multi-dimensional)** | `action_assess_route` already multi-factor & config-driven | **Extend (one engine)** | Add inputs: spend pool, event, existing supplier, emergency flags (MSA already = framework). Output not just a route but the resolved **template/survey/committee/approval bundle**. No second routing engine. | New input fields on case | none | Med | **P1** |
| 7 | **Approval Routes** | `beast.approval.matrix` per-stage + workflow stages; the engine already walks the full lifecycle | **Extend, not new engine** | "Approval Route" = the ordered set of matrix resolutions the workflow already performs. Make spend-pool/playbook a **scoping input** to the matrix, and surface a lifecycle **preview** (Config Simulator already resolves this). Do **not** build a parallel approval engine (forbidden). Full route object → Playbook foundation only. | matrix scope field | none | Med | **P1 (foundation) / P2 (full)** |
| 8 | **Event model** | Event is currently **analytic level 9** (`event`-context dimension) + `event_ref` Char on PR | **New model** `beast.event` | Dedicated operational model linking **to** the analytic dimension (keeps L9 for finance — separation preserved as instructed). PR gets `event_id`; `event_ref`/L9 remain the financial key. Close → ERR trigger. | New model + m2o on PR; backfill event_ref | light backfill | Med | **P1** |
| 9 | **EPA automation** | `beast.fasttrack` **is** EPA (governed accelerator: guardian, residual actions, post-use review, route snapshot) | **Extend** | Routing engine **recommends** fast-track/EPA from rules (need-date threshold, active event, amount, critical category, continuity flag); requester can still raise manually; Procurement approves. EPA stays the one emergency mechanism (route-level variation), not a new universe. | New recommendation fields | none | Low–Med | **P1** |
| 10 | **Emergency Recovery Review (ERR)** | `beast.fasttrack` post-use review + exception register exist; keyed to FT, **not** event closure | **Extend** | On **`beast.event` closure**, detect active EPA referencing the event's PRs → auto-create ERR (reuse the FT post-use-review + a review record); ERR mandatory before the EPA fully closes. Triggered by **event** closure, not PR closure. | ERR record + link | none | Med | **P1** |
| 11 | **Scope Package** | `beast.document` (versioned, `reference` sequence, `res_model/res_id`, envelope, sha256, access log); PR also has 4 loose Binary sourcing-pack slots | **New container + Extend** | New `beast.scope.package` groups `beast.document`; add `scope_package_id` to `beast.document`; migrate the PR's 4 Binary slots into documents inside a package. Reuse existing versioning/reference/naming. | New model + 1 field; migrate 4 binaries | **yes** (binary→document) | Med | **P1** |
| 12 | **Survey Builder (drag-and-drop)** | Odoo native `survey.survey` (has a builder); `beast.response.template` is BEAST-native w/ field types; **UI is Odoo 14 legacy JS, not Owl** | **Extend + Reuse Odoo survey; Defer custom drag-drop** | Reuse Odoo's survey builder for authoring; extend `beast.response.template.field` types (add rating / weighted-matrix). A bespoke Owl drag-drop builder is disproportionate on legacy JS → **Defer** (backlog). | New field types | none | Low (ext) | **P1 (types) / Defer (drag-drop)** |
| 13 | **Committee-based evaluation** | `beast.committee` (members, quorum, chair) — **no weighting, no sections, no external reviewers** | **Extend** | Add committee `weight`, committee `type`/template link; add **section** to criteria; external reviewers via survey-link token path (net-new, moderate). | New fields + section model | none | Med | **P1** |
| 14 | **Automatic score calculation (full hierarchy)** | criterion-weight → tech/commercial combined, transparent `calculation_basis` | **Extend** | Insert the missing layers: question/criterion → **section** → committee score → **committee weight** → overall → ranking. Keep the drill-down `calculation_basis` at every level. | ranking fields | none | Med | **P1** |
| 15 | **Survey statistics dashboard** | `commercial_comparison_html` + home dashboard (server-rendered HTML, `sanitize=False`) | **Extend** | Server-rendered live dashboard on the evaluation: progress, committee/reviewer completion, outstanding, avg scores, ranking, breakdown, recommendation. Matches the existing HTML-field dashboard pattern (no new JS framework needed). | computed HTML field | none | Low–Med | **P1** |
| — | **Super-admin overrides** | `group_role_overrider` **defined but 100% unwired**; overrides are per-feature; `beast.audit.event` already has `old_value`/`new_value` | **Extend (build the one service)** | A single governed override service: explicit action + mandatory reason + old/new value + user + timestamp + affected record + audit event; wire `group_role_overrider`. Not button-visibility only. | New override-log (or reuse audit) | none | Med | **P1** |
| — | **Budget GL-priority ("GL over Ls")** | `rank_candidates` already scores **GL exact +40 > each analytic level +15**; validation locates the Odoo budget line by a configured analytic level | **Reuse + document** | GL already outranks analytic levels in the finder. Make the "GL eligibility gate precedes level matching" explicit and documented; minor tightening only. | none | none | Low | **P1 (doc)** |
| — | **Dynamic required fields / checklists / RFQ health** | readiness-checklist pattern already exists (`beast.po.control` rows, closure checklist); PR has a next-action banner + journey rail | **Extend** | Route/spend-pool/template resolves required docs+fields → per-stage checklist (reuse the readiness pattern) → **RFQ Health %** on the sourcing event. Recommendation "why" text everywhere (Procurement Intelligence). | checklist rows + computed % | none | Low–Med | **P1 (foundations)** |

---

## B. Architecture decisions (Option A adapt vs Option B improve)

1. **Routing stays ONE engine (Option A).** `action_assess_route` is already the
   multi-dimensional, config-driven engine the request asks for. We extend its
   inputs and outputs; we do **not** create a second routing engine or a monolithic
   route model. A "route" resolves the end-to-end bundle (template, survey,
   committee, approval scope, required docs, EPA flag, scope-package + ERR
   requirements) — orchestrating existing models.

2. **Approvals stay the matrix (Option A) + Playbook foundation.** No parallel
   approval engine. Spend-pool/playbook becomes a **scoping input** to
   `beast.approval.matrix`; the lifecycle "Approval Route" is surfaced as a
   preview via the existing Config Simulator. The full Approval-Route object is a
   **Playbook** concern (foundation now, engine later).

3. **Playbook readiness (Option B-lite, foundation only).** We introduce a thin
   `beast.spend.pool` that already bundles *route + evaluation template + survey +
   committee structure + approval scope + required docs*. This **is** the
   playbook's data shape at small scale — the future `beast.procurement.playbook`
   can subsume it without a redesign. Routing references the pool, not dozens of
   loose records.

4. **Event is a new model (instructed, Option B).** `beast.event` owns the
   operational activity and **links to** the analytic dimension; L9/`event_ref`
   stay the financial key. This is the one place we deliberately add a model the
   codebase lacks, exactly as required ("Do not use Analytic Accounts as Events").

5. **EPA/ERR reuse fast-track (Option A).** `beast.fasttrack` is the emergency
   mechanism; EPA = a route-recommended, governed variation of it. ERR reuses the
   post-use-review machinery but is triggered by **event closure**.

6. **Documents consolidate into Scope Packages (Option B).** The PR's four loose
   Binary slots are inferior (unversioned, unreferenced, outside the document
   governance). They are migrated into `beast.document` rows inside a
   `beast.scope.package`. This removes a duplicate attachment path — consolidation,
   not duplication.

7. **Survey: reuse Odoo, defer drag-drop (Option A).** Odoo's `survey.survey` (with
   its native builder) and the BEAST `beast.response.template` field types are
   extended; a bespoke Owl drag-drop builder on Odoo-14 legacy JS is disproportionate
   and is queued.

8. **Override service is built once (Option B).** The unwired `group_role_overrider`
   is finally given a single audited override service, replacing the ad-hoc
   per-feature overrides' pattern with a consistent, governed one.

---

## C. What is explicitly NOT built now (queued) — see `ENHANCEMENT_BACKLOG.md`

Vendor recommendation engine · Negotiation workspace · Vendor clarification portal ·
Similar-procurement discovery · full SLA engine · Award-risk engine · Knowledge
capture · advanced analytics · the full Playbook engine · full Approval-Route
object · custom Owl drag-drop survey builder. Each is recorded with business value,
dependency, phase, likely models, existing-partial-support, and complexity.

---

## D. Outstanding constraints (must be resolved during build)

1. **pg_trgm availability** — true fuzzy/typo-tolerant search needs the Postgres
   `pg_trgm` extension (`CREATE EXTENSION`, superuser). If unavailable, fuzzy
   matching degrades to tokenized keyword+synonym `ilike` (still a large UX gain).
   Will detect at build time and log which mode is active. No silent cap.
2. **Odoo 14 legacy JS** — the design pack asks for polished workspaces; these are
   delivered with SCSS + the existing legacy-widget pattern (as
   `beast_timeline.js`), **not** Owl/React. Full drag-drop UIs are out of scope.
3. **Scope-package migration** — moving the four PR Binary slots into documents is
   a data migration; existing PRs keep their binaries until migrated (idempotent
   backfill).
4. **Event backfill** — existing PRs have `event_ref`/L9 but no `beast.event`;
   a backfill creates events from distinct L9 values.

---

## E. Delivery order (highest-value-first, dependency-aware)

1. **Spend Pool + routing inputs + Evaluation Template** (config spine; playbook-ready)
2. **Automatic evaluation/survey/committee/reviewer generation from the route**
3. **Committee weighting + sections + full weighted-score hierarchy + transparency**
4. **Survey statistics / evaluation command-centre dashboard**
5. **Catalogue search + keywords/synonyms + new-item proposal + merge**
6. **Event model + EPA route recommendation + ERR on event closure**
7. **Scope Package + document consolidation/migration**
8. **Super-admin override service + dynamic required fields / checklists / RFQ health**
9. **UI redesign pass (design pack) — interleaved or trailing, Playwright-gated**

Every slice: green full suite + Playwright gate + one commit, per the standing
directive. Nothing in the original request is deferred; only the roadmap
enhancements above are queued.
