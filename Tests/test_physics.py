"""Unit tests for physics.py: ball integration and segment collisions.

Run from the project root with:  python -m pytest tests -v
"""

import os
import sys
import pytest

# Make sure the project root (parent of tests/) is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from physics import Ball, Wall, GRAVITY, AIR_FRICTION, RESTITUTION


# ---------- Ball.apply_gravity ----------

def test_gravity_accelerates_downward():
    ball = Ball(0, 0)
    ball.apply_gravity(1.0)  # one full second
    assert ball.vy == pytest.approx(GRAVITY * AIR_FRICTION)  # drag applied


def test_position_integrates_velocity():
    ball = Ball(100, 200)
    ball.vx = 100.0
    ball.vy = 0.0
    ball.apply_gravity(1.0)
    assert ball.x == pytest.approx(100 + 100.0 * 0.99)  # moved right, dragged


def test_horizontal_velocity_decays_by_air_friction():
    ball = Ball(0, 0)
    ball.vx = 100.0
    ball.vy = 0.0
    ball.apply_gravity(1.0 / 60.0)
    assert 0 < ball.vx < 100.0  # slowed down but still moving


# ---------- Ball.collide_segment ----------

def test_ball_bounces_off_horizontal_floor():
    ball = Ball(100, 90, radius=10)
    ball.vy = 500.0  # moving down
    hit = ball.collide_segment(0, 100, 200, 100)  # floor at y=100
    assert hit
    assert ball.y == pytest.approx(90)       # pushed back exactly on surface
    assert ball.vy == pytest.approx(-500.0 * RESTITUTION)  # reflected


def test_ball_at_rest_on_floor_stays_put():
    ball = Ball(100, 90, radius=10)
    ball.vy = 0.0
    hit = ball.collide_segment(0, 100, 200, 100)
    assert hit
    assert ball.vy == pytest.approx(0.0)  # resting: no phantom bounce


def test_ball_bounces_off_vertical_wall():
    ball = Ball(10, 50, radius=10)
    ball.vx = -300.0  # moving left into the wall
    hit = ball.collide_segment(0, 0, 0, 100)  # wall at x=0
    assert hit
    assert ball.x == pytest.approx(10)
    assert ball.vx == pytest.approx(300.0 * RESTITUTION)


def test_no_collision_when_far_away():
    ball = Ball(500, 500, radius=10)
    hit = ball.collide_segment(0, 0, 100, 0)
    assert not hit


def test_ball_rolling_along_wall_does_not_penetrate():
    ball = Ball(50, 90, radius=10)
    ball.vx, ball.vy = 300.0, 0.0  # sliding parallel to the floor
    for _ in range(10):
        ball.apply_gravity(1.0 / 60.0)
        ball.collide_segment(0, 100, 400, 100)
    assert ball.y <= 90.5  # never sinks through


def test_endpoint_collision_caps_parameter():
    # Segment ends at (100, 0); ball just beyond the end should still
    # bounce off the endpoint (t clamped to 1)
    ball = Ball(110, 0, radius=10)
    ball.vx = -200.0  # moving toward the endpoint
    hit = ball.collide_segment(0, 0, 100, 0)
    assert hit
    assert ball.vx > 0  # pushed away from the endpoint


def test_zero_length_segment_is_ignored():
    ball = Ball(0, 50, radius=10)
    assert not ball.collide_segment(50, 50, 50, 50)


# ---------- Wall ----------

def test_wall_collides_delegates_to_ball():
    ball = Ball(50, 50, radius=10)
    wall = Wall(40, 0, 40, 100)  # vertical wall crossing the ball
    assert wall.collide(ball)
