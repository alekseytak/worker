"""Compare ideal ladders on identical finite windows and alignment budgets."""

from resonance import (
    PHI,
    cavity_ladder,
    common_harmonic_order,
    geometric_ladder,
    window_minimum,
)

Q_MIN = 200
Q_MAX = 200_000
EPS = 1e-3
MODE_COUNTS = (2, 3, 5, 8, 12, 13, 14)


def main() -> None:
    print(f"Window minimum W over [{Q_MIN}, {Q_MAX}], not the liminf C.")
    print(f"First alignment uses q in [1, {Q_MAX}] and strict tolerance {EPS:g}.")
    print(" N  model          W         argmin     first alignment")
    for n in MODE_COUNTS:
        for name, freqs in (
            ("phi", geometric_ladder(PHI, n)),
            ("cavity", cavity_ladder(n)),
        ):
            score, order = window_minimum(freqs, Q_MIN, Q_MAX)
            hit = common_harmonic_order(freqs, EPS, Q_MAX)
            print(
                f"{n:2d}  {name:6s}  {score:12.6f}  {order:7d}     {hit or 'not found'}"
            )


if __name__ == "__main__":
    main()
