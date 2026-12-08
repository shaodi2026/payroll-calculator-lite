import unittest
from decimal import Decimal

from payroll_calculator_lite.tax import (
    calculate_cumulative_tax,
    calculate_monthly_tax,
    monthly_taxable_income,
)


class TestMonthlyTax(unittest.TestCase):
    def test_zero_and_negative(self):
        self.assertEqual(calculate_monthly_tax(0).tax, Decimal("0.00"))
        self.assertEqual(calculate_monthly_tax(-500).tax, Decimal("0.00"))
        self.assertEqual(calculate_monthly_tax(0).bracket_index, -1)

    def test_first_bracket(self):
        r = calculate_monthly_tax(3000)
        self.assertEqual(r.tax, Decimal("90.00"))  # 3000*3%
        self.assertEqual(r.rate, Decimal("0.03"))

    def test_bracket_boundaries(self):
        # 12000*10%-210 = 990 ; just above moves to 20% bracket
        self.assertEqual(calculate_monthly_tax(12000).tax, Decimal("990.00"))
        r = calculate_monthly_tax(12001)
        self.assertEqual(r.rate, Decimal("0.20"))
        self.assertEqual(r.tax, Decimal("990.20"))  # 12001*20%-1410

    def test_known_values(self):
        cases = [
            (10000, "790.00"),   # 10000*10%-210
            (20000, "2590.00"),  # 20000*20%-1410
            (30000, "4840.00"),  # 30000*25%-2660
            (50000, "10590.00"), # 50000*30%-4410
            (80000, "20840.00"), # 80000*35%-7160
            (100000, "29840.00"),# 100000*45%-15160
        ]
        for taxable, expected in cases:
            with self.subTest(taxable=taxable):
                self.assertEqual(calculate_monthly_tax(taxable).tax, Decimal(expected))

    def test_continuity_at_boundaries(self):
        # Quick-deduction tables are continuous: tax just above a
        # boundary exceeds tax at the boundary by rate*delta only.
        for boundary in (3000, 12000, 25000, 35000, 55000, 80000):
            at = calculate_monthly_tax(boundary).tax
            above = calculate_monthly_tax(boundary + 100).tax
            self.assertGreater(above, at)
            self.assertLess(above - at, Decimal("100"))


class TestCumulativeTax(unittest.TestCase):
    def test_known_values(self):
        self.assertEqual(calculate_cumulative_tax(36000).tax, Decimal("1080.00"))
        self.assertEqual(calculate_cumulative_tax(144000).tax, Decimal("11880.00"))
        self.assertEqual(calculate_cumulative_tax(1000000).tax, Decimal("268080.00"))


class TestTaxableIncome(unittest.TestCase):
    def test_basic(self):
        # 15000 - 2000 social - 5000 threshold - 1000 special = 7000
        self.assertEqual(
            monthly_taxable_income(15000, 2000, special_additional_deductions=1000),
            Decimal("7000.00"),
        )

    def test_floored_at_zero(self):
        self.assertEqual(monthly_taxable_income(4000, 500), Decimal("0.00"))

    def test_custom_threshold(self):
        self.assertEqual(
            monthly_taxable_income(15000, 2000, threshold=0), Decimal("13000.00")
        )


if __name__ == "__main__":
    unittest.main()
