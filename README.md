# Cloth Cannon

Inspired by : https://www.instagram.com/p/DWgiVrbAWH8/ (Anish | Web Developer) | telegram.me/webdevelopment657 

A real-time cloth-physics playground built with **pygame**. A square sheet of fabric hangs from the top of the screen and a cannon sits below it, tracking your mouse. Fire balls into the cloth to dent it, rip it, and blast holes clean through — hard enough hits tear cohesive chunks loose that fall and pile up on the floor. Once you've made a mess, press **R** to stitch the damage back together.

The cloth is simulated with Verlet integration and a constraint solver, so it sags, swings, billows on impact, and tears the way real fabric would.

## Features

- **Verlet cloth simulation** — a grid of points pinned along the top edge, connected by spring constraints, sagging and swinging under gravity.
- **Mouse-aimed cannon** — the barrel follows your cursor; pull the trigger with the spacebar.
- **Accurate fast shots** — each ball is sub-stepped every frame, so high-speed shots never tunnel straight through the fabric.
- **Impact response** — the cloth billows and ripples where it's struck as the ball's momentum transfers in.
- **Speed-scaled destruction** — harder hits punch bigger holes, and any chunk that fully detaches falls away and collects at the bottom of the screen.
- **Tension coloring** — links shade from green (relaxed) toward red (about to snap).
- **Cutting & tearing** — slice the cloth by hand with right-click, and watch it auto-tear when it's stretched too far.
- **Live square counter** — shows how many cloth squares remain; it drops as the sheet is destroyed and climbs back as you repair it.
- **Smart repair** — pressing **R** rebuilds *only* the broken pieces: fallen points snap back home and torn links re-stitch in a sweep from the top-left, while the still-intact cloth keeps hanging undisturbed.

## Controls

| Input | Action |
| --- | --- |
| Move mouse | Aim the cannon |
| **Space** | Fire a ball |
| **Right-click** | Cut the cloth near the cursor |
| **R** | Repair the broken pieces |
| **Esc** | Quit |

## Requirements

- Python 3.8+
- [pygame](https://www.pygame.org/)

## Running

```bash
pip install pygame
python cloth_cannon.py
```

The game opens in fullscreen. Press **Esc** to exit.

> Assumes the script is named `cloth_cannon.py` — rename your file to match, or just swap in whatever you called it.

## Tweaking

All the tuning dials are constants at the top of the file. A few of the fun ones:

| Constant | What it controls |
| --- | --- |
| `MUZZLE_SPEED` | How fast and hard the cannon fires |
| `BREAK_SPEED` / `BREAK_SCALE` | How easily the cloth shatters, and how large the holes are |
| `MAX_V` | Cloth "violence" cap — higher means more dramatic impacts |
| `TEAR` | How far a link can stretch before it snaps |
| `REST` | Grid spacing between points |
| `REPAIR_RATE` | How quickly the **R** repair sweep runs |

## Playing in a browser (optional)

Pygame normally runs as a desktop app

## License

N/A