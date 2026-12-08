"""Fit two frequency ladders to the same five reported Schumann modes."""

from math import sqrt

from resonance import PHI

OBS = [7.83, 14.1, 20.3, 26.3, 32.5]
PHI_PRED = [PHI**k for k in range(5)]
NN1_PRED = [sqrt((n + 1) * (n + 2)) for n in range(5)]


def fit(pred: list[float], obs: list[float] = OBS) -> tuple[float, float, float]:
    """Least-squares scale for f_n = a*pred_n; return (a, rms, relative rms)."""
    a = sum(o * p for o, p in zip(obs, pred)) / sum(p * p for p in pred)
    rms = sqrt(sum((o - a * p) ** 2 for o, p in zip(obs, pred)) / len(obs))
    return a, rms, rms / (sum(obs) / len(obs))


def main() -> None:
    print("\nObserved Schumann modes:", OBS)
    print(
        "observed ratios to previous:",
        [round(OBS[i + 1] / OBS[i], 3) for i in range(4)],
    )
    print("phi would predict constant :", [round(PHI, 3)] * 4)
    print(
        "n(n+1) law predicts        :",
        [round(sqrt((n + 2) * (n + 3) / ((n + 1) * (n + 2))), 3) for n in range(4)],
    )
    for name, pred in (("phi ladder", PHI_PRED), ("sqrt(n(n+1))", NN1_PRED)):
        a, rms, rel = fit(pred)
        print(
            f"{name:<14} scale={a:7.4f} Hz  RMS={rms:6.3f} Hz  relative RMS={rel * 100:5.2f}%"
        )


if __name__ == "__main__":
    main()
