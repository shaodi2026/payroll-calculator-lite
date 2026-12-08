# payroll-calculator-lite

[![Tests](https://github.com/xx6708603-sys/payroll-calculator-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/xx6708603-sys/payroll-calculator-lite/actions/workflows/tests.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)

零依赖 Python 薪资计算工具：工资构成、加班费、中国个税月度测算、可配置社保公积金、文本/Markdown 工资条、月度薪资汇总。Python 3.11+，MIT 许可证。

> 重要口径：本工具是薪资**测算**工具，不是税务申报工具。个税按月度综合所得预扣预缴税率表做单月测算（应纳税所得额 = 应发合计 − 个人社保公积金 − 5000 元基本减除费用 − 专项附加扣除），未实现居民累计预扣法跨月累计、年度汇算清缴与申报逻辑；社保公积金默认比例与基数上下限仅为示例，实际以当地社保与公积金管理部门公布政策为准。正式发薪与申报前请以国家税务总局及当地政策复核。

## 使用场景

- 小微企业与创业团队：每月快速测算全员实发工资、个税与单位用工成本，先算清再发薪。
- 财务与人事外包：批量生成工资条（文本发邮件、Markdown 发协作文档），按部门汇总人数、总额与人均。
- 员工自查与谈薪：输入基本工资、加班、奖金与专项附加扣除，估算到手工资与税率档位。
- 财务自动化开发：作为零依赖计算内核嵌入考勤、HR、财务系统，替换散落在 Excel 里的公式。

## 功能

- 工资构成计算：基本工资 + 加班费 + 奖金 + 津贴补贴 − 其他扣款 = 应发合计；加班费按 150% / 200% / 300% 倍率测算（倍率可配置）。
- 个税累进计算：中国月度综合所得预扣预缴税率表（3%–45%，含速算扣除数）；另提供年度累计税率表函数供参考。测算口径见上，非税务申报。
- 社保公积金计算：养老、医疗、失业、住房公积金的个人与单位比例全部可配置，缴费基数可设上下限（住房公积金可单独设限）；默认示例比例：个人养老 8%、医疗 2%、失业 0.5%、公积金 7%，单位养老 16%、医疗 8%、失业 0.5%、公积金 7%，示例基数下限 4000、上限 30000，以当地政策为准。
- 工资条生成：纯文本与 Markdown 两种格式，含收入、个人扣除、个税、实发与单位成本。
- 月度薪资汇总：全员与按部门汇总人数、应发合计、实发合计、个税合计、人均实发与用工成本。
- 金额全程使用 Decimal 并按四舍五入到分，避免浮点误差。

## 安装

零第三方依赖。直接使用源码：

```bash
git clone <your-repo-url> payroll-calculator-lite
cd payroll-calculator-lite
PYTHONPATH=src python3 examples/demo.py
```

或以包形式安装到当前环境：

```bash
pip install .
```

## 快速开始

```python
from payroll_calculator_lite import (
    EmployeePayInput, calculate_overtime_pay, calculate_payroll,
    generate_text_payslip, summarize_payroll, format_summary_text,
)

overtime = calculate_overtime_pay(75, weekday_hours=6, weekend_hours=4)
result = calculate_payroll(
    EmployeePayInput(
        employee_id="E001", name="张三", department="研发部",
        base_salary=15000, overtime_pay=overtime, bonus=3000,
        allowances=800, special_additional_deductions=1000,
    ),
    month="2026-12",
)
print(generate_text_payslip(result))
print(format_summary_text(summarize_payroll([result])))
```

社保比例按城市调整示例：

```python
from decimal import Decimal
from payroll_calculator_lite import SocialConfig, calculate_payroll, EmployeePayInput

config = SocialConfig(
    housing_personal=Decimal("0.12"), housing_employer=Decimal("0.12"),
    min_base=Decimal("4494"), max_base=Decimal("22470"),  # 示例值，以当地公布为准
)
result = calculate_payroll(
    EmployeePayInput(employee_id="E001", name="张三", department="研发部", base_salary=15000),
    social_config=config,
)
```

## 真实示例输出

以下为在本仓库实际运行 `PYTHONPATH=src python3 examples/demo.py` 的完整输出（4 人、2 个部门、2026-12）：

```text
=== 文本工资条（张三） ===
工资条 2026-12
============================================
员工: 张三 (E001)  部门: 研发部
--------------------------------------------
收入
  基本工资: 15000.00
  加班费: 1275.00
  奖金: 3000.00
  津贴补贴: 800.00
  应发工资: 20075.00
  其他扣款: 0.00
  应发合计: 20075.00
个人扣除
  养老保险(个人): 1606.00
  医疗保险(个人): 401.50
  失业保险(个人): 100.38
  住房公积金(个人): 1405.25
  社保公积金个人合计: 3513.13
  应纳税所得额: 10561.87
  个人所得税(10%): 846.19
--------------------------------------------
实发工资: 15715.68
单位社保公积金合计: 6323.63
单位用工成本: 26398.63
注: 本工资条为测算结果，个税按月度测算口径、社保比例以当地政策为准，非税务申报凭证。

=== Markdown 工资条（王五） ===
# 工资条 2026-12

- 员工: 王五 (E003)
- 部门: 运营部

| 项目 | 金额 (CNY) |
| --- | ---: |
| 基本工资 | 9000.00 |
| 加班费 | 0.00 |
| 奖金 | 0.00 |
| 津贴补贴 | 600.00 |
| 应发工资 | 9600.00 |
| 其他扣款 | 300.00 |
| 应发合计 | 9300.00 |
| 养老保险(个人) | 744.00 |
| 医疗保险(个人) | 186.00 |
| 失业保险(个人) | 46.50 |
| 住房公积金(个人) | 651.00 |
| 社保公积金个人合计 | 1627.50 |
| 应纳税所得额 | 2672.50 |
| 个人所得税(3%) | 80.18 |
| **实发工资** | **7592.32** |
| 单位社保公积金合计 | 2929.50 |
| 单位用工成本 | 12229.50 |

> 注: 本工资条为测算结果，个税按月度测算口径、社保比例以当地政策为准，非税务申报凭证。

=== 月度薪资汇总 ===
范围              人数          应发合计          实发合计        个税合计        人均实发          用工成本
------------------------------------------------------------------------------------
研发部              2      34075.00      26820.68     1291.19    13410.34      44808.63
运营部              2      16600.00      13584.14      110.86     6792.07      21829.00
ALL              4      50675.00      40404.82     1402.05    10101.21      66637.63
```

## 运行测试

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

测试包含随机对照：个税与独立的逐档累进暴力实现对照（500 个随机应纳税所得额）、社保与手工公式对照、汇总与暴力求和对照、实发恒等式校验，种子固定可复现。

## 限制

- 个税为单月测算口径，不含累计预扣跨月累计、汇算清缴、年终奖单独计税、劳务报酬与稿酬等其他综合所得类别；结果不可直接用于申报。
- 社保公积金默认比例与基数上下限是示例，各城市比例、基数口径（是否含奖金津贴）、补缴与断缴规则不同，使用前必须按当地政策配置。
- 不处理个税专项附加扣除的资格认定、社保减免政策、工资支付合规审查与银行代发文件格式。
- 金额单位为人民币元；加班倍率按常见 150% / 200% / 300% 测算，调休抵扣等情形请调整倍率或直接传入加班费。

## 变现对接：财务自动化服务

本仓库的开源计算内核可直接对接付费的财务自动化服务：

- 企业薪资自动化：考勤与绩效数据接入、批量算薪、工资条分发、部门成本报表与月度对账，适合无专职财务的小微企业按月订阅。
- HR / 财务系统集成：把计算内核嵌入现有系统或做 API 服务，统一全公司算薪口径，减少 Excel 公式漂移与人工复核成本。
- 代理记账与人事外包：外包机构用本工具批量处理多家客户的薪资测算与工资条交付，按客户数或人头计费。
- 定制开发：按城市社保政策包、年终奖计税、累计预扣法与申报文件导出等需求做付费扩展。

开源版解决「算得准」，付费服务解决「每月自动跑完并交付」。如需接入，请通过仓库 Issue 留下公司规模、所在城市与现有系统信息。

## 路线图

- 居民累计预扣法：跨月累计应纳税所得额与已预缴税额抵扣。
- 年终奖单独计税测算与两种计税方式对比。
- 城市社保政策包：常用城市比例与基数上下限预置（标注政策来源与生效期）。
- CSV / Excel 批量导入导出与银行代发文件生成。
- 工资条批量分发（邮件与企业协作工具）。

## 许可证

MIT，见 [LICENSE](LICENSE)。


## FAQ
### How do I calculate monthly payroll with China individual income tax?

Build an EmployeePayInput (base salary, overtime pay, bonus, allowances, special additional deductions) and call calculate_payroll. It applies the monthly withholding brackets (3%-45% with quick deductions) on taxable income = gross - personal social insurance/housing fund - 5000 basic deduction - special additional deductions, then returns gross, tax, net pay, and employer cost.
### How is overtime pay calculated?

calculate_overtime_pay(hourly_rate, weekday_hours, weekend_hours, holiday_hours) applies 150% / 200% / 300% multipliers by default; the multipliers are configurable if your company policy differs.
### Can I use my city's social insurance rates?

Yes. Personal and employer rates for pension, medical, unemployment, and housing fund — plus contribution base floors and caps — are all configuration. The shipped defaults (e.g. personal pension 8%, medical 2%, unemployment 0.5%, housing fund 7%) are examples; set them to your local policy before real payroll.
### Is this a tax filing tool?

No. It is a single-month estimation tool: it does not implement cumulative withholding across months, annual settlement, or filing. Use it to plan and double-check payroll, then file through official channels with current local rules.
---

*Need this adapted to your files and rules, or done for you? Custom service: [Data Cleaning — Excel/CSV to analysis-ready files](https://www.fiverr.com/dishaodev/clean-your-messy-excel-or-csv-data-and-return-a-tidy-analysis-ready-file) (from $30). Related open-source tools: [attendance-tracker-lite](https://github.com/xx6708603-sys/attendance-tracker-lite), [expense-tracker-pro](https://github.com/xx6708603-sys/expense-tracker-pro), [onboarding-checklist-kit](https://github.com/xx6708603-sys/onboarding-checklist-kit).*
