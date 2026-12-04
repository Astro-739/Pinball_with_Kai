"""Neon Nova - flippers: rotating paddles that bat the ball upward.

A flipper is a line segment pivoting around its base point (the pivot).
When flipped it rotates quickly upward; when released it swings back
down. On contact the ball receives the velocity of the moving contact
point, which is what makes a flipper "bat" the ball.

Angle convention: self.angle is the tilt BELOW horizontal (radians,
positive = pointing down toward the drain). The tip direction is
inward: (dir_x, sin(angle)) with dir_x = -side, where side is -1 for
the left flipper (points right) and +1 for the right flipper
(points left).
"""

import math
import pygame

FLIP_SPEED_UP = 30.0    # rad/s while held (fast up-stroke)
FLIP_SPEED_DOWN = 12.0  # rad/s on release (gravity-like return)

class Flipper:
    """One flipper. side = -1 for left, +1 for right."""

    def __init__(self, pivot_x, pivot_y, length=84, side=-1):
        self.px, self.py = pivot_x, pivot_y
        self.length = length
        self.side = side
        self.rest_angle = math.radians(30)   # hangs 30 deg below horizontal
        self.up_angle = math.radians(-8)     # slightly above horizontal
        self.angle = self.rest_angle
        self.prev_angle = self.rest_angle    # angle before this substep's rotation
        self.flipping = False
        self.angular_velocity = 0.0          # rad/s, sign: + = moving down

    @property
    def tip(self):
        """Current tip position (inward direction depends on side)."""
        dx = -self.side * math.cos(self.angle)
        dy = math.sin(self.angle)
        return (self.px + self.length * dx, self.py + self.length * dy)

    def set_flipping(self, active):
        self.flipping = active

    def update(self, dt):
        """Rotate toward the up or rest angle; track angular velocity."""
        self.prev_angle = self.angle  # remember pre-move angle for sweep test
        target, speed = (self.up_angle, -FLIP_SPEED_UP) if self.flipping \
            else (self.rest_angle, FLIP_SPEED_DOWN)
        if speed < 0:
            self.angle = max(target, self.angle + speed * dt)
        else:
            self.angle = min(target, self.angle + speed * dt)
        # Angular velocity is 0 when we reached the target
        done = abs(self.angle - target) < 1e-9
        self.angular_velocity = 0.0 if done else speed

    def _segment_for_angle(self, angle):
        """Pivot->tip endpoints for a given flipper angle."""
        dx = -self.side * math.cos(angle)
        dy = math.sin(angle)
        return self.px, self.py, self.px + self.length * dx, self.py + self.length * dy

    def collide(self, ball, thickness=5):
        """Collide ball against the flipper, treated as a capsule.

        Checks BOTH the previous and current angle so the swept area
        between substeps is covered (no tunneling under a rising flipper).
        Pushes the ball out along the normal and adds the velocity of
        the contact point due to rotation, scaled stronger near the tip.
        """
        hit = False
        for angle in (self.prev_angle, self.angle):
            ax, ay, bx, by = self._segment_for_angle(angle)
            # Capsule: inflate the ball radius by the flipper thickness
            saved_r = ball.radius
            ball.radius = saved_r + thickness
            ok = ball.collide_segment(ax, ay, bx, by)
            ball.radius = saved_r
            if ok:
                hit = True
        if not hit:
            return False
        # Impulse from the current geometry
        ax, ay, bx, by = self._segment_for_angle(self.angle)
        abx, aby = bx - ax, by - ay
        ab2 = abx * abx + aby * aby
        if ab2 == 0:
            return True
        t = max(0.0, min(1.0,
               ((ball.x - ax) * abx + (ball.y - ay) * aby) / ab2))
        cx, cy = ax + abx * t, ay + aby * t
        # Velocity of the contact point from rotation: v = omega x r.
        # Screen y is down, so a downward-moving flipper (omega > 0)
        # gives contact velocity (-ry, rx) * omega.
        rx, ry = cx - self.px, cy - self.py
        omega = self.angular_velocity
        cvx, cvy = -omega * ry, omega * rx
        strength = 1.0 + 0.5 * t  # tip snap: stronger near the tip
        ball.vx += cvx * strength
        ball.vy += cvy * strength
        return True

    def draw(self, surf, color=(255, 120, 60)):
        tx, ty = self.tip
        pygame.draw.line(surf, color, (self.px, self.py), (tx, ty), 10)
        pygame.draw.circle(surf, color, (int(self.px), int(self.py)), 6)
