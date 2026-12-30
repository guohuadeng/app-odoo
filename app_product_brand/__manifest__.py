# -*- coding: utf-8 -*-

# Created on 2019-11-12
# author: 欧度智能，https://www.odooai.cn
# email: 300883@qq.com
# resource of odooai

# Odoo20在线用户手册（长期更新）
# https://www.odooai.cn/documentation/20.0/zh_CN/index.html

{
    'name': 'Product Brand Manager,产品品牌管理',
    'version': '20.0.26.12.30',
    'author': 'odooai.cn',
    'category': 'Base',
    'website': 'https://www.odooai.cn',
    'live_test_url': 'https://demo.odooapp.cn',
    'license': 'LGPL-3',
    'sequence': 2,
    'price': 0.00,
    'currency': 'EUR',
    'images': ['static/description/banner.png'],
    'summary': 'Product brand manager based on product.brand. 基于 product.brand 的产品品牌管理，原生品牌规格属性安装后自动归档。',
    'description': """
1. Product brand model (product.brand): name, logo, description, partner, products count.
2. Brand field on product template (SPU), shown in product list/kanban/search/form views.
3. Brand recorded on sale order line and group by brand in Sales / Purchase analysis reports.
4. On install, the native Brand product attribute (product.pa_brand) is archived automatically.
5. Multi-language Support. Multi-Company Support.
6. Support Odoo 20,19,18,17,16,15,14,13,12, Enterprise and Community Edition.

1. 独立品牌档案 product.brand：品牌名称、Logo、说明、业务伙伴、品牌产品数量
2. 产品模板SPU增加品牌字段，产品列表/看板/搜索/表单视图显示与分组
3. 销售订单行记录品牌，销售分析、采购分析报表支持按品牌分组统计
4. 安装时自动归档 Odoo 原生品牌属性（product.pa_brand），品牌统一改用 product.brand 管理
5. 多语言支持，多公司支持
6. 支持 Odoo 20,19,18,17,16,15,14,13,12, 企业版，社区版
    """,
    'depends': [
        'app_sale_pro',
        'app_purchase_pro',
    ],
    'data': [
        'views/product_brand_views.xml',
        'views/product_template_views.xml',
        'views/product_product_views.xml',
        'report/sale_report_views.xml',
        'report/purchase_report_views.xml',
        # v20：ir.model.access 与 ir.rule 合并为 ir.access，CSV 改名并放在 data 最后
        'security/ir.access.csv',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
}
