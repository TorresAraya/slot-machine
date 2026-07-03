"""Symbol and payline definitions for the slot machine.

Grid is 3 rows x 5 columns. 15 distinct emoji symbols are split into four
rarity tiers (rarer symbols are drawn less often). Unlike a classic slot
where the symbol determines the payout, here the *line shape* determines
the multiplier: landing N identical symbols in one of the recognized
shapes pays bet_per_line * that shape's multiplier. Multipliers are
calibrated to the real probability of each shape occurring (see
tests/test_engine.py and the design notes in README.md).

Two kinds of lines:
- "flexible" lines (HOR, VERT, DIAG, HOR-L, HOR-XL) are detected anywhere
  they fit on the grid -- e.g. HOR matches 3-in-a-row in any of the 3 rows,
  at any starting column.
- "fixed" lines (ZIG, ZAG, ABOVE, BELOW, EYE) are a single specific set of
  cells that must all show the same symbol.

The jackpot symbol (7's) never pays its line's normal multiplier; landing
it on a HOR, VERT or DIAG line instead wins the whole progressive pool.
"""

from dataclasses import dataclass

GRID_ROWS = 3
GRID_COLS = 5

JACKPOT_KEY = "seven"


@dataclass(frozen=True)
class Symbol:
    key: str
    emoji: str
    weight: int


SYMBOLS: list[Symbol] = [
    # Common (weight 18 each)
    Symbol("cherry", "\U0001F352", 18),
    Symbol("lemon", "\U0001F34B", 18),
    Symbol("orange", "\U0001F34A", 18),
    Symbol("grapes", "\U0001F347", 18),
    Symbol("bell", "\U0001F514", 18),
    # Mid (weight 9 each)
    Symbol("clover", "\U0001F340", 9),
    Symbol("fire", "\U0001F525", 9),
    Symbol("star", "⭐", 9),
    Symbol("watermelon", "\U0001F349", 9),
    Symbol("dice", "\U0001F3B2", 9),
    # Rare (weight 3 each)
    Symbol("gem", "\U0001F48E", 3),
    Symbol("crown", "\U0001F451", 3),
    Symbol("rainbow", "\U0001F308", 3),
    Symbol("money", "\U0001F4B0", 3),
    # Jackpot (weight 1)
    Symbol(JACKPOT_KEY, "7️⃣", 1),
]

SYMBOLS_BY_KEY: dict[str, Symbol] = {s.key: s for s in SYMBOLS}


def _hor_windows(length: int) -> list[list[tuple[int, int]]]:
    """Every contiguous horizontal run of `length` cells, any row."""
    return [
        [(r, c + i) for i in range(length)]
        for r in range(GRID_ROWS)
        for c in range(GRID_COLS - length + 1)
    ]


def _vert_windows() -> list[list[tuple[int, int]]]:
    """Every full column (top to bottom), any column."""
    return [[(r, c) for r in range(GRID_ROWS)] for c in range(GRID_COLS)]


def _diag_windows() -> list[list[tuple[int, int]]]:
    """Every down-right ("\\") diagonal of length 3. Single direction only."""
    return [
        [(i, c + i) for i in range(GRID_ROWS)]
        for c in range(GRID_COLS - GRID_ROWS + 1)
    ]


# Flexible lines: (name, candidate windows, multiplier). A window matches
# when every cell in it shows the same symbol.
FLEX_LINES: list[tuple[str, list[list[tuple[int, int]]], float]] = [
    ("HOR", _hor_windows(3), 3),
    ("VERT", _vert_windows(), 4),
    ("DIAG", _diag_windows(), 5),
    ("HOR-L", _hor_windows(4), 8),
    ("HOR-XL", _hor_windows(5), 15),
]

# Categories eligible to trigger the jackpot when the matched symbol is
# the jackpot symbol, instead of paying their normal multiplier.
JACKPOT_ELIGIBLE_CATEGORIES = {"HOR", "VERT", "DIAG"}

# Fixed lines: (name, cells, multiplier). A single specific shape on the grid.
FIXED_LINES: list[tuple[str, list[tuple[int, int]], float]] = [
    ("ZIG", [(2, 0), (1, 1), (0, 2), (1, 3), (2, 4)], 25),
    ("ZAG", [(0, 0), (1, 1), (2, 2), (1, 3), (0, 4)], 25),
    ("ABOVE", [(0, 2), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2), (2, 3), (2, 4)], 80),
    ("BELOW", [(2, 2), (1, 1), (1, 2), (1, 3), (0, 0), (0, 1), (0, 2), (0, 3), (0, 4)], 80),
    ("EYE", [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3)], 100),
]

NUM_LINES = len(FLEX_LINES) + len(FIXED_LINES)  # 11, used for total bet sizing

JACKPOT_BASE_POOL = 500.0
JACKPOT_CONTRIBUTION_RATE = 0.02
