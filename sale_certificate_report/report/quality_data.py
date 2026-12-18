import logging

from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


def _get_quality_checks(self, lot):
    """Return the latest evaluated measure check per control point for the lot.

    Quality checks are read with sudo as sales users usually have no access to
    the quality app. The search is restricted to lots of the printed order.
    """
    checks = (
        self.env["quality.check"]
        .sudo()
        .search(
            [
                "|",
                ("lot_ids", "in", lot.ids),
                ("lot_line_id", "in", lot.ids),
                ("test_type_id.technical_name", "=", "measure"),
                ("quality_state", "!=", "none"),
            ],
            order="control_date desc, id desc",
        )
    )
    latest = {}
    for check in checks:
        latest.setdefault(check.point_id, check)
    return checks.browse([check.id for check in latest.values()]).sorted(lambda c: (c.point_id.sequence, c.point_id.id))


def _get_certificates(self, order):
    """Return one certificate per delivery and lot of the sale order."""
    certificates = []
    pickings = order.picking_ids.filtered(lambda p: p.picking_type_code == "outgoing" and p.state != "cancel")
    for picking in pickings:
        for lot in picking.move_line_ids.lot_id:
            certificates.append(
                {
                    "picking": picking,
                    "lot": lot,
                    "product": lot.product_id,
                    "date": picking.date_done or picking.scheduled_date,
                    "checks": _get_quality_checks(self, lot),
                }
            )
    return certificates


def _get_report_values(self, docids, data=None, report_name=None):
    """Collect certificate data for the sale order quality report."""
    orders = self.env["sale.order"].browse(docids)
    certificates = {order.id: _get_certificates(self, order) for order in orders}
    if not any(certificates.values()):
        raise UserError(self.env._("There are no delivered lots on the selected sale orders."))
    return {
        "doc_ids": docids,
        "doc_model": "sale.order",
        "docs": orders,
        "certificates": certificates,
    }
