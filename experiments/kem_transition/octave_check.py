"""Recompute the octave-ladder claim against published Schumann modes.

Schumann modes (Wikipedia, Schumann resonances): 7.83, 14.1, 20.3, 26.3, 32.5 Hz.
EEG bands: theta 4-8, alpha 8-13, beta 13-30, gamma 30-100 Hz.
"""
from math import sqrt
from pathlib import Path
import sys

PHI = (1 + sqrt(5)) / 2
F0 = 7.83
SCHUMANN = (7.83, 14.1, 20.3, 26.3, 32.5)
BANDS = {'theta': (4, 8), 'alpha': (8, 13), 'beta': (13, 30), 'gamma': (30, 100)}


def ladder(k): return F0 * PHI ** k


def main():
    rows = []
    for k in range(5):
        f = ladder(k)
        near = min(SCHUMANN, key=lambda s: abs(s - f))
        delta = 100 * (f - near) / near
        band = next((n for n, (lo, hi) in BANDS.items() if lo <= f < hi), 'outside')
        rows.append((k, f, near, delta, band))
        print(f'k={k}  f={f:6.2f}  nearest={near:5.2f}  delta={delta:+6.1f}%  band={band}')
    assert abs(ladder(0) / (F0 * PHI) - 1) < 1e-12
    assert abs(12.67 - F0 * PHI) / (F0 * PHI) < 1e-4, '12.67 is 7.83*phi to rounding'
    matched = [r for r in rows if abs(r[3]) <= 5]
    assert [r[0] for r in matched] == [0, 2, 3], 'ladder hits only k=0,2,3 within 5%'
    assert all(r[4] != 'outside' for r in rows), 'every ladder value lies inside a standard EEG band'
    print('VERDICT: k=1 (12.67 Hz) and k=4 (53.67 Hz) have no Schumann counterpart within 5%;')
    print('every ladder value falls inside a standard EEG band, so EEG peaks cannot discriminate.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
