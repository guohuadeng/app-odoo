# -*- coding: utf-8 -*-
##############################################################################
#    Copyright (C) 2009-TODAY odooAi.cn Ltd. https://www.odooai.cn
#    Author: Ivan Deng，300883@qq.com
#    You can modify it under the terms of the GNU LESSER
#    GENERAL PUBLIC LICENSE (LGPL v3), Version 3.
#    See <http://www.gnu.org/licenses/>.
#
#    Permission is hereby granted to publish, distribute, sublicense, or sell
#    copies of the Software or modified copies of the Software, provided that
#    the above copyright notice and this permission notice are included in all
#    copies or substantial portions of the Software.
##############################################################################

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
        'views/menu_views.xml',
        'report/sale_report_views.xml',
        'report/purchase_report_views.xml',
        # v20：权限 CSV 统一为 ir.access 格式，放在 data 最后（此时模型与权限组均已就位）
        'security/ir.access.csv',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
}
