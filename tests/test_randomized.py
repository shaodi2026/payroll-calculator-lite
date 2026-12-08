"""Randomized cross-checks against independent brute-force implementations.

Each test compares the library against a from-scratch implementation
written differently (marginal bracket accumulation for tax, manual
loops for summaries and social insurance) over many random inputs
with a fixed seed, so failures are reproducible.
"""
import random
import unittest
from decimal import ROUND_HALF_UP, Decimal

from payroll_calculator_lite import EmployeePayInput, calculate_payroll, summarize_payroll
from payroll_calculator_lite.social import SocialConfig, calculate_social
from payroll_calculator_lite.tax import calculate_monthly_tax

CENT = Decimal("0.01")


def _round(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


# Independent brute-force tax: accumulate tax bracket by bracket.
_MONTHLY_EDGES = [
    (Decimal("3000"), Decimal("0.03")),
    (Decimal("12000"), Decimal("0.10")),
    (Decimal("25000"), Decimal("0.20")),
    (Decimal("35000"), Decimal("0.25")),
    (Decimal("55000"), Decimal("0.30")),
    (Decimal("80000"), Decimal("0.35")),
    (None, Decimal("0.45")),
]


def brute_force_monthly_tax(taxable):
    taxable = Decimal(str(taxable))
    if taxable <= 0:
        return Decimal("0.00")
    tax = Decimal("0")
    lower = Decimal("0")
    for upper, rate in _MONTHLY_EDGES:
        top = taxable if upper is None else min(taxable, upper)
        if top > lower:
            tax += (top - lower) * rate
        if upper is None or taxable <= upper:
            break
        lower = upper
    return _round(tax)


class TestRandomizedTax(unittest.TestCase):
    def test_matches_brute_force(self):
        rng = random.Random(20261209)
        for _ in range(500):
            taxable = rng.randrange(0, 200001)
            expected = brute_force_monthly_tax(taxable)
            actual = calculate_monthly_tax(taxable).tax
            self.assertEqual(
                actual, expected,
                f"taxable={taxable}: library={actual} brute={expected}",
            )

    def test_tax_is_monotonic(self):
        rng = random.Random(42)
        values = sorted(rng.randrange(0, 150001) for _ in range(200))
        taxes = [calculate_monthly_tax(v).tax for v in values]
        for earlier, later in zip(taxes, taxes[1:]):
            self.assertLessEqual(earlier, later)


class TestRandomizedSocial(unittest.TestCase):
    def test_matches_manual_calculation(self):
        rng = random.Random(7)
        cfg = SocialConfig()
        for _ in range(300):
            base = Decimal(rng.randrange(0, 60001))
            clamped = min(max(base, cfg.min_base), cfg.max_base)
            result = calculate_social(base, cfg)
            self.assertEqual(result.base, _round(clamped))
            self.assertEqual(result.pension_personal, _round(clamped * cfg.pension_personal))
            self.assertEqual(result.housing_employer, _round(clamped * cfg.housing_employer))
            manual_personal = sum(
                _round(clamped * r)
                for r in (cfg.pension_personal, cfg.medical_personal,
                          cfg.unemployment_personal, cfg.housing_personal)
            )
            self.assertEqual(result.personal_total, _round(manual_personal))


class TestRandomizedPayrollAndSummary(unittest.TestCase):
    def test_net_identity_and_summary_brute_force(self):
        rng = random.Random(2026)
        departments = ["研发部", "运营部", "销售部"]
        results = []
        for i in range(120):
            pay_input = EmployeePayInput(
                employee_id=f"E{i:03d}",
                name=f"员工{i}",
                department=rng.choice(departments),
                base_salary=rng.randrange(3000, 40001),
                overtime_pay=rng.randrange(0, 3001),
                bonus=rng.randrange(0, 8001),
                allowances=rng.randrange(0, 1001),
                other_deductions=rng.randrange(0, 501),
                special_additional_deductions=rng.choice([0, 1000, 2000]),
            )
            result = calculate_payroll(pay_input, month="2026-12")
            # Identity: net = payable gross - personal social - tax.
            self.assertEqual(
                result.net_pay,
                _round(result.payable_gross - result.personal_social_total - result.income_tax),
            )
            # Identity: employer cost = payable gross + employer social.
            self.assertEqual(
                result.employer_cost,
                _round(result.payable_gross + result.employer_social_total),
            )
            # Tax matches the independent brute-force implementation.
            self.assertEqual(
                result.income_tax,
                brute_force_monthly_tax(result.tax.taxable_income),
            )
            results.append(result)

        summary = summarize_payroll(results)
        # Brute-force overall totals with a plain loop.
        brute_net = Decimal("0")
        brute_gross = Decimal("0")
        brute_tax = Decimal("0")
        brute_by_dept = {}
        for r in results:
            brute_net += r.net_pay
            brute_gross += r.payable_gross
            brute_tax += r.tax.tax
            brute_by_dept[r.department] = brute_by_dept.get(r.department, Decimal("0")) + r.net_pay
        self.assertEqual(summary.overall.headcount, len(results))
        self.assertEqual(summary.overall.total_net, _round(brute_net))
        self.assertEqual(summary.overall.total_gross, _round(brute_gross))
        self.assertEqual(summary.overall.total_tax, _round(brute_tax))
        for dept, total in brute_by_dept.items():
            self.assertEqual(summary.by_department[dept].total_net, _round(total))


if __name__ == "__main__":
    unittest.main()
