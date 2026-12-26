"""
sat_solver.py - A clean, beginner-friendly Pure Python DPLL SAT Solver.

Supports:
- Conjunctive Normal Form (CNF) formulas represented as a list of clauses.
- Each clause is a list of non-zero integers (literals):
    * Positive integer k  means variable k is True
    * Negative integer -k means variable k is False
- Unit Propagation & Pure Literal Elimination for fast solving.
- Step-by-step statistics (decisions, propagations, backtracks).
"""

from typing import Dict, List, Optional, Tuple


class DPLLSolver:
    """DPLL-based Boolean Satisfiability (SAT) solver."""

    def __init__(self, clauses: List[List[int]], num_vars: int = 0):
        self.original_clauses = [list(c) for c in clauses]
        if num_vars == 0 and clauses:
            num_vars = max(abs(lit) for c in clauses for lit in c)
        self.num_vars = num_vars
        self.decisions = 0
        self.propagations = 0
        self.backtracks = 0

    def solve(self) -> Tuple[bool, Optional[Dict[int, bool]]]:
        """
        Solve the CNF formula.
        Returns:
            (True, assignment_dict) if satisfiable (SAT)
            (False, None) if unsatisfiable (UNSAT)
        """
        self.decisions = 0
        self.propagations = 0
        self.backtracks = 0
        result = self._dpll(self.original_clauses, {})
        if result is not None:
            # Fill in any unassigned "don't care" variables as False
            for v in range(1, self.num_vars + 1):
                if v not in result:
                    result[v] = False
            return True, result
        return False, None

    def _unit_propagate(
        self, clauses: List[List[int]], assignment: Dict[int, bool]
    ) -> Tuple[Optional[List[List[int]]], Dict[int, bool]]:
        """Repeatedly assign forced literals from single-literal (unit) clauses."""
        assignment = dict(assignment)
        changed = True

        while changed:
            changed = False
            unit_lit = None
            for clause in clauses:
                if len(clause) == 0:
                    return None, assignment  # Conflict! Empty clause.
                if len(clause) == 1:
                    unit_lit = clause[0]
                    break

            if unit_lit is not None:
                var = abs(unit_lit)
                val = unit_lit > 0
                if var in assignment:
                    if assignment[var] != val:
                        return None, assignment  # Conflict!
                    continue
                assignment[var] = val
                self.propagations += 1
                clauses = self._simplify(clauses, unit_lit)
                if clauses is None:
                    return None, assignment
                changed = True

        return clauses, assignment

    def _pure_literal_eliminate(
        self, clauses: List[List[int]], assignment: Dict[int, bool]
    ) -> Tuple[List[List[int]], Dict[int, bool]]:
        """Assign variables that appear with only one polarity (all + or all -)."""
        assignment = dict(assignment)
        counts = set()
        for clause in clauses:
            for lit in clause:
                counts.add(lit)

        pure_lits = [lit for lit in counts if -lit not in counts]
        for lit in pure_lits:
            var = abs(lit)
            if var not in assignment:
                assignment[var] = lit > 0
                clauses = [c for c in clauses if lit not in c]
        return clauses, assignment

    def _simplify(
        self, clauses: List[List[int]], lit: int
    ) -> Optional[List[List[int]]]:
        """Simplify CNF assuming `lit` is True."""
        new_clauses = []
        for clause in clauses:
            if lit in clause:
                continue  # Clause is already satisfied
            if -lit in clause:
                reduced = [l for l in clause if l != -lit]
                if not reduced:
                    return None  # Conflict! Empty clause
                new_clauses.append(reduced)
            else:
                new_clauses.append(clause)
        return new_clauses

    def _choose_literal(self, clauses: List[List[int]]) -> int:
        """
        Smart branching heuristic (improved after testing!):
        Pick a literal from the shortest clause (MOM-like heuristic)
        to trigger unit propagation faster and reduce backtracking.
        """
        shortest = min(clauses, key=len)
        return shortest[0]

    def _dpll(
        self, clauses: List[List[int]], assignment: Dict[int, bool]
    ) -> Optional[Dict[int, bool]]:
        # 1. Unit propagation
        clauses, assignment = self._unit_propagate(clauses, assignment)
        if clauses is None:
            return None

        # 2. Pure literal elimination
        clauses, assignment = self._pure_literal_eliminate(clauses, assignment)

        # 3. Base case: all clauses satisfied!
        if not clauses:
            return assignment

        # 4. Choose an unassigned variable and branch
        lit = self._choose_literal(clauses)
        self.decisions += 1

        # Try lit = True
        branch1 = self._simplify(clauses, lit)
        if branch1 is not None:
            assign1 = dict(assignment)
            assign1[abs(lit)] = lit > 0
            res = self._dpll(branch1, assign1)
            if res is not None:
                return res

        # Backtrack and try lit = False (-lit)
        self.backtracks += 1
        branch2 = self._simplify(clauses, -lit)
        if branch2 is not None:
            assign2 = dict(assignment)
            assign2[abs(lit)] = lit < 0
            res = self._dpll(branch2, assign2)
            if res is not None:
                return res

        return None

    def get_stats(self) -> Dict[str, int]:
        """Return solver performance statistics."""
        return {
            "variables": self.num_vars,
            "clauses": len(self.original_clauses),
            "decisions": self.decisions,
            "propagations": self.propagations,
            "backtracks": self.backtracks,
        }
