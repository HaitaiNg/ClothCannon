import pygame, math
import colorsys

pygame.init()
s = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

WIDTH = s.get_width()
HEIGHT = s.get_height()
CLOCK = pygame.time.Clock()
FONT = pygame.font.Font(None, 40)

REST = 20            # spring rest length
GRAVITY = 0.4        # cloth gravity
TEAR = 100           # spring snaps once stretched beyond this
MAX_V = 75           # cloth point speed cap -- raise for more violent impacts

BREAK_SPEED = 35     # ball must be at least this fast to shatter the cloth
BREAK_SCALE = 1.4    # bigger = larger hole per unit of extra speed

GRID_TOP = 100
GRID_LEFT = WIDTH / 4
GRID_BOTTOM = GRID_TOP + 29 * REST     # bottom row of the cloth
TOTAL_CELLS = 49 * 29                  # squares in a full, undamaged sheet

# -------------------------
# CLOTH
# -------------------------
def build_cloth():
    pts = []
    for y in range(30):
        for x in range(50):
            px = x * REST + GRID_LEFT
            py = y * REST + GRID_TOP
            pts.append([px, py, px, py, y == 0])   # [x, y, old_x, old_y, pinned]

    springs = []
    for i in range(len(pts)):
        if (i + 1) % 50:                 # horizontal links
            springs.append([i, i + 1, 1])
    for i in range(len(pts) - 50):       # vertical links
        springs.append([i, i + 50, 1])
    return pts, springs

P, S = build_cloth()

# -------------------------
# REPAIR ("R") -- rebuild only the broken pieces
# -------------------------
repairing = False    # True while a reset sweep is re-stitching broken pieces
repair = 0           # frontier index of the sweep (top-left -> bottom-right)
REPAIR_RATE = 25     # links re-stitched per frame during a reset

def home_of(i):
    """Original grid position of point index i."""
    return (i % 50) * REST + GRID_LEFT, (i // 50) * REST + GRID_TOP

def find_attached():
    """Flood-fill from the pinned points across live links.
    Returns a list: True where a point is still connected to the cloth,
    False for points that have broken off (fallen pieces)."""
    adj = [[] for _ in range(len(P))]
    for a, b, live in S:
        if live:
            adj[a].append(b)
            adj[b].append(a)
    seen = [p[4] for p in P]                 # start from pinned points
    stack = [i for i, on in enumerate(seen) if on]
    while stack:
        i = stack.pop()
        for j in adj[i]:
            if not seen[j]:
                seen[j] = True
                stack.append(j)
    return seen

# -------------------------
# SQUARE COUNTER
# A cell exists if all four of its links are live AND it is still
# attached to the pinned cloth (fallen pieces no longer count).
# -------------------------
def count_squares():
    seen = find_attached()
    n = len(P)
    h = bytearray(n)     # h[i] = 1 if horizontal link i -> i+1 is live
    v = bytearray(n)     # v[i] = 1 if vertical   link i -> i+50 is live
    for a, b, live in S:
        if live:
            if b == a + 1:
                h[a] = 1
            else:
                v[a] = 1
    c = 0
    for y in range(29):
        base = y * 50
        for x in range(49):
            tl = base + x
            if seen[tl] and h[tl] and h[tl + 50] and v[tl] and v[tl + 1]:
                c += 1
    return c

square_count = count_squares()
count_dirty = False      # recompute the counter only when something changes

# -------------------------
# GUN  (fixed below the grid, barrel tracks the mouse, fires on SPACE)
# -------------------------
GUN_POS = [GRID_LEFT + 490, min(GRID_BOTTOM + 600, HEIGHT - 60)]
BARREL_LEN = 70
MUZZLE_SPEED = 100   # how fast a fired ball leaves the barrel

BALL_R = 60
BALL_GRAVITY = 0.15  # mild drop on the shot (lower = flatter / truer aim)
TRANSFER = 0.9       # how much of the ball's momentum the cloth absorbs

ball = None          # the single in-flight ball, or None when the gun is ready

# -------------------------
# Resolve a ball/cloth impact. Returns True if anything was hit.
# Hard enough hits cut a hole loose so a cohesive chunk falls away.
# -------------------------
def ball_impact(b):
    hit = False
    for p in P:
        if p[4]:
            continue
        dx, dy = p[0] - b["x"], p[1] - b["y"]
        d = math.hypot(dx, dy)
        if 0 < d < BALL_R:
            nx, ny = dx / d, dy / d
            p[0] = b["x"] + nx * BALL_R
            p[1] = b["y"] + ny * BALL_R
            # bias the "old" position so the point inherits the ball's velocity
            p[2] = p[0] - b["vx"] * TRANSFER
            p[3] = p[1] - b["vy"] * TRANSFER
            hit = True

    if hit:
        speed = math.hypot(b["vx"], b["vy"])
        if speed > BREAK_SPEED:
            break_r = BALL_R + (speed - BREAK_SPEED) * BREAK_SCALE
            for sk in S:
                if sk[2]:
                    in1 = math.hypot(P[sk[0]][0] - b["x"], P[sk[0]][1] - b["y"]) < break_r
                    in2 = math.hypot(P[sk[1]][0] - b["x"], P[sk[1]][1] - b["y"]) < break_r
                    if in1 != in2:          # link crosses the rim -> cut it loose
                        sk[2] = 0
    return hit


while True:

    mx, my = pygame.mouse.get_pos()
    md = pygame.mouse.get_pressed()

    # -------------------------
    # EVENTS
    # -------------------------
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            exit()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            exit()

        if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
            attached = find_attached()
            # snap the fallen / detached points back to their home cells
            for i in range(len(P)):
                if not attached[i]:
                    hx, hy = home_of(i)
                    P[i][0] = P[i][2] = hx
                    P[i][1] = P[i][3] = hy
            # take every link in a damaged area down so it re-stitches with the sweep
            for sk in S:
                if not attached[sk[0]] or not attached[sk[1]]:
                    sk[2] = 0
            repair = 0
            repairing = True
            count_dirty = True

        # SPACE = fire one ball toward the cursor (only when the gun is ready)
        if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE and ball is None:
            dx, dy = mx - GUN_POS[0], my - GUN_POS[1]
            d = math.hypot(dx, dy) or 1.0
            ux, uy = dx / d, dy / d
            ball = {
                "x": GUN_POS[0] + ux * BARREL_LEN,
                "y": GUN_POS[1] + uy * BARREL_LEN,
                "vx": ux * MUZZLE_SPEED,
                "vy": uy * MUZZLE_SPEED,
            }

    s.fill((0, 5, 10))

    # -------------------------
    # FLIGHT (substepped so fast shots don't tunnel through the cloth)
    # -------------------------
    if ball is not None:
        ball["vy"] += BALL_GRAVITY
        speed = math.hypot(ball["vx"], ball["vy"])
        steps = max(1, min(8, int(speed / (BALL_R * 0.5)) + 1))
        sx, sy = ball["vx"] / steps, ball["vy"] / steps

        for _ in range(steps):
            ball["x"] += sx
            ball["y"] += sy
            if ball_impact(ball):       # contact -> dump momentum, reload the gun
                ball = None
                count_dirty = True      # the hit may have torn squares loose
                break

        # left the play area without hitting anything? reload the gun
        if ball is not None and (ball["x"] < -300 or ball["x"] > WIDTH + 300
                                 or ball["y"] < -300 or ball["y"] > HEIGHT + 300):
            ball = None

    # -------------------------
    # RESET SWEEP: re-stitch broken links from the top-left
    # -------------------------
    if repairing:
        repair = min(len(P), repair + REPAIR_RATE)
        for sk in S:
            if not sk[2] and sk[0] < repair and sk[1] < repair:
                sk[2] = 1
        count_dirty = True              # squares climb back as links reconnect
        if repair >= len(P):
            repairing = False

    # -------------------------
    # CLOTH PHYSICS (Verlet) -- paused while a repair sweep is running
    # -------------------------
    if not repairing:
        for p in P:
            if p[4]:
                continue
            vx = max(-MAX_V, min(MAX_V, (p[0] - p[2]) * 0.99))
            vy = max(-MAX_V, min(MAX_V, (p[1] - p[3]) * 0.99))
            p[2], p[3] = p[0], p[1]
            p[0] += vx
            p[1] += vy + GRAVITY
            if p[1] > HEIGHT:           # pile up on the floor
                p[1] = HEIGHT
                p[3] = p[1]

    # -------------------------
    # CONSTRAINT SOLVER (+ right-click cut, + auto-tear)
    # -------------------------
    for _ in range(6):
        for sk in S:
            if not sk[2]:
                continue
            p1, p2 = P[sk[0]], P[sk[1]]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            d = math.hypot(dx, dy) or 0.1

            if d > TEAR or (md[2] and math.hypot(
                    (p1[0] + p2[0]) / 2 - mx,
                    (p1[1] + p2[1]) / 2 - my) < 15):
                sk[2] = 0
                count_dirty = True      # a square just lost an edge
                continue

            f = (REST - d) / d * 0.5
            if not p1[4]:
                p1[0] -= dx * f
                p1[1] -= dy * f
            if not p2[4]:
                p2[0] += dx * f
                p2[1] += dy * f

    # -------------------------
    # UPDATE THE COUNTER (only when something actually changed)
    # -------------------------
    if count_dirty:
        square_count = count_squares()
        count_dirty = False

    # -------------------------
    # DRAW CLOTH (colored by stress)
    # -------------------------
    for sk in S:
        if not sk[2]:
            continue
        p1, p2 = P[sk[0]], P[sk[1]]
        d = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        stress = min(1.0, abs(d - REST) / 60)
        r, g, b = colorsys.hsv_to_rgb((1 - stress) * 0.4, 1, 1)
        pygame.draw.line(s, (int(r * 255), int(g * 255), int(b * 255)),
                         (p1[0], p1[1]), (p2[0], p2[1]), 2)

    # -------------------------
    # DRAW GUN (barrel tracks the cursor) + BALL
    # -------------------------
    gdx, gdy = mx - GUN_POS[0], my - GUN_POS[1]
    gd = math.hypot(gdx, gdy) or 1.0
    muzzle = (GUN_POS[0] + gdx / gd * BARREL_LEN, GUN_POS[1] + gdy / gd * BARREL_LEN)
    pygame.draw.line(s, (150, 160, 170), GUN_POS, muzzle, 8)               # barrel
    pygame.draw.circle(s, (90, 100, 110), (int(GUN_POS[0]), int(GUN_POS[1])), 16)  # base

    if ball is not None:
        pygame.draw.circle(s, (0, 200, 255), (int(ball["x"]), int(ball["y"])), BALL_R, 3)

    # -------------------------
    # HUD: square counter
    # -------------------------
    label = FONT.render(f"SQUARES: {square_count} / {TOTAL_CELLS}", True, (200, 220, 230))
    s.blit(label, (24, 22))

    pygame.display.flip()
    CLOCK.tick(60)