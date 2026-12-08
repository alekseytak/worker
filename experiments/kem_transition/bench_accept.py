"""Check three acceptance captures: transition, hold, deliberate gap."""
import json
import sys
from pathlib import Path

from capture import convert
from labels import Label

EXPECTED = {1: Label.TRANSITION, 2: Label.NO_TRANSITION, 3: Label.INVALID}
REASONS = {3: 'invalid sample grid'}


def main(paths):
    captures = [json.loads(line) for p in paths for line in Path(p).read_text().splitlines() if line.strip()]
    schedule = [{'session': '0', 'trial': str(t), 'block': '1'} for t in EXPECTED]
    rows, issues = convert(schedule, captures)
    failures = []
    for row in rows:
        trial, label = row['trial'], row['label']
        if label != EXPECTED[trial]:
            failures.append(f'trial {trial}: label {label}, expected {EXPECTED[trial]}')
        if trial == 3 and issues.get('0:3') != REASONS[3]:
            failures.append(f'trial 3: issue {issues.get("0:3")!r}, expected {REASONS[3]!r}')
    if failures:
        print('NOT ACCEPTED:\n' + '\n'.join(failures))
        return 1
    print('ACCEPTED: transition, hold and deliberate gap behave as specified')
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit('Usage: bench_accept.py capture*.jsonl')
    raise SystemExit(main(sys.argv[1:]))
