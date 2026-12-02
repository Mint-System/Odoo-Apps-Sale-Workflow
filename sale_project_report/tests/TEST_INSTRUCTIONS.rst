Setup:

- Install sale_project_report
- Open Sales App
- Goto Products > Products menu
- Create product "Paid Service" with Product Type "Service", Sales Price 100, Invoicing Policy "Based on Timesheets", Create on Order "Project & Task" and unit "Hours"
- Create product "Free Service" with the same settings but sales price 0

Create Data:

- Create a quotation with both products and quantity 30 each
- Confirm the order
- Open the created project and set "Allocated Time" to 20 hours on both tasks
- Record 10 hours timesheet on both tasks
- Go back to the order and create a regular invoice for the delivered hours
- Confirm the invoice

Check Report:

- Open Project App
- Goto Reporting > Project Analysis menu
- Check if the project shows 30 planned, 20 allocated, 10 timesheet and 10 invoiced hours
- Check if only the hours of "Paid Service" are counted
- Check if "Allocated / Planned" is 67%, "Timesheet / Allocated" 50% and "Timesheet / Planned" 33%
