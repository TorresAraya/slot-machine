from dataclasses import asdict

from flask import Flask, jsonify, render_template, request

from slot_engine import (
    FIXED_LINES,
    FLEX_LINES,
    GRID_COLS,
    GRID_ROWS,
    JACKPOT_BASE_POOL,
    NUM_LINES,
    SYMBOLS,
)
from slot_engine.engine import SlotEngine

app = Flask(__name__)
engine = SlotEngine()

MAX_BET_PER_LINE = 500
STARTING_BALANCE = 1000
CURRENCY_NAME = "Doblones"
CURRENCY_SYMBOL = "\U0001FA99"  # 🪙


def public_symbols():
    return [{"key": s.key, "emoji": s.emoji} for s in SYMBOLS]


def build_paytable():
    """One representative example shape per line type, for the paytable UI."""

    def to_grid(cells):
        grid = [[False] * GRID_COLS for _ in range(GRID_ROWS)]
        for r, c in cells:
            grid[r][c] = True
        return grid

    lines = []
    for name, windows, multiplier in FLEX_LINES:
        lines.append({
            "name": name,
            "multiplier": multiplier,
            "grid": to_grid(windows[0]),
            "flexible": True,
        })
    for name, cells, multiplier in FIXED_LINES:
        lines.append({
            "name": name,
            "multiplier": multiplier,
            "grid": to_grid(cells),
            "flexible": False,
        })
    return lines


@app.route("/")
def index():
    return render_template(
        "index.html",
        symbols=public_symbols(),
        paytable=build_paytable(),
        grid_rows=GRID_ROWS,
        grid_cols=GRID_COLS,
        num_lines=NUM_LINES,
        jackpot_base=JACKPOT_BASE_POOL,
        starting_balance=STARTING_BALANCE,
        currency_name=CURRENCY_NAME,
        currency_symbol=CURRENCY_SYMBOL,
        max_bet_per_line=MAX_BET_PER_LINE,
    )


@app.route("/api/spin", methods=["POST"])
def spin():
    data = request.get_json(silent=True) or {}

    try:
        bet_per_line = int(data.get("bet_per_line"))
    except (TypeError, ValueError):
        return jsonify(error="bet_per_line debe ser un entero"), 400

    if not (1 <= bet_per_line <= MAX_BET_PER_LINE):
        return jsonify(error=f"bet_per_line debe estar entre 1 y {MAX_BET_PER_LINE}"), 400

    try:
        jackpot_pool = float(data.get("jackpot_pool", JACKPOT_BASE_POOL))
    except (TypeError, ValueError):
        return jsonify(error="jackpot_pool debe ser numerico"), 400

    result = engine.spin(bet_per_line=bet_per_line, jackpot_pool=jackpot_pool)

    payload = asdict(result)
    symbol_emoji = {s.key: s.emoji for s in SYMBOLS}
    payload["grid"] = [[symbol_emoji[key] for key in row] for row in result.grid]
    for win in payload["line_wins"]:
        win["symbol"] = symbol_emoji[win["symbol"]]

    return jsonify(payload)


if __name__ == "__main__":
    app.run(debug=True)
