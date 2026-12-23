---
commit_ref: c897c4b8cc937c4d5dc672b61635fa279e9c47e6
title: "Bugfixing sale renting"
author: "Janik von Rotz <login@janikvonrotz.ch>"
session_id: 01a2a231-ecb0-72d3-91dd-e600db3f54db
action: implement
state: completed
date_completed: 2026-12-23
harness: Pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 522255
output_tokens: 104141
---

# Bugfixing sale renting

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

I need a few improvements for `./sale_renting_line_period` and `./sale_renting_lot_available`.

### Replace availability widget

When showing a `sale.order` the `product_uom_qty` is showing widget with the availability. Remove this widget if line is rental.

Then show the field `available_slot_ids_count` on the form. If there is widget to show infos this would be helpful.

### Prevent booking lot twice

When I use `./Odoo-Build/enterprise/sale_renting/wizard/rental_processing_views.xml` I can reuse a lot on multple lines.

Extend the `apply` method of `rental.order.wizard` and check if a lot is used multiple times. If this is the case, then raise a ValidationError.

### Bug: Book more than allowed

On the staging enviroment (<https://staging.odoo.tempco.ch/>) it was possible to book 2.0 qty for a product with qty 1.

The product is `M-START-15`.

Use `task load-dotenv staging.odoo.tempco.ch` to get the access info.

Try to reproduce the issue in the local env.

## Worklog

All changes are in `sale_renting_lot_available`; `sale_renting_line_period` needed no change.

### Replace availability widget

- New inherited view `view_order_form_inherit_rental_availability` adds the
  `available_slot_ids_count` column to the order line list (right after
  `product_uom_qty`) and to the line form inside `div[name='ordered_qty']`.
- The `qty_at_date_widget` is hidden on rental lines by overriding
  `_compute_qty_to_deliver` (`display_qty_widget = False`). An `invisible` attribute
  on a `<widget>` is ignored, and `column_invisible` cannot hide single rows.
- New field widget `rental_availability`
  (`static/src/js/rental_availability.js`, `static/src/xml/rental_availability.xml`)
  renders the count with an info popover (available qty, ordered qty, explanation).
  It renders nothing when the availability is not slot bound and turns red when the
  ordered qty exceeds the availability.
- `available_slot_ids_count` is a `Float` with two digits, so the widget shows `4.00`.
- German translations added for the new terms.

### Prevent booking lot twice

- `rental.order.wizard.apply()` checks the picked-up lots of all wizard lines and
  raises a `ValidationError` when a lot is used on more than one line.
- `sale.order.line` gets an `@api.constrains("pickedup_lot_ids")` check that also
  blocks picking up a lot that is already picked up on another line of the order.

### Bug: Book more than allowed

- Root cause: `_inverse_product_uom_qty` only validated when a free slot existed,
  so a product with no free slot (or an already booked product) accepted any qty.
  Reproduced locally with `M-START-15` (serial, 1 unit).
- Fix: new `_check_available_slot_qty()`, called from the `product_uom_qty` inverse
  and from `sale.order.write()` when `order_line` changes, so lines of the same
  product on one order are validated together.
- The count now returns `max(qty_available, 0)` for untracked storable products and
  `-1` when the availability is not slot bound.
- Staging finding: order `S00182` was a leftover draft test order whose line had
  `is_rental = false`, i.e. not a rental booking at all.

### Verification

```bash
odoo --database=sale_renting_bug --test-tags=/sale_renting_lot_available,/sale_renting_line_period ...
# 0 failed, 0 error(s) of 27 tests
```

New tests in `tests/test_rental_availability.py` cover the availability count, over
booking (single and multiple lines), duplicate lot pickup and the wizard check.

The test database is `sale_renting_bug`; the module was upgraded on `19.0` (the
database of the dev server).


@Clanker If author confirms results set frontmatter state to completed, otherwise to cancelled. Update frontmatter fields and if you have access to session info update token count. Finally, update the changelog with the most important changes.
