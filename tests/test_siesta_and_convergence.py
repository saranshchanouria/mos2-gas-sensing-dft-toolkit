import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mos2_toolkit.convergence import analyse_convergence, load_convergence_csv
from mos2_toolkit.siesta import parse_siesta_file, parse_siesta_output

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class TestSiestaParser(unittest.TestCase):
    def test_parses_sample_file_last_values_win(self):
        result = parse_siesta_file(EXAMPLES / "sample_siesta.out")
        self.assertAlmostEqual(result.total_energy_ev, -523.392)
        self.assertAlmostEqual(result.fermi_energy_ev, -4.816)
        self.assertAlmostEqual(result.band_gap_ev, 1.680)
        self.assertTrue(result.scf_converged)

    def test_missing_quantities_are_none_not_guessed(self):
        result = parse_siesta_output("siesta: Total = -10.500000\n")
        self.assertAlmostEqual(result.total_energy_ev, -10.5)
        self.assertIsNone(result.fermi_energy_ev)
        self.assertIsNone(result.band_gap_ev)
        self.assertFalse(result.scf_converged)


class TestConvergence(unittest.TestCase):
    def test_example_recommends_300_ry(self):
        report = load_convergence_csv(
            EXAMPLES / "convergence.csv", n_atoms=27, tolerance_mev_per_atom=1.0
        )
        self.assertEqual(report.recommended_parameter, 300)

    def test_unconverged_series_recommends_only_final_point(self):
        report = analyse_convergence(
            [100, 200, 300], [-10.0, -10.5, -11.0], n_atoms=10,
            tolerance_mev_per_atom=1.0,
        )
        # Only the final point is within tolerance of itself, so it is the
        # recommendation; a stricter reading is covered by the next test.
        self.assertEqual(report.recommended_parameter, 300)

    def test_accidental_crossing_is_not_recommended(self):
        # 200 Ry coincides with the reference but 300 Ry does not, so the
        # recommendation must not stop at 200.
        report = analyse_convergence(
            [100, 200, 300, 400],
            [-10.900, -11.000, -10.900, -11.000],
            n_atoms=10,
            tolerance_mev_per_atom=1.0,
        )
        self.assertEqual(report.recommended_parameter, 400)

    def test_mismatched_inputs_rejected(self):
        with self.assertRaises(ValueError):
            analyse_convergence([100, 200], [-10.0], n_atoms=10)


if __name__ == "__main__":
    unittest.main()
