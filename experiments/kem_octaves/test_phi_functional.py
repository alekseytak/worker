import unittest

from phi_functional import NN1_PRED, OBS, PHI_PRED, fit


class SpectrumTests(unittest.TestCase):
    def test_cavity_law_beats_phi_on_measured_modes(self):
        _, _, phi_rel = fit(PHI_PRED)
        _, _, nn1_rel = fit(NN1_PRED)
        self.assertLess(nn1_rel, phi_rel)
        self.assertLess(nn1_rel, 0.05)
        self.assertGreater(phi_rel, 0.15)

    def test_observed_ratios_are_not_constant(self):
        ratios = [OBS[i + 1] / OBS[i] for i in range(4)]
        self.assertGreater(max(ratios) - min(ratios), 0.5)


if __name__ == "__main__":
    unittest.main()
