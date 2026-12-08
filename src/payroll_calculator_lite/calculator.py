"""Core payroll calculation: composition, overtime, net pay."""
from __future__ import annotations

from decimal import Decimal

from .models import EmployeePayInput, PayrollResult
from .money import MoneyLike, money, to_decimal
from .social import SocialConfig, calculate_social
from .tax import DEFAULT_MONTHLY_THRESHOLD, calculate_monthly_tax, monthly_taxable_income


def calculate_overtime_pay(
    hourly_rate: MoneyLike,
    weekday_hours: MoneyLike = 0,
    weekend_hours: MoneyLike = 0,
    holiday_hours: MoneyLike = 0,
    weekday_multiplier: MoneyLike = Decimal("1.5"),
    weekend_multiplier: MoneyLike = Decimal("2"),
    holiday_multiplier: MoneyLike = Decimal("3"),
) -> Decimal:
    """Overtime pay with the common 150% / 200% / 300% multipliers.

    The multipliers are configurable because compensatory-leave rules
    and local practice can change what is actually paid in cash.
    """
    rate = to_decimal(hourly_rate)
    if rate < 0:
        raise ValueError("hourly_rate must not be negative")
    total = Decimal("0")
    for hours, multiplier in (
        (weekday_hours, weekday_multiplier),
        (weekend_hours, weekend_multiplier),
        (holiday_hours, holiday_multiplier),
    ):
        h = to_decimal(hours)
        if h < 0:
            raise ValueError("overtime hours must not be negative")
        total += rate * h * to_decimal(multiplier)
    return money(total)


def calculate_payroll(
    pay_input: EmployeePayInput,
    social_config: SocialConfig = SocialConfig(),
    tax_threshold: MoneyLike = DEFAULT_MONTHLY_THRESHOLD,
    month: str = "",
) -> PayrollResult:
    """Calculate one employee's monthly payroll.

    Composition:
        gross_pay     = base_salary + overtime_pay + bonus + allowances
        payable_gross = gross_pay - other_deductions
        taxable       = payable_gross - personal social/housing
                        - tax_threshold - special additional deductions
        net_pay       = payable_gross - personal social/housing - tax
        employer_cost = payable_gross + employer social/housing

    The social contribution base defaults to payable_gross and is
    clamped by `social_config` limits; pass `social_base` on the input
    to use a declared base instead. Tax uses the simplified monthly
    measurement caliber documented in `tax.py` (not a tax filing).
    """
    base_salary = money(pay_input.base_salary)
    overtime_pay = money(pay_input.overtime_pay)
    bonus = money(pay_input.bonus)
    allowances = money(pay_input.allowances)
    other_deductions = money(pay_input.other_deductions)

    gross_pay = money(base_salary + overtime_pay + bonus + allowances)
    payable_gross = money(gross_pay - other_deductions)
    if payable_gross < 0:
        raise ValueError("other_deductions must not exceed gross pay")

    declared_base = (
        to_decimal(pay_input.social_base)
        if pay_input.social_base is not None
        else payable_gross
    )
    social = calculate_social(declared_base, social_config)

    taxable = monthly_taxable_income(
        payable_gross,
        social.personal_total,
        threshold=tax_threshold,
        special_additional_deductions=pay_input.special_additional_deductions,
    )
    tax = calculate_monthly_tax(taxable)

    net_pay = money(payable_gross - social.personal_total - tax.tax)
    employer_cost = money(payable_gross + social.employer_total)

    return PayrollResult(
        employee_id=pay_input.employee_id,
        name=pay_input.name,
        department=pay_input.department,
        base_salary=base_salary,
        overtime_pay=overtime_pay,
        bonus=bonus,
        allowances=allowances,
        gross_pay=gross_pay,
        other_deductions=other_deductions,
        payable_gross=payable_gross,
        social=social,
        tax=tax,
        net_pay=net_pay,
        employer_cost=employer_cost,
        month=month,
    )
