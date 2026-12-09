"""Transparent weighted risk scoring for the local prototype."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Mapping

FACTOR_NAMES = (
    "deformation",
    "soil_moisture",
    "slope",
    "rainfall",
    "vegetation_change",
)

# Illustrative software defaults only; not calibrated for any site.
DEFAULT_WEIGHTS: Mapping[str, float] = MappingProxyType(
    {
        "deformation": 0.30,
        "soil_moisture": 0.25,
        "slope": 0.15,
        "rainfall": 0.20,
        "vegetation_change": 0.10,
    }
)


class RiskBand(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass(frozen=True)
class RiskInput:
    """Five explicitly normalized factor values, each in the range [0, 1]."""

    deformation: float
    soil_moisture: float
    slope: float
    rainfall: float
    vegetation_change: float

    @classmethod
    def from_mapping(cls, values: Mapping[str, object]) -> RiskInput:
        supplied = set(values)
        expected = set(FACTOR_NAMES)
        missing = expected - supplied
        extra = supplied - expected
        if missing or extra:
            details = []
            if missing:
                details.append(f"missing factors: {', '.join(sorted(missing))}")
            if extra:
                details.append(f"unknown factors: {', '.join(sorted(extra))}")
            raise ValueError("; ".join(details))

        normalized: dict[str, float] = {}
        for name in FACTOR_NAMES:
            value = values[name]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be a finite number from 0 to 1")
            number = float(value)
            if not math.isfinite(number) or not 0.0 <= number <= 1.0:
                raise ValueError(f"{name} must be a finite number from 0 to 1")
            normalized[name] = number
        return cls(**normalized)

    def as_mapping(self) -> Mapping[str, float]:
        return MappingProxyType({name: getattr(self, name) for name in FACTOR_NAMES})


@dataclass(frozen=True)
class RiskResult:
    score: float
    band: RiskBand
    factors: Mapping[str, float]
    weights: Mapping[str, float]


def classify_risk(score: float) -> RiskBand:
    """Classify a normalized score; exact boundaries enter the higher band."""
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("score must be a finite number from 0 to 1")
    score = float(score)
    if not math.isfinite(score) or not 0.0 <= score <= 1.0:
        raise ValueError("score must be a finite number from 0 to 1")
    if score < 0.30:
        return RiskBand.LOW
    if score < 0.60:
        return RiskBand.MODERATE
    if score < 0.80:
        return RiskBand.HIGH
    return RiskBand.CRITICAL


def calculate_risk(
    inputs: RiskInput,
    weights: Mapping[str, float] = DEFAULT_WEIGHTS,
) -> RiskResult:
    """Compute a weighted normalized score without imputing or clipping data."""
    if not isinstance(inputs, RiskInput):
        raise TypeError("inputs must be a RiskInput")

    if set(weights) != set(FACTOR_NAMES):
        raise ValueError(f"weights must contain exactly: {', '.join(FACTOR_NAMES)}")

    checked_weights: dict[str, float] = {}
    for name in FACTOR_NAMES:
        value = weights[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"weight for {name} must be a finite number from 0 to 1")
        number = float(value)
        if not math.isfinite(number) or not 0.0 <= number <= 1.0:
            raise ValueError(f"weight for {name} must be a finite number from 0 to 1")
        checked_weights[name] = number

    if not math.isclose(sum(checked_weights.values()), 1.0, rel_tol=0.0, abs_tol=1e-9):
        raise ValueError("weights must sum to 1")

    factors = inputs.as_mapping()
    score = sum(checked_weights[name] * factors[name] for name in FACTOR_NAMES)
    return RiskResult(
        score=score,
        band=classify_risk(score),
        factors=factors,
        weights=MappingProxyType(checked_weights),
    )
