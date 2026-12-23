# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import datetime

from odoo.exceptions import UserError, ValidationError
from odoo.fields import Command

from odoo.addons.sale.tests.common import SaleCommon


class TestRentalAvailability(SaleCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.printer = cls.env["product.product"].create(
            {
                "name": "Availability Printer",
                "type": "consu",
                "is_storable": True,
                "tracking": "serial",
                "rent_ok": True,
            }
        )
        cls.lots = cls.env["stock.lot"].create(
            [{"name": f"AVAIL{idx}", "product_id": cls.printer.id} for idx in range(1, 3)]
        )
        cls.stock_location = cls.env.ref("stock.stock_location_stock")
        for lot in cls.lots:
            cls.env["stock.quant"].create(
                {
                    "product_id": cls.printer.id,
                    "lot_id": lot.id,
                    "location_id": cls.stock_location.id,
                    "quantity": 1.0,
                }
            )

    def _new_order(self, qty=1):
        order = (
            self.env["sale.order"]
            .with_context(in_rental_app=True)
            .create(
                {
                    "partner_id": self.partner.id,
                    "rental_start_date": datetime(2026, 12, 1, 8),
                    "rental_return_date": datetime(2026, 12, 5, 17),
                    "order_line": [Command.create({"product_id": self.printer.id, "product_uom_qty": qty})],
                }
            )
        )
        order.order_line.is_rental = True
        return order

    def _new_picked_up_order(self, lot):
        """Return an order with the lot picked up on a line and a second open line."""
        order = self._new_order(qty=1)
        order.write(
            {
                "order_line": [Command.create({"product_id": self.printer.id, "product_uom_qty": 1})],
            }
        )
        order.action_confirm()
        order.order_line[0].pickedup_lot_ids = lot
        return order

    def test_available_slot_ids_count(self):
        """The availability counts the placeholder slots of the product."""
        line = self._new_order().order_line

        self.assertEqual(line.available_slot_ids_count, 2)

    def test_book_more_than_available(self):
        """Booking more qty than the available slots must raise."""
        order = self._new_order()

        with self.assertRaises(UserError):
            order.order_line.write({"product_uom_qty": 3.0})

    def test_book_last_available_slot(self):
        """Booking a product with no available slot must raise."""
        self._new_order().action_confirm()
        self._new_order().action_confirm()

        with self.assertRaises(UserError):
            self._new_order()

    def test_book_more_than_available_on_multiple_lines(self):
        """Lines of the same product must share the available slots."""
        order = self._new_order()

        with self.assertRaises(UserError):
            order.write(
                {
                    "order_line": [
                        Command.create({"product_id": self.printer.id, "product_uom_qty": 2}),
                    ]
                }
            )

    def test_pickup_lot_on_multiple_lines(self):
        """Picking up a lot that is picked up on another line must raise."""
        order = self._new_picked_up_order(self.lots[0])

        with self.assertRaises(ValidationError):
            order.order_line[-1].pickedup_lot_ids = self.lots[0]

    def test_duplicate_lot_in_wizard(self):
        """Picking up a lot that is picked up on another line in the wizard must raise."""
        order = self._new_picked_up_order(self.lots[0])
        wizard = (
            self.env["rental.order.wizard"]
            .with_context(order_line_ids=order.order_line.ids)
            .create({"order_id": order.id, "status": "pickup"})
        )
        wizard._get_wizard_lines()
        # The open line of the order picks up the lot already delivered on the other line
        open_line = wizard.rental_wizard_line_ids.filtered(lambda line: line.order_line_id != order.order_line[0])
        open_line.write({"pickedup_lot_ids": [Command.set(self.lots[0].ids)], "qty_delivered": 1.0})

        with self.assertRaises(ValidationError):
            wizard.apply()

    def test_pickup_different_lots_in_wizard(self):
        """Picking up a distinct lot per line must pass."""
        order = self._new_order(qty=2)
        order.action_confirm()
        wizard = (
            self.env["rental.order.wizard"]
            .with_context(order_line_ids=order.order_line.ids)
            .create({"order_id": order.id, "status": "pickup"})
        )
        wizard._get_wizard_lines()
        wizard.rental_wizard_line_ids.write(
            {
                "pickedup_lot_ids": [Command.set(self.lots[0].ids)],
                "qty_delivered": 1.0,
            }
        )
        wizard.apply()

        self.assertEqual(order.order_line.qty_delivered, 1.0)
        self.assertEqual(order.order_line.pickedup_lot_ids, self.lots[0])
