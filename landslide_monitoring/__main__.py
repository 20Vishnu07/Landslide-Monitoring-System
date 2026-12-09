"""Run the local landslide risk scoring simulation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .risk import DEFAULT_WEIGHTS, FACTOR_NAMES, RiskInput, calculate_risk

DEFAULT_INPUT = Path(__file__).resolve().parent.parent / "examples" / "demo_scenario.json"


def _read_scenario(path: Path) -> tuple[str, str, RiskInput]:
    try:
        with path.open(encoding="utf-8") as file:
            payload = json.load(file)
    except OSError as exc:
        raise ValueError(f"cannot read input file {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc.msg}") from exc

    if not isinstance(payload, dict):
        raise ValueError("input must be a JSON object")
    scenario = payload.get("scenario")
    source = payload.get("source")
    factors = payload.get("factors")
    if not isinstance(scenario, str) or not scenario.strip():
        raise ValueError("'scenario' must be a non-empty string")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("'source' must identify the data source")
    if not isinstance(factors, dict):
        raise ValueError("'factors' must be an object of normalized 0-to-1 values")
    return scenario, source, RiskInput.from_mapping(factors)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Score a local landslide-monitoring simulation input."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help=f"scenario JSON file (default: {DEFAULT_INPUT})",
    )
    args = parser.parse_args(argv)

    try:
        scenario, source, inputs = _read_scenario(args.input)
        result = calculate_risk(inputs)
    except (OSError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print("LANDSLIDE RISK SCORING SIMULATION - NOT A WARNING")
    print(f"Scenario: {scenario}")
    print(f"Input source: {source}")
    print("\nNormalized factors (0 = lower indicator, 1 = higher indicator):")
    for name in FACTOR_NAMES:
        print(f"  {name:20} {result.factors[name]:.2f}  (weight {DEFAULT_WEIGHTS[name]:.0%})")
    print(f"\nWeighted score: {result.score * 100:.1f}%")
    print(f"Prototype band: {result.band.value}")
    print(
        "\nThis unvalidated prototype does not issue operational alerts. "
        "Do not use it for evacuation, public-safety, or land-use decisions."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
