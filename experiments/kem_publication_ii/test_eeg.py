import unittest

import numpy as np
from eeg import features, paired_auc, trial_window


class EEGTests(unittest.TestCase):
    def test_window_does_not_cross_event(self):
        self.assertEqual(trial_window(1, 5, 160, 2000), slice(320, 800))
        self.assertIsNone(trial_window(1, 4.9, 160, 2000))
        self.assertIsNone(trial_window(1, 5, 160, 799))

    def test_phase_features_ignore_positive_gain(self):
        x = np.random.default_rng(11).normal(size=(6, 480))
        power, phase = features(x, 160)
        _, scaled = features(x * np.arange(1, 7)[:, None], 160)
        self.assertEqual((power.shape, phase.shape), ((12,), (30,)))
        np.testing.assert_allclose(phase, scaled, atol=1e-12)

    def test_auc_uses_subjects_as_units(self):
        y = np.array([0, 1, 0, 1])
        scores = np.array([0., 1., 3., 2.])
        np.testing.assert_equal(paired_auc(y, scores, np.array([1, 1, 2, 2])), [1., 0.])


if __name__ == '__main__':
    unittest.main()
