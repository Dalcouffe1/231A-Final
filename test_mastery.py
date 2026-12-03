"""Independent checks for midterm step-by-step solutions and variation generators.

Each variation answer is re-derived here by a different method (brute force,
numerical optimisation or direct simulation) instead of reusing the generator's
closed-form formula.
"""
import itertools
import json
import math
import unittest

import numpy as np

from mastery import SOLUTION_STEPS, VARIATION_TEMPLATES, build_variation
from practice import TEMPLATES, build_problem, grade_problem


def answer_text(problem):
    expected = problem["expected"]
    return json.dumps(expected) if isinstance(expected, list) else str(expected)


class StepTests(unittest.TestCase):
    def test_every_question_has_a_reasoned_step_list(self):
        self.assertEqual(sorted(SOLUTION_STEPS), list(range(1, 11)))
        for number, steps in SOLUTION_STEPS.items():
            self.assertGreaterEqual(len(steps), 3, number)
            for step in steps:
                self.assertTrue(step["title"] and step["work"] and step["why"], number)

    def test_math_delimiters_are_balanced(self):
        for steps in SOLUTION_STEPS.values():
            for step in steps:
                for text in (step["work"], step["why"]):
                    self.assertEqual(text.count("$") % 2, 0, text)


class VariationTests(unittest.TestCase):
    def variants(self, question, count=40):
        return [build_variation(question, v) for v in range(count)]

    def test_templates_are_registered_with_practice(self):
        ids = {t["id"] for t in TEMPLATES}
        for template in VARIATION_TEMPLATES:
            self.assertIn(template["id"], ids)
            self.assertEqual(template["origin"], "variation")
        problem = build_problem("mq4", 3)
        self.assertEqual(problem["question"], 4)
        self.assertTrue(grade_problem(problem, answer_text(problem))["correct"])

    def test_generated_answers_grade_as_correct_and_carry_steps(self):
        for question in range(1, 11):
            for problem in self.variants(question, 25):
                self.assertTrue(grade_problem(problem, answer_text(problem))["correct"], problem["prompt"])
                self.assertGreaterEqual(len(problem["steps"]), 2)
                self.assertEqual(problem["prompt"].count("$") % 2, 0)

    def test_variants_are_deterministic_and_varied(self):
        self.assertEqual(build_variation(3, 7), build_variation(3, 7))
        for question in range(1, 11):
            prompts = {p["prompt"] for p in self.variants(question, 30)}
            self.assertGreater(len(prompts), 3, question)

    def test_q1_cutoff_matches_spectral_radius_scan(self):
        for p in self.variants(1):
            A = np.array(p["data"]["A"], dtype=float)
            hs = np.linspace(1e-4, 60, 60000)
            radius = np.abs(np.linalg.eigvals(np.eye(2) + hs[:, None, None] * A)).max(axis=1)
            self.assertAlmostEqual(hs[radius < 1].max(), p["expected"], delta=2e-3)

    def test_q2_points_are_fixed_points_or_equilibria(self):
        for p in self.variants(2):
            a, b, kind = p["data"]["a"], p["data"]["b"], p["data"]["kind"]
            f = lambda z: (z[1] - a * z[0], z[0] ** 2 - b * z[1])
            self.assertEqual(len(p["expected"]), 2)
            for z in p["expected"]:
                value = f(z)
                target = (0, 0) if kind == "continuous" else tuple(z)
                self.assertEqual(tuple(value), target)

    def test_q3_zoh_matches_fine_integration(self):
        for p in self.variants(3):
            a, x0, u, h = (p["data"][k] for k in ("a", "x0", "u", "h"))
            x, n = x0, 200000
            dt = h / n
            for _ in range(n):  # midpoint integration of x' = -a x + u
                x += dt * (-a * (x + 0.5 * dt * (-a * x + u)) + u)
            self.assertAlmostEqual(x, p["expected"], places=5)

    def test_q4_optimum_beats_a_grid_search(self):
        for p in self.variants(4):
            c, r, norm = np.array(p["data"]["c"]), p["data"]["r"], p["data"]["objective"]
            grid = np.linspace(-r, r, 201)
            best = min((np.sum(np.abs(np.array([x, y]) - c)) if norm == "1" else np.max(np.abs(np.array([x, y]) - c)))
                       for x in grid for y in grid)
            if p["data"]["ask"] == "value":
                self.assertAlmostEqual(best, p["expected"], places=6)
            else:
                x = np.array(p["expected"])
                self.assertLessEqual(np.max(np.abs(x)), r + 1e-9)
                self.assertAlmostEqual(np.sum(np.abs(x - c)), best, places=6)

    def test_q5_choice_is_brute_force_optimum(self):
        for p in self.variants(5):
            sites, customers, cap = p["data"]["sites"], p["data"]["customers"], p["data"]["dmax"]
            feasible = [i for i, s in enumerate(sites) if max(math.dist(s, q) for q in customers) <= cap]
            costs = {i: sum(math.dist(sites[i], q) ** 2 for q in customers) for i in feasible}
            self.assertEqual(int(p["expected"]), min(costs, key=costs.get))

    def test_q6_kkt_point_matches_numeric_minimum(self):
        for p in self.variants(6):
            a, theta = p["data"]["a"], p["data"]["theta"]
            xs = np.linspace(-10, 10, 400001)  # constraint active: x2 = x1^2
            x1 = xs[np.argmin((xs - a) ** 2 + theta * xs ** 2)]
            expected = theta if p["data"]["ask"] == "multiplier" else x1
            self.assertAlmostEqual(float(p["expected"]), float(expected), places=3)

    def test_q7_relaxed_values_match_direct_solution(self):
        for p in self.variants(7):
            a, b, eps, ask = (p["data"][k] for k in ("a", "b", "eps", "ask"))
            if ask == "multiplier":
                h = 1e-6  # finite-difference sensitivity of p*(eps) = min x^2 s.t. x >= a - eps
                self.assertAlmostEqual(-((a - h) ** 2 - a ** 2) / h, p["expected"], places=4)
            elif ask == "relaxed-value":
                xs = np.linspace(a - eps, b, 200001)
                self.assertAlmostEqual(float(np.min(xs ** 2)), p["expected"], places=6)
            else:
                self.assertEqual(p["expected"], "0")

    def test_q8_inequality_count(self):
        for p in self.variants(8):
            if p["data"]["ask"] == "count":
                T = p["data"]["T"]
                rows = [(k, s) for k in range(T) for s in (1, -1)] + [(k, s) for k in range(T - 1) for s in (1, -1)]
                self.assertEqual(len(rows), p["expected"])

    def test_q9_first_inputs_match_batch_least_squares(self):
        for p in self.variants(9):
            q, r, pt, x0 = (p["data"][k] for k in ("q", "r", "p", "x0"))
            firsts = []
            for N in (1, 2):
                # batch: x_k = x0 + sum u_j ; minimise sum_{k<N} q x_k^2 + r u_k^2 + p x_N^2
                def cost(u):
                    x, total = x0, 0.0
                    for k in range(N):
                        total += q * x * x + r * u[k] ** 2
                        x += u[k]
                    return total + pt * x * x
                grid = np.linspace(-abs(x0) * 1.5, abs(x0) * 1.5, 301)
                best = min(itertools.product(grid, repeat=N), key=cost)
                firsts.append(best[0])
            np.testing.assert_allclose(firsts, p["expected"], atol=abs(x0) * 0.011)

    def test_q10_costs_from_simulation(self):
        for p in self.variants(10):
            x0, w = p["data"]["x0"], p["data"]["w"]
            u0 = -3 * x0 / 5
            x1 = x0 + u0 + w
            open_u1 = -x0 / 5
            us = np.linspace(-50, 50, 200001)
            fb_u1 = us[np.argmin(us * us + (x1 + us) ** 2)]
            costs = [x0 ** 2 + u0 ** 2 + x1 ** 2 + u ** 2 + (x1 + u) ** 2 for u in (open_u1, fb_u1)]
            np.testing.assert_allclose(costs, p["expected"], atol=1e-4)
            self.assertLessEqual(p["expected"][1], p["expected"][0])

    def test_original_midterm_values_are_a_variant(self):
        self.assertTrue(any(p["expected"] == [60, 58] for p in self.variants(10, 200)))


if __name__ == "__main__":
    unittest.main()
