import unittest

from phi_functional import CAND, J, NN1_PRED, OBS, PHI_PRED, fit


class FunctionalTests(unittest.TestCase):
    def test_phi_is_unique_argmax(self):
        scores = {k: J(v, 5000) for k, v in CAND.items()}
        best = max(scores, key=scores.get)
        self.assertEqual(best, 'phi')
        self.assertGreater(scores['phi'], scores['silver'])
        self.assertGreater(scores['phi'], scores['sqrt2'])

    def test_rationals_are_exact_resonances(self):
        for r in (2.0, 1.5, 4 / 3):
            self.assertEqual(J(r, 500), 0.0)

    def test_cavity_law_beats_phi_on_measured_modes(self):
        _, _, phi_rel = fit(PHI_PRED)
        _, _, nn1_rel = fit(NN1_PRED)
        self.assertLess(nn1_rel, phi_rel)
        self.assertLess(nn1_rel, 0.05)
        self.assertGreater(phi_rel, 0.15)

    def test_observed_ratios_are_not_constant(self):
        ratios = [OBS[i + 1] / OBS[i] for i in range(4)]
        self.assertGreater(max(ratios) - min(ratios), 0.5)


if __name__ == '__main__':
    unittest.main()
