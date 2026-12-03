import unittest
import numpy as np
from numerics import discretize, lqr, grid_control, interval_sets, linear_program


class NumericalTests(unittest.TestCase):
    def test_zoh_double_integrator_and_euler_boundary(self):
        result=discretize([[0,1],[0,0]],[[0],[1]],[1,0],0.2,1,5)
        np.testing.assert_allclose(result["zoh_A"],[[1,.2],[0,1]],atol=1e-12)
        np.testing.assert_allclose(result["zoh_B"],[[.02],[.2]],atol=1e-12)
        self.assertAlmostEqual(result["zoh"][-1][0],1.5)
        self.assertFalse(discretize([[-.1,0],[4,-.5]],[[0],[1]],[1,0],4,0,3)["euler_stable"])

    def test_lqr_matches_original_midterm_and_batch_cost(self):
        result=lqr([[1]],[[1]],[[1]],1,[[1]],[5],2)
        np.testing.assert_allclose(result["u"],[-3,-1])
        np.testing.assert_allclose(result["x"],[[5],[2],[1]])
        self.assertAlmostEqual(result["cost"],40)
        self.assertAlmostEqual(result["value_cost"],result["cost"])

    def test_grid_mpc_checks_terminal_feasibility_and_rejects_off_grid_input(self):
        result=grid_control(2,2,1,1,1,True,0)
        self.assertTrue(result["feasible"])
        self.assertEqual(result["predictions"][0]["x"][-1],0)
        self.assertEqual(result["predictions"][0]["u"],[-1,-1])
        self.assertFalse(grid_control(3,2,1,1,1,True,0)["feasible"])
        with self.assertRaises(ValueError):
            grid_control(.13,2,1,1,1,True,0)

    def test_predecessor_iteration_and_linear_program(self):
        sets=interval_sets(1,1,1,5,0,2)
        np.testing.assert_allclose(sets["controllable"][-1],[-3,3])
        result=linear_program([1,2],1)
        np.testing.assert_allclose(result["optimum"],[-2,-2])
        self.assertEqual(result["value"],-6)


if __name__=="__main__":
    unittest.main()
