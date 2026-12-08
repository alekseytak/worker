"""Does a resonance-avoidance cost select phi? And which law do measured modes obey?

Two separate questions, deliberately kept apart:

1. Can a cost functional be written whose maximiser is phi? (mathematics)
2. Does the one measured spectrum named in the corpus obey phi? (physics)
"""
from math import sqrt

PHI = (1 + sqrt(5)) / 2
CAND = {
    'phi': PHI,
    'sqrt2': sqrt(2),
    'plastic': 1.3247179572447460,
    'silver': 1 + sqrt(2),
    'ET 2^(1/12)': 2 ** (1 / 12),
    '3/2': 1.5,
    '4/3': 4 / 3,
    '2': 2.0,
}
OBS = [7.83, 14.1, 20.3, 26.3, 32.5]
PHI_PRED = [7.83 * PHI ** k for k in range(5)]
NN1_PRED = [sqrt((n + 1) * (n + 2)) for n in range(5)]


def J(r, qmax):
    """J(r) = min over q<=qmax of q * dist(q*r, nearest integer).

    Small J means a low-order rational approximates r, i.e. strong resonance.
    Maximising J means avoiding resonance.
    """
    return min(q * abs(q * r - round(q * r)) for q in range(1, qmax + 1))


def fit(pred, obs=OBS):
    """Least-squares scale for f_n = a*pred_n; return (a, rms, relative rms)."""
    a = sum(o * p for o, p in zip(obs, pred)) / sum(p * p for p in pred)
    rms = sqrt(sum((o - a * p) ** 2 for o, p in zip(obs, pred)) / len(obs))
    return a, rms, rms / (sum(obs) / len(obs))


def main():
    print(f'{"ratio":<12}{"value":>9}{"J(q<=500)":>12}{"J(q<=5000)":>12}{"rank":>6}')
    scores = {k: J(v, 5000) for k, v in CAND.items()}
    order = sorted(scores, key=scores.get, reverse=True)
    for k, v in CAND.items():
        print(f'{k:<12}{v:>9.6f}{J(v, 500):>12.6f}{scores[k]:>12.6f}{order.index(k) + 1:>6}')
    print(f'\nargmax J(q<=5000): {order[0]}  (phi J={scores["phi"]:.6f})')
    print(f'theoretical ceiling (Hurwitz): 1/sqrt(5) = {1 / sqrt(5):.6f}')
    assert order[0] == 'phi'
    assert all(scores['phi'] > scores[k] for k in CAND if k != 'phi')
    assert all(J(v, 500) == 0 for v in (2.0, 1.5, 4 / 3)), 'rationals are exact resonances'
    print('CHECK: phi uniquely maximises the finite resonance-avoidance cost')

    print('\nObserved Schumann modes:', OBS)
    print('observed ratios to previous:', [round(OBS[i + 1] / OBS[i], 3) for i in range(4)])
    print('phi would predict constant :', [round(PHI, 3)] * 4)
    print('n(n+1) law predicts        :',
          [round(sqrt((n + 2) * (n + 3) / ((n + 1) * (n + 2))), 3) for n in range(4)])
    for name, pred in (('phi ladder', PHI_PRED), ('sqrt(n(n+1))', NN1_PRED)):
        a, rms, rel = fit(pred)
        print(f'{name:<14} scale={a:7.4f} Hz  RMS={rms:6.3f} Hz  relative RMS={rel * 100:5.2f}%')
    _, _, phi_rel = fit(PHI_PRED)
    _, _, nn1_rel = fit(NN1_PRED)
    assert nn1_rel < phi_rel, 'the n(n+1) cavity law must fit better than the phi ladder'
    print(f'\nVERDICT: measured modes fit sqrt(n(n+1)) {nn1_rel * 100:.1f}% '
          f'vs phi {phi_rel * 100:.1f}%')
    print('The cavity selects a different mechanism; the phi ladder is rejected here.')


if __name__ == '__main__':
    main()
