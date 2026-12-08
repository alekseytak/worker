"""Produce the fixed randomized bench schedule without measured values."""
import csv
from itertools import product
from pathlib import Path
import random
import sys


def main(output):
    rng = random.Random(20261209)
    with Path(output).open('x', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('session', 'trial', 'block', 'target_phase_deg', 'repeat'))
        for session in range(1, 25):
            plan = list(product((1, 2), range(0, 360, 45), (1, 2)))
            rng.shuffle(plan)
            for trial, condition in enumerate(plan, 1):
                writer.writerow((session, trial, *condition))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: schedule.py new_schedule.csv')
    main(sys.argv[1])
