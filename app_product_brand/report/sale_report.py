# -*- coding: utf-8 -*-

from odoo import fields, models


class SaleReport(models.Model):
    _inherit = "sale.report"

    product_brand_id = fields.Many2one('product.brand', string='Product Brand', readonly=True)

    # v20 sale.report 改为 TableSQL 架构：新增列写入 _select_dict，非聚合列同时写入 _groupby_list
    def _select_dict(self, table):
        res = super()._select_dict(table)
        res['product_brand_id'] = table.product_brand_id
        return res

    def _groupby_list(self, table):
        return [
            *super()._groupby_list(table),
            table.product_brand_id,
        ]
