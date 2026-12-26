"""
sudoku_encoder.py - Encodes a 9x9 Sudoku puzzle into CNF clauses for our SAT solver.

Variable encoding:
Each cell (row r, col c) with digit d (where r, c, d are in 1..9) is mapped to a unique
positive integer variable ID from 1 to 729:
    var(r, c, d) = 81 * (r - 1) + 9 * (c - 1) + d
"""

from typing import Dict, List, Optional, Tuple
from sat_solver import DPLLSolver


def var_id(r: int, c: int, d: int) -> int:
    """Convert (row, col, digit) in 1..9 to unique SAT variable ID (1..729)."""
    return 81 * (r - 1) + 9 * (c - 1) + d


def encode_sudoku(board: List[List[int]]) -> List[List[int]]:
    """
    Convert a 9x9 Sudoku board (0 = empty cell, 1-9 = given clue)
    into a list of CNF clauses.
    """
    if len(board) != 9 or any(len(row) != 9 for row in board):
        raise ValueError("Board must be a 9x9 grid.")

    clauses: List[List[int]] = []

    # 1. Each cell contains at least one digit (1..9)
    for r in range(1, 10):
        for c in range(1, 10):
            clauses.append([var_id(r, c, d) for d in range(1, 10)])

    # 2. Each cell contains at most one digit
    for r in range(1, 10):
        for c in range(1, 10):
            for d1 in range(1, 10):
                for d2 in range(d1 + 1, 10):
                    clauses.append([-var_id(r, c, d1), -var_id(r, c, d2)])

    # 3. Each digit appears at most once in every row
    for r in range(1, 10):
        for d in range(1, 10):
            for c1 in range(1, 10):
                for c2 in range(c1 + 1, 10):
                    clauses.append([-var_id(r, c1, d), -var_id(r, c2, d)])

    # 4. Each digit appears at most once in every column
    for c in range(1, 10):
        for d in range(1, 10):
            for r1 in range(1, 10):
                for r2 in range(r1 + 1, 10):
                    clauses.append([-var_id(r1, c, d), -var_id(r2, c, d)])

    # 5. Each digit appears at most once in every 3x3 subgrid
    for box_r in range(0, 3):
        for box_c in range(0, 3):
            for d in range(1, 10):
                cells = [
                    (3 * box_r + r, 3 * box_c + c)
                    for r in range(1, 4)
                    for c in range(1, 4)
                ]
                for i in range(len(cells)):
                    for j in range(i + 1, len(cells)):
                        r1, c1 = cells[i]
                        r2, c2 = cells[j]
                        clauses.append([-var_id(r1, c1, d), -var_id(r2, c2, d)])

    # 6. Encode the given clues as unit clauses
    for r in range(9):
        for c in range(9):
            val = board[r][c]
            if not (0 <= val <= 9):
                raise ValueError(f"Invalid digit {val} at ({r+1}, {c+1}). Must be 0-9.")
            if val != 0:
                clauses.append([var_id(r + 1, c + 1, val)])

    return clauses


def decode_solution(assignment: Dict[int, bool]) -> List[List[int]]:
    """Decode SAT solver boolean assignment back into a 9x9 Sudoku grid."""
    grid = [[0 for _ in range(9)] for _ in range(9)]
    for r in range(1, 10):
        for c in range(1, 10):
            for d in range(1, 10):
                if assignment.get(var_id(r, c, d), False):
                    grid[r - 1][c - 1] = d
                    break
    return grid


def solve_sudoku(
    board: List[List[int]]
) -> Tuple[bool, Optional[List[List[int]]], Dict[str, int]]:
    """High-level helper to solve a 9x9 Sudoku using DPLLSolver."""
    clauses = encode_sudoku(board)
    solver = DPLLSolver(clauses, num_vars=729)
    sat, model = solver.solve()
    stats = solver.get_stats()
    if sat and model is not None:
        return True, decode_solution(model), stats
    return False, None, stats
