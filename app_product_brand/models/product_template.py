# -*- coding: utf-8 -*-

from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    brand_ids = fields.Many2many(
        'product.attribute.value', 'product_template_brand_attr_value_rel',
        'product_tmpl_id', 'value_id',
        string='Valid Product Brand', store=True, compute_sudo=True,
        compute='_compute_valid_product_template_attribute_line_ids')
    brand_count = fields.Integer(
        '# Brand', compute='_compute_valid_product_template_attribute_line_ids', store=True)

    @api.depends('attribute_line_ids.value_ids', 'active')
    def _compute_valid_product_template_attribute_line_ids(self):
        super()._compute_valid_product_template_attribute_line_ids()
        brand_attr = self.env.ref('product.pa_brand', raise_if_not_found=False)
        for record in self:
            bline = record.attribute_line_ids.filtered(
                lambda ptal: ptal.value_ids and ptal.attribute_id == brand_attr)
            # 只处理1个品牌规格
            if len(bline) == 1:
                record.brand_ids = bline.value_ids or False
            else:
                record.brand_ids = False
            record.brand_count = len(bline.value_ids)
