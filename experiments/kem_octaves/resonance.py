"""Quadratic surds, continued-fraction estimates and harmonic scans."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from decimal import Decimal
from math import isqrt

SQRT5 = 5**0.5
PHI = (1 + SQRT5) / 2


# ------------------------------------------------- exact quadratic numbers ---


@dataclass(frozen=True)
class Quad:
    """value = (A + B*sqrt(D)) / C with integers A, B, C, D, C > 0, D > 0."""

    A: int
    B: int
    D: int
    C: int = 1

    def floor(self) -> int:
        """Largest integer <= self, exact."""
        squared = self.B * self.B * self.D
        root = isqrt(squared)
        term = root if self.B >= 0 else -root - (root * root != squared)
        return (self.A + term) // self.C

    def sub_int(self, k: int) -> Quad:
        return Quad(self.A - k * self.C, self.B, self.D, self.C)

    def mul(self, other: Quad) -> Quad:
        """Exact product. Keeps D, so the result stays in the same quadratic field."""
        if self.D != other.D:
            raise ValueError("different radicands")
        a = self.A * other.A + self.B * other.B * self.D
        b = self.A * other.B + self.B * other.A
        c = self.C * other.C
        if c < 0:
            a, b, c = -a, -b, -c
        g = _gcd3(a, b, c)
        return Quad(a // g, b // g, self.D, c // g)

    def recip(self) -> Quad:
        """1/self, exact."""
        root = isqrt(self.D)
        if root * root == self.D:
            num = self.A + self.B * root
            if num == 0:
                raise ZeroDivisionError("reciprocal of zero")
            return Quad(self.C if num > 0 else -self.C, 0, self.D, abs(num))
        norm = self.D * self.B * self.B - self.A * self.A
        if norm == 0:
            raise ZeroDivisionError("reciprocal of zero")
        a = self.C * self.A
        b = -self.C * self.B
        c = -norm
        if c < 0:
            a, b, c = -a, -b, -c
        g = _gcd3(a, b, c)
        return Quad(a // g, b // g, self.D, c // g)

    def value(self) -> float:
        return (self.A + self.B * self.D**0.5) / self.C

    def __str__(self) -> str:
        return f"({self.A}+{self.B}*sqrt({self.D}))/{self.C}"


def _gcd3(a: int, b: int, c: int) -> int:
    from math import gcd

    g = gcd(abs(a), abs(b))
    g = gcd(g, abs(c))
    return g or 1


PHI_Q = Quad(1, 1, 5, 2)


# ------------------------------------------------------- continued fraction ---


def _quad_abs(u: int, v: int, D: int) -> Decimal:
    """|u + v*sqrt(D)| for integers u, v and D > 0, without cancellation.

    When u and v have the same sign there is nothing to cancel. When they
    differ in sign the direct subtraction loses all significant digits for
    large denominators, so the value is rationalised:

        |u + v*sqrt(D)| = |u^2 - D*v^2| / |u - v*sqrt(D)|

    and the numerator is an exact integer.
    """
    if v == 0:
        return Decimal(abs(u))
    if u == 0:
        return Decimal(abs(v)) * Decimal(D).sqrt()
    if (u > 0) == (v > 0):
        return Decimal(abs(u)) + Decimal(abs(v)) * Decimal(D).sqrt()
    norm = u * u - D * v * v
    denom = Decimal(abs(u)) + Decimal(abs(v)) * Decimal(D).sqrt()
    return Decimal(abs(norm)) / denom


def _cf_quad(q: Quad, n_terms: int) -> Iterator[tuple[int, Decimal]]:
    """Yield exact convergents and rounded Decimal errors."""
    alpha = q
    p_prev, p_prev2 = 1, 0
    d_prev, d_prev2 = 0, 1
    for _ in range(n_terms):
        a = alpha.floor()
        p = a * p_prev + p_prev2
        den = a * d_prev + d_prev2
        err = _quad_abs(den * q.A - p * q.C, den * q.B, q.D) / Decimal(q.C)
        yield den, err
        p_prev2, p_prev = p_prev, p
        d_prev2, d_prev = d_prev, den
        frac = alpha.sub_int(a)
        if frac.A == 0 and frac.B == 0:
            return
        alpha = frac.recip()


def markov_constant(value: Quad, q_min: int = 1000, n_terms: int = 60) -> float:
    """Estimate liminf q·||q*value|| from a finite convergent sample."""
    if value.B == 0 or isqrt(value.D) ** 2 == value.D:
        return 0.0
    eligible = [
        float(den * err) for den, err in _cf_quad(value, n_terms) if den >= q_min
    ]
    if not eligible:
        raise ValueError("no sampled convergent reaches q_min")
    return min(eligible)


# ------------------------------------------------- the flawed first version ---


def naive_j(r: float, qmax: int = 5000) -> float:
    """The flawed functional of the first version, kept as a regression test."""
    return min(q * abs(q * r - round(q * r)) for q in range(1, qmax + 1))


# ----------------------------------------------------------------- ladders ---


def geometric_ladder(ratio: float, n: int) -> list[float]:
    """Normalised geometric ladder 1, r, r^2, ... (f_1 = 1)."""
    out = [1.0]
    for _ in range(n - 1):
        out.append(out[-1] * ratio)
    return out


def cavity_ladder(n: int) -> list[float]:
    """Spherical cavity law sqrt(n(n+1)), normalised to f_1 = 1."""
    raw = [((k + 1) * (k + 2)) ** 0.5 for k in range(n)]
    return [f / raw[0] for f in raw]


def common_harmonic_order(
    freqs: list[float], eps: float, q_max: int = 2_000_000
) -> int | None:
    """Smallest q such that every q*f_i is within eps of an integer.

    That is the harmonic at which the whole ladder collapses onto a single
    fundamental 1/q. Small order = strong common resonance.
    """
    fs = [f / freqs[0] for f in freqs]
    for q in range(1, q_max + 1):
        if max(abs(q * f - round(q * f)) for f in fs) < eps:
            return q
    return None


def window_minimum(freqs: list[float], q_min: int, q_max: int) -> tuple[float, int]:
    """Finite-window minimum of q*max_i ||q*f_i/f_0|| and first minimiser."""
    if not 1 <= q_min <= q_max:
        raise ValueError("expected 1 <= q_min <= q_max")
    fs = [f / freqs[0] for f in freqs]
    return min(
        (q * max(abs(q * f - round(q * f)) for f in fs), q)
        for q in range(q_min, q_max + 1)
    )


def quad_nearest_deviation(q: int, f: Quad) -> Decimal:
    """Rounded Decimal deviation, with the nearest integer chosen exactly."""
    a, b, c = q * f.A, q * f.B, f.C
    nearest = Quad(2 * a + c, 2 * b, f.D, 2 * c).floor()
    return _quad_abs(a - nearest * c, b, f.D) / Decimal(c)


def exact_power_ladder(r: Quad, n: int) -> list[Quad]:
    """Powers r^0 .. r^(n-1), exactly, for a quadratic r.

    For r = phi this is F_k*phi + F_{k-1}, the Fibonacci recursion, so the
    whole ladder lives in the rank-2 module Z + Z*phi.
    """
    out = [Quad(1, 0, r.D, 1)]
    for _ in range(n - 1):
        out.append(out[-1].mul(r))
    return out


def exact_ladder_deviation(q: int, ladder: list[Quad]) -> Decimal:
    """max_i ||q * f_i|| for a ladder of exact surds, returned as Decimal."""
    worst = Decimal(0)
    for f in ladder:
        d = quad_nearest_deviation(q, f)
        worst = max(worst, d)
    return worst


def candidate_minimum(ladder: list[Quad], q_candidates: list[int]) -> float:
    """Minimum of q*max_i ||q*f_i|| over supplied candidates only."""
    best = None
    for q in q_candidates:
        val = float(Decimal(q) * exact_ladder_deviation(q, ladder))
        if best is None or val < best:
            best = val
    return best if best is not None else float("inf")


def fibonacci(n: int) -> list[int]:
    """F_0 = 0, F_1 = 1, ... n terms."""
    f = [0, 1]
    while len(f) < n:
        f.append(f[-1] + f[-2])
    return f[:n]
