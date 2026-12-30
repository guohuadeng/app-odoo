# -*- coding: utf-8 -*-

from odoo import fields, models
from odoo.tools import SQL


class PurchaseReport(models.Model):
    _inherit = "purchase.report"

    product_brand_id = fields.Many2one('product.brand', string='Product Brand', readonly=True)

    # v20 purchase.report 改为 TableSQL 架构（_select_list/_groupby_list），
    # 品牌字段在产品模板上，按 product_id.product_tmpl_id 关联取值
    def _select_list(self, table):
        return [
            *super()._select_list(table),
            SQL("%s AS product_brand_id", table.product_id.product_tmpl_id.product_brand_id),
        ]

    def _groupby_list(self, table):
        return [
            *super()._groupby_list(table),
            table.product_id.product_tmpl_id.product_brand_id,
        ]
