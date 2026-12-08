"""Evaluate the fixed transition pilot on a CSV of labeled trials."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MIN_GAIN = 0.010


def paired_gain(y, base, augmented, sessions):
    y, base, augmented, sessions = map(np.asarray, (y, base, augmented, sessions))
    delta = (y - base) ** 2 - (y - augmented) ** 2
    return np.array([delta[sessions == s].mean() for s in np.unique(sessions)])


def permute_phase(phase, sessions, blocks, rng):
    phase, sessions, blocks = map(np.asarray, (phase, sessions, blocks))
    shuffled = phase.copy()
    for session, block in sorted(set(zip(sessions, blocks))):
        mask = (sessions == session) & (blocks == block)
        shuffled[mask] = rng.permutation(phase[mask])
    return shuffled


def compare(rows, *, permutations=199):
    keys = [(int(r['session']), int(r['trial'])) for r in rows]
    scheduled = {(s, t) for s in range(1, 25) for t in range(1, 33)}
    if len(keys) != len(scheduled) or set(keys) != scheduled:
        raise ValueError('Require exactly one row per scheduled trial')
    rows = sorted(rows, key=lambda r: (int(r['session']), int(r['trial'])))
    invalid = Counter()
    valid = []
    for r in rows:
        s, b = int(r['session']), int(r['block'])
        if b not in (1, 2):
            raise ValueError('Block must be 1 or 2')
        label = r['label']
        if label == 'INVALID':
            invalid[s] += 1
        elif label in ('0', '1'):
            valid.append((s, b, float(r['amplitude']), float(r['bias']),
                          float(r['phase_rad']), int(label)))
        else:
            raise ValueError('Unrecognized label')
    blocks_per_session = Counter((int(r['session']), int(r['block'])) for r in rows)
    if any(blocks_per_session[s, b] != 16 for s in range(1, 25) for b in (1, 2)):
        raise ValueError('Each session requires 16 scheduled trials per block')
    if any(n > 4 for n in invalid.values()):
        raise ValueError('More than four invalid trials in a session')
    data = np.array(valid)
    if not np.isfinite(data).all():
        raise ValueError('Nonfinite data in labeled trial')
    sessions, blocks, _, _, phase, y = data.T
    train = sessions <= 12
    test = ~train
    if any(len(np.unique(y[mask])) != 2 for mask in (train, test)):
        raise ValueError('Both outcomes required in each split')
    base_x = data[:, 2:4]

    def predict(x):
        model = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=1000))
        model.fit(x[train], y[train])
        return model.predict_proba(x[test])[:, 1]

    def with_phase(p):
        return np.column_stack((base_x, np.sin(p), np.cos(p)))

    base = predict(base_x)

    def gains(p):
        return paired_gain(y[test], base, predict(with_phase(p)), sessions[test])

    delta = gains(phase)
    point = float(delta.mean())
    rng = np.random.default_rng(20261208)
    boot = rng.choice(delta, (10000, len(delta)), replace=True).mean(axis=1)
    ci = np.quantile(boot, (0.025, 0.975)).tolist()
    null = [gains(permute_phase(phase, sessions, blocks, rng)).mean()
            for _ in range(permutations)]
    null95 = float(np.quantile(null, 0.95))
    return dict(train_sessions=12, test_sessions=12, gain=point, ci95=ci,
                min_gain=MIN_GAIN, permutation_p95=null95, permutations=permutations,
                invalid_by_session=dict(sorted(invalid.items())),
                per_session_gain=dict(zip(range(13, 25), delta.tolist())),
                accepted=ci[0] > MIN_GAIN and point > null95)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trials', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with args.trials.open(newline='') as stream:
        result = compare(list(csv.DictReader(stream)))
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
