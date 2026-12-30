# -*- coding: utf-8 -*-


def migrate(cr, version):
    # 从旧属性版（<= 20.0.26.12.24）升级时不会触发 post_init_hook，这里补归档原生品牌属性 product.pa_brand
    cr.execute("""
        UPDATE product_attribute a
           SET active = FALSE
          FROM ir_model_data d
         WHERE d.module = 'product'
           AND d.name = 'pa_brand'
           AND d.model = 'product.attribute'
           AND d.res_id = a.id
           AND a.active IS TRUE
    """)
