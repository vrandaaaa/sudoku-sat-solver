# Sudoku SAT Solver (Pure Python DPLL)

A beginner-friendly Boolean Satisfiability (**SAT**) solver built from scratch in pure Python using the **DPLL algorithm**, paired with a **9×9 Sudoku encoder** and a clean **Flask web app**.

## Features
- **Pure Python DPLL SAT Solver** (`sat_solver.py`) with Unit Propagation, Pure Literal Elimination, and Shortest-Clause Branching.
- **Sudoku-to-SAT Encoder** (`sudoku_encoder.py`) that converts any 9×9 Sudoku into CNF clauses (729 variables) and decodes the solution.
- **Interactive Web UI** (`app.py` + `templates/index.html`) ready to deploy to Render or Railway.
- **Automated Unit Tests** (`tests/test_sat_solver.py`).

## Run Locally
```bash
pip install -r requirements.txt
python app.py
```
Then open `http://127.0.0.1:5000` in your browser.

## Run Tests
```bash
python -m unittest discover -s tests -v
```
