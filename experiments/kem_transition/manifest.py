"""Freeze a measurement run into a hash-linked manifest."""
import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = ('preregistration.md', 'protocol.md', 'schedule.csv', 'captures.jsonl')
PREREG_SECTIONS = ('Гипотеза', 'Основная метрика', 'Порог', 'Разбиение', 'Исключения', 'Выборка')
SETTINGS = {
    'instrument': ('model', 'serial', 'sample_rate_hz'),
    'calibration': ('v_ref_v', 'calibrated_utc', 'method'),
    'environment': ('temperature_c',),
    'operator': ('name',),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_settings(settings):
    for section, keys in SETTINGS.items():
        block = settings.get(section)
        if not isinstance(block, dict):
            raise ValueError(f'settings.{section} is required')
        for key in keys:
            if block.get(key) in (None, ''):
                raise ValueError(f'settings.{section}.{key} is required')
    if not float(settings['calibration']['v_ref_v']) > 0:
        raise ValueError('settings.calibration.v_ref_v must be positive')
    if int(settings['instrument']['sample_rate_hz']) < 1000:
        raise ValueError('settings.instrument.sample_rate_hz must be at least 1000')


def validate_preregistration(text):
    missing = [name for name in PREREG_SECTIONS if f'## {name}' not in text]
    if missing:
        raise ValueError(f'preregistration.md missing sections: {missing}')


def build(directory, settings, protocol_version):
    directory = Path(directory)
    missing = [name for name in REQUIRED if not (directory / name).is_file()]
    if missing:
        raise ValueError(f'missing required files: {missing}')
    validate_settings(settings)
    validate_preregistration((directory / 'preregistration.md').read_text())
    with (directory / 'schedule.csv').open(newline='') as file:
        scheduled = {(r['session'], r['trial']) for r in csv.DictReader(file)}
    captured = set()
    for line in (directory / 'captures.jsonl').read_text().splitlines():
        if line.strip():
            record = json.loads(line)
            captured.add((str(record['session']), str(record['trial'])))
    if len(captured) != len(scheduled):
        raise ValueError('captures do not cover every scheduled trial')
    if captured != scheduled:
        raise ValueError('captures contain unplanned trials')
    manifest = {
        'schema': 'kem-transition-manifest/v0.1',
        'created_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'protocol_version': protocol_version,
        'settings': settings,
        'counts': {'schedule': len(scheduled), 'captures': len(captured)},
        'files': {name: digest(directory / name) for name in REQUIRED},
    }
    target = directory / 'manifest.json'
    with target.open('x') as file:
        file.write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('settings', type=Path, help='instrument and calibration settings JSON')
    parser.add_argument('protocol_version')
    args = parser.parse_args()
    build(args.directory, json.loads(args.settings.read_text()), args.protocol_version)
    print('manifest written; run directory is frozen')


if __name__ == '__main__':
    main()
