---
commit_ref:
title: "Bugfixing sale renting"
author: "Janik von Rotz <login@janikvonrotz.ch>"
session_id:
action: implement
state: draft
date_completed: YYYY-MM-DD
harness:
provider:
model:
sandbox:
input_tokens:
output_tokens:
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

@Clanker Add a summary here once the task has been completed.

@Clanker If author confirms results set frontmatter state to completed, otherwise to cancelled. Update frontmatter fields and if you have access to session info update token count. Finally, update the changelog with the most important changes.
