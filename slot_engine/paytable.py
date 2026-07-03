"""Symbol definitions and payout table for the slot machine.

15 distinct emoji symbols split into four rarity tiers. Rarer symbols are
drawn less often (lower weight) and pay out more. The jackpot symbol pays
no fixed multiplier -- landing three of it on a payline wins the whole
progressive jackpot pool instead.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Symbol:
    key: str
    emoji: str
    weight: int
    multiplier: float | None  # None means "pays the jackpot pool"


JACKPOT_KEY = "seven"

SYMBOLS: list[Symbol] = [
    # Common (weight 18 each)
    Symbol("cherry", "\U0001F352", 18, 2),
    Symbol("lemon", "\U0001F34B", 18, 2),
    Symbol("orange", "\U0001F34A", 18, 3),
    Symbol("grapes", "\U0001F347", 18, 3),
    Symbol("bell", "\U0001F514", 18, 4),
    # Mid (weight 9 each)
    Symbol("clover", "\U0001F340", 9, 6),
    Symbol("fire", "\U0001F525", 9, 6),
    Symbol("star", "⭐", 9, 8),
    Symbol("watermelon", "\U0001F349", 9, 8),
    Symbol("dice", "\U0001F3B2", 9, 10),
    # Rare (weight 3 each)
    Symbol("gem", "\U0001F48E", 3, 20),
    Symbol("crown", "\U0001F451", 3, 25),
    Symbol("rainbow", "\U0001F308", 3, 30),
    Symbol("money", "\U0001F4B0", 3, 40),
    # Jackpot (weight 1)
    Symbol(JACKPOT_KEY, "7️⃣", 1, None),
]

SYMBOLS_BY_KEY: dict[str, Symbol] = {s.key: s for s in SYMBOLS}

# Payline coordinates as (row, col) triples over a 3x3 grid.
PAYLINES: list[list[tuple[int, int]]] = [
    [(0, 0), (0, 1), (0, 2)],  # top row
    [(1, 0), (1, 1), (1, 2)],  # middle row
    [(2, 0), (2, 1), (2, 2)],  # bottom row
    [(0, 0), (1, 1), (2, 2)],  # diagonal \
    [(0, 2), (1, 1), (2, 0)],  # diagonal /
]

JACKPOT_BASE_POOL = 500.0
JACKPOT_CONTRIBUTION_RATE = 0.02
