"""Social insurance and housing fund calculation.

Rates and base floors/ceilings differ by city and change over time.
The defaults below are *examples only* (a common combination) and must
be replaced with the rates and base limits published by your local
social insurance and housing fund authorities.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from .money import MoneyLike, money, to_decimal


@dataclass(frozen=True)
class SocialConfig:
    """Configurable contribution rates and base limits.

    Rates are fractions (0.08 means 8%). `min_base` / `max_base` clamp
    the contribution base; set either to None to disable that clamp.
    The housing fund uses the same base unless `housing_min_base` /
    `housing_max_base` are given.
    """

    pension_personal: Decimal = Decimal("0.08")
    pension_employer: Decimal = Decimal("0.16")
    medical_personal: Decimal = Decimal("0.02")
    medical_employer: Decimal = Decimal("0.08")
    unemployment_personal: Decimal = Decimal("0.005")
    unemployment_employer: Decimal = Decimal("0.005")
    housing_personal: Decimal = Decimal("0.07")
    housing_employer: Decimal = Decimal("0.07")
    # Example base limits only; replace with local published values.
    min_base: Optional[Decimal] = Decimal("4000")
    max_base: Optional[Decimal] = Decimal("30000")
    housing_min_base: Optional[Decimal] = None
    housing_max_base: Optional[Decimal] = None

    def __post_init__(self) -> None:
        for name in (
            "pension_personal", "pension_employer", "medical_personal",
            "medical_employer", "unemployment_personal",
            "unemployment_employer", "housing_personal", "housing_employer",
        ):
            value = getattr(self, name)
            if value < 0 or value > 1:
                raise ValueError(f"{name} must be between 0 and 1, got {value}")
        if self.min_base is not None and self.max_base is not None:
            if self.min_base > self.max_base:
                raise ValueError("min_base must not exceed max_base")


def clamp_base(base: MoneyLike, min_base: Optional[Decimal], max_base: Optional[Decimal]) -> Decimal:
    """Clamp a contribution base into [min_base, max_base]."""
    value = to_decimal(base)
    if value < 0:
        raise ValueError("contribution base must not be negative")
    if min_base is not None and value < min_base:
        value = min_base
    if max_base is not None and value > max_base:
        value = max_base
    return money(value)


@dataclass(frozen=True)
class SocialResult:
    base: Decimal  # clamped social insurance base
    housing_base: Decimal  # clamped housing fund base
    pension_personal: Decimal
    medical_personal: Decimal
    unemployment_personal: Decimal
    housing_personal: Decimal
    pension_employer: Decimal
    medical_employer: Decimal
    unemployment_employer: Decimal
    housing_employer: Decimal

    @property
    def personal_total(self) -> Decimal:
        return money(
            self.pension_personal + self.medical_personal
            + self.unemployment_personal + self.housing_personal
        )

    @property
    def employer_total(self) -> Decimal:
        return money(
            self.pension_employer + self.medical_employer
            + self.unemployment_employer + self.housing_employer
        )


def calculate_social(base: MoneyLike, config: SocialConfig = SocialConfig()) -> SocialResult:
    """Calculate personal and employer contributions for a declared base."""
    social_base = clamp_base(base, config.min_base, config.max_base)
    h_min = config.housing_min_base if config.housing_min_base is not None else config.min_base
    h_max = config.housing_max_base if config.housing_max_base is not None else config.max_base
    housing_base = clamp_base(base, h_min, h_max)
    return SocialResult(
        base=social_base,
        housing_base=housing_base,
        pension_personal=money(social_base * config.pension_personal),
        medical_personal=money(social_base * config.medical_personal),
        unemployment_personal=money(social_base * config.unemployment_personal),
        housing_personal=money(housing_base * config.housing_personal),
        pension_employer=money(social_base * config.pension_employer),
        medical_employer=money(social_base * config.medical_employer),
        unemployment_employer=money(social_base * config.unemployment_employer),
        housing_employer=money(housing_base * config.housing_employer),
    )
