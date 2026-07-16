# BEAST PROC — UI/UX Visual Comparison Report (pass 1)

**Method.** Every critical screen captured at 1920×1080 via the Playwright
harness (`tools/ui_screenshot_sweep.py <label>`, admin session, beast_dev)
BEFORE and AFTER the remediation; evidence under `docs/uiux/before/` and
`docs/uiux/after/`. The same harness doubles as the screenshot-regression
tool: run with label `baseline` after any UI change and diff the folders.

**Design system.** All corrections flow through the reusable system in
`beast_proc_theme/static/src/css/beast_theme.css` (design tokens: ink/gold
brand palette, status colors, radius, density variables; shared component
styling: shell, lists, forms, badges, buttons, launchpad cards, alerts,
journey rail) — no screen is styled individually. State columns use the
native `widget="badge"` with decoration mapping; density and hierarchy are
token-driven.

## Screen-by-screen

| Screen | Original issue | Reference behavior | Implemented correction | Remaining limitation | Evidence |
|---|---|---|---|---|---|
| Application shell (all screens) | Default Odoo plum navbar; no BEAST identity | ECC-style dark command bar with brand accent | Navbar ink-black with gold rule + gold brand mark (tokens) | Odoo home-menu grid keeps native styling | before/after `pr_list_zpr04.png` |
| PR list (ZPR04) | States as plain text; airy rows; identifiers styled like prose | Dense worklist, status immediately readable, monospace keys | `widget="badge"` states with semantic colors; row density via tokens; monospace `reference` column; in-flight bold / closed muted / terminal colored | Column width auto-layout still Odoo-managed | `pr_list_zpr04.png` |
| PR form | Requester rendered as a sub-header; whitespace deserts between groups; timeline buried in a tab; no "what now" | Object page: header = key, banner = next action, workflow rail always visible, dense grouped content | Header shows PR sequence only; Next-Action banner (who acts next / blocker); YOU ARE HERE NOW as sticky right journey rail; group/separator density; uppercase ECC-style section separators | Line-tree analytic columns still truncate at narrow widths (Odoo list rendering) | `pr_form_inflight.png` |
| My Launchpad (new) | Screen didn't exist — role navigation only via menus/palette | Role-scoped launchpad: every permitted screen as a card + reporting section | Kanban cards (T-code chip in ink/gold, name, description, Open) resolved through server-side T-code gating; "My Reports" child section | Cards are alphabetical/sequence-ordered; no per-user pinning yet | `launchpad.png` |
| My Role Workspace (ZMYW01) | Plain task list | Worklist with SLA visibility | Inherits list density + badge tokens; task decorations already semantic | Kanban-style SLA lane view not built | `workspace_zmyw01.png` |
| Approval Matrix (ZAPR01) | Free-text stage; business case noise; org as text | Config table keyed on real objects | Stage is an m2o (approval stages), department (hr.department) column participates in resolution, business case removed | — | `approval_matrix_zapr01.png` |
| Budget lines & availability (new view) | Availability visible only inside a version form | Instant availability worklist | Standalone color-coded availability list (red exhausted / amber <20% / green), grouped by version, active-version default | Percent thresholds are CSS-decoration fixed (0/20%), not config | `budget_lines.png` |
| Budget periods (ZBUD01) | Version admin mixed into daily menu | New period = governance event | Moved to Configuration center, gated; help text states version-preservation semantics | — | `budget_periods_zbud01.png` |
| Reservations | State plain text; no live line availability | Status-at-a-glance ledger | Badge states (cleared/consumed/released), "Line Available Now" related column/field | — | `reservations.png` |
| Clearance wizard (ZFUND01) | Bare technical wizard; optional evidence | Guided clearance with coordinates + mandated evidence | Coordinate section (find-or-create line), evidence upload mandatory under the mandate, pending-approver flow | Wizard is modal-only; no inline validation preview before Clear | (modal — not in sweep) |
| Approval request form | No path back to the PR; silent for non-approvers; no claim | Ticket points at its transaction; ownership explicit | "Open Purchase Request" button, BEAST context group, loud named refusal for non-approvers, Claim / Release Claim with claimed-by | — | (form-level) |
| Audit Center | — | Dense immutable ledger | Inherits density tokens; chain columns monospace via reference rule | — | `audit_center.png` |
| ZHOME | KPI tiles native | Command center | Untouched this pass (functional; next pass: tile grid via tokens) | Tile typography not yet tokenized | `zhome.png` |

## Platform constraints documented (unavoidable differences)
1. **Odoo list auto-layout** owns column widths; exact ECC fixed-grid column
   control is not achievable without replacing the list renderer.
2. **Form "Edit" mode** is an Odoo interaction paradigm (view → edit); an
   always-editable ECC screen would fight the framework and its guards.
3. **Statusbar** is Odoo's arrow-chevron pattern; the ECC status field
   equivalent is provided by the badge widgets + journey rail instead.
4. **Modal wizards** (clearance) can't be embedded inline without custom JS
   widgets — deferred to pass 2 with the sourcing panel work.

## Regression testing
`tools/ui_screenshot_sweep.py baseline` captures the canonical set; CI/dev
practice: re-run after UI changes and image-diff against `docs/uiux/after/`
(the accepted state). The harness needs the dev server on 8069 and the
seeded demo data (in-flight PR for the form shot).

# Pass 2 (2026-07-16) — evidence under `docs/uiux/pass2/`

| Screen | Pass-1 leftover | Implemented correction | Evidence |
|---|---|---|---|
| ZHOME | Tile typography/grid not tokenized | Command-center TILE GRID via tokens: responsive card grid, gold icon, 22px count, uppercase label, gold accent rule + ink hover (`.o_beast_home` component in beast_theme.css) | `pass2/zhome.png` |
| PR form | Modal-wizard constraint; no "what's coming"; no cycle signal | Sourcing panel is a native form tab (constraint 4 resolved without custom JS); pre-submission checklist + DoA preview panels (tokenized `o_beast_checklist` / `o_beast_doa_preview`); journey rail carries per-stage cycle-time chips (red over SLA) and the new DoA Approval stage | `pass2/pr_form_inflight.png` |
| Workspace (ZMYW01) | Kanban/SLA lane view not built | Open Record deep-link column + role-scoped "My Work" default; SLA lanes still open (backlog) | `pass2/workspace_zmyw01.png` |
| All screens | — | Fresh full-set capture after the session-3 flow changes (regression evidence) | `pass2/*.png` |

Remaining for later passes: full SA.1–SA.105 atlas coverage sweep,
workspace SLA-lane kanban, per-user launchpad pinning, configurable
budget-availability thresholds.
