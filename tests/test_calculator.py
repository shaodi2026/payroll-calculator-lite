import unittest
from decimal import Decimal

from payroll_calculator_lite import EmployeePayInput, calculate_payroll
from payroll_calculator_lite.calculator import calculate_overtime_pay
from payroll_calculator_lite.social import SocialConfig


class TestOvertime(unittest.TestCase):
    def test_multipliers(self):
        # 100/h: 2h weekday (1.5) + 3h weekend (2) + 1h holiday (3)
        # = 300 + 600 + 300 = 1200
        self.assertEqual(
            calculate_overtime_pay(100, weekday_hours=2, weekend_hours=3, holiday_hours=1),
            Decimal("1200.00"),
        )

    def test_zero(self):
        self.assertEqual(calculate_overtime_pay(50), Decimal("0.00"))

    def test_negative_hours_raises(self):
        with self.assertRaises(ValueError):
            calculate_overtime_pay(50, weekday_hours=-1)


class TestCalculatePayroll(unittest.TestCase):
    def test_composition_and_net(self):
        # gross = 12000+1500+2000+500 = 16000; payable = 16000-200=15800
        # social base 15800: personal = 15800*17.5% = 2765.00
        # taxable = 15800-2765-5000 = 8035 -> tax = 8035*10%-210 = 593.50
        # net = 15800-2765-593.50 = 12441.50
        r = calculate_payroll(EmployeePayInput(
            employee_id="E001", name="张三", department="研发部",
            base_salary=12000, overtime_pay=1500, bonus=2000,
            allowances=500, other_deductions=200,
        ))
        self.assertEqual(r.gross_pay, Decimal("16000.00"))
        self.assertEqual(r.payable_gross, Decimal("15800.00"))
        self.assertEqual(r.personal_social_total, Decimal("2765.00"))
        self.assertEqual(r.tax.taxable_income, Decimal("8035.00"))
        self.assertEqual(r.income_tax, Decimal("593.50"))
        self.assertEqual(r.net_pay, Decimal("12441.50"))
        # employer: 15800*31.5% = 4977.00; cost = 15800+4977 = 20777
        self.assertEqual(r.employer_social_total, Decimal("4977.00"))
        self.assertEqual(r.employer_cost, Decimal("20777.00"))

    def test_low_salary_no_tax(self):
        r = calculate_payroll(EmployeePayInput(
            employee_id="E002", name="李四", department="运营部", base_salary=4500,
        ))
        self.assertEqual(r.income_tax, Decimal("0.00"))
        self.assertEqual(r.net_pay, r.payable_gross - r.personal_social_total)

    def test_declared_social_base(self):
        r = calculate_payroll(EmployeePayInput(
            employee_id="E003", name="王五", department="研发部",
            base_salary=20000, social_base=10000,
        ))
        self.assertEqual(r.social.base, Decimal("10000.00"))
        self.assertEqual(r.personal_social_total, Decimal("1750.00"))

    def test_special_deductions_reduce_tax(self):
        plain = calculate_payroll(EmployeePayInput(
            employee_id="E004", name="赵六", department="销售部", base_salary=15000,
        ))
        with_special = calculate_payroll(EmployeePayInput(
            employee_id="E004", name="赵六", department="销售部", base_salary=15000,
            special_additional_deductions=2000,
        ))
        self.assertLess(with_special.income_tax, plain.income_tax)

    def test_deductions_exceeding_gross_raises(self):
        with self.assertRaises(ValueError):
            calculate_payroll(EmployeePayInput(
                employee_id="E005", name="钱七", department="销售部",
                base_salary=1000, other_deductions=2000,
            ))

    def test_negative_input_raises(self):
        with self.assertRaises(ValueError):
            EmployeePayInput(employee_id="E006", name="孙八", department="销售部", base_salary=-1)

    def test_empty_identity_raises(self):
        with self.assertRaises(ValueError):
            EmployeePayInput(employee_id="", name="孙八", department="销售部", base_salary=1000)

    def test_custom_social_config_no_clamp(self):
        cfg = SocialConfig(min_base=None, max_base=None)
        r = calculate_payroll(
            EmployeePayInput(employee_id="E007", name="周九", department="财务部", base_salary=2000),
            social_config=cfg,
        )
        self.assertEqual(r.social.base, Decimal("2000.00"))


if __name__ == "__main__":
    unittest.main()
