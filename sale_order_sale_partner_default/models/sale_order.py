# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.depends("partner_id", "company_id")
    def _compute_partner_sale_id(self):
        """Leave the sale contact empty if the company setting says so."""
        empty_orders = self.filtered(
            lambda o: o.company_id.sale_partner_default == "empty"
        )
        empty_orders.partner_sale_id = False
        return super(SaleOrder, self - empty_orders)._compute_partner_sale_id()
