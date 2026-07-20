# Workflow Configurator — Unification Plan

**Status:** SHIPPED 2026-07-20 (commit 3da501b, suite 542 green) · **Date:** 2026-07-20

> Delivered A+B+C. One revision during build: truly global triggers
> (`WF-RETURN`, escalations) are not per-workflow, so the designer covers
> **stage-entry** notifications (`WF-ENTER:<code>`) only; global triggers stay
> on the Advanced → SLA & Notifications screen. JS/QWeb UI needs a visual check
> in ZWFD01 (server round-trips are unit-tested).

**Decisions (2026-07-20):** (1) designer becomes the **primary** editor; the
standalone *Workflow Routes* and *SLA & Notifications* menus are **relabelled /
moved under "Advanced"** (not deleted — fallback for edge cases). (2) **Yes** to
per-stage notification-rule editing in the designer. (3) Ship **A + B + C in one
pass**, one deploy, one report.

Goal: one view to configure everything about a workflow, instead of hopping
between menus. This document reports what the configurator already does, what
is genuinely missing, what should stay out, and how I'd close the gap.

---

## 1. Surprise finding: routes are already in the designer

The **Workflow Designer** (`beast_proc_workflow_designer`, T-code **ZWFD01**,
client action `beast_workflow_designer`) is already a single canvas that edits
**four** artifacts against the same records the classic menus touch:

| Section | Model | In designer today |
|---|---|---|
| Workflow header | `beast.workflow.definition` | ✅ |
| Stages (incl. **SLA hours**, protected, auto-advance, owner role) | `beast.workflow.stage` | ✅ |
| Approval matrix (bands, mode, quorum, role/named, risk, context) | `beast.approval.matrix` | ✅ |
| **Policy routes** (preconditions) | `beast.workflow.route` | ✅ *(conditional)* |

So "policy routes aren't there" is **partly stale** — routes ARE wired
end-to-end (`designer.py` load/save; `workflow_designer.js` handlers; QWeb
routes strip + editor; round-trip test `test_designer_enhancements.py`). Why it
*feels* absent:

1. The routes strip only renders when **`beast_proc_pr` is installed AND a
   workflow is selected** (`has_routes` flag). Easy to miss.
2. A **separate "Workflow Routes" menu still exists** (`action_beast_workflow_route`),
   so the old hop is still available — reinforcing the impression they live
   elsewhere.
3. The designer's route editor exposes only a **subset** of route fields.

### Route fields: in designer vs on the model
In designer (`ROUTE_FIELDS`, `designer.py:26-28`): `name`, `sequence`,
`context_type`, `department_id`, `allowed_sourcing_routes`,
`required_doc_types`, `allow_dimension_override`.

**Missing from the designer** (exist on the model): `allowed_template_ids`
(the tender-template pin just added in task #38 — important), `active`,
`company_id`, `notes`. `workflow_code` is implicit (stamped to the current
workflow on save).

---

## 2. The real gap: notification rules (per stage)

`beast.notification.rule` (`beast_task.py:336-460`) is **stage/action-scoped**
— each rule fires on a `trigger_code` like `WF-ENTER:<stage_code>` or
`WF-RETURN`, choosing channel + template + recipient mode
(stage_owner / requester / followers / role / approvers). It is **not** in the
designer; it's edited on a separate **"SLA & Notifications (ZSLA01)"** menu.

This is the biggest genuine "hop": to say *"when a PR enters Budget Check,
email the FP&A group"* you leave the designer entirely. Since the trigger is
literally the stage code, this belongs **per-stage inside the designer**.

SLA itself is **not** missing — `stage.sla_hours` is already a stage field and
already in the designer; only the escalation/notification wiring lives in the
notification catalogue.

---

## 3. What should stay OUT (orthogonal — not workflow-scoped)

Folding these in would be miscategorisation; they key on different axes:

| Config | Store | Real scope | Why it's not per-workflow |
|---|---|---|---|
| Authority overrides | `ir.config_parameter beast_authority.*` | GLOBAL (per action / per role) | No workflow key; a settings/params concern |
| FD rules L1/L3 | `beast.fd.rule` | company / context / category / dept / **dimension** | Keyed to dimensions, own MOF menu |
| Budget policy | `beast.budget.policy` | GLOBAL per check, per lifecycle **phase** (PR/award/PO) | Phase ≠ stage; company-global |
| Procurement playbook | `beast.procurement.playbook` | spend-pool / context / dept / amount | Deliberately route- & workflow-agnostic |

At most, the configurator could show **read-only contextual links** ("FD
override policy is governed globally here…") where a field bridges — notably
`route.allow_dimension_override`, which falls back to the global
`beast_mof.dimension_override_allowed` param.

---

## 4. Proposed plan

**Batch A — complete + surface routes (small):**
1. Add the missing route fields to the designer route editor — **`allowed_template_ids`**
   (multi-select), `active`, `notes`. Extend `ROUTE_FIELDS`, the `designer_load`
   route payload, `designer_save` write-list, the JS state/payload, and the QWeb
   route editor.
2. Make routes **discoverable**: always show the routes strip when a workflow is
   selected (even before any route exists) with an inline "Add route" affordance
   and a one-line explainer; keep the graceful "requires PR module" guard.

**Batch B — notification rules per stage (the real gap):**
3. Add a **Notifications** sub-section to the stage inspector: list/edit the
   `beast.notification.rule` rows whose `trigger_code` is `WF-ENTER:<stage.code>`
   (plus a workflow-level slot for `WF-RETURN`/global triggers). Fields:
   channel, template, recipient_mode, role_group. New `NOTIF_FIELDS` allow-list
   + load/save branches mirroring the route pattern; new JS section + QWeb block.
   Re-key `trigger_code` automatically from the stage code on save.

**Batch C — designer as primary (relabel, don't delete):**
4. Move the standalone **Workflow Routes** and **SLA & Notifications** menus
   under an **"Advanced"** sub-menu of BEAST Configuration and point users to the
   designer as the primary path. Records + views stay intact (edge-case
   fallback); only menu placement/labels change.

Shipping **A + B + C together** in one pass: implement → full suite green →
deploy beast_dev → one report.

---

## 5. Constraint to be aware of

The designer is **legacy Odoo-14 `web.AbstractAction` + jQuery + QWeb**, not
Owl. There is no ready many2many-tags widget in it, so `allowed_template_ids`
(and notification template pickers) need either a simple multi-select/checklist
rendered from the load payload, or a small bespoke jQuery widget — not the
native `many2many_tags`. This is doable (the route/rule sections already hand-
render selects), just not "free."

---

## 6. Decisions (resolved 2026-07-20)
1. **Primary, not sole** — designer is the primary editor; standalone menus
   relabelled under "Advanced" (Batch C).
2. **Notifications in the designer** — yes, per-stage (Batch B). Trigger set:
   `WF-ENTER:<stage_code>` per stage + a workflow-level slot for `WF-RETURN`
   and other global triggers.
3. **Orthogonal configs** — left on their own menus (authority / FD-rules /
   budget-policy / playbook); not folded in.
4. **Sequencing** — A + B + C shipped together.
