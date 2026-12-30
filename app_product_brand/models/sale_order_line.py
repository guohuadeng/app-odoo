# -*- coding: utf-8 -*-
from odoo import fields, models, api, _


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    product_brand_id = fields.Many2one(
        'product.brand',
        string='Brand',
        compute='_compute_product_brand_id',
        readonly=True, store=True,
        help='Select a brand for this product'
    )

    # v20 适配：product_code 已是 app_sale_pro 的存储 related 字段，categ_id 是原生 related 字段，
    # 不再像 v16 那样在 _compute_product_code 里回写，只计算品牌字段
    @api.depends('product_id')
    def _compute_product_brand_id(self):
        for rec in self:
            rec.product_brand_id = rec.product_id.product_brand_id
