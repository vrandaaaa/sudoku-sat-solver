"""
app.py - Simple Flask Web Interface for the Sudoku SAT Solver.
Run locally:  python app.py
Open browser: http://127.0.0.1:5000
"""

from flask import Flask, jsonify, render_template, request
from sudoku_encoder import solve_sudoku

app = Flask(__name__)

DEFAULT_PUZZLE = [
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


@app.route("/")
def index():
    return render_template("index.html", default_puzzle=DEFAULT_PUZZLE)


@app.route("/solve", methods=["POST"])
def solve():
    data = request.get_json(silent=True)
    if not data or "board" not in data:
        return jsonify({"error": "Missing 'board' in JSON request."}), 400

    board = data["board"]
    try:
        sat, solution, stats = solve_sudoku(board)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    if sat:
        return jsonify({"status": "SAT", "solution": solution, "stats": stats})
    return jsonify({"status": "UNSAT", "solution": None, "stats": stats})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
