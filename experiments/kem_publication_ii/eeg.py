"""Fixed pilot: EEGMMIDB run 04, left vs right cued motor imagery."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from itertools import combinations
import json
from pathlib import Path
from time import sleep
from urllib.request import urlopen

import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt, welch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CHANNELS = ('FC3', 'FC4', 'C3', 'C4', 'CP3', 'CP4')
BANDS = ((8, 13), (13, 30))
BASE = 'https://physionet.org/files/eegmmidb/1.0.0/'
MIN_GAIN = 0.02


def trial_window(onset, next_onset, fs, n):
    start, stop = round((onset + 1) * fs), round((onset + 4) * fs)
    if onset + 4 > next_onset + 1e-6 or not 0 <= start < stop <= n:
        return None
    return slice(start, stop)


def features(x, fs):
    if not np.isfinite(x).all() or np.any(np.std(x, axis=1) == 0):
        raise ValueError('Nonfinite or flat window')
    freq, psd = welch(x, fs=fs, nperseg=fs, axis=1)
    power, phase = [], []
    pairs = tuple(combinations(range(len(x)), 2))
    for lo, hi in BANDS:
        power.extend(np.log(np.maximum(psd[:, (freq >= lo) & (freq < hi)].sum(axis=1), 1e-30)))
        filtered = sosfiltfilt(butter(4, (lo, hi), fs=fs, btype='bandpass', output='sos'), x)
        angles = np.angle(hilbert(filtered, axis=1))[:, fs//2:-fs//2]
        phase.extend(np.abs(np.sin(angles[i] - angles[j]).mean()) for i, j in pairs)
    return np.array(power), np.array(phase)


def paired_auc(y, scores, groups):
    return np.array([roc_auc_score(y[groups == g], scores[groups == g]) for g in np.unique(groups)])


def load(subject, cache):
    from pyedflib import EdfReader

    folder = f'S{subject:03d}'
    path = cache / f'{folder}R04.edf'
    if not path.is_file():
        for attempt in range(3):
            try:
                with urlopen(f'{BASE}{folder}/{path.name}', timeout=25) as response:
                    data = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
                sleep(attempt + 1)
        tmp = path.with_suffix('.part')
        tmp.write_bytes(data)
        tmp.replace(path)
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    with EdfReader(str(path)) as reader:
        labels = [label.upper().strip('. ') for label in reader.getSignalLabels()]
        indices = [labels.index(ch) for ch in CHANNELS]
        assert all(reader.getSampleFrequency(i) == 160 for i in indices)
        data = np.stack([reader.readSignal(i) for i in indices])
        onsets, _, annotations = reader.readAnnotations()
    rows = []
    for i, (onset, label) in enumerate(zip(onsets[:-1], annotations[:-1])):
        if label in ('T1', 'T2'):
            w = trial_window(onset, onsets[i+1], 160, data.shape[1])
            if w is not None:
                power, phase = features(data[:, w], 160)
                rows.append((label == 'T2', power, phase))
    if len({y for y, _, _ in rows}) != 2:
        raise ValueError(f'{folder}: at least one class missing')
    return rows, digest


def evaluate(cache):
    # IDs are selected before any metrics. No exclusions or substitutions.
    with ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(lambda subject: load(subject, cache), range(1, 61)))
    y, power, phase, groups = map(np.array, zip(*(
        (*row, i) for i, (rows, _) in enumerate(records, 1) for row in rows
    )))
    train = groups <= 40
    test = ~train
    rng = np.random.default_rng(20261208)
    shuffled = y.copy()
    for subject in range(1, 41):
        mask = groups == subject
        shuffled[mask] = rng.permutation(y[mask])

    def auc(x, targets):
        model = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=2000))
        model.fit(x[train], targets[train])
        return paired_auc(y[test], model.decision_function(x[test]), groups[test])

    both = np.column_stack((power, phase))
    base, augmented = auc(power, y), auc(both, y)
    ctrl_base, ctrl_aug = auc(power, shuffled), auc(both, shuffled)
    delta = augmented - base
    draws = rng.choice(delta, size=(10000, len(delta)), replace=True).mean(axis=1)
    lo, hi = np.quantile(draws, (0.025, 0.975))
    return dict(train_subjects=40, test_subjects=20, train_windows=int(train.sum()),
                test_windows=int(test.sum()), baseline=float(base.mean()),
                augmented=float(augmented.mean()), delta=float(delta.mean()),
                ci95=[float(lo), float(hi)], min_gain=MIN_GAIN,
                gain_threshold_pass=bool(lo > MIN_GAIN),
                shuffled_baseline=float(ctrl_base.mean()), shuffled_augmented=float(ctrl_aug.mean()),
                per_subject=[dict(subject=int(g), baseline=float(a), augmented=float(b))
                             for g, a, b in zip(np.unique(groups[test]), base, augmented)],
                sha256={f'S{i:03d}R04.edf': sha for i, (_, sha) in enumerate(records, 1)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evaluate(args.cache), indent=2) + '\n')


if __name__ == '__main__':
    main()
