import json
import tempfile
import unittest
from pathlib import Path

from manifest import build


class ManifestTests(unittest.TestCase):
    def run_dir(self, overrides=None):
        d = Path(tempfile.mkdtemp())
        protocol = d / 'protocol.md'
        protocol.write_text('# frozen\n')
        sections = ''.join(f'## {name}\n' for name in ('Гипотеза', 'Основная метрика', 'Порог', 'Разбиение', 'Исключения', 'Выборка'))
        (d / 'preregistration.md').write_text(sections)
        settings = {'instrument': {'model': 'scope', 'serial': 's1', 'sample_rate_hz': 10000},
                    'calibration': {'v_ref_v': 2.0, 'calibrated_utc': '2026-12-08T00:00:00Z', 'method': 'multimeter'},
                    'environment': {'temperature_c': 22}, 'operator': {'name': 'A'}}
        settings.update((overrides or {}).pop('settings.json', {}))
        schedule = d / 'schedule.csv'
        schedule.write_text('session,trial,block,target_phase_deg,repeat\n1,1,1,0,1\n')
        captures = d / 'captures.jsonl'
        captures.write_text(json.dumps({'session': 1, 'trial': 1}) + '\n')
        for name, content in (overrides or {}).items():
            if name != 'settings.json':
                (d / name).write_text(content)
        return d, settings

    def test_builds_manifest_with_sha256_chain(self):
        d, settings = self.run_dir()
        manifest = build(d, settings, 'pilot-v0.1')
        self.assertEqual(manifest['counts'], {'schedule': 1, 'captures': 1})
        self.assertEqual(len(manifest['files']['protocol.md']), 64)
        self.assertEqual(manifest['protocol_version'], 'pilot-v0.1')
        saved = json.loads((d / 'manifest.json').read_text())
        self.assertEqual(saved, manifest)

    def test_missing_capture_for_scheduled_trial_fails(self):
        d, settings = self.run_dir({'captures.jsonl': ''})
        with self.assertRaisesRegex(ValueError, 'captures'):
            build(d, settings, 'pilot-v0.1')

    def test_required_settings_and_files_enforced(self):
        d, settings = self.run_dir()
        settings['calibration'].pop('v_ref_v')
        with self.assertRaises(ValueError):
            build(d, settings, 'pilot-v0.1')
        d2, settings2 = self.run_dir()
        (d2 / 'captures.jsonl').unlink()
        with self.assertRaisesRegex(ValueError, 'missing'):
            build(d2, settings2, 'pilot-v0.1')

    def test_incomplete_preregistration_is_rejected(self):
        d, settings = self.run_dir({'preregistration.md': '## Гипотеза\n'})
        with self.assertRaisesRegex(ValueError, 'preregistration'):
            build(d, settings, 'pilot-v0.1')

    def test_manifest_is_not_overwritten(self):
        d, settings = self.run_dir()
        build(d, settings, 'pilot-v0.1')
        with self.assertRaises(FileExistsError):
            build(d, settings, 'pilot-v0.1')


if __name__ == '__main__':
    unittest.main()
