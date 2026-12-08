import unittest

from capture import convert


class CaptureTests(unittest.TestCase):
    schedule = [{'session': '1', 'trial': '1', 'block': '2'},
                {'session': '1', 'trial': '2', 'block': '1'}]

    def record(self, **changes):
        return dict({'session': 1, 'trial': 1, 'v_ref': 2, 'amplitude': .4,
                     'bias': 0, 'phase_rad': .2, 'time_us': list(range(-20000, 100000, 1000)),
                     'output_v': [.2] * 110 + [1.6] * 10}, **changes)

    def test_normalizes_voltage_and_preserves_missing_trial(self):
        rows, issues = convert(self.schedule, [self.record()])
        self.assertEqual([r['label'] for r in rows], ['1', 'INVALID'])
        self.assertEqual(rows[0]['block'], 2)
        self.assertEqual(issues, {'1:2': 'missing capture'})

    def test_gap_even_with_same_count_invalidates_capture(self):
        row = self.record()
        row['time_us'][30] += 1000
        rows, issues = convert(self.schedule, [row])
        self.assertEqual(rows[0]['label'], 'INVALID')
        self.assertIn('sample grid', issues['1:1'])

    def test_bad_calibration_invalidates_capture(self):
        rows, _ = convert(self.schedule, [self.record(v_ref=0)])
        self.assertEqual(rows[0]['label'], 'INVALID')

    def test_duplicate_or_unplanned_capture_stops_import(self):
        for records in ([self.record(), self.record()], [self.record(trial=3)]):
            with self.assertRaises(ValueError):
                convert(self.schedule, records)
