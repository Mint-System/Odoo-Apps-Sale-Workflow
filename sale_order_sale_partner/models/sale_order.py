import logging

from odoo import api, fields, models

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = "sale.order"

    partner_sale_id = fields.Many2one(
        "res.partner",
        string="Sale Contact Address",
        compute="_compute_partner_sale_id",
        store=True,
        readonly=False,
        precompute=True,
    )

    @api.depends("partner_id")
    def _compute_partner_sale_id(self):
        for order in self:
            if order.partner_id:
                address = order.partner_id.address_get(["sale"])
                order.partner_sale_id = address.get("sale", False)
            else:
                order.partner_sale_id = False

    def _create_invoices(self, final=False, grouped=False):
        moves = super()._create_invoices(final=final, grouped=grouped)
        if "partner_sale_id" in self.env["account.move"]._fields:
            for move in moves:
                orders = move.line_ids.sale_line_ids.order_id
                move.partner_sale_id = orders.partner_sale_id[:1]
        return moves
