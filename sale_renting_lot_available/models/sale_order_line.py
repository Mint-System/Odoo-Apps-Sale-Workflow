# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import logging

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    rental_slot_ids = fields.One2many("stock.rental.slot", "so_line_id", string="Rental Slots")
    pickedup_lot_ids = fields.Many2many(
        "stock.lot",
        "rental_pickedup_lot_rel",
        domain="[('product_id', '=', product_id)]",
        copy=False,
        inverse="_inverse_pickedup_lot_ids",
    )
    product_uom_qty = fields.Float(
        inverse="_inverse_product_uom_qty",
    )
    available_slot_ids_count = fields.Float(
        compute="_compute_available_slot_ids_count", digits=(16, 2)
    )

    @api.depends(
        "is_storable",
        "product_uom_qty",
        "qty_delivered",
        "state",
        "move_ids",
        "product_uom_id",
        "is_rental",
    )
    def _compute_qty_to_deliver(self):
        """
        Never show the stock availability widget on rental lines.

        The `qty_at_date_widget` is hidden per row through `display_qty_widget`.
        """
        res = super()._compute_qty_to_deliver()
        for line in self:
            if line.is_rental:
                line.display_qty_widget = False
        return res

    def _inverse_product_uom_qty(self):
        """
        Generate slot when qty changes.
        """
        for line in self.filtered(lambda lg: lg.state != "cancel"):
            if line.is_rental:
                line._check_available_slot_qty()
                line._generate_stock_rental_lot()

    def _check_available_slot_qty(self):
        """
        Raise if the requested qty exceeds the qty available in the rental period.

        The availability is only limited if the product has rental slots. A
        negative count means the availability is not tracked by slots.
        """
        for line in self:
            available_qty = line.available_slot_ids_count
            if available_qty < 0 or line.product_uom_qty <= available_qty:
                continue
            raise UserError(
                _(
                    "The currently available rental qty for '%(product)s' is %(available)s.",
                    product=line.product_id.name,
                    available=available_qty,
                )
            )

    def _inverse_pickedup_lot_ids(self):
        """
        Generate slot entries when picked-up lots change.
        """
        for line in self.filtered(lambda lg: lg.state == "sale"):
            line._generate_stock_rental_lot()

    @api.constrains("pickedup_lot_ids")
    def _check_pickedup_lot_ids(self):
        """
        Raise if a lot is picked up on several lines of the order.

        A lot is a physical unit, it can only be delivered once.
        """
        for line in self:
            other_lines = line.order_id.order_line - line
            duplicate_lots = line.pickedup_lot_ids & other_lines.pickedup_lot_ids
            if duplicate_lots:
                raise ValidationError(
                    _(
                        "The lot '%(lot)s' is already picked up on another line of the order.",
                        lot=duplicate_lots[0].display_name,
                    )
                )

    def _generate_stock_rental_lot(self):
        """
        Unlink existing and create new stock.rental.slot entry for each lot or qty.
        """
        for line in self:
            line.rental_slot_ids.sudo().unlink()

            # Create pickedup slots
            if line.is_rental and line.pickedup_lot_ids and not line.returned_lot_ids:
                for lot in line.pickedup_lot_ids:
                    line.env["stock.rental.slot"].create(
                        {"so_line_id": line.id, "lot_id": lot.id, "product_id": line.product_id.id}
                    )
                # Create slots for the qty that has not been picked up yet
                for _qty in range(int(line.product_uom_qty) - len(line.pickedup_lot_ids)):
                    line.env["stock.rental.slot"].create({"so_line_id": line.id, "product_id": line.product_id.id})

            # Update slot if returned
            elif line.is_rental and line.returned_lot_ids:
                pickedup_slot_ids = line.order_id.order_line.rental_slot_ids
                for lot in line.pickedup_lot_ids:
                    pickedup_slot_id = pickedup_slot_ids.filtered(lambda p, lot=lot: p.lot_id == lot)
                    if pickedup_slot_id:
                        pickedup_slot_id.write({"so_line_id": line.id})

            # Create qty slots
            elif line.is_rental and not line.rental_slot_ids:
                for _qty in range(int(line.product_uom_qty)):
                    self.env["stock.rental.slot"].create({"so_line_id": line.id, "product_id": line.product_id.id})

    def unlink(self):
        self.rental_slot_ids.sudo().unlink()
        return super().unlink()

    def _compute_available_slot_ids_count(self):
        """
        For rental products with lots count placeholder slots minus the booked slots in time range.
        For stored rental products without lot return stored qty as count.
        A negative count means the availability is not limited by rental slots.
        """
        for line in self:
            if line.product_id.tracking in ["serial", "lot"]:
                if not line.rental_start_date or not line.rental_return_date:
                    line.available_slot_ids_count = 0
                    continue

                # Count the booked slots of other lines; the slots of the line
                # itself must not reduce its own availability.
                booked_slots = self.env["stock.rental.slot"].search(
                    [
                        ("is_placeholder", "=", False),
                        ("so_line_id", "!=", line.id),
                        ("product_id", "=", line.product_id.id),
                        ("company_id", "=", line.company_id),
                        ("start_date", "<=", line.rental_return_date),
                        ("return_date", ">=", line.rental_start_date),
                    ]
                )
                product_placeholder_slot_count = self.env["stock.rental.slot"].search_count(
                    [
                        ("is_placeholder", "=", True),
                        ("product_id", "=", line.product_id),
                        ("company_id", "=", line.company_id),
                    ]
                )
                # Booked slots that do not overlap each other only block one item at a time
                max_overlap = self.env["stock.rental.slot"]._get_max_overlap(booked_slots)
                line.available_slot_ids_count = max(product_placeholder_slot_count - max_overlap, 0)

            elif line.product_id.is_storable and line.product_id.tracking == "none":
                line.available_slot_ids_count = max(line.product_id.qty_available, 0)

            else:
                line.available_slot_ids_count = -1
