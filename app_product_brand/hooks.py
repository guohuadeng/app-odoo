# -*- coding: utf-8 -*-


def post_init_hook(env):
    # 安装后归档 Odoo 原生品牌属性 product.pa_brand，品牌管理统一改用 product.brand
    brand_attr = env.ref('product.pa_brand', raise_if_not_found=False)
    if brand_attr:
        brand_attr.write({'active': False})
