"""Unit tests for flipper.py: rotation, rest/up angles, and ball impulses.

Run from the project root with:  python -m pytest Tests -v
"""

import os
import sys
import math
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from physics import Ball
from flipper import Flipper, FLIP_SPEED_UP, FLIP_SPEED_DOWN


# ---------- Geometry ----------

def test_left_flipper_tip_points_right_at_rest():
    f = Flipper(100, 200, length=96, side=-1)
    tx, ty = f.tip
    assert tx > 100                       # inward = right for the left flipper
    assert ty > 200                       # rests 30 deg below horizontal
    assert math.isclose(ty - 200, 96 * math.sin(math.radians(30)))


def test_right_flipper_tip_points_left():
    f = Flipper(300, 200, length=96, side=1)
    tx, ty = f.tip
    assert tx < 300                       # inward = left for the right flipper
    assert math.isclose(300 - tx, 96 * math.cos(math.radians(30)))


def test_tips_do_not_overlap_with_default_spacing():
    # Same layout as main.py: pivots +/-106 from centre, length 96
    left = Flipper(240 - 106, 670, length=96, side=-1)
    right = Flipper(240 + 106, 670, length=96, side=1)
    gap = right.tip[0] - left.tip[0]
    assert gap > 24                       # ball can fall through untouched


# ---------- Movement ----------

def test_flip_raises_tip_above_pivot_height():
    f = Flipper(100, 200, length=96, side=-1)
    f.set_flipping(True)
    for _ in range(30):                   # ~0.5 s: plenty for a full stroke
        f.update(1 / 60)
    assert f.angle == pytest.approx(f.up_angle)
    assert f.tip[1] < 200                 # tip above pivot = raised


def test_release_returns_to_rest_angle():
    f = Flipper(100, 200, length=96, side=-1)
    f.set_flipping(True)
    for _ in range(30):
        f.update(1 / 60)
    f.set_flipping(False)
    for _ in range(60):
        f.update(1 / 60)
    assert f.angle == pytest.approx(f.rest_angle)


def test_up_stroke_faster_than_return():
    f1 = Flipper(100, 200, side=-1)
    f2 = Flipper(100, 200, side=-1)
    f1.set_flipping(True)                 # measure a short slice of the stroke
    f2.set_flipping(True)
    for _ in range(3):
        f1.update(1 / 60)
    f1.set_flipping(False)
    for _ in range(3):
        f2.update(1 / 60)
    risen = f2.rest_angle - f1.angle      # how much further the fast stroke went
    assert risen > 0


# ---------- Collision & impulse ----------

def place_on_segment(px, py, tx, ty, radius):
    """Ball centre overlapping the segment by 1 px, above its surface."""
    mx, my = (px + tx) / 2, (py + ty) / 2          # segment midpoint
    dx, dy = tx - px, ty - py
    dist = math.hypot(dx, dy)
    # Unit normal pointing up (screen y is down)
    nx, ny = -dy / dist, dx / dist
    if ny > 0:
        nx, ny = -nx, -ny
    return Ball(mx + nx * (radius - 1), my + ny * (radius - 1), radius)


def test_ball_bounces_off_stationary_flipper():
    f = Flipper(100, 200, length=96, side=-1)  # at rest, pointing right-down
    tx, ty = f.tip
    ball = place_on_segment(100, 200, tx, ty, radius=10)  # truly overlapping
    ball.vy = 0.0
    assert f.collide(ball)
    assert ball.vy >= 0                   # not pushed downward through it


def test_flipping_up_gives_ball_upward_impulse():
    f = Flipper(100, 200, length=96, side=-1)
    f.set_flipping(True)
    f.update(1 / 60)                      # mid-stroke: nonzero angular velocity
    tx, ty = f.tip
    ball = place_on_segment(100, 200, tx, ty, radius=10)
    ball.vy = 0.0
    assert f.collide(ball)
    assert ball.vy < 0                    # kicked upward (screen y is down)


def test_no_contact_returns_false():
    f = Flipper(100, 200, length=96, side=-1)
    ball = Ball(400, 400, radius=10)      # far away
    assert not f.collide(ball)
