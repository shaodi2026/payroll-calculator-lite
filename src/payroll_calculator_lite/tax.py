"""China individual income tax: progressive calculation (measurement only).

Measurement caliber (important)
--------------------------------
This module implements the *monthly* comprehensive-income withholding
table (月度综合所得预扣预缴税率表, monthly-converted brackets with quick
deductions) plus the *annual cumulative* table for reference. It is a
payroll **estimation / measurement** tool:

- Monthly mode: taxable = payable gross - personal social insurance &
  housing fund - monthly threshold (default 5000 CNY) - special
  additional deductions, then the monthly table is applied to that
  single-month amount. It does NOT implement the resident cumulative
  withholding method across months, annual reconciliation (汇算清缴),
  non-resident rules, or any filing logic.
- Cumulative mode: applies the annual cumulative table to a cumulative
  taxable amount supplied by the caller.

It is not tax advice and must not be used as a tax return. Always check
the current rules published by the State Taxation Administration and
your local tax authority before filing or withholding.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Tuple

from .money import MoneyLike, money, to_decimal


@dataclass(frozen=True)
class TaxBracket:
    """One bracket: taxable income up to `upper` taxed at `rate`."""

    upper: Decimal  # Decimal('Infinity') for the top bracket
    rate: Decimal
    quick_deduction: Decimal


# Monthly comprehensive-income withholding table (monthly-converted).
# 不超过3000:3%/0; 3000-12000:10%/210; 12000-25000:20%/1410;
# 25000-35000:25%/2660; 35000-55000:30%/4410; 55000-80000:35%/7160;
# 超过80000:45%/15160
MONTHLY_BRACKETS: Tuple[TaxBracket, ...] = (
    TaxBracket(Decimal("3000"), Decimal("0.03"), Decimal("0")),
    TaxBracket(Decimal("12000"), Decimal("0.10"), Decimal("210")),
    TaxBracket(Decimal("25000"), Decimal("0.20"), Decimal("1410")),
    TaxBracket(Decimal("35000"), Decimal("0.25"), Decimal("2660")),
    TaxBracket(Decimal("55000"), Decimal("0.30"), Decimal("4410")),
    TaxBracket(Decimal("80000"), Decimal("0.35"), Decimal("7160")),
    TaxBracket(Decimal("Infinity"), Decimal("0.45"), Decimal("15160")),
)

# Annual cumulative withholding table (resident cumulative method).
# 不超过36000:3%/0; 36000-144000:10%/2520; 144000-300000:20%/16920;
# 300000-420000:25%/31920; 420000-660000:30%/52920;
# 660000-960000:35%/85920; 超过960000:45%/181920
ANNUAL_CUMULATIVE_BRACKETS: Tuple[TaxBracket, ...] = (
    TaxBracket(Decimal("36000"), Decimal("0.03"), Decimal("0")),
    TaxBracket(Decimal("144000"), Decimal("0.10"), Decimal("2520")),
    TaxBracket(Decimal("300000"), Decimal("0.20"), Decimal("16920")),
    TaxBracket(Decimal("420000"), Decimal("0.25"), Decimal("31920")),
    TaxBracket(Decimal("660000"), Decimal("0.30"), Decimal("52920")),
    TaxBracket(Decimal("960000"), Decimal("0.35"), Decimal("85920")),
    TaxBracket(Decimal("Infinity"), Decimal("0.45"), Decimal("181920")),
)

DEFAULT_MONTHLY_THRESHOLD = Decimal("5000")


@dataclass(frozen=True)
class TaxResult:
    taxable_income: Decimal
    tax: Decimal
    rate: Decimal
    quick_deduction: Decimal
    bracket_index: int  # 0-based; -1 when taxable income <= 0


def _apply_table(taxable: Decimal, brackets: Tuple[TaxBracket, ...]) -> TaxResult:
    taxable = money(taxable)
    if taxable <= 0:
        return TaxResult(Decimal("0.00"), Decimal("0.00"), Decimal("0"), Decimal("0"), -1)
    for i, bracket in enumerate(brackets):
        if taxable <= bracket.upper:
            tax = money(taxable * bracket.rate - bracket.quick_deduction)
            if tax < 0:
                tax = Decimal("0.00")
            return TaxResult(taxable, tax, bracket.rate, bracket.quick_deduction, i)
    # Unreachable because the last bracket is infinite.
    raise AssertionError("no tax bracket matched")  # pragma: no cover


def calculate_monthly_tax(taxable_income: MoneyLike) -> TaxResult:
    """Apply the monthly withholding table to a monthly taxable amount."""
    return _apply_table(to_decimal(taxable_income), MONTHLY_BRACKETS)


def calculate_cumulative_tax(cumulative_taxable_income: MoneyLike) -> TaxResult:
    """Apply the annual cumulative table to a cumulative taxable amount."""
    return _apply_table(to_decimal(cumulative_taxable_income), ANNUAL_CUMULATIVE_BRACKETS)


def monthly_taxable_income(
    payable_gross: MoneyLike,
    personal_social_total: MoneyLike,
    threshold: MoneyLike = DEFAULT_MONTHLY_THRESHOLD,
    special_additional_deductions: MoneyLike = 0,
    other_tax_deductions: MoneyLike = 0,
) -> Decimal:
    """Monthly taxable income under the simplified measurement caliber.

    taxable = payable_gross - personal social/housing - threshold
              - special additional deductions - other tax deductions,
    floored at zero.
    """
    value = (
        to_decimal(payable_gross)
        - to_decimal(personal_social_total)
        - to_decimal(threshold)
        - to_decimal(special_additional_deductions)
        - to_decimal(other_tax_deductions)
    )
    return money(value) if value > 0 else Decimal("0.00")
