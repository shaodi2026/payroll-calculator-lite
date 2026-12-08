import unittest

from payroll_calculator_lite import (
    EmployeePayInput,
    calculate_payroll,
    generate_markdown_payslip,
    generate_text_payslip,
)


def _sample():
    return calculate_payroll(
        EmployeePayInput(
            employee_id="E001", name="张三", department="研发部",
            base_salary=12000, overtime_pay=1500, bonus=2000,
            allowances=500, other_deductions=200,
        ),
        month="2026-12",
    )


class TestTextPayslip(unittest.TestCase):
    def test_contains_key_lines(self):
        text = generate_text_payslip(_sample())
        self.assertIn("工资条 2026-12", text)
        self.assertIn("张三 (E001)", text)
        self.assertIn("研发部", text)
        self.assertIn("实发工资: 12441.50", text)
        self.assertIn("个人所得税(10%): 593.50", text)
        self.assertIn("非税务申报凭证", text)

    def test_no_month(self):
        r = calculate_payroll(EmployeePayInput(
            employee_id="E002", name="李四", department="运营部", base_salary=8000,
        ))
        text = generate_text_payslip(r)
        self.assertTrue(text.startswith("工资条\n"))


class TestMarkdownPayslip(unittest.TestCase):
    def test_table_structure(self):
        md = generate_markdown_payslip(_sample())
        self.assertIn("# 工资条 2026-12", md)
        self.assertIn("| 项目 | 金额 (CNY) |", md)
        self.assertIn("| **实发工资** | **12441.50** |", md)
        self.assertIn("| 基本工资 | 12000.00 |", md)


if __name__ == "__main__":
    unittest.main()
