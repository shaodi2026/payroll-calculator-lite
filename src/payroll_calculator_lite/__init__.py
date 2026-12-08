"""payroll-calculator-lite: zero-dependency payroll calculation.

Salary composition, China monthly individual income tax measurement,
configurable social insurance & housing fund, payslips, and monthly
summaries. Measurement only: not a tax filing tool.
"""
from .calculator import calculate_overtime_pay, calculate_payroll
from .models import EmployeePayInput, PayrollResult
from .payslip import generate_markdown_payslip, generate_text_payslip
from .social import SocialConfig, SocialResult, calculate_social, clamp_base
from .summary import MonthlySummary, PayrollSummary, format_summary_text, summarize_payroll
from .tax import (
    ANNUAL_CUMULATIVE_BRACKETS,
    MONTHLY_BRACKETS,
    TaxResult,
    calculate_cumulative_tax,
    calculate_monthly_tax,
    monthly_taxable_income,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "ANNUAL_CUMULATIVE_BRACKETS",
    "MONTHLY_BRACKETS",
    "EmployeePayInput",
    "MonthlySummary",
    "PayrollResult",
    "PayrollSummary",
    "SocialConfig",
    "SocialResult",
    "TaxResult",
    "calculate_cumulative_tax",
    "calculate_monthly_tax",
    "calculate_overtime_pay",
    "calculate_payroll",
    "calculate_social",
    "clamp_base",
    "format_summary_text",
    "generate_markdown_payslip",
    "generate_text_payslip",
    "monthly_taxable_income",
    "summarize_payroll",
]
