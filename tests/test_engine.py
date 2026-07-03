import random

import pytest

from slot_engine import JACKPOT_BASE_POOL, SYMBOLS
from slot_engine.engine import SlotEngine

# A 3x5 grid with no accidental matches on any row, column, diagonal, or
# fixed shape -- used as a clean base that individual tests overwrite a
# few cells of to build an exact scenario.
FILLER = [
    ["cherry", "lemon", "orange", "grapes", "bell"],
    ["clover", "fire", "star", "watermelon", "dice"],
    ["gem", "crown", "rainbow", "money", "cherry"],
]


def filler():
    return [row[:] for row in FILLER]


def engine_with_grid(grid):
    e = SlotEngine(rng=random.Random(1))
    e._generate_grid = lambda: grid
    return e


def win_names(result):
    return sorted(w.name for w in result.line_wins)


def test_symbols_are_unique_and_have_positive_weight():
    keys = [s.key for s in SYMBOLS]
    assert len(keys) == 15
    assert len(set(keys)) == 15
    assert all(s.weight > 0 for s in SYMBOLS)


def test_filler_grid_has_no_accidental_wins():
    result = engine_with_grid(filler()).spin(bet_per_line=10, jackpot_pool=500.0)
    assert result.line_wins == []
    assert result.total_win == 0


def test_hor_win_any_row_any_position():
    grid = filler()
    grid[1][1] = grid[1][2] = grid[1][3] = "star"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == ["HOR"]
    assert result.line_wins[0].cells == [(1, 1), (1, 2), (1, 3)]
    assert result.total_win == 30  # 10 * 3


def test_vert_win_any_column():
    grid = filler()
    grid[0][3] = grid[1][3] = grid[2][3] = "dice"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == ["VERT"]
    assert result.line_wins[0].cells == [(0, 3), (1, 3), (2, 3)]
    assert result.total_win == 40  # 10 * 4


def test_diag_single_direction():
    grid = filler()
    grid[0][0] = grid[1][1] = grid[2][2] = "money"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == ["DIAG"]
    assert result.total_win == 50  # 10 * 5


def test_hor_l_also_contains_two_hor_windows():
    grid = filler()
    grid[0][0] = grid[0][1] = grid[0][2] = grid[0][3] = "grapes"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == ["HOR", "HOR", "HOR-L"]
    assert result.total_win == 140  # 2*(10*3) + 10*8


def test_hor_xl_cascades_through_hor_and_hor_l():
    grid = filler()
    grid[2] = ["gem"] * 5
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == ["HOR", "HOR", "HOR", "HOR-L", "HOR-L", "HOR-XL"]
    assert result.total_win == 400  # 3*30 + 2*80 + 150


def test_zig_shape_overlaps_one_diag_window():
    grid = filler()
    for r, c in [(2, 0), (1, 1), (0, 2), (1, 3), (2, 4)]:
        grid[r][c] = "crown"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == ["DIAG", "ZIG"]
    assert result.total_win == 300  # 10*5 + 10*25


def test_zag_shape_overlaps_one_diag_window():
    grid = filler()
    for r, c in [(0, 0), (1, 1), (2, 2), (1, 3), (0, 4)]:
        grid[r][c] = "dice"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == ["DIAG", "ZAG"]
    assert result.total_win == 300  # 10*5 + 10*25


def test_above_triangle_cascades_through_smaller_shapes():
    grid = filler()
    cells = [(0, 2), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2), (2, 3), (2, 4)]
    for r, c in cells:
        grid[r][c] = "fire"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == [
        "ABOVE", "DIAG", "HOR", "HOR", "HOR", "HOR", "HOR-L", "HOR-L", "HOR-XL", "VERT", "ZIG",
    ]
    assert result.total_win == 1570


def test_below_triangle_cascades_through_smaller_shapes():
    grid = filler()
    cells = [(2, 2), (1, 1), (1, 2), (1, 3), (0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]
    for r, c in cells:
        grid[r][c] = "fire"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == [
        "BELOW", "DIAG", "HOR", "HOR", "HOR", "HOR", "HOR-L", "HOR-L", "HOR-XL", "VERT", "ZAG",
    ]
    assert result.total_win == 1570


def test_eye_donut_cascades_through_smaller_shapes():
    grid = filler()
    cells = [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3)]
    for r, c in cells:
        grid[r][c] = "star"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert win_names(result) == [
        "DIAG", "EYE", "HOR", "HOR", "HOR", "HOR", "HOR", "HOR-L", "HOR-L", "HOR-XL",
        "VERT", "VERT", "VERT",
    ]
    assert result.total_win == 1630


def test_jackpot_via_hor_pays_whole_pool_and_resets():
    grid = filler()
    grid[1][1] = grid[1][2] = grid[1][3] = "seven"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert result.jackpot_won is True
    assert len(result.line_wins) == 1
    assert result.line_wins[0].is_jackpot is True
    # pool grows by this spin's contribution (10*11*0.02=2.2) before being won
    assert result.total_win == 502.0
    assert result.jackpot_pool == JACKPOT_BASE_POOL


def test_jackpot_via_vert():
    grid = filler()
    grid[0][2] = grid[1][2] = grid[2][2] = "seven"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    assert result.jackpot_won is True
    assert result.total_win == 502.0


def test_jackpot_pays_only_once_even_with_overlapping_hor_windows():
    grid = filler()
    grid[0][0] = grid[0][1] = grid[0][2] = grid[0][3] = "seven"
    result = engine_with_grid(grid).spin(bet_per_line=10, jackpot_pool=500.0)
    jackpot_wins = [w for w in result.line_wins if w.is_jackpot]
    assert len(jackpot_wins) == 2  # two overlapping HOR windows both match
    assert result.jackpot_won is True
    # HOR-L (4 sevens) is not jackpot-eligible, pays its normal multiplier;
    # the jackpot itself is only paid once despite 2 matching HOR windows.
    assert result.total_win == 582.0  # 10*8 (HOR-L) + 502.0 (pool, once)
    assert result.jackpot_pool == JACKPOT_BASE_POOL


def test_defaults_to_base_pool_when_none_given():
    grid = filler()
    result = engine_with_grid(grid).spin(bet_per_line=10)
    assert result.jackpot_pool == JACKPOT_BASE_POOL + result.jackpot_contribution


def test_rejects_non_positive_bet():
    engine = SlotEngine(rng=random.Random(1))
    with pytest.raises(ValueError):
        engine.spin(bet_per_line=0)
    with pytest.raises(ValueError):
        engine.spin(bet_per_line=-5)


def test_grid_shape_and_symbol_validity():
    engine = SlotEngine(rng=random.Random(1))
    result = engine.spin(bet_per_line=10, jackpot_pool=500.0)
    assert len(result.grid) == 3
    assert all(len(row) == 5 for row in result.grid)
    valid_keys = {s.key for s in SYMBOLS}
    assert all(cell in valid_keys for row in result.grid for cell in row)


def test_same_seed_produces_same_sequence():
    engine_a = SlotEngine(rng=random.Random(42))
    engine_b = SlotEngine(rng=random.Random(42))
    result_a = engine_a.spin(bet_per_line=10, jackpot_pool=500.0)
    result_b = engine_b.spin(bet_per_line=10, jackpot_pool=500.0)
    assert result_a.grid == result_b.grid
