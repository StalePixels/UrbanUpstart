"""The edge of the town: building site (57, 66 to 68), rain (65, 75), Crash Lane (69, 70), canal (74, 85, 86),
car park (76), the tall fence (77, 78, 80, 87, 90, 97, 99, 100), airport (79, 88, 89, 98)."""
import math

import numpy as np

from palette import colour, lighter
from people import officer
from pix import tidy
from places import Shot, place
from plants import *
from rooms import *
from scenes_civic import cross_road, flag_path, view
from sky import SUN, Sky
from town import *


def dull(yaw, x=0.0, y=0.0, z=1.7, f=150, horizon=38, cx=128, turn=0, **k):
    """Under the edge of the cloud: no sun, no hard shadows."""
    s = view(yaw, x, y, z, f, horizon, cx, turn, sun=None, base=0, sky=k.pop("sky", Sky("dull", town=.8, sun=False)), side_step=-1, **k)
    s.levels = (9e9,)
    return s


def by_side(s, c, x0, y0, x1, y1, z0, z1, face=None, step=0):
    return s.quad((x0, y0, z0), (x1 - x0, y1 - y0, 0), (0, 0, z1 - z0), c, face, step=step)


def puddles(px, s, spots, c="445", rim="223"):
    """Pools that mirror what stands behind them. spots: x, y, half width, half depth."""
    q = px.q.copy()
    h, w = q.shape
    ys, xs = np.mgrid[0:h, 0:w]
    hy = s.horizon
    for x, y, a, b in spots:
        cx, cy, k = px.at(s.pt((x, y, 0)))
        _, y0, _ = px.at(s.pt((x, y + b, 0)))
        _, y1, _ = px.at(s.pt((x, y - b, 0)))
        ry = max(1.2, (y1 - y0) / 2)
        rx = a * k
        m = ((xs + .5 - cx) / rx) ** 2 + ((ys + .5 - (y0 + y1) / 2) / ry) ** 2 <= 1
        e = m & ~np.roll(m, 1, 0)
        for yy, xx in zip(*np.nonzero(m)):
            my = int(round(2 * hy - yy))
            px.q[yy, xx] = q[max(0, min(h - 1, my)), xx] if my >= 0 else int(c, 8)
        px.q[e] = int(rim, 8)
    px.q = tidy(px.q)


def rain(px, seed=0, c="556", far="445", n=70):
    """Slanted strokes, long ones near and short ones far."""
    for i in range(n):
        x, y = (i * 97 + seed * 31) % 268 - 4, (i * 41 + (i // 7) * 13 + seed * 17) % 74 - 4
        L = 7 if i % 3 == 0 else 4
        for j in range(L):
            px.put(x - j // 3, y + j, c if L > 4 else far)


# --- the rain -------------------------------------------------------------------

@place(65)
def rainy():
    """Looks north up a street in the rain."""
    s = dull(0, .9, 0, 1.7, 132, 40, sky=Sky("rain", town=.9, sun=False), turn=-4)
    s.ground(-3.5, -4, 3.5, 70, "tar", face=road_marks(7, 74, seed=1))
    for side in (-1, 1):
        x0, x1 = sorted((side * 3.5, side * 6))
        flag_path(s, x0, -4, x1, 70)
        k = side * 3.5
        s.box(min(k, k + side * .2), -4, 0, max(k, k + side * .2), 70, .14, "concrete")
    with s.push(-6, 5, 0, -90):
        terrace(s, 8, "dbrick", seed=15, boarded=(2, 5))
    with s.push(6, 46, 0, 90):
        terrace(s, 9, "brick", seed=52, boarded=(3,))
    for x, y, d in ((-3.9, 10, 1), (3.9, 20, -1), (-3.9, 34, 1)):
        lamp(s, x, y, d)

    def wet(px):
        puddles(px, s, ((-1.5, 5.9, 1.7, 1.1), (1.9, 8.2, 1.4, 1.7), (-1.0, 13, 1.7, 3)))
        rain(px, 1)
    return Shot(s, wet)


@place(75)
def rainy_two():
    """Looks west in the rain at houses with a gutter that has burst; the street runs across."""
    s = dull(270, 0, -3.2, 1.7, 172, 39, sky=Sky("rain", town=.9, sun=False))
    s.ground(-60, -3, 60, 6.4, "tar")
    for i in range(-14, 14):
        s.ground(i * 4, 2.95, i * 4 + 2, 3.08, "white", z=.005, shadow=False)
    s.box(-60, 6.4, 0, 60, 6.6, .14, "concrete")
    flag_path(s, -40, 6.6, 40, 8.8)
    with s.push(-26, 8.8):
        terrace(s, 10, "dbrick", seed=72, boarded=(3,))
    lamp(s, -5.6, 7.0, 1)

    def wet(px):
        for x0, z0 in ((3.9, 5.4), (-.9, 5.4)):                       # water from the gutter
            a, b, k = px.at(s.pt((x0, 8.6, z0)))
            c, d, _ = px.at(s.pt((x0 + .1, 8.2, .14)))
            for i in range(round(b), round(d)):
                t = max(0, (i - b) / (d - b))
                x = round(a + 5 * t ** .5)
                px.put(x, i, "667")
                px.put(x + 1, i, "456")
                if x0 > 0:
                    px.put(x + 2, i, "667" if (i // 3) % 2 else "456")
            for e in (-4, -2, 3, 5):
                px.line(round(c) + 3 + e, round(d), round(c) + 3 + e + (1 if e > 0 else -1), round(d) - 2, "667")
        puddles(px, s, ((-2.0, 4.2, 2.6, 1.0), (3.6, 3.7, 1.8, .9), (-6.2, 4.6, 1.2, .7)))
        rain(px, 4, n=80)
    return Shot(s, wet)


# --- the building site ------------------------------------------------------------

def mud(s, seed=0):
    """Ruts, ridges and a mud ground."""
    s.ground(-200, -6, 200, 200, "mud+1")
    s.ground(-200, 26, 200, 200, "mud", z=.01, shadow=False)
    for k, x0 in enumerate((-1.9, -.7)):
        ribbon(s, [(x0 + seed, 0, .34), (x0 + seed + .4, 6, .34), (x0 + seed + 2.0, 12, .34), (x0 + seed + 5.4, 20, .34), (x0 + seed + 13, 34, .34)], "mud-1", "mud+2", .02)


def lumps(s, spots):
    for x, y, r in spots:
        s.ball((x, y, 0), (r * 1.6, r, r * .55), "mud", shadow=False)
        s.ball((x - r * .5, y - r * .2, 0), (r * .8, r * .7, r * .35), "mud+1", shadow=False)


def crane(s, x, y, h=26, jib=20, c="yellow"):
    s.bar((x - .6, y, 0), (x - .6, y, h), c, .16)
    s.bar((x + .6, y, 0), (x + .6, y, h), c, .16)
    n = int(h / 2.4)
    for i in range(n):
        a, b = h * i / n, h * (i + 1) / n
        s.bar((x - .6, y, a), (x + .6, y, b), c, .05)
    s.box(x - .8, y - .6, h, x + .8, y + .6, h + 1.6, "steel")
    s.bar((x - 6, y, h + 1.7), (x + jib, y, h + 1.7), c, .2)
    s.bar((x, y, h + 4.6), (x + jib * .8, y, h + 1.8), c, .05)
    s.bar((x, y, h + 4.6), (x - 6, y, h + 1.8), c, .05)
    s.bar((x, y, h + 1.6), (x, y, h + 4.6), c, .2)
    s.box(x - 6, y - .5, h + .3, x - 4, y + .5, h + 1.7, "concrete")
    s.bar((x + jib * .7, y, h + 1.6), (x + jib * .7, y, h - 9), "iron+1", .03)
    s.box(x + jib * .7 - .3, y - .1, h - 9.8, x + jib * .7 + .3, y + .1, h - 9, "red")


def shell(s, w=15, d=8, scaffold=True):
    """The unfinished building, its front at y = 0: a brick ground floor with empty openings, a concrete floor on it,
    and a second storey that stops in steps. w: 12 to 16."""
    c, k = "brick", "concrete+1"
    top = [(w, 3.4), (w, 4.2), (w * .94, 4.2), (w * .94, 4.7), (w * .86, 4.7), (w * .86, 5.2), (w * .74, 5.2), (w * .74, 5.9), (w * .5, 5.9), (w * .5, 6.4),
           (w * .3, 6.4), (w * .3, 5.7), (w * .2, 5.7), (w * .2, 5.0), (w * .08, 5.0), (w * .08, 4.4), (0, 4.4), (0, 3.4)]
    f = Front(w, 6.4)
    f.bricks(c, .46, .2)
    bays = ((.06, "w"), (.3, "d"), (.52, "w"), (.77, "w"))
    for u, t in bays:
        x = w * u
        if t == "d":
            f.rect(x, 0, x + 1.5, 2.45, "black+1")
            f.rect(x + .2, 0, x + 1.3, 1.2, "black+2")
        else:
            f.rect(x, .95, x + 2.0, 2.45, "black+1")
            f.rect(x + .3, .95, x + 1.7, 1.6, "black+2")
            f.rect(x - .15, .8, x + 2.15, .95, k)
        f.rect(x - .2, 2.45, x + (1.7 if t == "d" else 2.2), 2.75, k)
    f.rect(0, 3.0, w, 3.4, "concrete+2")                             # the floor between the storeys
    f.rect(0, 2.92, w, 3.0, "concrete-2")
    for u in (.34, .56):                                              # openings above, the sky seen through them
        f.rect(w * u, 4.2, w * u + 1.8, 5.55, "@666")
        f.rect(w * u, 4.2, w * u + 1.8, 4.5, "@555")
        f.rect(w * u - .15, 4.05, w * u + 1.95, 4.2, k)
        f.rect(w * u - .15, 5.55, w * u + 1.95, 5.8, k)
    s.poly([(0, 0, 0), (w, 0, 0)] + [(x, 0, z) for x, z in top], c, f)
    for x in (0, w):                                                  # the ends, one step darker
        g = Front(d, 5)
        g.bricks(c, .46, .2)
        g.rect(0, 3.0, d, 3.4, "concrete+1")
        q = s.poly([(x, 0, 0), (x, d, 0), (x, d, 3.4), (x, d * .7, 3.4), (x, d * .7, 3.9), (x, d * .4, 3.9), (x, d * .4, 4.2), (x, 0, 4.2)], c, g, step=-1)
    for u, z in ((.02, 4.4), (.14, 5.0), (.4, 6.4), (.46, 6.4), (.62, 5.9), (.9, 4.7)):      # iron rods stand up from the wall
        s.bar((w * u, 0, z), (w * u, 0, z + .9), "rust", .05)
    if scaffold:
        n = 5
        for i in range(n):
            x = -.5 + i * w * .62 / (n - 1)
            s.bar((x, -1.2, 0), (x, -1.2, 7.4), "iron+1", .09)
        for z in (2.3, 4.5, 6.7):
            s.bar((-.9, -1.2, z), (w * .62, -1.2, z), "iron+1", .08)
            s.box(-.8, -1.3, z - .42, w * .61, -.5, z - .3, "wood+2", bottom=True)
        s.bar((-.5, -1.2, 0), (w * .155 - .5, -1.2, 2.3), "iron+1", .07)
        s.bar((w * .31 - .5, -1.2, 2.3), (w * .155 - .5, -1.2, 4.5), "iron+1", .07)


@place(66)
def muddy_site():
    """Looks west over the mud: pools, duckboards, a beam, rubble."""
    s = dull(270, 0, 0, 1.7, 146, 32)
    mud(s)
    lumps(s, ((-6.5, 9, .7), (-3.4, 6.6, .4), (5.6, 7.4, .5), (8.8, 12, .9), (3.4, 5.4, .3), (-9.5, 15, 1.0), (.5, 16, .6)))
    for i in range(6):                                                 # boards to walk on, not all of them flat
        with s.push(-4.6 + i * .25, 5.4 + i * 1.15, .04, 6 + (i * 37) % 12):
            s.box(-1.1, -.22, 0, 1.1, .2, .07, "wood" if i % 2 else "wood+1", line=True)
    for i, x in enumerate((-12, -8, -4, 0, 4, 8, 12)):
        s.bar((x, 25, 0), (x + (i % 3 - 1) * .1, 25, 1.3), "orange+1", .12)
        s.bar((x, 25, 1.1), (x + 4, 25, 1.05), "orange", .08)
    rubble(s, 2.3, 8.0, 1.0)
    with s.push(-5.2, 9.6, .3, 40):                                     # a thick beam, stuck in the mud
        s.box(-1.5, -.2, 0, 1.5, .2, .34, "wood-1", line=True)
    crane(s, -17, 50, 24, 18)
    with s.push(-3.0, 38):
        shell(s, 14, 8)

    def hand(px):
        puddles(px, s, ((-.9, 6.8, 1.7, .9), (6.4, 9.4, 1.8, .9), (-7.6, 7.2, 1.5, .7), (1.6, 10.6, 1.8, .8), (2.4, 4.9, 1.0, .3)), "555", "211")
    return Shot(s, hand)


@place(67)
def on_site():
    """Looks south: the unfinished building close to us, brick up to the second storey, scaffold on its left half."""
    s = dull(180, 0, 0, 1.7, 112, 51)
    mud(s, -3)
    crane(s, 15, 34, 17, -13)
    with s.push(-6.6, 12.4, 0, 9):
        shell(s, 15, 8)
    s.ball((13.4, 13.6, 0), (3.2, 2.2, 2.0), "sand+1")                     # a heap of sand
    s.ball((12.3, 12.6, 0), (1.9, 1.4, 1.3), "sand", shadow=False)
    for i in range(3):                                                     # bricks on a board
        for j in range(3 - i):
            with s.push(6.0 + j * .62 + i * .3, 8.6, i * .36):
                s.box(0, 0, 0, .6, .5, .34, ("brick+1", "brick", "brick+1")[(i + j) % 3], line=True)
    with s.push(-6.6, 7.6, .25, 40):                                       # a thick beam, stuck in the mud
        s.box(-1.2, -.18, 0, 1.2, .18, .3, "wood-1", line=True)
    rubble(s, 2.0, 8.0, .9)
    lumps(s, ((-3.6, 7.4, .4), (10.4, 9.4, .5)))
    return Shot(s, lambda px: puddles(px, s, ((-.4, 7.4, 1.8, .7), (-6.4, 8.2, 1.3, .6), (4.0, 7.8, 1.0, .4)), "555", "211"))


@place(68)
def pipes():
    """Looks west: two concrete pipes, each as high as a child, lie in the mud."""
    s = dull(270, 0, 0, 1.6, 150, 34)
    mud(s, -4)
    c = "concrete"
    for x, y, a, L in ((-1.6, 8.2, 24, 4.6), (1.9, 7.6, 14, 4.6)):
        with s.push(x, y, 0, a):
            R = .98
            s.cyl((0, 0, R), (0, L, R), R, c, bands=[(0, .22, lighter(c, 1)), (L * .5, L * .5 + .1, lighter(c, -1))], line=True)
            s.cyl((0, -.012, R), (0, -.002, R), R, lighter(c, 1), line=True)
            s.cyl((0, -.03, R), (0, -.014, R), R * .8, "black", shadow=False)
    lumps(s, ((-4.8, 6.6, .5), (-.6, 6.9, .4), (4.3, 6.6, .5), (7.0, 9, .7), (-7.6, 10, .8), (.2, 13.5, .7)))
    for x, y, a, w in ((-6.4, 7.4, 70, 1.3), (5.6, 10.6, 30, 1.6), (5.4, 10.4, 40, 1.4)):
        with s.push(x, y, .1, a):
            s.box(-w, -.12, 0, w, .12, .08, "wood+1", line=True)
    rubble(s, 6.6, 8.6, .95)                                            # rubbish on the right, two iron hoops nearer
    for x, y, q in ((4.1, 9.4, .3), (3.3, 6.2, .3)):
        for i in range(12):
            a, b = i * math.pi / 6, (i + 1) * math.pi / 6
            s.bar((x + math.cos(a) * q, y, q + math.sin(a) * q), (x + math.cos(b) * q, y, q + math.sin(b) * q), "rust+1", .07)
    with s.push(-15, 34):
        shell(s, 13, 8)
    crane(s, 13, 48, 22, 12)
    for i in range(9):
        s.bar((-18 + i * 4.5, 24, 0), (-18 + i * 4.5, 24, 1.4), "orange+1", .12)
        s.bar((-18 + i * 4.5, 24, 1.2), (-13.5 + i * 4.5, 24, 1.2), "orange", .08)

    def hand(px):
        puddles(px, s, ((-3.6, 5.6, 1.4, .5), (3.2, 5.3, 1.3, .4), (7.4, 11.5, 1.6, .8)), "555", "211")
        for x, y in ((-1.6, 8.2), (1.9, 7.6)):                           # light catches the lower lip of the bore
            a, b, k = px.at(s.pt((x, y, .98)))
            r = .98 * .8 * k
            for i in range(20):
                t = math.pi * (.15 + .7 * i / 19)
                px.put(round(a + math.cos(t) * (r - 1)), round(b + math.sin(t) * (r - 1)), "334")
                px.put(round(a + math.cos(t) * (r - 2)), round(b + math.sin(t) * (r - 2)), "112")
    return Shot(s, hand)


@place(57)
def in_shell():
    """Inside the unfinished building, looking south: block walls with ragged tops, open sky, props, mud."""
    s = dull(180, 0, 0, 1.6, 104, 37)
    W, D = 9.0, 6.6
    s.ground(-W / 2, -3, W / 2, D, "mud+1")
    top = [(-4.5, 3.0), (-3.7, 3.0), (-3.7, 2.7), (-2.9, 2.7), (-2.9, 2.4), (-1.2, 2.4), (-1.2, 2.1), (-.4, 2.1), (-.4, 1.8), (.9, 1.8), (.9, 2.4), (2.1, 2.4), (2.1, 2.7), (2.9, 2.7), (2.9, 3.0), (4.5, 3.0)]
    f = Front(9, 3)
    for r in range(1, 11):
        f.line([(0, r * .3), (9, r * .3)], "concrete-1")
    for r in range(10):
        for i in range(16):
            x = i * .6 + (.3 if r % 2 else 0)
            f.line([(x, r * .3), (x, r * .3 + .3)], "concrete-1")
    f.courses(BLOCKS, {"d": "concrete-1", "l": "concrete+1"}, .6, .3, None, (3, 2))
    q = s.poly([(-4.5, D, 0), (4.5, D, 0)] + [(x, D, z) for x, z in top[::-1]], "concrete", f)
    q.marks += [("poly", [(5.6, .9), (7.0, .9), (7.0, 2.1), (5.6, 2.1)], "@555", 0), ("poly", [(5.6, .9), (7.0, .9), (7.0, 1.35), (5.6, 1.35)], "@444", 0),
                ("poly", [(5.5, 2.1), (7.1, 2.1), (7.1, 2.3), (5.5, 2.3)], "concrete+2", 0), ("poly", [(5.5, .8), (7.1, .8), (7.1, .9), (5.5, .9)], "concrete-3", 0)]
    for side in (-1, 1):
        g = Front(9.6, 3)
        for r in range(1, 11):
            g.line([(0, r * .3), (9.6, r * .3)], "concrete-2" if side < 0 else "concrete-1")
        if side > 0:
            g.rect(6.2, 0, 7.3, 2.1, "black+1")
            g.rect(6.1, 2.1, 7.4, 2.32, "concrete+1")
        s.quad((side * W / 2, -3, 0), (0, 9.6, 0), (0, 0, 3.0), "concrete", g, step=-1 if side < 0 else 0)
    for i in range(5):                                                   # bare beams across, with the sky between
        y = 1.0 + i * 1.35
        if i != 2:
            s.box(-4.5, y, 3.0, 4.5, y + .16, 3.2, "wood+1", bottom=True)
    s.box(-4.5, 4.9, 3.2, -1.4, 6.6, 3.26, "wood", bottom=True)
    for x, y in ((-1.6, 4.2), (1.7, 3.8)):                               # steel props
        s.bar((x, y, 0), (x, y, 3.0), "red+1", .09)
        s.box(x - .14, y - .14, 0, x + .14, y + .14, .04, "red")
        s.bar((x - .12, y, 1.6), (x + .12, y, 1.6), "steel+1", .06)
    lumps(s, ((-2.7, 3.2, .3), (2.4, 2.9, .26), (.9, 5.7, .4)))
    return Shot(s, lambda px: puddles(px, s, ((.9, 3.3, .9, .5), (-1.9, 4.7, .9, .4)), "555", "211"))


# --- Crash Lane ---------------------------------------------------------------------

def crash_road(s):
    """Crash Lane: it runs from the near left to the far right, and a long red building stands on the right of it."""
    s.ground(-300, -5, 300, 300, "grass")
    s.poly([(-9.5, 2, .02), (-1.6, 2, .02), (30, 92, .02), (24, 92, .02)], "tar", shadow=False)
    for a, b in (((-9.5, 2), (24, 92)), ((-1.6, 2), (30, 92))):
        s.poly([(a[0], a[1], .03), (a[0] + .3, a[1], .03), (b[0] + .3, b[1], .03), (b[0], b[1], .03)], "concrete+1", shadow=False)
    for i in range(16):
        t0, t1 = i / 16, (i + .45) / 16
        x = lambda t: -5.55 + 32.55 * t
        y = lambda t: 2 + 90 * t
        s.poly([(x(t0) - .07, y(t0), .035), (x(t0) + .07, y(t0), .035), (x(t1) + .07, y(t1), .035), (x(t1) - .07, y(t1), .035)], "white", shadow=False)


def red_block(s, x, y):
    """The red building: four square windows in a row and more beyond the edge of the picture."""
    f = Front(16, 5.2)
    f.bricks("brick")
    f.rect(0, 0, 16, .4, "dbrick-1")
    for i in range(6):
        f.window(1.0 + i * 2.2, 2.4, 1.25, 1.35, "cross", "white", lintel="stone", lit=i == 1)
    f.rect(0, 4.75, 16, 5.0, "stone-1")
    with s.push(x, y):
        building(s, 16, 9, 5.2, "brick", f, flat=True)


@place(69)
def crash_lane():
    """Looks north up Crash Lane to the airport gate."""
    s = view(0, 0, 0, 1.75, 140, 30, sky=Sky("north", town=.7))
    crash_road(s)
    red_block(s, 5.8, 15.5)
    with s.push(27, 94):                                                  # the airport gate, far off
        fence(s, -40, -4, 0, 3, 4)
        s.box(-4.4, 0, 0, -3.6, .6, 4.4, "concrete+1")
        s.box(3.6, 0, 0, 4.4, .6, 4.4, "concrete+1")
        s.box(-4.8, -.1, 4.4, 4.8, .7, 5.6, "blue")
    s.box(2.8, 8.4, .5, 5.8, 8.46, 1.12, "@777")
    for x in (3.2, 5.4):
        s.bar((x, 8.5, 0), (x, 8.5, .5), "iron+2", .1)
    tufts(s, -20, 8, -7, 34, 30, "grass", 4)

    def hand(px):
        x, y, k = px.at(s.pt((4.3, 8.4, .82)))
        px.text(x, round(y) - 2, "CRASH LANE", "001", small=True, centre=True)
    return Shot(s, hand)


@place(70)
def crash_lane_end():
    """Still on Crash Lane, farther west: the same road and the same red building."""
    s = view(270, 0, 0, 1.75, 140, 30, shade_step=0, sky=Sky("west", town=.7))
    crash_road(s)
    red_block(s, 5.8, 15.5)
    s.sprite((-22, 34, 0), leafy(9, 5, "goldleaf", 1))
    tufts(s, -22, 8, -7, 34, 30, "grass", 9)
    return Shot(s)


# --- the canal -------------------------------------------------------------------------

def in_water(code):
    """The water's version of a colour: each channel one level down, the blue kept. All are Next colours."""
    r, g, b = code >> 6, code >> 3 & 7, code & 7
    return max(0, r - 2) << 6 | max(0, g - 1) << 3 | max(1, b - 1)


def water(px, s, mask, y0, ripples=("134", "245"), shift=1):
    """Fills mask with the mirrored picture. y0: the row of the far water edge, or a function of x."""
    q = px.q.copy()
    h, w = q.shape
    for x in range(w):
        col_ = np.nonzero(mask[:, x])[0]
        if not len(col_):
            continue
        e = y0(x) if callable(y0) else y0
        for y in col_:
            d = y - e
            k = (1 if (int(d) // 2) % 3 == 1 else 0) * shift
            sy = int(round(e - 1 - d))
            xx = min(w - 1, max(0, x + k))
            c = q[max(0, sy), xx]
            px.q[y, x] = in_water(int(c))
    for i in range(46):                                                    # long flat ripples
        y = int(5 + (i * 29) % (h - 5))
        x = (i * 83 + 11) % w
        L = 4 + (y * 9) // h + i % 4
        if all(0 <= x + j < w and mask[y, x + j] for j in range(L)):
            for j in range(L):
                px.put(x + j, y, ripples[i % 2])
    px.q[mask] = tidy(px.q)[mask]


@place(74)
def canal_wide():
    """Looks east over the canal at its widest. Mills on the far side stand in the water."""
    s = view(90, 0, 0, 1.75, 146, 31, sky=Sky("east", town=.8))
    s.ground(-60, -4, 60, 5.0, "path", face=flags(120, 9, size=1.0))
    s.box(-60, 5.0, -.7, 60, 5.7, .04, "stone")
    for i in range(-14, 15):
        s.quad((i * 1.7, 5.0, .045), (.05, 0, 0), (0, .7, 0), "stone-2", shadow=False)
    s.ground(-200, 5.7, 200, 34, "water", z=-.7)
    s.box(-200, 34, -.7, 200, 35.4, .75, "stone", top="stone+1")
    for i in range(-22, 23):                                              # its blocks
        s.quad((i * 2.9 + (i * 7 % 5) * .2, 33.98, -.7), (.16, 0, 0), (0, 0, 1.45), "stone-2", shadow=False)
    s.ground(-200, 35, 200, 200, "grass", z=.5)
    for x, w, h, c, k in ((-31, 17, 11, "brick", 3), (-12, 15, 8.4, "dbrick", 5), (5, 19, 12.4, "brick", 8), (26, 14, 8, "dbrick", 6)):
        with s.push(x, 38, .5):
            building(s, w, 12, h, c, works_front(c, w, h, k, far=True), flat=(k % 2 == 0), rise=3)
    s.cyl((1.8, 48, 0), (1.8, 48, 26), 1.3, "brick", .9)

    def hand(px):
        m = np.isin(px.q, [int(c, 8) for c in ("123", "234", "012")]) & (s.I >= 0)
        _, e, _ = px.at(s.pt((0, 34, -.7)))
        ys = np.mgrid[0:72, 0:256][0]
        m = (ys >= round(e)) & np.isin(s.I, [i for i, z in enumerate(s.surf) if z.c == "water"]) & (px.q == px.q)
        water(px, s, m, round(e))
    return Shot(s, hand)


def waters(s):
    return np.isin(s.I, [i for i, z in enumerate(s.surf) if z.c == "water"])


def hump(s, x0, x1, y0, y1, rise=2.6, c="brick", arch=3.4):
    """A brick bridge that goes over from x0 to x1, y0 its near side."""
    n = 18
    top = [(x0 + (x1 - x0) * i / n, .1 + rise * math.sin(math.pi * i / n) ** 1.1) for i in range(n + 1)]
    m = (x0 + x1) / 2
    a = [(m + arch * math.cos(t), -.7 + 2.35 * math.sin(t)) for t in np.linspace(0, math.pi, 13)]
    for y, st in ((y1, -1), (y0, 0)):
        pts = [(x, y, z + .85) for x, z in top[::-1]] + [(x0, y, -.7), (a[-1][0], y, -.7)] + [(p, y, q) for p, q in a[::-1][1:-1]] + [(a[0][0], y, -.7), (x1, y, -.7)]
        f = s.poly(pts, c, step=st)
        if st == 0:
            u = lambda p, q: ((s.pt((p, y, q)) - f.o) @ f.eu, (s.pt((p, y, q)) - f.o) @ f.ev)
            for i in range(26):                                            # odd bricks, and the ring of the arch
                bx, bz = x0 + .6 + (i * 1.37) % (x1 - x0 - 1.2), .3 + (i * .43) % 2.4
                tz = .1 + rise * math.sin(math.pi * (bx - x0) / (x1 - x0)) ** 1.1 + .4
                if bz < tz and math.hypot((bx - m) / (arch + .6), (bz + .7) / 2.9) > 1:
                    f.marks.append(("poly", [u(bx, bz), u(bx + .5, bz), u(bx + .5, bz + .18), u(bx, bz + .18)], lighter(c, -1 if i % 3 else 1), 0))
            for (p, q), (p2, q2) in zip(a, a[1:]):
                k = 1.16
                f.marks.append(("poly", [u(p, q), u(p2, q2), u(m + (p2 - m) * k, -.7 + (q2 + .7) * k), u(m + (p - m) * k, -.7 + (q + .7) * k)], "stone", 0))
            for (p, q), (p2, q2) in zip(top, top[1:]):
                f.marks.append(("poly", [u(p, q + .7), u(p2, q2 + .7), u(p2, q2 + .87), u(p, q + .87)], "stone+1", 0))
    for (p, q), (p2, q2) in zip(top, top[1:]):
        s.quad((p, y0, q), (0, y1 - y0, 0), (p2 - p, 0, q2 - q), "path")
    for (p, q), (p2, q2) in zip(a, a[1:]):
        s.quad((p, y0, q), (0, y1 - y0, 0), (p2 - p, 0, q2 - q), lighter(c, -2))


@place(85)
def canal_side():
    """Looks west along the towpath; the bridge is ahead."""
    s = view(270, -.6, 0, 1.7, 144, 35, shade_step=0, sky=Sky("west", town=.7), turn=8)
    s.ground(-200, -5, -2.2, 200, "dry")
    s.ground(-2.2, -5, 1.6, 200, "sand-1", z=.01)
    s.box(1.6, -5, -.7, 2.2, 200, .05, "stone+1")
    s.ground(2.2, -5, 13, 200, "water", z=-.7)
    s.box(13, -5, -.7, 14.4, 200, .5, "stone")
    for i in range(22):                                                    # the blocks of both edges
        y = 3.4 + i * 1.5
        s.quad((1.6, y, .055), (.6, 0, 0), (0, .1, 0), "stone-2", shadow=False)
        s.quad((12.98, y, -.7), (0, .14, 0), (0, 0, 1.2), "stone-2", shadow=False)
        s.quad((13, y, .505), (1.4, 0, 0), (0, .12, 0), "stone-2", shadow=False)
    s.ground(13.6, -5, 200, 200, "grass", z=.1)
    with s.push(2.2 + 5.4, 34, 0, 0):
        hump(s, -8, 8, 0, 3.4, 2.8, "brick", 4.0)
    with s.push(17, 52, 0, 0):
        building(s, 8, 8, 6, "dbrick", None, rise=3)
        chimney(s, 1, 4, 9, "dbrick", 2)
    for y in (7.5, 15, 25):
        s.cyl((1.3, y, 0), (1.3, y, .5), .13, "iron+1", .11, line=True)
    s.sprite((-6.0, 11, 0), leafy(7.6, 81, "goldleaf", 1, shade=1))
    s.sprite((-11, 24, 0), leafy(9, 82, "goldleaf", 1))
    s.sprite((19, 23, .1), leafy(8, 83, "goldleaf", -1))
    s.sprite((25, 38, .1), leafy(9, 84, "goldleaf", -1))
    tufts(s, -9, 5, -2.4, 30, 26, "dry", 3)
    for i in range(16):                                                     # reeds by the far side
        s.sprite((12.6 - (i % 3) * .3, 11 + i * 1.3, -.7), tuft("goldleaf", i, 1))

    def hand(px):
        m = waters(s)
        e = lambda x: s.horizon + .7
        q = px.q.copy()
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            z = s.f * (1.7 + .7) / max(1, (y + .5 - s.horizon))
            my = int(round(2 * s.horizon - y + s.f * 1.4 / z))              # the point as far above the water as this is below
            c = q[max(0, min(71, my)), min(255, x + (1 if (y // 2) % 3 == 1 else 0))]
            px.q[y, x] = in_water(int(c)) if not m[max(0, min(71, my)), x] else int("134", 8)
        for i in range(26):
            y = 40 + (i * 7) % 30
            x = 134 + (i * 37) % 110
            L = 3 + (y - 38) // 4
            if all(x + j < 256 and m[y, x + j] for j in range(L)):
                for j in range(L):
                    px.put(x + j, y, "356" if i % 2 else "134")
        px.q[m] = tidy(px.q)[m]
    return Shot(s, hand)


@place(86)
def bridge():
    """Looks north at the bridge over the canal. The old house stands on the far side."""
    s = view(0, 0, 0, 1.7, 140, 37, sky=Sky("north", town=.6))
    s.ground(-200, -5, 200, 7.0, "dry")
    s.ground(-60, 4.0, 60, 7.0, "sand", z=.01)
    s.box(-60, 7.0, -.7, 60, 7.5, .05, "stone")
    s.ground(-200, 7.5, 200, 19, "water", z=-.7)
    s.box(-200, 19, -.7, 200, 20.8, .05, "stone", top="stone+1")
    for i in range(-14, 15):                                                  # its blocks
        s.quad((i * 1.9 + (i * 7 % 5) * .15, 18.98, -.7), (.13, 0, 0), (0, 0, .75), "stone-2", shadow=False)
        s.quad((i * 1.9 + (i * 7 % 5) * .15, 19, .055), (.13, 0, 0), (0, 1.8, 0), "stone-1", shadow=False)
    s.ground(-200, 20.8, 200, 200, "dry", z=.05)
    # the bridge goes away from us: a road that climbs, its two walls, and the arch seen from the side
    n = 14
    zz = [.05 + 2.1 * math.sin(math.pi * i / n) for i in range(n + 1)]
    yy = [6.2 + 14.6 * i / n for i in range(n + 1)]
    for i in range(n):
        s.quad((-1.7, yy[i], zz[i]), (3.4, 0, 0), (0, yy[i + 1] - yy[i], zz[i + 1] - zz[i]), "path+1" if i % 2 else "path", None)
        for x in (-1.7, 1.7):
            q = -1 if x < 0 else 1
            s.poly([(x, yy[i], zz[i] - .3), (x, yy[i + 1], zz[i + 1] - .3), (x, yy[i + 1], zz[i + 1] + 1.0), (x, yy[i], zz[i] + 1.0)], "brick")
            s.poly([(x + q * .35, yy[i], -.7), (x + q * .35, yy[i + 1], -.7), (x + q * .35, yy[i + 1], zz[i + 1] + 1.0), (x + q * .35, yy[i], zz[i] + 1.0)], "brick")
            s.quad((min(x, x + q * .35) - .04, yy[i], zz[i] + 1.0), (.43, 0, 0), (0, yy[i + 1] - yy[i], zz[i + 1] - zz[i]), "stone+1")
    for x in (-1.88, 1.88):                                                  # the piers at its foot
        s.box(x - .36, 5.7, 0, x + .36, 6.4, 1.45, "brick", face=wallmarks("brick", .72, 1.45), line=True)
        s.box(x - .44, 5.6, 1.45, x + .44, 6.5, 1.62, "stone+1", line=True)
        s.ball((x, 6.05, 1.8), .22, "stone")
    with s.push(3.2, 36, .15):
        old_house(s)
    s.sprite((-8.4, 24, .15), bare(8, 5))
    s.sprite((16, 28, .15), bare(8, 9))
    s.sprite((-19, 30, .15), leafy(8, 86, "goldleaf", -1))
    tufts(s, -14, 21, 16, 34, 26, "dry", 3, .15)
    for i in range(12):
        s.sprite((-12 + i * .8 if i < 8 else 4 + i * .6, 18.6, -.7), tuft("goldleaf", i, 1))
    tufts(s, -9, 3.6, -2.6, 6.4, 7, "dry", 1)
    tufts(s, 2.8, 3.6, 9, 6.4, 7, "dry", 2)

    def hand(px):
        m = waters(s)
        _, e, _ = px.at(s.pt((0, 19, -.7)))
        water(px, s, m, round(e))
    return Shot(s, hand)


def old_house(s, close=False):
    """The deserted house: three floors, slates gone, boards, one crooked chimney. 9 m wide. Its door is in the middle."""
    w, h = 9, 7.2
    f = Front(w, h)
    c = "dbrick"
    f.bricks(c)
    f.rect(0, 0, w, .5, lighter(c, -2))
    f.poly([(0, 4.2), (.9, 4.6), (1.5, 5.6), (.8, 6.4), (0, 6.6)], "stone-2")
    f.poly([(6.6, .5), (7.4, .5), (8.0, 1.5), (7.5, 2.2), (6.8, 1.6)], "stone-2")
    f.window(.9, 1.1, 1.5, 1.7, "boarded", "stone-2", lintel="stone-1", sill="stone-1")
    f.window(6.6, 1.1, 1.5, 1.7, "broken", "wood-1", lintel="stone-1", sill="stone-1")
    f.window(1.0, 4.4, 1.3, 1.6, "broken", "wood-1", lintel="stone-1", sill="stone-1")
    f.window(3.9, 4.4, 1.2, 1.6, "boarded", "wood-1", lintel="stone-1", sill="stone-1")
    f.window(6.7, 4.4, 1.3, 1.6, "broken", "wood-1", lintel="stone-1", sill="stone-1")
    f.line([(5.6, 7.2), (5.3, 6.4), (5.8, 5.6), (5.4, 4.6), (5.9, 3.8), (5.6, 3.1)], lighter(c, -3), .05)      # a long crack
    f.rect(3.5, 0, 5.5, 2.9, "stone-1")
    f.rect(3.65, 0, 5.35, 2.75, "stone-3")
    f.rect(3.75, .1, 5.25, 2.6, "rust")                                      # the rusty iron door
    for x in (3.75, 4.25, 4.75):
        f.rect(x, .1, x + .06, 2.6, "rust-2")
    for z in (.3, 1.25, 2.3):
        f.rect(3.75, z, 5.25, z + .12, "rust+1")
        for i in range(4):
            f.rect(3.85 + i * .4, z + .03, 3.93 + i * .4, z + .09, "rust+3")
    f.poly([(4.3, .5), (4.7, .45), (4.75, 1.1), (4.45, 1.2)], "rust+2")
    f.poly([(4.85, 1.45), (5.15, 1.5), (5.1, 2.2), (4.9, 2.1)], "rust+1")
    f.rect(5.0, 1.2, 5.12, 1.42, "iron+2")
    building(s, w, 7, h, c, f, wallmarks(c, 7, h), "slate-1", 2.6)
    for x, z, a, b in ((1.2, .5, 1.5, .7), (5.4, 1.2, 1.7, .8), (3.2, 1.7, 1.0, .5), (7.2, .3, 1.0, .6)):         # holes in the roof
        y0 = z * 3.5 / 2.6 - .02
        k = 2.6 / 3.5
        s.poly([(x, y0, h + y0 * k + .04), (x + a, y0 + .1, h + (y0 + .1) * k + .04), (x + a * .8, y0 + b, h + (y0 + b) * k + .04), (x + a * .1, y0 + b * .8, h + (y0 + b * .8) * k + .04)], "black", shadow=False)
    with s.push(8.0, 3.5, h + 2.4, 0):
        s.box(-.45, -.3, -1, .45, .3, .9, "dbrick")
        s.box(-.38, -.25, .9, .3, .25, 1.4, "dbrick+1")
    chimney(s, .8, 3.5, h + 2.5, "dbrick", 1)


# --- car park -----------------------------------------------------------------------------

def float_(s, c="red+1"):
    """A milk float: a cab with a low flat bed behind it. It points to the left, 4.6 m long."""
    cab = [(0, .35), (0, 1.1), (.18, 2.05), (1.5, 2.1), (1.5, .35)]
    f = Face(1.5, 1.8)
    f.poly([(.2, 1.15), (.32, 1.92), (.95, 1.95), (.95, 1.15)], "glass+1")
    f.poly([(.3, 1.25), (.36, 1.85), (.62, 1.86)], "glass+3")
    f.rect(1.05, .45, 1.1, 2.05, lighter(c, -2))
    f.oval(.86 - .46, -.08, .86 + .46, .84, "black")
    d = lighter(c, -1)
    b = Front(3.1, .42)
    b.text(1.05, .21, "MILK", .4, "@777")
    s.box(1.5, 0, .5, 4.6, 1.7, .92, c, top="wood", face=b, line=True)
    s.box(1.5, .02, .92, 1.6, 1.68, 1.5, d)
    extrude(s, cab, 0, 1.7, f, c, [c, "glass+1", c, d, d, None])
    s.box(1.6, .1, .3, 4.5, 1.6, .5, "black+1")
    for x in (.86, 3.7):
        wheel(s, x, .06, .36)
        wheel(s, x, 1.62, .36)
    s.box(-.08, 0, .36, .02, 1.7, .5, "steel+1")
    for y in (.25, 1.45):
        s.box(-.04, y - .12, .62, 0, y + .12, .86, "@776")


@place(76)
def car_park():
    """Looks north over a large car park, empty but for one van."""
    s = view(0, 0, 0, 1.75, 146, 32, shade_step=0, sky=Sky("north", town=.9))
    s.ground(-200, -5, 200, 200, "tar+1")
    s.ground(-200, 38, 200, 200, "dry", z=.02)
    for row in (4.6, 11.6, 19.6, 29):                                         # bays
        for i in range(-12, 13):
            s.ground(i * 2.7 - .06, row, i * 2.7 + .06, row + 4.6, "white+1", z=.01, shadow=False)
        s.ground(-33, row + 4.5, 33, row + 4.62, "white+1", z=.01, shadow=False)
    for x, y, a in ((-6, 7, 0), (6.4, 9.6, 1), (1.2, 17, 1), (-11, 15, 0)):
        s.poly([(x, y, .012), (x + 1.4, y + .2, .012), (x + 1.7, y + 1.0, .012), (x + .4, y + 1.3, .012), (x - .3, y + .7, .012)], "tar-1", shadow=False)
    with s.push(.2, 9.6, 0, 6):
        float_(s)
    for zz in (.55, 1.05):                                                     # the rail: from the near left to the middle, then across
        s.bar((-5.4, 5.4, zz), (-1.6, 20, zz), "blue", .09)
        s.bar((-1.6, 20, zz), (40, 20, zz), "blue", .09)
    for i in range(5):
        t = i / 4
        s.bar((-5.4 + 3.8 * t, 5.4 + 14.6 * t, 0), (-5.4 + 3.8 * t, 5.4 + 14.6 * t, 1.1), "blue-1", .1)
    for i in range(8):
        s.bar((-1.6 + i * 4, 20, 0), (-1.6 + i * 4, 20, 1.1), "blue-1", .1)
    with s.push(-33, 38):
        railings(s, 0, 66, 0, 1.3, "steel-1", .5)
    for x, y in ((-10.8, 24, ), (13.5, 24)):
        lamp(s, x, y, 1 if x < 0 else -1, 6.4)
    with s.push(10, 46):
        building(s, 24, 10, 8, "dbrick", works_front("dbrick", 24, 8, 3, far=True), flat=True)
    s.sprite((-19, 44, 0), leafy(9, 91, "leaf", -1))
    s.sprite((-27, 41, 0), leafy(8, 92, "leaf", -1))
    return Shot(s)


# --- the tall fence ----------------------------------------------------------------------

def windsock(s, x, y, h=6):
    s.bar((x, y, 0), (x, y, h), "white+1", .14)
    for i in range(5):
        s.cyl((x + .1 + i * .55, y, h - .4 - i * .08), (x + .1 + (i + 1) * .55, y, h - .4 - (i + 1) * .08), .42 - i * .05, "red+1" if i % 2 == 0 else "white+2", .37 - i * .05, shadow=False)


def hangar(s, w=22, d=20, c="steel", door="blue", open_=False):
    """An arched hangar. Its front at y = 0."""
    n = 14
    h, r = 3.0, 4.6
    pts = [(w / 2 - w / 2 * math.cos(math.pi * i / n), h + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    f = s.poly([(0, 0, 0), (w, 0, 0)] + [(a, 0, b) for a, b in pts[::-1]], c)
    u = lambda p, q: ((s.pt((p, 0, q)) - f.o) @ f.eu, (s.pt((p, 0, q)) - f.o) @ f.ev)
    a, b = w * .12, w * .88
    f.marks.append(("poly", [u(a, 0), u(b, 0), u(b, 4.6), u(a, 4.6)], "black+1" if open_ else door, 0))
    for i in range(1, 6):
        x = a + (b - a) * i / 6
        if not open_ or i in (1, 5):
            f.marks.append(("line", [u(x, 0), u(x, 4.6)], lighter(door, -2), .1))
    if open_:
        for p, q in ((a, a + (b - a) / 6), (b - (b - a) / 6, b)):
            f.marks.append(("poly", [u(p, 0), u(q, 0), u(q, 4.6), u(p, 4.6)], door, 0))
    f.marks.append(("poly", [u(w * .3, 5.2), u(w * .7, 5.2), u(w * .7, 6.4), u(w * .3, 6.4)], "white+2", 0))
    for (p, q), (p2, q2) in zip(pts, pts[1:]):
        s.quad((p, 0, q), (0, d, 0), (p2 - p, 0, q2 - q), c)
    s.quad((0, d, 0), (0, -d, 0), (0, 0, h), c)
    s.quad((w, 0, 0), (0, d, 0), (0, 0, h), c)


def tower(s, x, y, h=9):
    """The control tower."""
    with s.push(x, y):
        s.box(-2, -2, 0, 2, 2, h, "white", face=(lambda f: (f.rect(1.6, 0, 2.6, 2.2, "blue"), [f.rect(1.7, 3 + i * 2, 2.5, 4 + i * 2, "glass+1") for i in range(int((h - 3) / 2))], f)[-1])(Front(4, h)))
        g = Front(5.6, 2.2)
        g.rect(.1, .3, 5.5, 1.9, "glass+2")
        for i in range(1, 5):
            g.rect(i * 1.12 - .07, .3, i * 1.12 + .07, 1.9, "white+1")
        s.box(-2.8, -2.8, h, 2.8, 2.8, h + 2.2, "white+1", face=g, sideface=g)
        s.box(-3.2, -3.2, h + 2.2, 3.2, 3.2, h + 2.6, "blue")
        s.bar((0, 0, h + 2.6), (0, 0, h + 5.4), "steel", .1)
        s.ball((0, 0, h + 5.4), .24, "@600")


def light_plane(s, c="white+1", stripe="blue"):
    """A light plane with a low wing and its cabin on top. It points to the right. 8 m long, 9 m across. x = 0 is the tail."""
    pts = [(0, 1.45), (0, 1.75), (.5, 1.95), (3.7, 2.15), (4.2, 2.72), (5.3, 2.72), (6.1, 2.15), (7.5, 2.05), (7.9, 1.75), (7.7, 1.3), (6.8, 1.0), (4.0, 1.0)]
    f = Face(8, 2)
    f.poly([(0, 1.46), (3.6, 1.24), (7.7, 1.36), (7.8, 1.54), (3.6, 1.46), (0, 1.58)], stripe)
    f.poly([(3.85, 2.12), (4.25, 2.64), (4.7, 2.64), (4.7, 2.12)], "glass+1")
    f.poly([(4.82, 2.12), (4.82, 2.64), (5.26, 2.64), (5.95, 2.12)], "glass+1")
    f.poly([(4.0, 2.25), (4.28, 2.6), (4.55, 2.62)], "glass+3")
    f.poly([(4.9, 2.25), (4.9, 2.62), (5.2, 2.62)], "glass+3")
    f.line([(5.95, 1.1), (5.95, 2.05)], "white-1")
    d = lighter(c, -1)
    extrude(s, pts, -.5, .5, f, c, [d, c, c, "glass+1", c, "glass+2", c, c, d, d, d, d])
    s.poly([(-.1, 0, 1.7), (1.1, 0, 1.85), (.55, 0, 3.4), (-.25, 0, 3.4)], stripe, line=True)       # the fin
    s.poly([(0, -1.7, 1.8), (.9, -1.5, 1.8), (.9, 1.5, 1.8), (0, 1.7, 1.8)], c, line=True)
    for q in (-1, 1):                                                                              # the wing, low, swept back
        a, b, e = [(5.6, q * .45, 1.2), (3.3, q * .45, 1.2), (2.2, q * 4.4, .82)], None, (3.4, q * 4.4, .82)
        s.poly([a[0], a[1], a[2], e], lighter(c, 1 if q > 0 else 0), line=True)
        s.poly([(2.2, q * 4.4, .825), e, (3.79, q * 3.7, .888), (2.395, q * 3.7, .888)], stripe, shadow=False)
    s.cyl((7.85, 0, 1.68), (8.15, 0, 1.68), .2, "red", .06, line=True)
    for a in (28, 208):
        q = math.radians(a)
        s.bar((8.0, 0, 1.68), (8.0, math.cos(q) * .95, 1.68 + math.sin(q) * .95), "black+2", .13)
    for x, y in ((7.0, 0), (4.5, -1.15), (4.5, 1.15)):
        s.bar((x, y * .4, 1.05), (x, y, .28), "steel", .09)
        s.cyl((x, y - .08, .25), (x, y + .08, .25), .25, "black+1")
        s.cyl((x, y - .1, .25), (x, y - .08, .25), .11, "steel+1", shadow=False)


def field_(s, runway=30, base="grass"):
    """The airfield: grass and a runway that crosses the view."""
    s.ground(-300, 0, 300, 300, base)
    s.ground(-300, 14, 300, 300, lighter(base, -1), z=.01, shadow=False)
    s.ground(-300, runway, 300, runway + 12, "concrete", z=.03, shadow=False)
    for i in range(-14, 15):
        s.ground(i * 9, runway + 5.6, i * 9 + 5, runway + 6.4, "white+1", z=.04, shadow=False)


@place(77)
def fence_keep_out():
    """Looks north-west: the fence across the way, KEEP OUT, hangars behind."""
    s = view(330, 0, 0, 1.7, 142, 40, shade_step=0, sky=Sky("north", town=.7))
    field_(s, 34)
    s.ground(-90, -3, 90, 7.4, "path-1", z=.02, face=None)
    s.ground(-90, 6.4, 90, 8.6, "grass+1", z=.03, shadow=False)
    with s.push(-24, 52):
        hangar(s, 22)
    with s.push(4, 56):
        hangar(s, 22, open_=True)
    fence(s, -14, 14, 8, 3.0, 3.5)
    tufts(s, -10, 7.0, 10, 8.0, 16, "grass", 3)
    return Shot(s)


@place(78)
def fence_tower():
    """Looks north: the fence turns a corner; the control tower and the windsock are inside."""
    s = view(0, 0, 0, 1.7, 140, 42, shade_step=0, sky=Sky("north", town=.7), turn=0)
    field_(s, 38)
    s.ground(-90, -3, 90, 7.2, "dry", z=.02)
    tower(s, 5.4, 33, 8.2)
    with s.push(9, 34):
        s.box(0, 0, 0, 14, 7, 3.6, "white", face=(lambda f: ([f.rect(.8 + i * 1.9, 1.2, 2.2 + i * 1.9, 2.6, "@763" if i % 3 == 1 else "glass+1") for i in range(7)], f)[-1])(Front(14, 3.6)))
        s.box(-.3, -.3, 3.6, 14.3, 7.3, 3.95, "blue")
    windsock(s, -9.6, 26, 7)
    fence(s, -14, 14, 8.2, 3.0, 3.5)
    s.sprite((9.6, 6.6, 0), bush(3.0, 1.2, 5, "goldleaf", -1))
    tufts(s, -10, 5.4, 10, 7.8, 20, "dry", 4)
    return Shot(s)


@place(80)
def fence_road():
    """Looks east through the fence at the airport buildings and the tower."""
    s = view(90, 0, 0, 1.7, 142, 41, sky=Sky("east", town=.7))
    field_(s, 48)
    s.ground(-90, -3, 90, 7.4, "grass+1", z=.02)
    with s.push(-20, 40):
        f = Front(26, 5.2)
        for i in range(11):
            f.rect(.9 + i * 2.3, 2.6, 2.6 + i * 2.3, 4.2, "@763" if i % 4 == 1 else "glass+1")
        f.rect(0, 0, 26, 1.6, "blue+1")
        s.box(0, 0, 0, 26, 9, 5.2, "white+1", face=f)
        s.box(-.4, -.6, 5.2, 26.4, 9.4, 5.8, "blue", bottom=True)
    tower(s, 12.5, 40, 8)
    windsock(s, 20, 34, 6)
    fence(s, -14, 14, 8, 3.0, 3.5)
    tufts(s, -10, 5.4, 10, 7.6, 20, "grass", 6)
    return Shot(s)


@place(87)
def fence_plane():
    """Looks west through the fence over the airfield, into the low sun."""
    s = view(270, 0, 0, 1.7, 144, 41, shade_step=0, sky=Sky("west", town=.7))
    field_(s, 30, "grass")
    s.ground(-90, -3, 90, 7.4, "dry", z=.02)
    windsock(s, 9, 24, 6)
    fence(s, -14, 14, 7.8, 3.1, 4.0)
    s.sprite((-7.4, 6.8, 0), bush(2.2, 1.0, 3, "goldleaf", 1))
    tufts(s, -10, 5.2, 10, 7.4, 24, "dry", 2)
    return Shot(s)


@place(90)
def fence_tanks():
    """Looks east over the fence at the fuel tanks and the back of the hall."""
    s = view(90, 0, 0, 1.7, 140, 41, sky=Sky("east", town=.7))
    field_(s, 60)
    s.ground(-90, -3, 90, 7.4, "grass+1", z=.02)
    for x, c in ((-13.5, "white+1"), (-6.8, "white+1")):
        s.cyl((x, 25, 0), (x, 25, 5.4), 3.0, c, bands=[(0, .5, "steel-1"), (2.5, 3.3, "red"), (5.1, 5.4, "steel")])
        s.cyl((x, 25, 5.4), (x, 25, 6.0), 3.0, "steel+1", .4)
        s.bar((x + 1.4, 22.3, 0), (x + 1.4, 22.3, 6), "steel-1", .08)
        s.bar((x + 1.9, 22.4, 0), (x + 1.9, 22.4, 6), "steel-1", .08)
        for i in range(8):
            s.bar((x + 1.4, 22.3, .5 + i * .7), (x + 1.9, 22.4, .5 + i * .7), "steel-1", .05)
    s.bar((-10.4, 24, .6), (-3, 24, .6), "steel", .2)
    with s.push(1, 24):
        f = Front(16, 6)
        for i in range(20):
            f.line([(i * .8, 0), (i * .8, 6)], "steel")
        f.rect(1.4, 0, 4.4, 3.4, "blue")
        for i in range(6):
            f.line([(1.4, .5 + i * .5), (4.4, .5 + i * .5)], "blue-1")
        f.rect(6.6, 0, 7.6, 2.2, "red-1")
        for i in range(3):
            f.rect(9.0 + i * 2.2, 3.2, 10.6 + i * 2.2, 4.4, "@763" if i == 1 else "glass+1")
        building(s, 16, 9, 6, "steel+1", f, Front(1, 1), "steel", 1.8)
    fence(s, -14, 14, 8, 3.0, 3.5)
    tufts(s, -10, 5.4, 10, 7.6, 20, "grass", 8)

    return Shot(s)


@place(97)
def fence_corner():
    """A dead end, looking west: brambles, the fence, the end of the runway with its lights."""
    s = view(278, 0, 0, 1.7, 142, 38, shade_step=0, sky=Sky("west", town=.6))
    field_(s, 24, "dry")
    s.ground(-90, -3, 90, 7.4, "dry", z=.02)
    for i in range(-7, 8):
        s.bar((i * 4.2, 23.4, 0), (i * 4.2, 23.4, .7), "steel-1", .1)
        s.ball((i * 4.2, 23.4, .85), .22, "@777" if i % 2 else "@740", shadow=False)
    for x, w, h in ((-14, 5, 3.2), (15, 4, 3)):
        with s.push(x, 40):
            g = Front(w, h)
            g.rect(.5, 0, 1.6, 2.1, "red-1")
            g.rect(2.2, 1.1, 3.4, 2.0, "@763")
            building(s, w, 4, h, "dbrick", g, Front(1, 1), "slate", 1.2)
    fence(s, -14, 14, 8, 3.0, 3.5)
    for i, (x, y, w, h) in enumerate(((-7.6, 7.2, 3.2, 1.5), (-4.2, 7.5, 2.8, 1.1), (6.6, 7.0, 3.0, 1.5), (3.4, 7.5, 2.2, .9), (-9.8, 6.6, 3, 1.7))):
        s.sprite((x, y, 0), bush(w, h, i + 3, "goldleaf", 1 if x < 0 else -1, shade=i % 2))
    s.sprite((-11, 13, 0), bare(7.4, 4, "bark", 1))
    tufts(s, -9, 4.8, 9, 7.4, 24, "dry", 12)
    return Shot(s)


@place(99)
def fence_takeoff():
    """Looks south over the airfield; long grass at the fence."""
    s = view(180, 0, 0, 1.7, 142, 45, shade_step=0, sky=Sky("south", town=.8))
    field_(s, 26, "grass")
    s.ground(-90, -3, 90, 7.4, "grass+1", z=.02)
    with s.push(-22, 50):
        hangar(s, 20, open_=True)
    tower(s, 6, 54, 8)
    fence(s, -14, 14, 8, 2.7, 3.5)
    for i in range(30):                                                          # long grass against the wire
        s.sprite((-9 + i * .62, 7.4 + (i % 3) * .2, 0), tuft("grass", i, 2 if i % 4 == 0 else 1))
    return Shot(s)


@place(100)
def fence_far():
    """The far corner, looking south-east: old concrete, a sentry hut, pine trees along the wire."""
    s = view(128, 0, 0, 1.7, 142, 40, sky=Sky("east", town=.7))
    field_(s, 44, "grass")
    s.ground(-90, -3, 90, 7.6, "grass", z=.02)
    s.quad((-3.4, -3, .03), (3.2, 0, 0), (1.6, 11, 0), "concrete", None)
    with s.push(-10.4, 8.2, 0, 0):
        fence(s, 0, 25, 0, 3.0, 3.14)
    with s.push(3.0, 13):                                                         # the empty hut, inside the wire
        f = Front(2.4, 2.5)
        f.rect(.7, 0, 1.7, 2.0, "black+1")
        f.rect(1.9, 1.1, 2.25, 1.7, "glass+1")
        for i in range(5):
            f.rect(i * .5, 2.1, i * .5 + .25, 2.5, "red+1")
        building(s, 2.4, 2.4, 2.5, "white+1", f, Front(1, 1), "tile", .9)
        s.bar((2.9, -.4, 1.0), (7.6, -.4, 1.0), "white+1", .14)
        for i in range(4):
            s.bar((3.2 + i * 1.15, -.42, 1.0), (3.7 + i * 1.15, -.42, 1.0), "red+1", .14)
        s.bar((7.6, -.4, 0), (7.6, -.4, 1.1), "white", .12)
    for x, y, h, sd in ((-13, 17, 9, 1), (-9.2, 20, 8, 2), (-17, 22, 10, 3), (15, 26, 9, 4), (19.5, 23, 9, 5)):
        s.sprite((x, y, 0), conifer(h, sd, side=-1))
    with s.push(-3, 60):
        hangar(s, 20)
    tufts(s, -9, 4.8, 9, 7.8, 24, "grass", 2)
    return Shot(s)


# --- the airport ---------------------------------------------------------------------------

@place(79)
def airport_gate():
    """Looks north at the way in: an arch with the name, the fence each side, the road through it."""
    s = view(0, 0, 0, 1.7, 116, 51, shade_step=0, sky=Sky("north", town=.6))
    s.ground(-200, -5, 200, 300, "grass")
    s.ground(-3.6, -5, 3.6, 40, "tar", z=.02, face=road_marks(7.2, 45, seed=2))
    for x in (-3.9, 3.6):
        s.ground(x, -5, x + .3, 40, "concrete+1", z=.03)
    with s.push(-13, 40):
        g = Front(26, 6)
        for i in range(11):
            g.rect(.8 + i * 2.3, 3.3, 2.6 + i * 2.3, 5.0, "@763" if i % 4 == 2 else "glass+1")
        g.rect(0, 0, 26, 2.6, "@763")
        for i in range(14):
            g.rect(i * 2 - .08, 0, i * 2 + .08, 2.6, "steel-1")
        s.box(0, 0, 0, 26, 9, 6, "white+1", face=g)
        s.box(-.6, -1.4, 2.7, 26.6, 0, 3.1, "blue", bottom=True)
        s.box(-.4, -.4, 6, 26.4, 9.4, 6.5, "blue")
    tower(s, 17, 46, 8)
    windsock(s, -17, 36, 6)
    for x in (-4.9, 4.9):                                                          # the arch
        s.box(x - .55, 11.4, 0, x + .55, 12.4, 4.0, "white+1", face=None, line=True)
        s.box(x - .7, 11.3, 0, x + .7, 12.5, .7, "stone")
    n = 12
    lo = [(-5.45 + 10.9 * i / n, 3.7 + .7 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    hi = [(-5.45 + 10.9 * i / n, 5.4 + 1.2 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    s.poly([(a, 11.4, b) for a, b in lo] + [(a, 11.4, b) for a, b in hi[::-1]], "blue", line=False)
    for (a, b), (c, d) in zip(hi, hi[1:]):
        s.quad((a, 11.4, b), (0, 1, 0), (c - a, 0, d - b), "white+1")
        s.bar((a, 11.38, b), (c, 11.38, d), "white+2", .12)
    for (a, b), (c, d) in zip(lo, lo[1:]):
        s.bar((a, 11.38, b), (c, 11.38, d), "white+2", .1)
    fence(s, -20, -5.5, 12, 2.8, 3.6)
    fence(s, 5.5, 20, 12, 2.8, 3.6)
    for x in (-7.4, 7.4):
        s.cyl((x, 9.2, 0), (x, 9.2, .5), .9, "stone", 1.0, line=True)
        s.sprite((x, 9.0, .42), bush(2.0, .8, 3 + int(x), "leaf", -1))
    lamp(s, -6.6, 15, 1)
    tufts(s, -14, 6, -4.4, 11, 14, "grass", 5)
    tufts(s, 4.4, 6, 14, 11, 14, "grass", 6)

    def name(px):
        x, y, k = px.at(s.pt((0, 11.4, 5.5)))
        px.text(x, round(y) - 6, "SCARTHORPE", "777", small=False, centre=True)
        px.text(x, round(y) + 3, "AIRPORT", "774", small=True, centre=True)
    return Shot(s, name)


@place(88)
def airfield():
    """On the airfield, looking north-east: the light plane, close, its door toward us."""
    s = view(20, 0, 0, 1.6, 132, 40, sky=Sky("north", town=.6), turn=0)
    s.ground(-300, -5, 300, 300, "concrete")
    for i in range(-8, 9):
        s.quad((i * 3.4, -5, .01), (.07, 0, 0), (0, 21, 0), "concrete-1", shadow=False)
    for j in range(6):
        s.ground(-60, 1 + j * 3.4, 60, 1.07 + j * 3.4, "concrete-1", z=.01, shadow=False)
    s.ground(-300, 16, 300, 300, "grass", z=.02)
    s.ground(-300, 34, 300, 44, "concrete", z=.03)
    for i in range(-10, 11):
        s.ground(i * 9, 38.6, i * 9 + 5, 39.4, "white+1", z=.04, shadow=False)
    with s.push(-23, 46):
        hangar(s, 20)
    windsock(s, 13.5, 24, 6.4)
    with s.push(-4.6, 10.2, 0, 10):
        light_plane(s)

    def name(px):
        x, y, k = px.at(s.pt((-1.75, 9.6, 1.82)))
        px.text(x, round(y) - 2, "FLY PA AIR", "014", small=True, centre=True)
    return Shot(s, name)


@place(89)
def airport_hall():
    """The hall, looking north: the officer at his desk with his hand held out, and the way to the planes behind him."""
    s = Scene((0, 0, 1.9), 0, 96, 26, 128, base=-1, lamps=(.16, .55, 2.0), sky=Sky("north", town=.6))
    s.frame = (0., 0., 0., 0., 1.)
    X, D, Hh = 7.0, 7.2, 3.6
    s.ground(-X, -2, X, D, "cream", face=None)
    fl = Front(2 * X, D + 2)
    tiles("cream", "cream-1", 1.0)(fl, 2 * X, D + 2)
    s.surf[-1].marks += fl.marks
    for x0, x1, z0, z1 in ((-X, -5.6, 0, Hh), (-5.6, -.2, 0, 1.6), (-5.6, -.2, 3.1, Hh), (-.2, X, 0, Hh)):      # the far wall, with a long window
        f = Front(x1 - x0, z1 - z0)
        if z0 == 0:
            f.rect(0, 0, x1 - x0, min(1.5, z1), "cream+1")
            f.rect(0, 1.5, x1 - x0, 1.58, "white+2")
        if x0 == -.2:
            f.rect(5.2, 0, 6.4, 2.3, "white+1")                                      # the door to the field
            f.rect(5.3, 0, 6.3, 2.2, "blue")
            f.rect(5.5, 1.2, 6.1, 1.9, "@577")
        if x0 == -X:
            f.rect(.35, 1.95, .8, 2.5, "white+2")                                     # the light switch, high on the left
            f.rect(.5, 2.12, .65, 2.32, "steel-1")
        s.quad((x0, D, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), "red", f)
    for i in range(5):
        s.bar((-5.6 + i * 1.35, D, 1.6), (-5.6 + i * 1.35, D, 3.1), "white+1", .1)
    s.bar((-5.6, D, 1.62), (-.2, D, 1.62), "white+1", .12)
    s.bar((-5.6, D, 3.08), (-.2, D, 3.08), "white+1", .12)
    s.ground(-60, D + .1, 60, 200, "grass", z=-.2)
    s.ground(-60, 24, 60, 32, "concrete", z=-.18)
    with s.push(-10, 34):
        hangar(s, 12)
    for side in (-1, 1):
        f = Front(D + 2, Hh)
        f.rect(0, 0, D + 2, 1.5, "cream+1")
        f.rect(0, 1.5, D + 2, 1.58, "white+2")
        s.quad((side * X, -2, 0), (0, D + 2, 0), (0, 0, Hh), "red", f, step=-1 if side < 0 else 0)
    c = Front(2 * X, D + 2)
    for i in range(1, 7):
        c.line([(0, i * 1.5), (2 * X, i * 1.5)], "white-1")
    s.quad((-X, -2, Hh), (2 * X, 0, 0), (0, D + 2, 0), "white", c)
    for x in (-3.6, 3.0):
        s.box(x - 1.4, 3.2, Hh - .06, x + 1.4, 3.5, Hh - .01, "@777", bottom=True)
        s.light((x, 3.3, Hh - .4), 5.5, shadow=False)
    for i in range(3):                                                                 # seats for passengers
        with s.push(-5.6 + i * .95, 5.2):
            s.box(-.38, -.3, .38, .38, .3, .48, "blue+1", line=True)
            s.box(-.38, .24, .48, .38, .34, .98, "blue+1", line=True)
            s.bar((0, 0, 0), (0, 0, .38), "steel", .07)
    d = Front(3.4, 1.0)
    d.rect(.1, .12, 3.3, .82, "green+1")
    d.rect(.2, .22, 3.2, .74, "green")
    with s.push(-.45, -.95):
        s.box(.75, 3.3, 0, 4.2, 4.0, 1.02, "green+1", face=d, line=True)
        s.box(.65, 3.2, 1.02, 4.3, 4.1, 1.1, "wood+1", line=True)

    def hand(px):
        a, b, k = px.at(s.pt((1.95, 3.0, 1.1)))
        officer(px, round(a), round(b) + 1)
    return Shot(s, hand)


@place(98)
def cockpit():
    """In the pilot's seat: the instrument panel, and the runway through the four panes of the windscreen."""
    s = view(300, 0, 0, 2.2, 150, 21, shade_step=0, sky=Sky("west", town=.6))
    s.ground(-300, -5, 300, 300, "grass")
    s.quad((-4.5, 0, .02), (9, 0, 0), (0, 260, 0), "concrete")
    for i in range(26):
        s.quad((-.25, 3 + i * 9, .03), (.5, 0, 0), (0, 5, 0), "white+1", shadow=False)
    for i in range(14):
        for x in (-5.2, 5.2):
            s.ball((x, 14 + i * 12, .3), .2, "@774", shadow=False)
    with s.push(-34, 74):
        hangar(s, 22)

    def panel(px):
        r, t, o, L = px.rect, px.text, px.oval, px.line
        # the frame of the windscreen, in four panes
        r(0, 0, 255, 2, "112")
        px.poly([(0, 0), (10, 0), (3, 34), (0, 34)], "112")
        px.poly([(255, 0), (245, 0), (252, 34), (256, 34)], "112")
        for x in (69, 127, 185):
            r(x, 2, x + 2, 32, "112")
            r(x, 2, x, 32, "334")
        r(0, 3, 255, 3, "223")
        # the cowling and the panel
        px.poly([(38, 31), (76, 27), (180, 27), (218, 31)], "557")
        px.poly([(38, 31), (76, 27), (180, 27), (176, 29), (80, 29), (52, 31)], "777")
        px.poly([(0, 34), (24, 30), (232, 30), (256, 34), (256, 72), (0, 72)], "001")
        px.poly([(0, 36), (24, 32), (232, 32), (256, 36), (256, 72), (0, 72)], "223")
        px.poly([(0, 36), (24, 32), (232, 32), (256, 36), (256, 37), (232, 33), (24, 33), (0, 37)], "445")

        def dial(x, y, R, a, ticks=8, arc=None):
            o(x, y, R + 1.4, R + 1.4, "112")
            o(x, y, R + .6, R + .6, "556")
            o(x, y, R - .4, R - .4, "001")
            for i in range(ticks):
                q = i * 2 * math.pi / ticks
                L(round(x - .5 + math.cos(q) * (R - 2)), round(y - .5 + math.sin(q) * (R - 2)), round(x - .5 + math.cos(q) * (R - 3)), round(y - .5 + math.sin(q) * (R - 3)), "667")
            if arc:
                for i in range(12):
                    q = -2.2 + i * .1
                    px.put(round(x - .5 + math.cos(q) * (R - 1.6)), round(y - .5 + math.sin(q) * (R - 1.6)), arc)
            q = math.radians(a)
            L(round(x - .5), round(y - .5), round(x - .5 + math.cos(q) * (R - 3.4)), round(y - .5 + math.sin(q) * (R - 3.4)), "777")
            r(round(x - .5), round(y - .5), round(x + .5), round(y + .5), "600")
        dial(30, 52, 13, 0, 12, "600")                                                     # the large dial, alone on the left
        r(49, 38, 107, 71, "112")                                                          # lamps over a gauge
        r(50, 39, 106, 71, "556")
        r(51, 40, 105, 71, "223")
        r(52, 41, 104, 51, "001")
        for i in range(7):                                                                 # two red, three green, two red
            c, d = (("600", "300"), ("271", "031"))[2 <= i <= 4]
            x = 53 + i * 7.4
            r(round(x), 42, round(x) + 6, 50, d)
            o(x + 3.5, 46.5, 2.8, 2.8, c)
            r(round(x + 2), 45, round(x + 2) + 1, 45, "777")
        r(50, 54, 106, 55, "556")
        r(52, 58, 104, 69, "001")                                                          # the gauge: red, with a yellow end
        r(53, 59, 103, 68, "500")
        r(53, 59, 103, 61, "611")
        r(99, 59, 103, 68, "750")
        r(99, 59, 103, 61, "772")
        r(112, 38, 148, 62, "001")                                                         # the ignition: a plate with a slot for the key
        r(113, 39, 147, 61, "455")
        r(113, 39, 147, 39, "677")
        r(114, 41, 146, 47, "776")
        t(131, 42, "IGNITION", "300", small=True, centre=True)
        o(130.5, 54.5, 5.4, 5.4, "112")
        o(130.5, 54.5, 4.4, 4.4, "667")
        r(127, 54, 133, 55, "001")
        dial(162, 50, 9.4, 180, arc="050")                                                 # four dials in a row on the right
        dial(186, 50, 9.4, 70, arc="600")
        dial(210, 50, 9.4, -60)
        dial(234, 50, 9.4, 0, arc="050")
    return Shot(s, panel)
