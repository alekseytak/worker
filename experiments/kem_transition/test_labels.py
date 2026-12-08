import unittest

from labels import Label, classify


class TraceTests(unittest.TestCase):
    before = [0.1] * 20

    def test_sustained_high_including_at_horizon(self):
        self.assertIs(classify(self.before, [0.1] * 90 + [0.8] * 10), Label.TRANSITION)

    def test_early_high_can_end_before_horizon(self):
        self.assertIs(classify(self.before, [0.9] * 10 + [0.1] * 90), Label.TRANSITION)

    def test_short_spikes_do_not_accumulate(self):
        after = [0.9] * 9 + [0.5] + [0.9] * 9 + [0.1] * 81
        self.assertIs(classify(self.before, after), Label.NO_TRANSITION)

    def test_no_transition(self):
        self.assertIs(classify(self.before, [0.1] * 100), Label.NO_TRANSITION)

    def test_truncated_window_is_not_negative_or_positive(self):
        self.assertIs(classify(self.before, [0.9] * 99), Label.INVALID)

    def test_missing_value_invalidates_entire_window(self):
        self.assertIs(classify(self.before, [0.9] * 99 + [float('nan')]), Label.INVALID)

    def test_initial_condition_required(self):
        self.assertIs(classify([0.1] * 19 + [0.3], [0.9] * 100), Label.INVALID)


if __name__ == '__main__':
    unittest.main()
