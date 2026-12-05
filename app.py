
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__)

WINNING_LINES = [
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6)
]


@app.route("/")
def index():
    return send_from_directory(app.root_path, "tic.html")


def check_winner(board):
    for a, b, c in WINNING_LINES:
        if board[a] in ("X", "O") and board[a] == board[b] == board[c]:
            return board[a]

    if all(cell in ("X", "O") for cell in board):
        return "Draw"

    return None


def get_winning_line(board):
    for a, b, c in WINNING_LINES:
        if board[a] in ("X", "O") and board[a] == board[b] == board[c]:
            return [a, b, c]

    return None


def computer_move(board):
    for a, b, c in WINNING_LINES:
        line = [board[a], board[b], board[c]]

        if line.count("X") == 2 and line.count(None) == 1:
            return (a, b, c)[line.index(None)]

    for i, cell in enumerate(board):
        if cell is None:
            return i

    return None


@app.route("/move", methods=["POST"])
def move():
    data = request.get_json(force=True)
    board = data.get("board", [None] * 9)
    choice = data.get("choice")

    if isinstance(choice, int) and 0 <= choice <= 8 and board[choice] is None:
        board[choice] = "X"
    else:
        return jsonify({"error": "Invalid move"}), 400

    winner = check_winner(board)
    comp_idx = None
    reason = None

    if winner is None:
        comp_idx = computer_move(board)

        if comp_idx is not None:
            board[comp_idx] = "O"
            reason = "Computer selected an available square"

        winner = check_winner(board)

    winning_line = get_winning_line(board)

    return jsonify({
        "board": board,
        "computerMove": comp_idx,
        "winner": winner,
        "winningLine": winning_line,
        "reason": reason
    })

if __name__ == "__main__":
    app.run(debug=True, port=5001)