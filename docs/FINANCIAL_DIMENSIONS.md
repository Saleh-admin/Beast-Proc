# Financial Dimensions — auto-population, precedence & governed override

_Re-engineering batch 5. Financial-dimension NAMES are configuration
(`beast.fd.dimension` registry) — there are no `AA1/AA2` literals anywhere;
view labels are injected at runtime from the registry._

## Capture

The PR **header** captures the financial context (company, department, event,
analytic dimensions L1–L10, GL account, MoF-configured dimensions). Each PR
**line** carries the same dimension slots; the line is the authoritative point
of enforcement, snapshot and cost-string composition.

## Auto-population precedence (highest wins)

When a line's dimension slot is empty, it is filled by the first source that
provides a value, in this order:

1. **Explicit value on the line** — whatever the requester entered on the line
   always wins and is never overwritten by a default.
2. **PR header value** — `_apply_header_dimensions` / the header onchange copy
   header dimensions into empty line slots.
3. **Catalogue item default** — the selected item's FP&A financial mapping
   (`_onchange_catalogue_item_id`) fills still-empty slots.
4. **MoF rule-engine default** — `beast.fd.rule.resolve_line` (context /
   department / GL / category) supplies the remaining defaults, applied both
   live (header onchange) and authoritatively at submission.

At **submission** the resolved rule set is frozen per line in
`dimension_rules_snapshot`, mandatory dimensions are enforced
(`check_line_dimensions`, error `COST-001` if incomplete), and the cost string
is composed. Submission is the single enforcement point — PO/bill lines
inherit without re-enforcement.

## Governed override

A **derived** dimension may be overridden only through the governed override
wizard (`beast.fd.override.wizard`), which requires ALL of:

- **Role permits** — the **Overrider** role (enforced by
  `beast.override.log.record`).
- **Route permits** — the request's workflow route `allow_dimension_override`
  flag; when the request carries no route, the global policy parameter
  `beast_mof.dimension_override_allowed` (default `True`) applies.
- **Reason recorded** — a mandatory reason.

The change is written to the **append-only** `beast.override.log` with a
guardian-flagged `OVERRIDE` audit event (old → new value, user, timestamp),
and the line cost string is recomposed. Ordinary draft data entry by the
requester is not an "override" and needs no governance — only changing a
value the system derived does.
