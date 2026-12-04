"""Neon Nova - simple 2D physics: balls and line-segment walls."""

import math

GRAVITY = 900.0      # px/s^2, pulls the ball "down" the table
AIR_FRICTION = 0.99  # velocity retained per step (small drag)
RESTITUTION = 0.85   # energy kept on bounce (0..1)

class Ball:
    """A circle that moves under gravity and bounces off line segments."""

    def __init__(self, x, y, radius=12):
        self.x, self.y = float(x), float(y)
        self.radius = radius
        self.vx, self.vy = 0.0, 0.0  # velocity in px/s

    def apply_gravity(self, dt):
        """Integrate one physics step."""
        self.vy += GRAVITY * dt
        # mild drag so the ball settles eventually
        self.vx *= AIR_FRICTION
        self.vy *= AIR_FRICTION
        self.x += self.vx * dt
        self.y += self.vy * dt

    def collide_segment(self, ax, ay, bx, by):
        """Collide against a wall segment A->B. Push out and reflect."""
        # Vector from A to B and its squared length
        abx, aby = bx - ax, by - ay
        ab2 = abx * abx + aby * aby
        if ab2 == 0:
            return False
        # Closest point on segment to ball center (param t clamped to 0..1)
        t = ((self.x - ax) * abx + (self.y - ay) * aby) / ab2
        t = max(0.0, min(1.0, t))
        cx, cy = ax + abx * t, ay + aby * t
        # Distance from ball to that closest point
        dx, dy = self.x - cx, self.y - cy
        dist = math.hypot(dx, dy)
        if dist > self.radius or dist == 0:
            return False
        # Push ball out of the wall along the normal
        nx, ny = dx / dist, dy / dist
        overlap = self.radius - dist
        self.x += nx * overlap
        self.y += ny * overlap
        # Reflect velocity along the normal, keeping tangential speed
        vn = self.vx * nx + self.vy * ny
        if vn < 0:  # only bounce if moving into the wall
            self.vx -= (1 + RESTITUTION) * vn * nx
            self.vy -= (1 + RESTITUTION) * vn * ny
        return True

class Wall:
    """A straight wall segment the ball bounces off."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay, self.bx, self.by = ax, ay, bx, by

    def collide(self, ball):
        return ball.collide_segment(self.ax, self.ay, self.bx, self.by)

    def draw(self, surf, color=(120, 200, 255)):
        pygame_line(surf, color, self)

def pygame_line(surf, color, wall):
    import pygame
    pygame.draw.line(surf, color, (wall.ax, wall.ay), (wall.bx, wall.by), 4)
