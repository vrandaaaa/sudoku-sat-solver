"""
Automated unit tests for the DPLL SAT Solver and Sudoku Encoder.
Run with: python -m unittest discover -s tests -v
"""

import unittest
from sat_solver import DPLLSolver
from sudoku_encoder import solve_sudoku


def is_valid_sudoku(grid):
    target = set(range(1, 10))
    for i in range(9):
        if set(grid[i]) != target:
            return False
        if {grid[r][i] for r in range(9)} != target:
            return False
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            box = {grid[br + r][bc + c] for r in range(3) for c in range(3)}
            if box != target:
                return False
    return True


class TestDPLLSolver(unittest.TestCase):
    def test_simple_sat(self):
        # (x1 OR x2) AND (-x1 OR x2) AND (-x2 OR x3)
        clauses = [[1, 2], [-1, 2], [-2, 3]]
        sat, model = DPLLSolver(clauses).solve()
        self.assertTrue(sat)
        self.assertTrue(model[2])
        self.assertTrue(model[3])

    def test_simple_unsat(self):
        # (x1) AND (-x1)
        clauses = [[1], [-1]]
        sat, model = DPLLSolver(clauses).solve()
        self.assertFalse(sat)
        self.assertIsNone(model)

    def test_pigeonhole_unsat(self):
        # 3 pigeons in 2 holes -> UNSAT
        # Variables: p(i, j) where i in 1..3 (pigeon), j in 1..2 (hole)
        def p(i, j): return (i - 1) * 2 + j
        clauses = [
            [p(1, 1), p(1, 2)],
            [p(2, 1), p(2, 2)],
            [p(3, 1), p(3, 2)],
            [-p(1, 1), -p(2, 1)], [-p(1, 1), -p(3, 1)], [-p(2, 1), -p(3, 1)],
            [-p(1, 2), -p(2, 2)], [-p(1, 2), -p(3, 2)], [-p(2, 2), -p(3, 2)],
        ]
        sat, _ = DPLLSolver(clauses, num_vars=6).solve()
        self.assertFalse(sat)

    def test_sudoku_solvable(self):
        board = [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9],
        ]
        sat, solution, stats = solve_sudoku(board)
        self.assertTrue(sat)
        self.assertTrue(is_valid_sudoku(solution))
        self.assertEqual(stats["variables"], 729)

    def test_sudoku_unsat(self):
        # Conflict: two 5s in row 1
        board = [[0] * 9 for _ in range(9)]
        board[0][0] = 5
        board[0][1] = 5
        sat, solution, _ = solve_sudoku(board)
        self.assertFalse(sat)
        self.assertIsNone(solution)

    def test_invalid_board_raises(self):
        with self.assertRaises(ValueError):
            solve_sudoku([[0] * 3 for _ in range(3)])


if __name__ == "__main__":
    unittest.main()
