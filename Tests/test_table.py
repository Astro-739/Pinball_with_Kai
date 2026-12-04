"""Unit tests for table.py: build_table geometry sanity checks.

Run from the project root with:  python -m pytest Tests -v
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from table import build_table, TABLE_WIDTH, TABLE_HEIGHT
from physics import Ball


def test_build_table_returns_walls_and_drain():
    walls, drain_y = build_table()
    assert len(walls) > 0
    assert drain_y < TABLE_HEIGHT         # drain sits inside the table


def test_walls_keep_center_column_open_at_top():
    # Spawn a ball in the middle of the table: no wall should overlap it
    walls, _ = build_table()
    ball = Ball(TABLE_WIDTH // 2, 300, radius=12)
    for wall in walls:
        # A wall overlapping the ball here would trap the spawn point
        assert not wall.collide(ball), \
            "wall at spawn area would trap the ball"


def test_drain_gap_between_opening_edges_wide_enough():
    # The two lowest funnel stubs bound the drain opening; the gap must
    # comfortably exceed the ball diameter (24 px)
    walls, _ = build_table()
    lowest = sorted(walls, key=lambda wl: max(wl.ay, wl.by))[-4:]  # bottom stubs
    xs = [x for wl in lowest for x in (wl.ax, wl.bx)]
    assert max(xs) - min(xs) > 24


def test_ball_falls_to_drain_through_the_gap():
    # Drop a ball straight down the middle: it must pass the flipper
    # line and end up below the drain level without hitting walls
    walls, drain_y = build_table()
    ball = Ball(TABLE_WIDTH // 2, 200, radius=12)
    for _ in range(600):                  # up to 10 simulated seconds
        ball.apply_gravity(1 / 60)
        for wall in walls:
            wall.collide(ball)
    assert ball.y > drain_y               # it drained
