import unittest
from practice import build_problem, grade_problem


class PracticeTests(unittest.TestCase):
    def test_fraction_lqr_gain_and_matrix_order(self):
        problem=build_problem("lqr-gain",0)
        self.assertTrue(grade_problem(problem,"3/5")["correct"])
        problem=build_problem("equilibrium-points",0)
        self.assertTrue(grade_problem(problem,"[[4,8],[0,0]]")["correct"])
        self.assertFalse(grade_problem(problem,"[[1,1],[0,0]]")["correct"])

    def test_kkt_unbounded_case_and_proof_rubric(self):
        problem=build_problem("kkt-multiplier",0)
        self.assertTrue(grade_problem(problem,"2")["correct"])
        problem=build_problem("terminal-proof",0)
        grade=grade_problem(problem,"Shift the sequence and append a terminal action.")
        self.assertIsNone(grade["correct"])
        self.assertTrue(grade["rubric"])


if __name__=="__main__":
    unittest.main()
