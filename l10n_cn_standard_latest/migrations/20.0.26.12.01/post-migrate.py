# -*- coding: utf-8 -*-
"""Odoo 20 默认会计科目迁移。

Odoo 20 起以下默认科目由 res.company 字段驱动（company_default_for），写入时同步
ir.default，目标模型上的 company_dependent 字段再以其作为兜底默认值：
    receivable_account_id         -> res.partner.property_account_receivable_id
    payable_account_id            -> res.partner.property_account_payable_id
    income_account_id             -> product.category.property_account_income_categ_id
    expense_account_id            -> product.category.property_account_expense_categ_id
    account_stock_valuation_id    -> product.category.property_stock_valuation_account_id

旧版科目表模板顶层的 property_* 键在 v20 会被忽略，存量库因此新建客户/产品品类时
这些字段为空。本迁移只为尚未配置公司默认科目的存量公司补齐（不覆盖用户已选值）。
"""
import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

# chart_template -> {公司字段: 科目 xmlid}
_ACCOUNT_MAP = {
    'cn_standard': {
        'receivable_account_id': 'account_1122',
        'payable_account_id': 'account_2202',
        'income_account_id': 'account_6001',
        'expense_account_id': 'account_6401',
        'account_stock_valuation_id': 'account_1405_01',
    },
    'cn_standard_smb': {
        'receivable_account_id': 'account_1122_smb',
        'payable_account_id': 'account_2202_smb',
        'income_account_id': 'account_6001_smb',
        'expense_account_id': 'account_6401_smb',
        'account_stock_valuation_id': 'account_1405_01_smb',
    },
}


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    chart_model = env['account.chart.template']
    companies = env['res.company'].search([('chart_template', 'in', list(_ACCOUNT_MAP))])
    for company in companies:
        chart = chart_model.with_company(company)
        vals = {}
        for company_field, account_xmlid in _ACCOUNT_MAP[company.chart_template].items():
            if company[company_field]:
                continue
            account = chart.ref(account_xmlid, raise_if_not_found=False)
            if account:
                vals[company_field] = account.id
            else:
                _logger.warning('cn chart: %s not found for company %s',
                                account_xmlid, company.name)
        if vals:
            company.write(vals)
            _logger.info('cn chart: set default accounts for %s: %s', company.name, vals)