# -*- coding: utf-8 -*-

from odoo import fields, models


class ProductProduct(models.Model):
    _inherit = 'product.product'

    # 品牌映射字段：值来自 product.pa_brand 属性下的 attribute.value
    product_brand_id = fields.Many2one(
        'product.attribute.value',
        string='Brand',
        readonly=True,
        domain=lambda self: self._default_domain_field_brand(),
        help='Select a brand for this product.',
    )

    def _default_domain_field_brand(self):
        attr = self.env.ref('product.pa_brand', raise_if_not_found=False)
        if attr:
            return [('attribute_id', '=', attr.id)]
        return False
