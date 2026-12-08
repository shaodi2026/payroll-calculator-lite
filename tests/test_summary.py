import unittest
from decimal import Decimal

from payroll_calculator_lite import (
    EmployeePayInput,
    calculate_payroll,
    format_summary_text,
    summarize_payroll,
)


def _results():
    inputs = [
        EmployeePayInput(employee_id="E001", name="张三", department="研发部", base_salary=12000, bonus=2000),
        EmployeePayInput(employee_id="E002", name="李四", department="研发部", base_salary=10000),
        EmployeePayInput(employee_id="E003", name="王五", department="运营部", base_salary=8000, allowances=500),
    ]
    return [calculate_payroll(i, month="2026-12") for i in inputs]


class TestSummary(unittest.TestCase):
    def test_overall(self):
        results = _results()
        s = summarize_payroll(results)
        self.assertEqual(s.overall.headcount, 3)
        self.assertEqual(s.overall.total_net, sum(r.net_pay for r in results))
        self.assertEqual(s.overall.total_gross, sum(r.payable_gross for r in results))
        self.assertEqual(s.overall.total_tax, sum(r.tax.tax for r in results))

    def test_by_department(self):
        s = summarize_payroll(_results())
        self.assertEqual(sorted(s.by_department), ["研发部", "运营部"])
        self.assertEqual(s.by_department["研发部"].headcount, 2)
        self.assertEqual(s.by_department["运营部"].headcount, 1)
        dept_net = sum(d.total_net for d in s.by_department.values())
        self.assertEqual(dept_net, s.overall.total_net)

    def test_averages(self):
        s = summarize_payroll(_results())
        expected = (s.overall.total_net / 3).quantize(Decimal("0.01"))
        self.assertEqual(s.overall.average_net, expected)

    def test_empty(self):
        s = summarize_payroll([])
        self.assertEqual(s.overall.headcount, 0)
        self.assertEqual(s.overall.total_net, Decimal("0.00"))
        self.assertEqual(s.overall.average_net, Decimal("0.00"))
        self.assertEqual(s.by_department, {})

    def test_format_text(self):
        text = format_summary_text(summarize_payroll(_results()))
        self.assertIn("研发部", text)
        self.assertIn("ALL", text)


if __name__ == "__main__":
    unittest.main()
