# -*- coding: utf-8 -*-
"""S4-era §6 (execution packages): a PR now carries one sourcing case
PER PACKAGE — the one-case-per-PR SQL constraint retires (the Python
constraint keeps the legacy un-scoped case unique)."""


def migrate(cr, version):
    cr.execute(
        "ALTER TABLE beast_sourcing_case "
        "DROP CONSTRAINT IF EXISTS beast_sourcing_case_pr_uniq")
