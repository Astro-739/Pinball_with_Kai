"""Neon Nova - pinball game. Entry point with fixed-timestep game loop."""

import sys
import math
import pygame
from physics import Ball
from table import build_table, TABLE_WIDTH, TABLE_HEIGHT
from flipper import Flipper

# Window size matches the table dimensions
WIDTH, HEIGHT = TABLE_WIDTH, TABLE_HEIGHT
# Physics runs at a fixed 60 steps per second for stability
PHYSICS_HZ = 60
DT = 1.0 / PHYSICS_HZ

def main():
    # Init pygame and create the window
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Neon Nova")
    clock = pygame.time.Clock()

    # Build the real table (walls + drain level) and spawn the ball.
    # Drop it from the top with a random sideways push: it rolls along
    # the curved border down toward the flippers, varying every launch.
    import random
    walls, drain_y = build_table()
    ball = Ball(WIDTH // 2, 100)
    ball.vx = random.uniform(-220, 220)   # random sideways throw
    ball.vy = random.uniform(20, 120)     # mostly falls down

    # Flippers mounted at the drain opening (left points right, etc.).
    # At rest each flipper reaches ~96*cos(30deg) = 83 px inward, so the
    # pivots are placed ~211 px apart to leave a ~45 px gap between the
    # tips — enough for the ball (24 px) to fall through untouched.
    flip_left = Flipper(WIDTH // 2 - 106, 670, length=96, side=-1)
    flip_right = Flipper(WIDTH // 2 + 106, 670, length=96, side=1)
    flippers = [flip_left, flip_right]

    # Accumulator pattern: real elapsed time is converted into
    # fixed-size physics steps, so physics is frame-rate independent
    accumulator = 0.0

    running = True
    while running:
        # --- Handle events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # Flipper input: left/right Shift
        keys = pygame.key.get_pressed()
        flip_left.set_flipping(keys[pygame.K_LSHIFT])
        flip_right.set_flipping(keys[pygame.K_RSHIFT])

        # --- Advance physics in fixed steps ---
        # Cap frame time so a hitch doesn't cause a huge catch-up
        frame_time = min(clock.tick(60) / 1000.0, 0.25)
        accumulator += frame_time
        while accumulator >= DT:
            # 4 substeps per frame prevent tunneling through thin walls
            SUBSTEPS = 4
            sdt = DT / SUBSTEPS
            for _ in range(SUBSTEPS):
                for f in flippers:
                    f.update(sdt)
                ball.apply_gravity(sdt)
                for wall in walls:
                    wall.collide(ball)
                for f in flippers:
                    f.collide(ball)
                # Clamp speed so the ball can never outrun collision checks
                speed = math.hypot(ball.vx, ball.vy)
                if speed > 1500:
                    ball.vx *= 1500 / speed
                    ball.vy *= 1500 / speed
            accumulator -= DT

        # --- Render ---
        screen.fill((10, 10, 30))  # dark space-blue background
        for wall in walls:
            wall.draw(screen)
        for f in flippers:
            f.draw(screen)
        pygame.draw.circle(screen, (255, 230, 150),
                           (int(ball.x), int(ball.y)), ball.radius)
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
