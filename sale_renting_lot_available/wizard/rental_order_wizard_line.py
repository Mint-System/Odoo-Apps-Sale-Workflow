# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from collections import Counter

from odoo import _, models
from odoo.exceptions import ValidationError


class RentalOrderWizard(models.TransientModel):
    _inherit = "rental.order.wizard"

    def _check_duplicate_lot_ids(self):
        """
        Raise if a lot is booked on several lines of the wizard.

        A lot is a physical unit, it can only be rented once in a period.
        """
        self.ensure_one()
        lot_counter = Counter(self.rental_wizard_line_ids.pickedup_lot_ids)
        duplicate_lot_ids = [lot.id for lot, count in lot_counter.items() if count > 1]
        if duplicate_lot_ids:
            raise ValidationError(
                _(
                    "The following lots are booked on multiple lines: %s.",
                    ", ".join(self.env["stock.lot"].browse(duplicate_lot_ids).mapped("display_name")),
                )
            )

    def apply(self):
        """
        Check the lots before the wizard lines are applied.
        """
        for wizard in self:
            wizard._check_duplicate_lot_ids()
        return super().apply()
