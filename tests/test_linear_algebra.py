"""Normal, edge, and NumPy validation tests for the from-scratch math engine."""

import unittest

import numpy as np

from math_engine.linear_algebra import determinant, matrix_rank, null_space_basis, solve_linear_system


class DeterminantTests(unittest.TestCase):
    def test_normal_two_by_two(self):
        self.assertAlmostEqual(determinant([[1, 2], [3, 4]]), -2.0)

    def test_singular_and_empty_edge_cases(self):
        self.assertEqual(determinant([[1, 2], [2, 4]]), 0.0)
        self.assertEqual(determinant([]), 1.0)
        with self.assertRaises(ValueError):
            determinant([[1, 2, 3], [4, 5, 6]])

    def test_matches_numpy(self):
        matrix = [[2.0, -1.0, 3.0], [4.0, 2.0, 1.0], [-2.0, 5.0, 7.0]]
        self.assertAlmostEqual(determinant(matrix), float(np.linalg.det(np.array(matrix))), places=8)


class RankTests(unittest.TestCase):
    def test_normal_rank(self):
        self.assertEqual(matrix_rank([[1, 2, 3], [2, 4, 6], [0, 1, 1]]), 2)

    def test_zero_and_empty_edge_cases(self):
        self.assertEqual(matrix_rank([[0, 0], [0, 0]]), 0)
        self.assertEqual(matrix_rank([], ncols=3), 0)

    def test_matches_numpy(self):
        matrix = [[1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [0.0, 1.0, 1.0], [4.0, 8.0, 12.0]]
        self.assertEqual(matrix_rank(matrix), int(np.linalg.matrix_rank(np.array(matrix))))


class GaussianEliminationTests(unittest.TestCase):
    def test_unique_solution(self):
        result = solve_linear_system([[2, 1], [1, -1]], [5, 1])
        self.assertEqual(result.status, "unique")
        self.assertAlmostEqual(result.values[0], 2.0)
        self.assertAlmostEqual(result.values[1], 1.0)

    def test_infinite_and_inconsistent_edge_cases(self):
        many = solve_linear_system([[1, 1], [2, 2]], [2, 4])
        impossible = solve_linear_system([[1, 1], [2, 2]], [2, 5])
        self.assertEqual(many.status, "infinite")
        self.assertEqual(many.rank, 1)
        self.assertEqual(impossible.status, "inconsistent")

    def test_matches_numpy_solve(self):
        matrix = [[3.0, 2.0, -1.0], [2.0, -2.0, 4.0], [-1.0, .5, -1.0]]
        rhs = [1.0, -2.0, 0.0]
        result = solve_linear_system(matrix, rhs)
        expected = np.linalg.solve(np.array(matrix), np.array(rhs))
        self.assertEqual(result.status, "unique")
        for actual, reference in zip(result.values, expected):
            self.assertAlmostEqual(actual, float(reference), places=8)


class NullSpaceTests(unittest.TestCase):
    def test_returns_basis_for_homogeneous_solutions(self):
        matrix = [[1, 2, 3], [2, 4, 6]]
        basis = null_space_basis(matrix)
        self.assertEqual(len(basis), 2)
        for vector in basis:
            for row in matrix:
                self.assertAlmostEqual(sum(a * b for a, b in zip(row, vector)), 0.0)

    def test_full_rank_has_no_free_vectors(self):
        self.assertEqual(null_space_basis([[1, 0], [0, 1]]), ())

    def test_nullity_matches_numpy(self):
        matrix = np.array([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0]])
        basis = null_space_basis(matrix.tolist())
        self.assertEqual(len(basis), matrix.shape[1] - int(np.linalg.matrix_rank(matrix)))


if __name__ == "__main__":
    unittest.main()
