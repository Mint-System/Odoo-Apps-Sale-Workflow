- Create an product which is an subscription and set billing to fixed price.
- Create a subscription or sale order template with "Automatically post invoices" set to True.
- Create a subscription or sale order template with "Automatically post invoices" set to False.
- Create a two sale orders with the created templates.
- Check the status of the boolean "Automatically post invoices" in the sale orders.
- Confirm both templates and check that the next invoice date is today.
- Go to planned actions and manually run the action "Sale Subscription: generate recurring invoices and payments" (sale_subscription.account_analytic_cron_for_invoice)
- Check in both sale orders the status of the created invoices.

