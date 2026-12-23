# -*- coding: utf-8 -*-
"""预收类科目口径对齐（2027 列报口径）。

背景：2027 年起执行《企业会计准则第 30 号——财务报表列报》，销售预收列"合同负债"。
科目表 CSV 只对新建账套生效，存量库需要在这里把预收科目对齐：

企业会计准则（cn_standard）
    2205 合同负债
        2205.01 合同负债-商品销售预收
        2205.02 合同负债-服务类预收
    2203 预收账款（一级，仅非收入准则类预收：经营租赁预收租金等）
    —— 2203 下的商品/服务明细属于销售预收口径，已不合规，有余额的保留、空的删除。

小企业会计准则（cn_standard_smb）
    2203 预收账款 + 2203.01 商品 / 2203.02 服务
    —— 不设合同负债，空的 2205 家族删除。

本脚本幂等：缺什么补什么，已有的一律不动；删除只针对"无分录、无子科目"的空科目。
"""
import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

_NAME_2205_01 = '合同负债-商品销售预收'
_NAME_2205_02 = '合同负债-服务类预收'
_NAME_2203 = '预收账款'


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    chart_model = env['account.chart.template']

    companies = env['res.company'].search([('chart_template', '=', 'cn_standard')])
    for company in companies:
        chart = chart_model.with_company(company)
        acc = chart.env['account.account']

        # 2205.01 改名（老名字叫「预收账款_商品销售预收」，挂在合同负债下容易误读）
        a = _find(acc, '2205.01')
        if a and a.name != _NAME_2205_01:
            a.with_context(lang='zh_CN').write({'name': _NAME_2205_01})

        # 2205.02 服务类预收
        if not _find(acc, '2205.02'):
            parent = _find(acc, '2205')
            if parent:
                _create(acc, '2205.02', _NAME_2205_02, parent)
                _logger.info('cn_standard: created 2205.02 on %s', company.name)

        # 2203 一级（非收入准则类预收）
        if not _find(acc, '2203'):
            _create(acc, '2203', _NAME_2203, False)
            _logger.info('cn_standard: created 2203 on %s', company.name)

        # 2203 下的商品/服务明细属于销售预收口径，空则清理
        for code in ('2203.01', '2203.02'):
            _drop_if_empty(env, acc, code)

        # 公司预收款科目为空时，按商品类落到 2205.01（与服务模块初始化口径一致），已有配置不动
        _ensure_downpayment(company, acc, '2205.01')

    smb_companies = env['res.company'].search([('chart_template', '=', 'cn_standard_smb')])
    for company in smb_companies:
        chart = chart_model.with_company(company)
        acc = chart.env['account.account']
        for code in ('2205.02', '2205.01', '2205'):
            _drop_if_empty(env, acc, code)
        _ensure_downpayment(company, acc, '2203.01')

    if companies or smb_companies:
        _logger.info('cn_standard: prepayment accounts aligned for %s + %s company(ies).',
                     len(companies), len(smb_companies))


def _find(acc, code):
    return acc.search([('code', '=', code)], limit=1)


def _create(acc, code, name, parent):
    vals = {
        'code': code,
        'name': name,
        'account_type': 'liability_current',
        'reconcile': True,
    }
    if parent:
        vals['parent_id'] = parent.id
    return acc.create(vals)


def _ensure_downpayment(company, acc, code):
    """公司预收款科目为空时补默认值（商品类明细），已配置的不覆盖。"""
    if not(hasattr(company, 'downpayment_account_id') and company.downpayment_account_id):
        return
    account = _find(acc, code)
    if account:
        company.downpayment_account_id = account.id
        _logger.info('cn chart: set downpayment account %s on %s', code, company.name)


def _drop_if_empty(env, acc, code):
    """只有无分录、无子科目时才删除，避免删掉有数据的科目。"""
    account = _find(acc, code)
    if not account:
        return
    if account.child_ids:
        return
    if env['account.move.line'].search_count([('account_id', '=', account.id)]):
        return
    try:
        account.unlink()
        _logger.info('cn chart: removed empty account %s %s', code, account.name)
    except Exception as exc:  # noqa: BLE001 - 删不掉就留着，不影响升级
        _logger.warning('cn chart: cannot remove account %s: %s', code, exc)
