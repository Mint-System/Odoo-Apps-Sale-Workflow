# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Sale Subscription Invoice Draft",
    "summary": """
        Set automatic invoice sending for subscriptions in the sale order.
    """,
    "author": "Mint System GmbH",
    "website": "https://www.mint-system.ch/",
    "category": "Repository",
    "development_status": "Production/Stable",
    "version": "18.0.1.1.0",
    "license": "OPL-1",
    "depends": ["sale_subscription", "sale_management"],
    "data": ["views/sale_order.xml", "views/sale_order_template.xml"],
    "installable": True,
    "application": False,
    "auto_install": False,
    "images": ["images/screen.png"],
}
