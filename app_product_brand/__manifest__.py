# -*- coding: utf-8 -*-

# Created on 2019-11-12
# author: 欧度智能，https://www.odooai.cn
# email: 300883@qq.com
# resource of odooai

{
    'name': 'Product Brand Manager,产品品牌管理',
    'version': '20.0.26.12.24',
    'author': 'odooai.cn',
    'category': 'Base',
    'website': 'https://www.odooai.cn',
    'live_test_url': 'https://demo.odooapp.cn',
    'license': 'LGPL-3',
    'sequence': 2,
    'price': 0.00,
    'currency': 'EUR',
    'images': ['static/description/banner.png'],
    'summary': 'Brand manager based on product attribute. 基于产品规格属性的品牌管理，一个品牌属性多个品牌值。',
    'description': """
1. No separate product.brand model, brand is a product attribute (product.pa_brand).
2. Multiple brands are attribute values under the Brand attribute, easy to manage in Brand Management menu.
3. Brand value on SPU is mapped to the SKU field product_brand_id, easy to search, filter and group in product views.
4. Brand count display on product template.
5. Multi-language Support. Multi-Company Support.
6. Support Odoo 20,19,18,17,16,15,14,13,12, Enterprise and Community Edition.

1. 不再单独建 product.brand 模型，品牌用产品规格属性（product.pa_brand）来处理
2. 多个品牌就是品牌属性下的多个属性值，可在品牌管理菜单中集中维护
3. 产品款号SPU上设置的品牌属性值，映射为SKU的 product_brand_id 字段，方便列表、搜索、分组统计
4. 产品模板上显示品牌数量
5. 多语言支持，多公司支持
6. Odoo 20,19,18,17,16,15,14,13,12, 企业版，社区版支持
    """,
    'depends': [
        'app_product_variant_pro',
    ],
    'data': [
        'data/product_attribute_data.xml',
        'views/product_attribute_value_views.xml',
        'views/product_product_views.xml',
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
