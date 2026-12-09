import math
import unittest

from landslide_monitoring.risk import (
    DEFAULT_WEIGHTS,
    FACTOR_NAMES,
    RiskBand,
    RiskInput,
    calculate_risk,
    classify_risk,
)


class RiskInputTests(unittest.TestCase):
    def test_from_mapping_accepts_complete_normalized_values(self):
        inputs = RiskInput.from_mapping({name: 0.5 for name in FACTOR_NAMES})
        self.assertEqual(inputs.as_mapping(), {name: 0.5 for name in FACTOR_NAMES})

    def test_from_mapping_rejects_missing_or_unknown_factors(self):
        with self.assertRaisesRegex(ValueError, "missing factors"):
            RiskInput.from_mapping({"deformation": 0.2})
        with self.assertRaisesRegex(ValueError, "unknown factors"):
            RiskInput.from_mapping(
                {**{name: 0.2 for name in FACTOR_NAMES}, "tilt": 0.1}
            )

    def test_from_mapping_rejects_boolean_nonfinite_and_out_of_range_values(self):
        for invalid in (True, math.nan, math.inf, -0.01, 1.01, "0.5"):
            with self.subTest(value=invalid):
                values = {name: 0.5 for name in FACTOR_NAMES}
                values["rainfall"] = invalid
                with self.assertRaisesRegex(ValueError, "rainfall"):
                    RiskInput.from_mapping(values)


class RiskCalculationTests(unittest.TestCase):
    def test_weighted_score_uses_documented_factors_and_defaults(self):
        inputs = RiskInput.from_mapping(
            {
                "deformation": 0.45,
                "soil_moisture": 0.70,
                "slope": 0.52,
                "rainfall": 0.60,
                "vegetation_change": 0.35,
            }
        )
        result = calculate_risk(inputs)
        self.assertAlmostEqual(result.score, 0.543)
        self.assertEqual(result.band, RiskBand.MODERATE)
        self.assertAlmostEqual(sum(DEFAULT_WEIGHTS.values()), 1.0)

    def test_custom_weights_must_be_complete_and_sum_to_one(self):
        inputs = RiskInput.from_mapping({name: 0.5 for name in FACTOR_NAMES})
        weights = dict(DEFAULT_WEIGHTS)
        weights["rainfall"] = 0.1
        with self.assertRaisesRegex(ValueError, "sum to 1"):
            calculate_risk(inputs, weights)
        with self.assertRaisesRegex(ValueError, "exactly"):
            calculate_risk(inputs, {"deformation": 1.0})

    def test_band_boundaries_enter_the_higher_band(self):
        cases = (
            (0.0, RiskBand.LOW),
            (0.299999, RiskBand.LOW),
            (0.30, RiskBand.MODERATE),
            (0.599999, RiskBand.MODERATE),
            (0.60, RiskBand.HIGH),
            (0.799999, RiskBand.HIGH),
            (0.80, RiskBand.CRITICAL),
            (1.0, RiskBand.CRITICAL),
        )
        for score, expected in cases:
            with self.subTest(score=score):
                self.assertEqual(classify_risk(score), expected)

    def test_classification_rejects_invalid_scores(self):
        for score in (-0.1, 1.1, math.nan, math.inf, True):
            with self.subTest(score=score):
                with self.assertRaises(ValueError):
                    classify_risk(score)


if __name__ == "__main__":
    unittest.main()
