# Pinball Game — "Neon Nova" — Project Plan

## Goal
Build a retro-futuristic space-themed pinball game in Python (Pygame),
named **Neon Nova**.

## Feature Overview
- Classic pinball table: two flippers, launch plunger, three bumpers,
  two slingshots, drop targets
- Multiplier lanes: rolling through top lanes lights up N-O-V-A;
  completing the word doubles the score
- Warp hole: swallows the ball, awards bonus points, ejects it randomly
- Ball save: short protection window after launch
- Juice: particles, screen shake, sounds, combo counter with decay
- Tilt mechanic: nudge via arrow keys, penalty when abused

## Roadmap / Milestones

### Milestone 1 — Foundation (steps 1–2)
1. Setup: install pygame, project skeleton, fixed-timestep game loop
   (60 Hz physics, decoupled rendering)
2. Physics engine: circle-vs-line-segment collision, gravity,
   restitution, friction — ball bouncing in a walled box

### Milestone 2 — Table
3. Table geometry: walls and curves as line segments/arcs in a data
   structure (table = data, not hardcoded)
4. Flippers: rotating segments, angular velocity transferred to ball,
   flipper-tip "snap" impulse

### Milestone 3 — Playfield objects
5. Plunger lane, bumpers (repel + score), slingshots, drop targets
6. Warp hole and multiplier lanes (N-O-V-A)

### Milestone 4 — Game rules
7. Game state: balls remaining, score, multiplier, combo, ball save,
   TILT logic

### Milestone 5 — Polish
8. Effects: particles, screen shake, sounds (pygame mixer)
9. Menus, pause, high-score persistence

## File Structure
- `main.py`         — game loop and window
- `physics.py`      — collision and movement math
- `table.py`        — table geometry and playfield objects
- `flipper.py`      — flipper behaviour
- `game_state.py`   — scoring, balls, multiplier, tilt
- `effects.py`      — particles, shake, sound

## Working Agreements
- Small, simple code with comments explaining the goal of each section
- Plan and code changes are reviewed before applying
- One milestone at a time; test after each step

## Status
- [x] Milestone 1 — Foundation (game loop + physics, incl. unit tests)
- [ ] Milestone 2 — Table (next up: step 3)
- [ ] Milestone 3 — Playfield objects
- [ ] Milestone 4 — Game rules
- [ ] Milestone 5 — Polish
