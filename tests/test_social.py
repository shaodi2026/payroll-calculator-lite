import unittest
from decimal import Decimal

from payroll_calculator_lite.social import SocialConfig, calculate_social, clamp_base


class TestClampBase(unittest.TestCase):
    def test_below_min(self):
        self.assertEqual(clamp_base(2000, Decimal("4000"), Decimal("30000")), Decimal("4000.00"))

    def test_above_max(self):
        self.assertEqual(clamp_base(50000, Decimal("4000"), Decimal("30000")), Decimal("30000.00"))

    def test_inside(self):
        self.assertEqual(clamp_base(10000, Decimal("4000"), Decimal("30000")), Decimal("10000.00"))

    def test_no_clamp(self):
        self.assertEqual(clamp_base(100, None, None), Decimal("100.00"))

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            clamp_base(-1, None, None)


class TestCalculateSocial(unittest.TestCase):
    def test_default_rates_at_10000(self):
        r = calculate_social(10000)
        self.assertEqual(r.pension_personal, Decimal("800.00"))
        self.assertEqual(r.medical_personal, Decimal("200.00"))
        self.assertEqual(r.unemployment_personal, Decimal("50.00"))
        self.assertEqual(r.housing_personal, Decimal("700.00"))
        self.assertEqual(r.personal_total, Decimal("1750.00"))
        self.assertEqual(r.pension_employer, Decimal("1600.00"))
        self.assertEqual(r.medical_employer, Decimal("800.00"))
        self.assertEqual(r.unemployment_employer, Decimal("50.00"))
        self.assertEqual(r.housing_employer, Decimal("700.00"))
        self.assertEqual(r.employer_total, Decimal("3150.00"))

    def test_base_clamped_low(self):
        r = calculate_social(1000)
        self.assertEqual(r.base, Decimal("4000.00"))
        self.assertEqual(r.pension_personal, Decimal("320.00"))

    def test_custom_config(self):
        cfg = SocialConfig(
            housing_personal=Decimal("0.12"),
            housing_employer=Decimal("0.12"),
            min_base=None,
            max_base=None,
        )
        r = calculate_social(10000, cfg)
        self.assertEqual(r.housing_personal, Decimal("1200.00"))
        self.assertEqual(r.housing_employer, Decimal("1200.00"))

    def test_housing_separate_base_limits(self):
        cfg = SocialConfig(
            min_base=Decimal("4000"), max_base=Decimal("30000"),
            housing_min_base=Decimal("2000"), housing_max_base=Decimal("20000"),
        )
        r = calculate_social(25000, cfg)
        self.assertEqual(r.base, Decimal("25000.00"))
        self.assertEqual(r.housing_base, Decimal("20000.00"))

    def test_invalid_rate_raises(self):
        with self.assertRaises(ValueError):
            SocialConfig(pension_personal=Decimal("1.5"))

    def test_invalid_base_range_raises(self):
        with self.assertRaises(ValueError):
            SocialConfig(min_base=Decimal("5000"), max_base=Decimal("4000"))


if __name__ == "__main__":
    unittest.main()
