# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    sale_partner_default = fields.Selection(
        [
            ("sale_address", "Sale Address of Customer"),
            ("empty", "Empty"),
        ],
        string="Default Sale Contact",
        default="sale_address",
        required=True,
    )
