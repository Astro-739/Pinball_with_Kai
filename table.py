"""Neon Nova - table geometry: the playfield defined as data, not code.

The table is built from straight wall segments. Curves are approximated
by chains of short segments, which our segment-collision physics handles.
Y grows downward (pygame convention): the drain is at the bottom.
"""

import math

# Table dimensions in pixels (same as the game window)
TABLE_WIDTH = 480
TABLE_HEIGHT = 800
WALL_T = 4  # wall thickness used only for drawing

class Wall:
    """A straight wall segment the ball bounces off."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay, self.bx, self.by = ax, ay, bx, by

    def collide(self, ball):
        return ball.collide_segment(self.ax, self.ay, self.bx, self.by)

    def draw(self, surf, color=(120, 200, 255)):
        import pygame
        pygame.draw.line(surf, color, (self.ax, self.ay), (self.bx, self.by), WALL_T)

def arc_wall(cx, cy, radius, a0_deg, a1_deg, pieces=12):
    """Approximate an arc by a chain of wall segments.

    Angles in degrees, clockwise in screen space (y down)."""
    pts = []
    for i in range(pieces + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / pieces)
        pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    return [Wall(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
            for i in range(len(pts) - 1)]

def build_table():
    """Return (walls, drain_y): the table as a list of Walls plus the
    y-coordinate below which the ball is lost."""
    w, h = TABLE_WIDTH, TABLE_HEIGHT
    m = 20          # outer margin
    # Drain geometry must match the flipper pivots in main.py:
    # pivots are +/-106 px from centre; opening edge ~= pivot x.
    half_open = 106     # half-width of the drain opening
    left_flip_x = w // 2 - half_open    # left edge of drain opening
    right_flip_x = w // 2 + half_open   # right edge of drain opening
    flip_y = h - 130    # y of the flipper pivot line
    outlane_h = 60      # how deep below flippers the outlanes drop

    walls = []

    # --- Outer border ---
    walls += [Wall(m, m, w - m, m)]                     # top
    walls += arc_wall(w - m, m + 140, 140, 90, 180)     # top-right curve
    walls += [Wall(w - m, m + 140, w - m, flip_y)]      # right side
    walls += [Wall(m, m + 140, m, flip_y)]              # left side
    walls += arc_wall(m, m + 140, 140, 180, 270)        # top-left curve

    # --- Lower funnel down to the drain ---
    # Left outlane: angled wall guiding to the left flipper pivot area
    walls += [Wall(m, flip_y, left_flip_x - 40, flip_y + outlane_h)]
    # Right outlane: mirrored
    walls += [Wall(w - m, flip_y, right_flip_x + 40, flip_y + outlane_h)]

    # --- Drain edge: small stubs under the flipper pivots ---
    walls += [Wall(left_flip_x - 40, flip_y + outlane_h, left_flip_x, flip_y + outlane_h + 20)]
    walls += [Wall(right_flip_x, flip_y + outlane_h + 20, right_flip_x + 40, flip_y + outlane_h)]

    drain_y = flip_y + outlane_h + 30
    return walls, drain_y
