# -*- coding: utf-8 -*-
"""对齐 2026 年增值税法：补 5% 征收率、修正税行科目、停用 10% 税项。

科目表数据在安装时由 chart template 写入（noupdate），模块升级不会重读
CSV，因此存量库必须在此手工补写：
1. 创建缺失的 2221.16 预缴增值税 / 2221.17 待认证进项税额 /
   2221.18 待转销项税额 / 2221.19 简易计税及 5% 税组、5%/3%/1% 简易计税税项；
2. 存量税项的税额行统一挂到 2221.01.05（销项）、2221.01.01（进项）、
   2221.19（简易计税），修复原来税额行为空导致税金不进应交税费的问题；
3. 1% 价外税原数据为 3%、归属 3% 税组，按现行征收率改为 1%；
4. 2019-04-01 起已废止的 10% 税率税项停用（保留记录以便历史凭证追溯）；
5. 1471 存货跌价准备改为流动资产：它是存货的备抵科目，随存货列示。
"""
import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

_CHART = 'cn_standard'

_OUTPUT_ACCOUNT = 'account_2221_01_05'   # 一般计税销项税额
_INPUT_ACCOUNT = 'account_2221_01_01'    # 进项税额
_SIMPLE_ACCOUNT = 'account_2221_19'      # 简易计税

# 一般计税销项：13% / 9% / 6% 及 0%
_SALE_NORMAL = (
    'l10n_cn_standard_sale_0',
    'l10n_cn_standard_sale_included_13',
    'l10n_cn_standard_sale_excluded_13',
    'l10n_cn_standard_sale_included_9',
    'l10n_cn_standard_sale_excluded_9',
    'l10n_cn_standard_sale_included_6',
    'l10n_cn_standard_sale_excluded_6',
)

# 简易计税（征收率）销项：5% / 3% / 1%
_SALE_SIMPLE = (
    'l10n_cn_standard_sale_included_5',
    'l10n_cn_standard_sale_excluded_5',
    'l10n_cn_standard_sale_included_3',
    'l10n_cn_standard_sale_excluded_3',
    'l10n_cn_standard_sale_included_1',
    'l10n_cn_standard_sale_excluded_1',
)

# 进项：全部挂 2221.01.01 进项税额
_PURCHASE = (
    'l10n_cn_standard_purchase_0',
    'l10n_cn_standard_purchase_excluded_13',
    'l10n_cn_standard_purchase_excluded_9',
    'l10n_cn_standard_purchase_excluded_6',
    'l10n_cn_standard_purchase_excluded_5',
    'l10n_cn_standard_purchase_excluded_3',
    'l10n_cn_standard_purchase_excluded_1',
    'l10n_cn_standard_purchase_included_13',
    'l10n_cn_standard_purchase_included_9',
    'l10n_cn_standard_purchase_included_6',
    'l10n_cn_standard_purchase_included_5',
    'l10n_cn_standard_purchase_included_3',
    'l10n_cn_standard_purchase_included_1',
)

# 2019-04-01 起废止的 10% 税率
_OBSOLETE = (
    'l10n_cn_standard_sale_included_10',
    'l10n_cn_standard_sale_excluded_10',
    'l10n_cn_standard_purchase_excluded_10',
    'l10n_cn_standard_purchase_included_10',
)

_MISSING_MODELS = ('account.account', 'account.tax.group', 'account.tax')


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    companies = env['res.company'].search([('chart_template', '=', _CHART)])
    if not companies:
        return
    chart_model = env['account.chart.template']
    for company in companies:
        chart = chart_model.with_company(company)
        data = chart._get_chart_template_data(_CHART, demo=False)
        data.pop('template_data', None)
        _create_missing_records(chart, data)
        _fix_tax_accounts(chart)
        _fix_account_types(chart)
        _apply_translations(chart, data, company)
    _logger.info('cn_standard: 2026 VAT alignment migration done for %s company(ies).',
                 len(companies))


def _create_missing_records(chart, data):
    """只创建存量库缺少的科目/税组/税项，已存在的一律不动。

    直接整体重放 chart data 会给存量税项追加一套税额行（CSV 生成的是
    create 指令），所以这里按 xmlid 过滤，只补新增记录。

    account.account 额外按编码兜底：历史库里有科目是手工建的、没有 xmlid，
    按 xmlid 判断会认为缺失，再建就撞「科目编码必须唯一」。这里先按编码找，
    找到就补 xmlid 关联（认领），不再重复创建。
    """
    missing = {}
    adopted = 0
    for model in _MISSING_MODELS:
        values = {}
        for xmlid, template in (data.get(model) or {}).items():
            if chart.ref(xmlid, raise_if_not_found=False):
                continue
            if model == 'account.account':
                code = template.get('code')
                existing = (
                    chart.env['account.account'].search([('code', '=', code)], limit=1)
                    if code else chart.env['account.account']
                )
                if existing:
                    _adopt_existing(chart, xmlid, existing)
                    adopted += 1
                    continue
            values[xmlid] = template
        if values:
            missing[model] = values
    if missing:
        chart._load_data(missing)
    if adopted:
        _logger.info('cn_standard: adopted %s existing account(s) by code.', adopted)


def _adopt_existing(chart, xmlid, account):
    """给手工建的同编码科目补上科目表 xmlid（account.<公司id>_<xmlid>）。"""
    full = chart.company_xmlid(xmlid)
    module, name = full.split('.', 1)
    chart.env['ir.model.data'].create({
        'module': module,
        'name': name,
        'model': 'account.account',
        'res_id': account.id,
        'noupdate': True,
    })
    _logger.info('cn_standard: adopted existing account %s (%s) as %s',
                 account.display_name, account.code, full)


def _apply_translations(chart, data, company):
    """给本次补建的记录补译文。

    _load_data 会丢弃 `字段@语种` 键，本迁移新建的 5% 税组等只有英文名；
    这里复用科目表自带的翻译接口补中文（overwrite=False，不动已有译文）。
    """
    installed = [code for code, _name in chart.env['res.lang'].get_installed()]
    langs = [lang for lang in installed if lang != 'en_US']
    if not langs:
        return
    chart._load_translations(langs=langs, companies=company, template_data=data)


def _fix_tax_accounts(chart):
    out_acc = chart.ref(_OUTPUT_ACCOUNT, raise_if_not_found=False)
    in_acc = chart.ref(_INPUT_ACCOUNT, raise_if_not_found=False)
    simple_acc = chart.ref(_SIMPLE_ACCOUNT, raise_if_not_found=False)
    if not (out_acc and in_acc and simple_acc):
        _logger.warning('cn_standard: tax accounts missing on company %s, skip tax patch.',
                        chart.env.company.name)
        return

    for xmlids, account in (
        (_SALE_NORMAL, out_acc),
        (_SALE_SIMPLE, simple_acc),
        (_PURCHASE, in_acc),
    ):
        for xmlid in xmlids:
            tax = chart.ref(xmlid, raise_if_not_found=False)
            if tax:
                _repoint_tax_lines(tax, account)

    # 1% 价外税历史数据：金额被误写成 3%、归入 3% 税组
    vat_1 = chart.ref('l10n_cn_tax_group_vat_1', raise_if_not_found=False)
    tax_1 = chart.ref('l10n_cn_standard_sale_excluded_1', raise_if_not_found=False)
    if tax_1 and vat_1 and (tax_1.amount != 1.0 or tax_1.tax_group_id != vat_1):
        tax_1.write({'amount': 1.0, 'tax_group_id': vat_1.id})

    for xmlid in _OBSOLETE:
        tax = chart.ref(xmlid, raise_if_not_found=False)
        if tax and tax.active:
            tax.write({'active': False})


def _fix_account_types(chart):
    """修正科目类型：1471 存货跌价准备是存货备抵，应随存货归为流动资产。"""
    account = chart.ref('account_1471', raise_if_not_found=False)
    if account and account.account_type != 'asset_current':
        account.write({'account_type': 'asset_current'})


def _repoint_tax_lines(tax, account):
    for lines in (tax.invoice_repartition_line_ids, tax.refund_repartition_line_ids):
        tax_lines = lines.filtered(lambda line: line.repartition_type == 'tax')
        changed = tax_lines.filtered(lambda line: line.account_id != account)
        if changed:
            changed.write({'account_id': account.id})