"""Independent numerical checks for the authored mock-final question bank."""
import itertools
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

from finals import FINAL_QUESTIONS, question_points
from study import Library


class FinalBankTests(unittest.TestCase):
    def test_bank_shape(self):
        self.assertGreaterEqual(len(FINAL_QUESTIONS), 8)
        for qid, q in FINAL_QUESTIONS.items():
            self.assertGreater(qid, 100)
            self.assertTrue(q["prompt"] and q["steps"] and q["rubric"] and q["points"] > 0)
            for text in [q["prompt"], *[s["work"] + s["why"] for s in q["steps"]]]:
                self.assertEqual(text.count("$") % 2, 0, (qid, text))
        self.assertEqual(question_points(1), 6)
        self.assertEqual(question_points(101), FINAL_QUESTIONS[101]["points"])

    def test_dp_value_functions(self):  # F101: x+=x+u, stage x^2+u^2, terminal x^2, N=2
        us = np.linspace(-3, 3, 60001)
        x = 1.0
        j1 = lambda z: np.min(z * z + us * us + (z + us) ** 2)
        self.assertAlmostEqual(j1(x), 1.5, places=6)
        j0 = np.min(x * x + us * us + 1.5 * (x + us) ** 2)
        self.assertAlmostEqual(j0, 1.6, places=6)
        self.assertAlmostEqual(us[np.argmin(x * x + us * us + 1.5 * (x + us) ** 2)], -0.6, places=3)

    def test_batch_matrices_match_simulation(self):  # F102
        A = np.array([[1, 1], [0, 1]]); B = np.array([[0], [1]])
        Sx = np.vstack([np.eye(2), A, A @ A])
        Su = np.vstack([np.zeros((2, 2)), np.hstack([B, np.zeros((2, 1))]), np.hstack([A @ B, B])])
        rng = np.random.default_rng(0)
        for _ in range(5):
            x0 = rng.normal(size=(2, 1)); u = rng.normal(size=(2, 1))
            x1 = A @ x0 + B * u[0]; x2 = A @ x1 + B * u[1]
            np.testing.assert_allclose(np.vstack([x0, x1, x2]), Sx @ x0 + Su @ u)
        np.testing.assert_allclose(Sx, np.array(FINAL_QUESTIONS[102]["data"]["Sx"]))
        np.testing.assert_allclose(Su, np.array(FINAL_QUESTIONS[102]["data"]["Su"]))

    def test_riccati_numbers(self):  # F103: x+=2x+u, Q=R=1
        P = 0.0
        Ps = []
        for _ in range(2):
            P = 1 + 4 * P - 4 * P * P / (1 + P)
            Ps.append(P)
        self.assertEqual(Ps, [1.0, 3.0])
        for _ in range(200):
            P = 1 + 4 * P - 4 * P * P / (1 + P)
        self.assertAlmostEqual(P, 2 + math.sqrt(5), places=9)
        F = -2 * P / (1 + P)
        self.assertAlmostEqual(-F, (1 + math.sqrt(5)) / 2, places=9)
        self.assertAlmostEqual(2 + F, 2 / (3 + math.sqrt(5)), places=9)
        self.assertAlmostEqual(FINAL_QUESTIONS[103]["data"]["P_inf"], P, places=6)

    def test_control_invariant_iteration(self):  # F105: x+=2x+u, |x|<=10, |u|<=1
        grid_u = np.linspace(-1, 1, 2001)
        def pre_interval(c):  # brute-force Pre([-c,c]) ∩ [-10,10] on a grid
            xs = np.linspace(-10, 10, 40001)
            ok = [x for x in xs if np.any(np.abs(2 * x + grid_u) <= c + 1e-12)]
            return max(ok)
        c = 10.0
        seq = []
        for _ in range(4):
            c = min(c, pre_interval(c)); seq.append(c)
        np.testing.assert_allclose(seq, [5.5, 3.25, 2.125, 1.5625], atol=1e-3)
        self.assertAlmostEqual(FINAL_QUESTIONS[105]["data"]["limit"], 1.0)

    def test_terminal_set(self):  # F107
        phi = (1 + math.sqrt(5)) / 2
        self.assertAlmostEqual(FINAL_QUESTIONS[107]["data"]["xf"], 1 / phi, places=6)
        for x in np.linspace(-1 / phi, 1 / phi, 101):
            u = -phi * x
            self.assertLessEqual(abs(u), 1 + 1e-9)
            self.assertLessEqual(abs(2 * x + u), 1 / phi + 1e-9)

    def test_lp_duality(self):  # F108
        best = min((x1 + x2, x1, x2) for x1, x2 in itertools.product(np.linspace(0, 3, 601), repeat=2)
                   if x1 + 2 * x2 >= 2 - 1e-9 and 2 * x1 + x2 >= 2 - 1e-9)
        self.assertAlmostEqual(best[0], 4 / 3, places=2)
        y = np.array([1 / 3, 1 / 3])
        A = np.array([[1, 2], [2, 1]])
        self.assertTrue(np.all(A.T @ y <= 1 + 1e-12))
        self.assertAlmostEqual(2 * y.sum(), 4 / 3)


class FinalExamFlowTests(unittest.TestCase):
    def test_final_mode_mixes_originals_and_authored_and_hides_solutions(self):
        with tempfile.TemporaryDirectory() as folder:
            library = Library(Path(folder) / "db.sqlite")
            exam_id = library.start_exam("final", 180, now="2026-12-01T10:00:00+00:00")
            exam = library.get_exam(exam_id, now="2026-12-01T10:05:00+00:00")
            originals = [q for q in exam["questions"] if q <= 10]
            authored = [q for q in exam["questions"] if q > 100]
            self.assertEqual(len(originals), 4)
            self.assertEqual(sorted(authored), sorted(FINAL_QUESTIONS))
            self.assertNotIn("steps", exam["authored"][str(authored[0])])
            library.submit_exam(exam_id)
            done = library.get_exam(exam_id)
            self.assertIn("steps", done["authored"][str(authored[0])])
            self.assertIn(str(originals[0]), done["original_steps"])
            library.grade_exam(exam_id, {str(authored[0]): FINAL_QUESTIONS[authored[0]]["points"]})
            with self.assertRaises(ValueError):
                library.grade_exam(exam_id, {str(authored[0]): FINAL_QUESTIONS[authored[0]]["points"] + 1})

    def test_backup_with_final_exam_restores(self):
        with tempfile.TemporaryDirectory() as folder:
            library = Library(Path(folder) / "db.sqlite")
            exam_id = library.start_exam("final", 180, now="2026-12-01T10:00:00+00:00")
            library.submit_exam(exam_id)
            library.grade_exam(exam_id, {"103": 9})
            snapshot = Path(folder) / "copy.sqlite"
            library.snapshot(snapshot)
            library.restore(snapshot)
            self.assertEqual(library.get_exam(exam_id)["grades"], {"103": 9})


if __name__ == "__main__":
    unittest.main()
