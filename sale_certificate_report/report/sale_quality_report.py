import logging

from odoo import api, models

from . import quality_data

_logger = logging.getLogger(__name__)


class ReportSaleQuality(models.AbstractModel):
    _name = "report.sale_certificate_report.sale_quality"
    _description = "Sale quality report"

    @api.model
    def _get_report_values(self, docids, data=None):
        return quality_data._get_report_values(self, docids, data, self._name)
