"""Data models for payroll calculation."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Optional

from .money import MoneyLike, to_decimal
from .social import SocialResult
from .tax import TaxResult


def _non_negative(name: str, value: MoneyLike) -> Decimal:
    result = to_decimal(value)
    if result < 0:
        raise ValueError(f"{name} must not be negative, got {result}")
    return result


@dataclass(frozen=True)
class EmployeePayInput:
    """One employee's monthly pay inputs (all amounts in CNY)."""

    employee_id: str
    name: str
    department: str
    base_salary: MoneyLike
    overtime_pay: MoneyLike = 0
    bonus: MoneyLike = 0
    allowances: MoneyLike = 0
    other_deductions: MoneyLike = 0  # e.g. absence / late deductions
    social_base: Optional[MoneyLike] = None  # defaults to payable gross
    special_additional_deductions: MoneyLike = 0  # 专项附加扣除 (monthly)

    def __post_init__(self) -> None:
        if not self.employee_id:
            raise ValueError("employee_id must not be empty")
        if not self.name:
            raise ValueError("name must not be empty")
        if not self.department:
            raise ValueError("department must not be empty")
        for name in (
            "base_salary", "overtime_pay", "bonus", "allowances",
            "other_deductions", "special_additional_deductions",
        ):
            _non_negative(name, getattr(self, name))
        if self.social_base is not None:
            _non_negative("social_base", self.social_base)


@dataclass(frozen=True)
class PayrollResult:
    """Calculated monthly payroll for one employee."""

    employee_id: str
    name: str
    department: str
    base_salary: Decimal
    overtime_pay: Decimal
    bonus: Decimal
    allowances: Decimal
    gross_pay: Decimal  # base + overtime + bonus + allowances
    other_deductions: Decimal
    payable_gross: Decimal  # gross_pay - other_deductions
    social: SocialResult
    tax: TaxResult
    net_pay: Decimal
    employer_cost: Decimal  # payable_gross + employer social total
    month: str = field(default="")  # e.g. "2026-12", informational only

    @property
    def personal_social_total(self) -> Decimal:
        return self.social.personal_total

    @property
    def employer_social_total(self) -> Decimal:
        return self.social.employer_total

    @property
    def income_tax(self) -> Decimal:
        return self.tax.tax
