"""Payslip (工资条) generation in plain text and Markdown."""
from __future__ import annotations

from .models import PayrollResult
from .money import fmt


def _rate_text(rate) -> str:
    # rate is a Decimal fraction like 0.20 -> "20%"; 0.005 -> "0.5%"
    pct = format((rate * 100).normalize(), "f")
    return f"{pct}%"


def generate_text_payslip(result: PayrollResult) -> str:
    """Render a plain-text payslip suitable for terminals and email."""
    s = result.social
    title = f"工资条 {result.month}".rstrip()
    lines = [
        title,
        "=" * 44,
        f"员工: {result.name} ({result.employee_id})  部门: {result.department}",
        "-" * 44,
        "收入",
        f"  基本工资: {fmt(result.base_salary)}",
        f"  加班费: {fmt(result.overtime_pay)}",
        f"  奖金: {fmt(result.bonus)}",
        f"  津贴补贴: {fmt(result.allowances)}",
        f"  应发工资: {fmt(result.gross_pay)}",
        f"  其他扣款: {fmt(result.other_deductions)}",
        f"  应发合计: {fmt(result.payable_gross)}",
        "个人扣除",
        f"  养老保险(个人): {fmt(s.pension_personal)}",
        f"  医疗保险(个人): {fmt(s.medical_personal)}",
        f"  失业保险(个人): {fmt(s.unemployment_personal)}",
        f"  住房公积金(个人): {fmt(s.housing_personal)}",
        f"  社保公积金个人合计: {fmt(s.personal_total)}",
        f"  应纳税所得额: {fmt(result.tax.taxable_income)}",
        f"  个人所得税({_rate_text(result.tax.rate)}): {fmt(result.tax.tax)}",
        "-" * 44,
        f"实发工资: {fmt(result.net_pay)}",
        f"单位社保公积金合计: {fmt(s.employer_total)}",
        f"单位用工成本: {fmt(result.employer_cost)}",
        "注: 本工资条为测算结果，个税按月度测算口径、社保比例以当地政策为准，非税务申报凭证。",
    ]
    return "\n".join(lines)


def generate_markdown_payslip(result: PayrollResult) -> str:
    """Render a Markdown payslip suitable for docs and chat tools."""
    s = result.social
    title = f"# 工资条 {result.month}".rstrip()
    lines = [
        title,
        "",
        f"- 员工: {result.name} ({result.employee_id})",
        f"- 部门: {result.department}",
        "",
        "| 项目 | 金额 (CNY) |",
        "| --- | ---: |",
        f"| 基本工资 | {fmt(result.base_salary)} |",
        f"| 加班费 | {fmt(result.overtime_pay)} |",
        f"| 奖金 | {fmt(result.bonus)} |",
        f"| 津贴补贴 | {fmt(result.allowances)} |",
        f"| 应发工资 | {fmt(result.gross_pay)} |",
        f"| 其他扣款 | {fmt(result.other_deductions)} |",
        f"| 应发合计 | {fmt(result.payable_gross)} |",
        f"| 养老保险(个人) | {fmt(s.pension_personal)} |",
        f"| 医疗保险(个人) | {fmt(s.medical_personal)} |",
        f"| 失业保险(个人) | {fmt(s.unemployment_personal)} |",
        f"| 住房公积金(个人) | {fmt(s.housing_personal)} |",
        f"| 社保公积金个人合计 | {fmt(s.personal_total)} |",
        f"| 应纳税所得额 | {fmt(result.tax.taxable_income)} |",
        f"| 个人所得税({_rate_text(result.tax.rate)}) | {fmt(result.tax.tax)} |",
        f"| **实发工资** | **{fmt(result.net_pay)}** |",
        f"| 单位社保公积金合计 | {fmt(s.employer_total)} |",
        f"| 单位用工成本 | {fmt(result.employer_cost)} |",
        "",
        "> 注: 本工资条为测算结果，个税按月度测算口径、社保比例以当地政策为准，非税务申报凭证。",
    ]
    return "\n".join(lines)
