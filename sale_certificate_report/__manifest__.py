# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Sale Certificate Report",
    "summary": """
        Generates certificate of quality checks.
    """,
    "author": "Mint System GmbH",
    "website": "https://www.mint-system.ch/",
    "category": "Repository",
    "development_status": "Production/Stable",
    "version": "20.0.1.0.0",
    "license": "AGPL-3",
    "depends": ["sale_stock", "quality_control"],
    "data": [
        "report/sale_quality_report.xml",
        "views/sale_order.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "images": ["images/screen.png"],
}
