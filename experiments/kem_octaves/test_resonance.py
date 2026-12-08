"""Regression checks for the resonance calculations."""

import unittest
from math import sqrt

import resonance as R
from resonance import Quad

PHI = (1 + sqrt(5)) / 2


class ExactArithmeticTests(unittest.TestCase):
    def test_phi_is_exactly_representable(self):
        self.assertAlmostEqual(Quad(1, 1, 5, 2).value(), PHI, places=15)
        self.assertAlmostEqual(Quad(3, 1, 5, 2).value(), PHI**2, places=15)

    def test_exact_predicates(self):
        q = Quad(1, 1, 5, 2)
        self.assertEqual(q.floor(), 1)
        self.assertEqual(q.sub_int(1).floor(), 0)
        self.assertAlmostEqual(q.recip().value(), 1 / PHI, places=15)
        self.assertAlmostEqual(q.recip().recip().value(), PHI, places=15)

    def test_floor_of_near_boundary_is_exact(self):
        # sqrt(2) is just below 1.5 in this representation; floor must not
        # drift with floating point.
        q = Quad(0, 1, 2)
        self.assertEqual(q.floor(), 1)
        self.assertEqual(Quad(7, 1, 2).floor(), 8)  # 8.414...
        self.assertEqual(Quad(-7, 1, 2).floor(), -6)  # -5.585...

    def test_quad_abs_has_no_cancellation(self):
        # |u + v*sqrt(D)| for opposite signs must be exact.
        val = R._quad_abs(1, -1, 2)
        self.assertAlmostEqual(float(val), abs(1 - sqrt(2)), places=15)


class MarkovConstantTests(unittest.TestCase):
    def test_phi_attains_the_hurwitz_bound(self):
        c = R.markov_constant(Quad(1, 1, 5, 2), q_min=10**6, n_terms=80)
        self.assertAlmostEqual(c, 1 / sqrt(5), places=9)

    def test_whole_phi_orbit_ties(self):
        """The bound is attained by the whole modular orbit, not by phi alone."""
        phi = Quad(1, 1, 5, 2)
        orbit = {
            "phi": phi,
            "phi^2": Quad(3, 1, 5, 2),
            "1/phi": phi.recip(),
            "phi-1": phi.sub_int(1),
            "2-phi": Quad(3, -1, 5, 2),
        }
        for name, v in orbit.items():
            c = R.markov_constant(v, q_min=10**6, n_terms=80)
            self.assertAlmostEqual(c, 1 / sqrt(5), places=9, msg=name)

    def test_known_quadratic_constants(self):
        for d in (2, 3, 5, 7):
            with self.subTest(d=d):
                self.assertAlmostEqual(
                    R.markov_constant(Quad(0, 1, d)), 1 / sqrt(4 * d), places=6
                )

    def test_square_radicand_is_rational(self):
        self.assertEqual(R.markov_constant(Quad(1, 1, 9, 2)), 0)

    def test_rationals_are_exact_resonances(self):
        for r in (2.0, 1.5, 4 / 3):
            self.assertEqual(R.naive_j(r, 500), 0.0)


class FlawedVersionRegressionTests(unittest.TestCase):
    """The first version's claim was false. Keep it that way, loudly."""

    def test_flawed_functional_does_not_single_out_phi(self):
        jphi = R.naive_j(PHI, 5000)
        self.assertAlmostEqual(R.naive_j(3 - PHI, 5000), jphi, places=12)
        self.assertAlmostEqual(jphi, abs(PHI - 2), places=12)

    def test_flawed_value_for_phi_is_the_q1_term(self):
        self.assertAlmostEqual(R.naive_j(PHI, 5000), abs(PHI - 2), places=9)


class LadderConstantTests(unittest.TestCase):
    """Numerical cross-check: C(phi ladder with N modes) = F_(N-1)/sqrt(5).

    This REFUTES the earlier claim that C = c(phi) for a geometric ladder.
    """

    def test_ladder_constant_closed_form(self):
        phi_q = Quad(1, 1, 5, 2)
        F = R.fibonacci(60)
        for N in (3, 5, 8):
            ladder = R.exact_power_ladder(phi_q, N)
            c = R.candidate_minimum(ladder, F[10:50])
            expected = F[N - 1] / sqrt(5)
            self.assertAlmostEqual(c, expected, delta=1e-3 * expected, msg=f"N={N}")

    def test_large_fibonacci_denominator_has_no_rounding_failure(self):
        q = R.fibonacci(200)[-1]
        ladder = R.exact_power_ladder(R.PHI_Q, 14)
        self.assertAlmostEqual(
            float(q * R.exact_ladder_deviation(q, ladder)),
            R.fibonacci(14)[-1] / sqrt(5),
            places=10,
        )

    def test_window_reports_minimum_and_its_order(self):
        self.assertEqual(R.window_minimum([1.0, 1.25], 2, 3), (0.75, 3))
        self.assertEqual(R.window_minimum([1.0, 1.25], 1, 4), (0.0, 4))

    def test_first_alignment_on_common_budget(self):
        self.assertEqual(
            R.common_harmonic_order(R.geometric_ladder(PHI, 8), 1e-3, 6765), 6765
        )
        self.assertIsNone(R.common_harmonic_order(R.cavity_ladder(8), 1e-3, 6765))


if __name__ == "__main__":
    unittest.main()
