# -*- coding: utf-8 -*-
"""R1.6 — allocation-ledger adoption for historic records.

* every ACTIVE legacy reservation with a budget line becomes exactly one
  ``source='migration'`` allocation (idempotent — re-running never
  duplicates);
* line classifications backfill from DETERMINISTIC evidence only (the
  catalogue item); everything else stays unclassified as the review queue
  (decision D3 — never guess financial classification).

Runs AFTER the module loads (post-migrate) so the ORM and the new model
are available. Both operations delegate to model methods, which the test
suite exercises directly."""
import logging

from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    migrated = env['beast.budget.allocation']._migrate_legacy_reservations()
    backfilled, review = env[
        'beast.proc.request.line']._backfill_line_classification()
    _logger.info(
        'R1.6 ledger adoption: %d reservation(s) migrated to allocations; '
        '%d line(s) classified from catalogue evidence; %d line(s) left '
        'for the classification review queue.',
        len(migrated), len(backfilled), len(review))
