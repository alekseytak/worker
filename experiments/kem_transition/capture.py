"""Convert instrument captures to the frozen transition pilot CSV."""
import argparse
import csv
import json
from math import isfinite
from pathlib import Path

from labels import Label, classify

GRID = list(range(-20_000, 100_000, 1_000))
FIELDS = ('session', 'trial', 'block', 'amplitude', 'bias', 'phase_rad', 'label')


def convert(schedule, captures):
    planned = {(int(r['session']), int(r['trial'])): int(r['block']) for r in schedule}
    if not planned or len(planned) != len(schedule) or any(b not in (1, 2) for b in planned.values()):
        raise ValueError('Invalid schedule: empty, duplicate trial, or unknown block')
    observed = {}
    for r in captures:
        key = (r['session'], r['trial'])
        if any(type(v) is not int for v in key) or key not in planned or key in observed:
            raise ValueError(f'Duplicate or unplanned capture: {key}')
        observed[key] = r
    rows, issues = [], {}
    for (session, trial), block in sorted(planned.items()):
        row = dict(session=session, trial=trial, block=block, amplitude='', bias='',
                   phase_rad='', label=Label.INVALID)
        try:
            trace = observed.get((session, trial))
            if trace is None:
                raise ValueError('missing capture')
            if trace['time_us'] != GRID:
                raise ValueError('invalid sample grid')
            v_ref = float(trace['v_ref'])
            if not isfinite(v_ref) or v_ref <= 0:
                raise ValueError('invalid reference voltage')
            samples = [float(v) / v_ref for v in trace['output_v']]
            if len(samples) != len(GRID) or not all(map(isfinite, samples)):
                raise ValueError('incomplete or nonfinite voltage samples')
            amplitude, bias, phase = (float(trace[name]) for name in ('amplitude', 'bias', 'phase_rad'))
            if amplitude < 0 or not all(map(isfinite, (amplitude, bias, phase))):
                raise ValueError('invalid recorded input settings')
            label = classify(samples[:20], samples[20:])
            if label is Label.INVALID:
                raise ValueError('initial state A not established')
            row.update(amplitude=amplitude, bias=bias, phase_rad=phase, label=label)
        except (KeyError, TypeError, ValueError, OverflowError) as error:
            issues[f'{session}:{trial}'] = str(error)
        rows.append(row)
    return rows, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('schedule', type=Path)
    parser.add_argument('captures', type=Path)
    parser.add_argument('output', type=Path, help='new directory for CSV and issues')
    args = parser.parse_args()
    with args.schedule.open(newline='') as file:
        schedule = list(csv.DictReader(file))
    with args.captures.open(encoding='utf-8') as file:
        rows, issues = convert(schedule, (json.loads(line) for line in file if line.strip()))
    args.output.mkdir()
    with (args.output / 'trials.csv').open('x', newline='') as file:
        writer = csv.DictWriter(file, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (args.output / 'issues.json').write_text(json.dumps(issues, indent=2) + '\n')
    print(f'{len(rows) - len(issues)}/{len(rows)} valid captures; see issues.json')


if __name__ == '__main__':
    main()
