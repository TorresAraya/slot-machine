import random

import pytest

from slot_engine import JACKPOT_BASE_POOL, JACKPOT_KEY, SYMBOLS, SYMBOLS_BY_KEY
from slot_engine.engine import SlotEngine


def make_engine():
    return SlotEngine(rng=random.Random(1))


def force_grid(engine, grid):
    engine._generate_grid = lambda: grid


def test_symbols_are_unique_and_have_positive_weight():
    keys = [s.key for s in SYMBOLS]
    assert len(keys) == 15
    assert len(set(keys)) == 15
    assert all(s.weight > 0 for s in SYMBOLS)


def test_no_win_still_contributes_to_jackpot():
    engine = make_engine()
    force_grid(engine, [
        ["cherry", "lemon", "orange"],
        ["grapes", "bell", "clover"],
        ["fire", "star", "watermelon"],
    ])
    result = engine.spin(bet_per_line=10, jackpot_pool=500.0)

    assert result.total_win == 0
    assert result.line_wins == []
    assert result.jackpot_won is False
    # total_bet = 10 * 5 lines = 50, contribution = 2% = 1.0
    assert result.jackpot_contribution == 1.0
    assert result.jackpot_pool == 501.0


def test_top_row_win_pays_bet_times_multiplier():
    engine = make_engine()
    force_grid(engine, [
        ["cherry", "cherry", "cherry"],
        ["grapes", "bell", "clover"],
        ["fire", "star", "watermelon"],
    ])
    result = engine.spin(bet_per_line=10, jackpot_pool=500.0)

    cherry_multiplier = SYMBOLS_BY_KEY["cherry"].multiplier
    assert result.total_win == 10 * cherry_multiplier
    assert len(result.line_wins) == 1
    assert result.line_wins[0].symbol == "cherry"
    assert result.jackpot_won is False


def test_multiple_paylines_can_win_simultaneously():
    engine = make_engine()
    # Top row all "gem", diagonal (0,0),(1,1),(2,2) also all "gem" since
    # grid[0][0] is gem and we set the diagonal cells to gem too.
    force_grid(engine, [
        ["gem", "gem", "gem"],
        ["lemon", "gem", "orange"],
        ["grapes", "bell", "gem"],
    ])
    result = engine.spin(bet_per_line=5, jackpot_pool=500.0)

    gem_multiplier = SYMBOLS_BY_KEY["gem"].multiplier
    assert len(result.line_wins) == 2  # top row + diagonal \
    assert result.total_win == 2 * (5 * gem_multiplier)


def test_jackpot_symbol_wins_whole_pool_and_resets():
    engine = make_engine()
    force_grid(engine, [
        [JACKPOT_KEY, JACKPOT_KEY, JACKPOT_KEY],
        ["lemon", "orange", "grapes"],
        ["bell", "clover", "fire"],
    ])
    result = engine.spin(bet_per_line=10, jackpot_pool=750.0)

    # pool grows by contribution before being won
    won_amount = 750.0 + round(10 * 5 * 0.02, 2)
    assert result.jackpot_won is True
    assert result.total_win == won_amount
    assert result.jackpot_pool == JACKPOT_BASE_POOL


def test_defaults_to_base_pool_when_none_given():
    engine = make_engine()
    force_grid(engine, [
        ["cherry", "lemon", "orange"],
        ["grapes", "bell", "clover"],
        ["fire", "star", "watermelon"],
    ])
    result = engine.spin(bet_per_line=10)
    assert result.jackpot_pool == JACKPOT_BASE_POOL + result.jackpot_contribution


def test_rejects_non_positive_bet():
    engine = make_engine()
    with pytest.raises(ValueError):
        engine.spin(bet_per_line=0)
    with pytest.raises(ValueError):
        engine.spin(bet_per_line=-5)


def test_grid_shape_and_symbol_validity():
    engine = make_engine()
    result = engine.spin(bet_per_line=10, jackpot_pool=500.0)
    assert len(result.grid) == 3
    assert all(len(row) == 3 for row in result.grid)
    valid_keys = {s.key for s in SYMBOLS}
    assert all(cell in valid_keys for row in result.grid for cell in row)


def test_same_seed_produces_same_sequence():
    engine_a = SlotEngine(rng=random.Random(42))
    engine_b = SlotEngine(rng=random.Random(42))
    result_a = engine_a.spin(bet_per_line=10, jackpot_pool=500.0)
    result_b = engine_b.spin(bet_per_line=10, jackpot_pool=500.0)
    assert result_a.grid == result_b.grid
