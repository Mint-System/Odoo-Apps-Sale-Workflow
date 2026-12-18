# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def action_print_quality_certificate(self):
        self.ensure_one()
        return self.env.ref("sale_certificate_report.sale_quality_report").report_action(self)
