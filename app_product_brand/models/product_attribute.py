# -*- coding: utf-8 -*-

from odoo import _, models
from odoo.exceptions import UserError


class ProductAttribute(models.Model):
    _inherit = 'product.attribute'

    def _extra_map_field(self):
        return super()._extra_map_field() + ['product_brand_id']

    def _default_domain_map_field(self):
        # color_size 若不调用 super 硬编码覆盖 _extra_map_field，这里独立并入品牌映射字段
        names = list(dict.fromkeys(self._extra_map_field() + ['product_brand_id']))
        return [
            ('model_id', '=', self.env.ref('product.model_product_product').id),
            '|', ('name', '=ilike', 'x_%'),
            ('name', 'in', names),
        ]

    def unlink(self):
        # 原生品牌属性（product.pa_brand）不可删除
        brand_attr = self.env.ref('product.pa_brand', raise_if_not_found=False)
        if brand_attr and brand_attr & self:
            raise UserError(_('You cannot delete System Attribute!'))
        return super().unlink()
