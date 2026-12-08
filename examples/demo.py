"""Demo: one month of payroll for a small team.

Run from the repository root:
    PYTHONPATH=src python3 examples/demo.py

Scenario: a 4-person team across two departments in 2026-12. One
employee has overtime computed from hours, one claims a special
additional deduction, one has an absence deduction. The demo prints
a text payslip, a Markdown payslip, and the monthly summary.
"""
from payroll_calculator_lite import (
    EmployeePayInput,
    calculate_overtime_pay,
    calculate_payroll,
    format_summary_text,
    generate_markdown_payslip,
    generate_text_payslip,
    summarize_payroll,
)


def main() -> None:
    month = "2026-12"
    # 张三: 6 weekday overtime hours + 4 weekend hours at 75 CNY/h.
    zhang_overtime = calculate_overtime_pay(75, weekday_hours=6, weekend_hours=4)

    inputs = [
        EmployeePayInput(
            employee_id="E001", name="张三", department="研发部",
            base_salary=15000, overtime_pay=zhang_overtime, bonus=3000,
            allowances=800, special_additional_deductions=1000,
        ),
        EmployeePayInput(
            employee_id="E002", name="李四", department="研发部",
            base_salary=12000, bonus=1500, allowances=500,
        ),
        EmployeePayInput(
            employee_id="E003", name="王五", department="运营部",
            base_salary=9000, allowances=600, other_deductions=300,
        ),
        EmployeePayInput(
            employee_id="E004", name="赵六", department="运营部",
            base_salary=6500, bonus=800,
        ),
    ]
    results = [calculate_payroll(i, month=month) for i in inputs]

    print("=== 文本工资条（张三） ===")
    print(generate_text_payslip(results[0]))
    print()
    print("=== Markdown 工资条（王五） ===")
    print(generate_markdown_payslip(results[2]))
    print()
    print("=== 月度薪资汇总 ===")
    print(format_summary_text(summarize_payroll(results)))


if __name__ == "__main__":
    main()
