# Configurable Approval Authority (config-first)

**Principle (2026-07-19):** no approval, role gate, or stage is hard-coded —
"hard coding anything can kill the process." Every role gate resolves the
authorised group(s) from configuration, defaulting to the shipped group so
behaviour is unchanged until the business reconfigures it.

## How it resolves

A role gate (`_assert_group` / `_beast_user_in_authority`) checks, in order:

1. **Per-action override** — `ir.config_parameter` `beast_authority.<param_key>`
2. **Per-role override** — `ir.config_parameter` `beast_authority.role.<group_xmlid>`
3. **Shipped default** — the group the code was written with.

Each value is a **comma-separated list of group XMLIDs** (any one satisfies
the gate). A **beast admin** always passes; sanctioned system hooks (`su`)
pass. Set values in *Settings → Technical → System Parameters*.

## Per-action keys shipped so far

| Key | Action | Default group |
|---|---|---|
| `beast_authority.tender_award` | Mark tender awarded | Head of Procurement |
| `beast_authority.tender_cancel` | Cancel a tender | Head of Procurement |
| `beast_authority.award_no_award` | Conclude with NO AWARD | Head of Procurement |
| `beast_authority.award_cancel` | Cancel an award (post-approval) | System Administrator |

## Per-role override (applies to every gate using that group)

Example — route **all** Head-of-Procurement gates to a "Procurement
Director" group without touching code:

```
beast_authority.role.beast_proc_core.group_role_head_procurement = beast_proc_core.group_role_procurement_director
```

## Notes

- WHERE approvals happen (stages) and WHO approves by value band still live
  in the workflow definition + `beast.approval.matrix` (keyed by `stage_code`)
  — this authority layer governs the discrete role-gated *actions* on top.
- New role gates should pass a `param_key` so they are individually
  overridable; even without one, the per-role override always applies.
