"""Core spin logic for the slot machine. Pure Python, no web framework
dependency, so it can be unit tested and reused independently of Flask.
"""

import random
from dataclasses import dataclass

from .paytable import (
    FIXED_LINES,
    FLEX_LINES,
    GRID_COLS,
    GRID_ROWS,
    JACKPOT_BASE_POOL,
    JACKPOT_CONTRIBUTION_RATE,
    JACKPOT_ELIGIBLE_CATEGORIES,
    JACKPOT_KEY,
    NUM_LINES,
    SYMBOLS,
)

_WEIGHTED_KEYS = [s.key for s in SYMBOLS]
_WEIGHTS = [s.weight for s in SYMBOLS]


@dataclass
class LineWin:
    name: str
    cells: list[tuple[int, int]]
    symbol: str
    amount: float
    is_jackpot: bool = False


@dataclass
class SpinResult:
    grid: list[list[str]]
    line_wins: list[LineWin]
    total_win: float
    bet_per_line: int
    total_bet: int
    jackpot_won: bool
    jackpot_pool: float
    jackpot_contribution: float


class SlotEngine:
    """Stateless-per-call game engine.

    The engine never stores balance or jackpot itself -- the caller
    (the Flask API, backed by the browser's localStorage) passes in the
    current jackpot pool on every spin and receives the updated value
    back, since this project has no server-side database.
    """

    def __init__(self, rng: random.Random | None = None):
        self._rng = rng or random.Random()

    def _draw_symbol(self) -> str:
        return self._rng.choices(_WEIGHTED_KEYS, weights=_WEIGHTS, k=1)[0]

    def _generate_grid(self) -> list[list[str]]:
        return [
            [self._draw_symbol() for _ in range(GRID_COLS)]
            for _ in range(GRID_ROWS)
        ]

    def _evaluate(self, grid: list[list[str]], bet_per_line: int) -> list[LineWin]:
        wins: list[LineWin] = []

        for name, windows, multiplier in FLEX_LINES:
            for cells in windows:
                symbols_here = [grid[r][c] for r, c in cells]
                if len(set(symbols_here)) != 1:
                    continue
                symbol = symbols_here[0]
                if symbol == JACKPOT_KEY and name in JACKPOT_ELIGIBLE_CATEGORIES:
                    wins.append(LineWin(name, cells, symbol, amount=0, is_jackpot=True))
                else:
                    wins.append(LineWin(name, cells, symbol, amount=bet_per_line * multiplier))

        for name, cells, multiplier in FIXED_LINES:
            symbols_here = [grid[r][c] for r, c in cells]
            if len(set(symbols_here)) == 1:
                symbol = symbols_here[0]
                wins.append(LineWin(name, cells, symbol, amount=bet_per_line * multiplier))

        return wins

    def spin(self, bet_per_line: int, jackpot_pool: float | None = None) -> SpinResult:
        if bet_per_line <= 0:
            raise ValueError("bet_per_line must be positive")

        jackpot_pool = JACKPOT_BASE_POOL if jackpot_pool is None else jackpot_pool

        grid = self._generate_grid()
        wins = self._evaluate(grid, bet_per_line)

        total_bet = bet_per_line * NUM_LINES
        contribution = round(total_bet * JACKPOT_CONTRIBUTION_RATE, 2)
        new_jackpot = round(jackpot_pool + contribution, 2)

        jackpot_wins = [w for w in wins if w.is_jackpot]
        jackpot_won = len(jackpot_wins) > 0
        normal_win = sum(w.amount for w in wins if not w.is_jackpot)

        if jackpot_won:
            for w in jackpot_wins:
                w.amount = new_jackpot  # shown per matched line, paid once below
            total_win = normal_win + new_jackpot
            new_jackpot = JACKPOT_BASE_POOL
        else:
            total_win = normal_win

        return SpinResult(
            grid=grid,
            line_wins=wins,
            total_win=total_win,
            bet_per_line=bet_per_line,
            total_bet=total_bet,
            jackpot_won=jackpot_won,
            jackpot_pool=new_jackpot,
            jackpot_contribution=contribution,
        )
