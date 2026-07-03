"""Core spin logic for the slot machine. Pure Python, no web framework
dependency, so it can be unit tested and reused independently of Flask.
"""

import random
from dataclasses import dataclass, field

from .paytable import (
    JACKPOT_BASE_POOL,
    JACKPOT_CONTRIBUTION_RATE,
    JACKPOT_KEY,
    PAYLINES,
    SYMBOLS,
    SYMBOLS_BY_KEY,
)

GRID_ROWS = 3
GRID_COLS = 3
NUM_LINES = len(PAYLINES)

_WEIGHTED_KEYS = [s.key for s in SYMBOLS]
_WEIGHTS = [s.weight for s in SYMBOLS]


@dataclass
class LineWin:
    line_index: int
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

    def _evaluate_lines(self, grid: list[list[str]], bet_per_line: int) -> list[LineWin]:
        wins: list[LineWin] = []
        for index, line in enumerate(PAYLINES):
            symbols = [grid[r][c] for r, c in line]
            if symbols[0] == symbols[1] == symbols[2]:
                key = symbols[0]
                if key == JACKPOT_KEY:
                    wins.append(LineWin(index, key, amount=0, is_jackpot=True))
                else:
                    multiplier = SYMBOLS_BY_KEY[key].multiplier
                    wins.append(LineWin(index, key, amount=bet_per_line * multiplier))
        return wins

    def spin(self, bet_per_line: int, jackpot_pool: float | None = None) -> SpinResult:
        if bet_per_line <= 0:
            raise ValueError("bet_per_line must be positive")

        jackpot_pool = JACKPOT_BASE_POOL if jackpot_pool is None else jackpot_pool

        grid = self._generate_grid()
        line_wins = self._evaluate_lines(grid, bet_per_line)

        total_bet = bet_per_line * NUM_LINES
        contribution = round(total_bet * JACKPOT_CONTRIBUTION_RATE, 2)
        new_jackpot = round(jackpot_pool + contribution, 2)

        jackpot_won = any(w.is_jackpot for w in line_wins)
        jackpot_amount = 0.0
        if jackpot_won:
            jackpot_amount = new_jackpot
            for w in line_wins:
                if w.is_jackpot:
                    w.amount = jackpot_amount
            new_jackpot = JACKPOT_BASE_POOL

        total_win = sum(w.amount for w in line_wins)

        return SpinResult(
            grid=grid,
            line_wins=line_wins,
            total_win=total_win,
            bet_per_line=bet_per_line,
            total_bet=total_bet,
            jackpot_won=jackpot_won,
            jackpot_pool=new_jackpot,
            jackpot_contribution=contribution,
        )
