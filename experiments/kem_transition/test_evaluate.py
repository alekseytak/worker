import unittest

import numpy as np

from evaluate import compare, paired_gain, permute_phase


class ProtocolTests(unittest.TestCase):
    def test_sessions_have_equal_weight(self):
        result = paired_gain([0, 1, 1], [1, 1, 1], [0, 1, 1], [13, 14, 14])
        np.testing.assert_allclose(result, [1, 0])

    def test_shuffle_keeps_each_block(self):
        phase = np.arange(6)
        session, block = [1, 1, 1, 1, 2, 2], [1, 1, 2, 2, 1, 1]
        out = permute_phase(phase, session, block, np.random.default_rng(7))
        for i in (0, 2, 4):
            self.assertEqual(set(out[i:i + 2]), set(phase[i:i + 2]))

    def test_known_phase_effect_and_no_effect(self):
        row = [(s, t + 1, 1 + t // 16, t // 16, 0, (t % 8) * np.pi / 4)
               for s in range(1, 25) for t in range(32)]
        for effect in (False, True):
            trials = [dict(zip(('session', 'trial', 'block', 'amplitude', 'bias', 'phase_rad', 'label'),
                               (*r, str(int(np.cos(r[5]) > 0) if effect else r[3])))) for r in row]
            report = compare(trials, permutations=19)
            self.assertEqual(report['accepted'], effect)
            self.assertEqual(report['test_sessions'], 12)

    def test_missing_trial_fails_closed(self):
        with self.assertRaisesRegex(ValueError, 'scheduled'):
            compare([])


if __name__ == '__main__':
    unittest.main()
