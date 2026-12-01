import unittest
from src.design import latin_hypercube_design

class TestLHS(unittest.TestCase):
    def test_bounds_and_shape(self):
        df = latin_hypercube_design(["a", "b"], [1, 10], [2, 20], 12, seed=7)
        self.assertEqual(df.shape, (12, 3))
        self.assertTrue(df["a"].between(1, 2).all())
        self.assertTrue(df["b"].between(10, 20).all())

if __name__ == "__main__":
    unittest.main()
