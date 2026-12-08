"""Monthly payroll summaries: overall and per department."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, Iterable, List

from .models import PayrollResult
from .money import money


@dataclass(frozen=True)
class PayrollSummary:
    """Aggregated totals for a group of payroll results."""

    label: str  # "ALL" or a department name
    headcount: int
    total_gross: Decimal  # sum of payable_gross
    total_net: Decimal
    total_tax: Decimal
    total_personal_social: Decimal
    total_employer_social: Decimal
    total_employer_cost: Decimal
    average_net: Decimal
    average_gross: Decimal


def _summarize(label: str, results: List[PayrollResult]) -> PayrollSummary:
    headcount = len(results)
    total_gross = money(sum((r.payable_gross for r in results), Decimal("0")))
    total_net = money(sum((r.net_pay for r in results), Decimal("0")))
    total_tax = money(sum((r.tax.tax for r in results), Decimal("0")))
    total_personal = money(sum((r.social.personal_total for r in results), Decimal("0")))
    total_employer_social = money(sum((r.social.employer_total for r in results), Decimal("0")))
    total_cost = money(sum((r.employer_cost for r in results), Decimal("0")))
    if headcount:
        average_net = money(total_net / headcount)
        average_gross = money(total_gross / headcount)
    else:
        average_net = Decimal("0.00")
        average_gross = Decimal("0.00")
    return PayrollSummary(
        label=label,
        headcount=headcount,
        total_gross=total_gross,
        total_net=total_net,
        total_tax=total_tax,
        total_personal_social=total_personal,
        total_employer_social=total_employer_social,
        total_employer_cost=total_cost,
        average_net=average_net,
        average_gross=average_gross,
    )


@dataclass(frozen=True)
class MonthlySummary:
    overall: PayrollSummary
    by_department: Dict[str, PayrollSummary]


def summarize_payroll(results: Iterable[PayrollResult]) -> MonthlySummary:
    """Summarize a month's payroll results overall and by department."""
    items = list(results)
    overall = _summarize("ALL", items)
    departments: Dict[str, List[PayrollResult]] = {}
    for item in items:
        departments.setdefault(item.department, []).append(item)
    by_department = {
        name: _summarize(name, departments[name])
        for name in sorted(departments)
    }
    return MonthlySummary(overall=overall, by_department=by_department)


def format_summary_text(summary: MonthlySummary) -> str:
    """Render a compact text table of a monthly summary."""
    from .money import fmt

    header = (
        f"{'范围':<12}{'人数':>6}{'应发合计':>14}{'实发合计':>14}"
        f"{'个税合计':>12}{'人均实发':>12}{'用工成本':>14}"
    )
    lines = [header, "-" * len(header)]

    def row(s: PayrollSummary) -> str:
        return (
            f"{s.label:<12}{s.headcount:>6}{fmt(s.total_gross):>14}"
            f"{fmt(s.total_net):>14}{fmt(s.total_tax):>12}"
            f"{fmt(s.average_net):>12}{fmt(s.total_employer_cost):>14}"
        )

    for name in sorted(summary.by_department):
        lines.append(row(summary.by_department[name]))
    lines.append(row(summary.overall))
    return "\n".join(lines)
