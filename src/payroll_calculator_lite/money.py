"""Money helpers based on Decimal. Zero dependencies."""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Union

MoneyLike = Union[int, float, str, Decimal]

_CENT = Decimal("0.01")


def to_decimal(value: MoneyLike) -> Decimal:
    """Convert an int/float/str/Decimal to Decimal without float artefacts."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def money(value: MoneyLike) -> Decimal:
    """Round to cents using ROUND_HALF_UP, the usual payroll convention."""
    return to_decimal(value).quantize(_CENT, rounding=ROUND_HALF_UP)


def fmt(value: MoneyLike) -> str:
    """Format as a plain two-decimal string, e.g. '12345.60'."""
    return f"{money(value):.2f}"
