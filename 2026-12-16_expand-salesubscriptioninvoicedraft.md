---
commit_ref: 5f13bec3c4389da8655b246b03fb4c0c659bab01
title: "expand sale_subscription_invoice_draft"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a27a32-a21b-7256-9c85-f20262b6d6cf
action: implement
state: completed
date_completed: 2026-12-16
harness: pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 490034
output_tokens: 127449
---

# expand sale_subscription_invoice_draft

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

It is your task to expand `sale_subscription_invoice_draft` with a feature that creates automatic invoices in draft by default, but can be automated to set it to confirmed from the sale order template or sale order.

Add the dependency `sale_management`

Change the summary to "Set automatic invoice sending for subscriptions in the sale order."

Add two boolean fields:
sale.order:auto_post_invoice default: "False" 
sale.order.template:auto_post_invoice default: "False"  
Title for both: "Automatically post invoices"/"Rechnungen automatisch senden"

For sale.order:auto_post_invoice, make it an computed field:
``` python
@api.depends('sale_order_template_id')  
def _compute_auto_post_invoice(self):  
	for order in self.filtered('sale_order_template_id'):  
		order.auto_post_invoice = order.sale_order_template_id.auto_post_invoice
```

For the German words, include the translation file.

Only show the boolean fields if 'is_subscription' is True.

In `_process_auto_invoice`, if auto_post_invoice is True, run the `super()._process_auto_invoice(self,invoice)` method. Otherwise do an empty return.

## Worklog

Implemented the feature in `sale_subscription_invoice_draft`.

- Added `sale_management` to `depends` and set the requested summary.
- Added `auto_post_invoice` on `sale.order.template` (plain Boolean, default `False`).
- Added `auto_post_invoice` on `sale.order` as a stored computed field, editable, computed from the template.
- `_process_auto_invoice` now posts the invoice only when the flag is set, otherwise it leaves it in draft.
- Both fields are shown in the views only when `is_subscription` is `True`.
  On the template this means the field is also visible on a brand new template,
  because the subscription action sets `default_is_subscription: 1`. That is
  intended: templates created from that menu are meant to become subscriptions.
- Added `i18n/de.po` with the German translation.

Deviations from the original snippet:

- The compute loop iterates over `self` instead of `self.filtered('sale_order_template_id')`. With the filter, the field defaulted to `False` during `create()` because `sale_order_template_id` was not yet available when the compute ran; iterating all records lets an empty template correctly resolve to `False`.
- No `depends=` kwarg on the field, the `@api.depends` decorator is sufficient.

Note: `_process_auto_invoice(self, invoice)` takes one argument in Odoo 18, so it is called as `super()._process_auto_invoice(invoice)`.

Verified via shell: template with the flag `True` -> order inherits `True` -> invoice is posted; with `False` the invoice stays in draft.

### Payment exception flag

Leaving the invoice in draft left `payment_exception` set on the subscription,
showing a false "Zahlungsfehler" badge. Upstream sets the flag before calling
`_process_auto_invoice` and only clears it for a posted invoice, so the early
return skipped the reset. `_process_auto_invoice` now clears the flag itself
when it leaves the invoice in draft. This affects every subscription, not only
the ones using the new flag: the previous version always returned early, so
flagged contracts were silently skipped by later cron runs, which filter on
`payment_exception = False`.

Verified via shell through `_handle_automatic_invoices`: with the flag `False`
the invoice stays draft and the flag ends up `False`; with `True` the invoice is
posted and the flag ends up `False` after the upstream cleanup.

## WIP

Completed. The author confirmed the UI checks and that keeping
`sale.order.auto_post_invoice` editable rather than strictly derived from the
template is fine. The changelog entry is added.

Resolved during review:

The template field was briefly gated on `not plan_id` because the field showed up
on a brand new template. That was reverted: the `sale_subscription` template
action sets `default_is_subscription: 1` on purpose, so a template created from
the Subscriptions menu is meant to become a subscription and the field should be
visible right away. The view is back to `invisible="not is_subscription"`.

Note for later: `pre-commit` cannot run in this environment (nodeenv fails with
`ValueError: invalid literal for int() with base 10: '0-alpha'`), so only syntax
and XML validation were run.


@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.
