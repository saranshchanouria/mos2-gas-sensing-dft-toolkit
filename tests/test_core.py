import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mos2_toolkit.core import (
    KB_EV_PER_K,
    adsorption_energy,
    analyse_row,
    classify_regime,
    conductivity_ratio,
    format_duration,
    load_results,
    recovery_time,
)

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class TestCorePhysics(unittest.TestCase):
    def test_adsorption_energy_sign(self):
        # Complex lower than the separated parts: exothermic, negative.
        self.assertAlmostEqual(adsorption_energy(-100.5, -90.0, -10.0), -0.5)

    def test_recovery_time_formula(self):
        expected = math.exp(0.5 / (KB_EV_PER_K * 300.0)) / 1e12
        self.assertAlmostEqual(recovery_time(-0.5, 300.0), expected)

    def test_stronger_binding_recovers_more_slowly(self):
        self.assertGreater(recovery_time(-0.8), recovery_time(-0.3))

    def test_heating_speeds_recovery(self):
        self.assertLess(recovery_time(-0.68, 400.0), recovery_time(-0.68, 300.0))

    def test_conductivity_ratio_gap_shrink_increases_sigma(self):
        self.assertGreater(conductivity_ratio(1.68, 1.58), 1.0)
        self.assertAlmostEqual(conductivity_ratio(1.68, 1.68), 1.0)

    def test_regime_thresholds(self):
        self.assertEqual(classify_regime(-0.2), "physisorption")
        self.assertIn("weak chemisorption", classify_regime(-0.7))
        self.assertEqual(classify_regime(-1.4), "chemisorption")

    def test_invalid_temperature_rejected(self):
        with self.assertRaises(ValueError):
            recovery_time(-0.5, temperature_k=0)

    def test_format_duration(self):
        self.assertEqual(format_duration(0.5), "500.00 ms")
        self.assertEqual(format_duration(120), "2.00 min")
        self.assertEqual(format_duration(math.inf), "effectively irreversible")


class TestExampleData(unittest.TestCase):
    def test_sample_results_sorted_by_binding_strength(self):
        results = load_results(EXAMPLES / "sample_results.csv")
        self.assertEqual([r.gas for r in results],
                         ["NO2", "SO2", "NH3", "H2O", "CO", "H2"])
        self.assertAlmostEqual(results[0].adsorption_energy_ev, -0.68, places=6)

    def test_analyse_row_without_charge_transfer(self):
        row = {
            "gas": "NH3",
            "e_complex_ev": -820.520,
            "e_substrate_ev": -523.400,
            "e_gas_ev": -296.800,
            "band_gap_before_ev": 1.680,
            "band_gap_after_ev": 1.640,
        }
        result = analyse_row(row)
        self.assertIsNone(result.charge_transfer_e)
        self.assertAlmostEqual(result.adsorption_energy_ev, -0.32, places=6)


if __name__ == "__main__":
    unittest.main()
