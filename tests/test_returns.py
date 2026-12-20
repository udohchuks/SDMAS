# D010 T008 W008
import unittest
from returns import advantages, cost_fractions, increments, policy_loss, team_return


class TestReturns(unittest.TestCase):
    def test_success_beats_failure(self):
        # A success ends with every milestone met, so P(final) = 1.
        worst_success = team_return(True, 1.0, 1.0, p_final=1.0, p_initial=1.0)
        best_failure = team_return(False, 0.0, 0.0, p_final=1.0, p_initial=0.0)
        self.assertAlmostEqual(worst_success, 0.80)
        self.assertGreaterEqual(worst_success, 0.55)
        self.assertAlmostEqual(best_failure, 0.25)
        self.assertGreater(worst_success, best_failure)

    def test_cost_fractions(self):
        ct, ca = cost_fractions(tokens=5000, token_budget=4000, actions={"skill": 30, "post": 4, "wait": 2, "read": 9}, horizon=10)
        self.assertEqual(ct, 1.0)
        self.assertAlmostEqual(ca, 1.0)
        ct, ca = cost_fractions(tokens=1000, token_budget=4000, actions={"skill": 4, "post": 1, "wait": 1, "read": 50}, horizon=10)
        self.assertAlmostEqual(ct, 0.25)
        self.assertAlmostEqual(ca, 6 / 20)

    def test_progress_increments(self):
        p = [0.0, 0.25, 0.25, 0.75, 0.5]
        self.assertAlmostEqual(sum(increments(p)), p[-1] - p[0])
        self.assertEqual(len(increments(p)), len(p) - 1)

    def test_shared_advantage(self):
        r = [0.1, 0.4, 0.7, 0.2]
        mean = sum(r) / 4
        std = (sum((x - mean) ** 2 for x in r) / 4) ** 0.5
        a = advantages(r, eps=1e-6)
        for got, x in zip(a, r):
            self.assertAlmostEqual(got, (x - mean) / (std + 1e-6))

    def test_skip_no_variation(self):
        self.assertIsNone(advantages([0.25, 0.25, 0.25]))

    def test_loss(self):
        a = [1.0, -1.0]
        la, lb = [-2.0, -3.0], [-1.0, -0.5]
        self.assertAlmostEqual(policy_loss(a, la, lb), -((1.0 * -3.0) + (-1.0 * -3.5)) / 2)
        with self.assertRaises(ValueError):
            policy_loss(a, la, lb[:1])


class TestGuards(unittest.TestCase):
    # D010 T026 W027
    def test_bad_inputs_refused(self):
        from returns import cost_fractions, team_return
        for call in (lambda: advantages([]), lambda: policy_loss([], [], []),
                     lambda: cost_fractions(1, 0, {}, 5), lambda: cost_fractions(1, 10, {}, 0),
                     lambda: team_return(True, 0, 0, 1.2, 0), lambda: team_return(True, 0, 0, 0.5, -0.1)):
            with self.assertRaises(ValueError):
                call()
        self.assertAlmostEqual(team_return(False, 0, 0, 0.0, 0.5), -0.125)


if __name__ == "__main__":
    unittest.main()
