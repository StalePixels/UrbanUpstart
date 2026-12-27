"""Rooms and the things in them. A room is in its local frame: the back wall is at y = d, the floor at z = 0,
x goes from 0 to w. The viewer stands near y = 0."""
import math

import numpy as np

from palette import lighter
from pix import Face, Scene
from town import Front, wire


def indoors(yaw=0, f=96, horizon=30, cx=128, **k):
    """A scene in a frame that is turned to the view, so that x is right and y is away in it."""
    s = Scene((0, 0, 1.45), yaw, f, horizon, cx, **k)
    s.frame = (0., 0., 0., float(yaw), 1.)
    return s


def split(a, b, hole):
    """The parts of a..b that a hole (from, to) leaves."""
    if not hole:
        return [(a, b)]
    return [(p, q) for p, q in ((a, hole[0]), (hole[1], b)) if q - p > 1e-3]


def room(s, w, d, h, wall, floor, ceiling="white", skirt="white", back=None, left=None, right=None, marks=None, floormarks=None, rail=None, cornice=True, near=-1.5, step=(0, -1, -1)):
    """Four walls, floor and ceiling. back, left, right: a hole in that wall, (from, to, bottom, top).
    marks(face, width, height) draws on each wall. step: steps of light for the back, left and right wall."""
    def side(ax, a, b, hole, st):
        L = b - a
        f = Front(L, h)
        if marks:
            marks(f, L, h)
        if rail:
            f.rect(0, rail, L, rail + .09, skirt)
            f.line([(0, rail - .02), (L, rail - .02)], lighter(wall, -2))
        f.rect(0, 0, L, .15, skirt)
        f.line([(0, .15), (L, .15)], lighter(skirt, -2))
        if cornice:
            f.rect(0, h - .12, L, h, ceiling)
            f.line([(0, h - .13), (L, h - .13)], lighter(wall, -2))
        parts = [(a, b, 0, h)]
        if hole:
            parts = [(a, hole[0], 0, h), (hole[1], b, 0, h), (hole[0], hole[1], 0, hole[2]), (hole[0], hole[1], hole[3], h)]
        for p, q, z0, z1 in parts:
            if q - p < 1e-3 or z1 - z0 < 1e-3:
                continue
            g = Face(q - p, z1 - z0)
            dx, dz = -(p - a), -z0
            for m in f.marks:
                if m[0] in ("poly", "line"):
                    g.marks.append((m[0], [(u + dx, v + dz) for u, v in m[1]]) + tuple(m[2:]))
                else:
                    bx = m[-2] if m[0] == "courses" else m[-1]
                    bx = bx or (0, 0, L, h)
                    if m[0] == "stamps":
                        g.marks.append(m[:-1] + ((bx[0] + dx, bx[1] + dz, bx[2] + dx, bx[3] + dz),))
                    else:
                        g.marks.append(m[:-2] + ((bx[0] + dx, bx[1] + dz, bx[2] + dx, bx[3] + dz), m[-1]))
            o, u = {"b": ((p, d, z0), (q - p, 0, 0)), "l": ((0, p, z0), (0, q - p, 0)), "r": ((w, p, z0), (0, q - p, 0))}[ax]
            s.quad(o, u, (0, 0, z1 - z0), wall, g, group=-20 - "blr".index(ax), step=st)
    side("b", 0, w, back, step[0])
    side("l", near, d, left, step[1])
    side("r", near, d, right, step[2])
    ff = Front(w, d - near)
    if floormarks:
        floormarks(ff, w, d - near)
    s.floor = s.quad((0, near, 0), (w, 0, 0), (0, d - near, 0), floor, ff)
    s.quad((0, near, h), (w, 0, 0), (0, d - near, 0), ceiling, step=-1)


def tiles(a, b, size=.42):
    """Floor tiles in two colours."""
    def draw(f, w, h):
        for j in range(int(h / size) + 1):
            for i in range(int(w / size) + 1):
                if (i + j) % 2:
                    f.rect(i * size, j * size, min(w, (i + 1) * size), min(h, (j + 1) * size), b)
    return draw


def boards(c, size=.2):
    """Floor boards that run away from the viewer."""
    def draw(f, w, h):
        for i in range(1, int(w / size) + 1):
            f.line([(i * size, 0), (i * size, h)], lighter(c, -1))
            y = (.9, 2.1, 1.4, 2.8, .4)[i % 5]
            f.line([(i * size, y), (min(w, (i + 1) * size), y)], lighter(c, -2))
    return draw


def stripes(b, gap=.3, wide=.12):
    def draw(f, w, h):
        for i in range(int(w / gap) + 1):
            f.rect(i * gap, 0, min(w, i * gap + wide), h, b)
    return draw


def flowers(rows, key, du=.5, dv=.42, z0=.2, z1=None):
    def draw(f, w, h):
        f.stamps(rows, key, du, dv, (0, z0, w, z1 or h - .15))
    return draw


def on_wall(s, side, at, a, b, z0, z1, c, face=None, out=.01, **k):
    """A flat thing on a wall: side "b", "l" or "r", at: where that wall is. a, b: along the wall."""
    if side == "b":
        return s.quad((a, at - out, z0), (b - a, 0, 0), (0, 0, z1 - z0), c, face, shadow=False, **k)
    if side == "l":
        return s.quad((at + out, a, z0), (0, b - a, 0), (0, 0, z1 - z0), c, face, shadow=False, **k)
    return s.quad((at - out, b, z0), (0, a - b, 0), (0, 0, z1 - z0), c, face, shadow=False, **k)


def door(s, side, at, a, w=.85, h=2.02, c="white", frame=None, glass=0, panels=2, lit=0, sign=None, step=0):
    """A closed door on a wall."""
    frame = frame or c
    f = Front(w + .24, h + .12)
    f.rect(0, 0, w + .24, h + .12, frame)
    f.rect(.07, 0, w + .17, h + .05, lighter(frame, -3))
    f.door(.12, 0, w, h, c, None, glass=glass, panels=panels, lit=lit, letterbox=False)
    if sign:
        f.rect(.12 + w * .2, h - .5, .12 + w * .8, h - .34, sign)
    return on_wall(s, side, at, a - .12, a + w + .12, 0, h + .12, frame, f, .02, step=step)


def frame(s, side, at, a, b, z0, z1, c="white", t=.1):
    """The wooden edge round a hole in a wall."""
    for p, q, za, zb in ((a - t, a, z0, z1 + t), (b, b + t, z0, z1 + t), (a, b, z1, z1 + t)) + (((a - t, b + t, z0 - t, z0),) if z0 > .05 else ()):
        on_wall(s, side, at, p, q, za, zb, c, out=.03)


def window(s, side, at, a, b, z0, z1, kind="cross", c="white", sill=True):
    """Bars and frame in a window hole. The view through it is what stands outside."""
    frame(s, side, at, a, b, z0, z1, c, .08)

    def bar(p, q, za, zb):
        P = {"b": lambda u: (u, at, 0), "l": lambda u: (at, u, 0), "r": lambda u: (at, u, 0)}[side]
        x0, y0, _ = P(p)
        x1, y1, _ = P(q)
        s.bar((x0, y0, za), (x1, y1, zb), c, .05)
    xm, zm = (a + b) / 2, z0 + (z1 - z0) * .55
    if kind in ("cross", "sash"):
        bar(xm, xm, z0, z1)
        bar(a, b, zm, zm)
    elif kind == "grid":
        for i in (1, 2):
            bar(a + (b - a) * i / 3, a + (b - a) * i / 3, z0, z1)
        bar(a, b, (z0 + z1) / 2, (z0 + z1) / 2)
    elif kind == "bars":
        n = max(3, int((b - a) / .16))
        for i in range(1, n):
            q = a + (b - a) * i / n
            bar(q, q, z0, z1)
    if sill:
        if side == "b":
            s.box(a - .14, at - .18, z0 - .07, b + .14, at, z0, c, bottom=True)
        elif side == "l":
            s.box(at, a - .14, z0 - .07, at + .18, b + .14, z0, c, bottom=True)
        else:
            s.box(at - .18, a - .14, z0 - .07, at, b + .14, z0, c, bottom=True)


def curtains(s, side, at, a, b, z0, z1, c, open_=.24, pole="wood"):
    w = (b - a) * open_
    for p, q, r in ((a - .18, a + w, 0), (b - w, b + .18, 1)):
        f = Front(q - p, z1 - z0)
        n = 3
        for i in range(n):
            u = (q - p) * i / n
            f.rect(u, 0, u + (q - p) / n * .45, z1 - z0, lighter(c, -1))
        f.rect(0, 0, q - p, .07, lighter(c, 1))
        on_wall(s, side, at, p, q, z0, z1, c, f, .1)
    on_wall(s, side, at, a - .3, b + .3, z1 - .02, z1 + .06, pole, out=.12)


def pendant(s, x, y, h, drop=.55, power=2.2, shade="cream", bare=False):
    """A hanging lamp, with a shade or as a bare bulb."""
    s.bar((x, y, h - drop), (x, y, h), "iron", .015)
    s.ball((x, y, h - drop - .07), .07, "@777", shadow=False)
    if not bare:
        s.cyl((x, y, h - drop - .12), (x, y, h - drop + .12), .27, lighter(shade, 2), .12, shadow=False)
    s.light((x, y, h - drop - .1), power)


def standard_lamp(s, x, y, shade="@774", power=1.4, h=1.5, c="yellow"):
    s.bar((x, y, 0), (x, y, h), c, .05)
    s.cyl((x, y, 0), (x, y, .05), .15, c, shadow=False)
    s.cyl((x, y, h - .08), (x, y, h + .24), .25, shade, .13, shadow=False)
    s.light((x, y, h + .02), power, shadow=False)


def picture(s, side, at, a, b, z0, z1, face, frame_="yellow-1"):
    f = Front(b - a + .12, z1 - z0 + .12)
    f.rect(0, 0, b - a + .12, z1 - z0 + .12, frame_)
    f.marks += [shifted(m, .06, .06) for m in face.marks]
    on_wall(s, side, at, a - .06, b + .06, z0 - .06, z1 + .06, frame_, f, .03)


def shifted(m, du, dv):
    if m[0] in ("poly", "line"):
        return (m[0], [(u + du, v + dv) for u, v in m[1]]) + tuple(m[2:])
    if m[0] == "text":
        return ("text", m[1] + du, m[2] + dv) + tuple(m[3:])
    return m


def seascape(w=.9, h=.6):
    f = Front(w, h)
    f.rect(0, 0, w, h, "sky+2")
    f.rect(0, 0, w, h * .42, "sky-1")
    f.poly([(w * .5, h * .4), (w * .5, h * .9), (w * .76, h * .42)], "white+1")
    f.poly([(w * .46, h * .42), (w * .46, h * .8), (w * .26, h * .42)], "cream+1")
    f.poly([(w * .24, h * .4), (w * .8, h * .4), (w * .7, h * .24), (w * .34, h * .24)], "wood-1")
    return f


def flower_picture(w=.4, h=.55):
    f = Front(w, h)
    f.rect(0, 0, w, h, "cream+1")
    f.rect(w * .4, h * .1, w * .62, h * .38, "blue")
    for x, z, c in ((.28, .62, "red+1"), (.52, .8, "yellow+1"), (.76, .62, "pink"), (.52, .55, "orange+1")):
        f.line([(w * .51, h * .38), (w * x, h * z)], "green+1")
        f.oval(w * x - .055, h * z - .055, w * x + .055, h * z + .055, c)
    return f


def table(s, x0, y0, x1, y1, h=.74, c="wood", leg=.07):
    s.box(x0, y0, h - .06, x1, y1, h, c, bottom=True)
    for x in (x0 + .05, x1 - .05 - leg):
        for y in (y0 + .05, y1 - .05 - leg):
            s.box(x, y, 0, x + leg, y + leg, h - .06, c)


def chair(s, x, y, yaw=0, c="wood", seat=.45, h=.95):
    with s.push(x, y, 0, yaw):
        s.box(-.22, -.22, seat - .05, .22, .22, seat, c, bottom=True)
        for a in (-.2, .2):
            s.bar((a, -.2, 0), (a, -.2, seat), c, .05)
            s.bar((a, .2, 0), (a, .2, h), c, .05)
        for z in (.64, .8, .93):
            s.bar((-.2, .2, z), (.2, .2, z), c, .06)


def armchair(s, x, y, yaw=0, c="olive", cushion=None, w=.95):
    q = cushion or lighter(c, 1)
    with s.push(x, y, 0, yaw):
        a = w / 2
        s.box(-a, -.4, .06, a, .45, .38, c)
        s.box(-a + .18, -.43, .36, a - .18, .3, .52, q, line=True)
        s.box(-a + .12, .2, .4, a - .12, .46, 1.02, c, front=q, line=True)
        for k in (-1, 1):
            s.box(k * a, -.44, .06, k * (a - .18), .44, .66, c, line=True)


def sofa(s, x, y, yaw=0, c="olive", cushion=None):
    armchair(s, x, y, yaw, c, cushion, 1.9)


def television(s, x, y, yaw=0):
    with s.push(x, y, 0, yaw):
        for a in (-.32, .32):
            s.bar((a, -.2, 0), (a, -.2, .42), "black+2", .04)
        f = Front(.84, .58)
        f.rect(.05, .06, .6, .52, "black")
        f.rect(.09, .1, .56, .48, "@467")
        f.rect(.09, .1, .56, .22, "@142")
        f.rect(.24, .1, .42, .28, "@500")
        f.oval(.25, .24, .41, .44, "@643")
        for i in range(3):
            f.rect(.67, .42 - i * .13, .75, .49 - i * .13, "cream")
        s.box(-.42, -.24, .42, .42, .24, 1.0, "wood-1", face=f, line=True)
        s.bar((-.04, 0, 1.0), (-.34, .05, 1.5), "steel+1", .01)
        s.bar((.04, 0, 1.0), (.36, .05, 1.46), "steel+1", .01)


def plant(s, x, y, z, k=1.0, pot="cream", c="green"):
    """A big-leaved plant in a pot."""
    from palette import CODES, NAMES
    g = CODES[NAMES.index(c)]

    def make(px):
        n = max(8, int(.95 * k * px))
        a = np.full((n, n * 5 // 4), -1, int)
        ys, xs = np.mgrid[0:n, 0:a.shape[1]] + .5
        cx, base = a.shape[1] / 2, n - 1
        leaves = [(-1.25, .62, 3), (1.2, .6, 3), (-.85, .82, 4), (.9, .8, 3), (-.5, .95, 4), (.55, .97, 4), (-.18, 1.05, 5), (.2, .9, 5), (-1.5, .42, 4), (1.5, .44, 4)]
        for t, L, tone in leaves:
            L *= n * .85
            x1, y1 = cx + math.sin(t) * L * .8, base - math.cos(t * .8) * L * .95
            for i in range(int(L * 2)):
                q = i / (L * 2)
                xx, yy = cx + (x1 - cx) * q, base + (y1 - base) * (q ** .75 if abs(t) > .4 else q)
                r = n * .075 * math.sin(max(0, q - .3) / .7 * math.pi) + .5
                m = (xs - xx) ** 2 + (ys - yy) ** 2 < r * r
                a[m] = g[tone]
                if r > 1.4:
                    m = (xs - xx + .6) ** 2 + (ys - yy + .8) ** 2 < (r * .45) ** 2
                    a[m] = g[min(7, tone + 1)]
        return a, cx, n
    with s.push(x, y, z, 0, k):
        s.cyl((0, 0, 0), (0, 0, .28), .13, pot, .18, bands=[(.22, .28, lighter(pot, 1))], line=True)
        s.sprite((0, 0, .24), make, .02)


def fridge(s, x, y, yaw=0):
    with s.push(x, y, 0, yaw):
        f = Front(.66, 1.55)
        f.rect(0, 0, .66, .1, "iron")
        f.rect(0, 1.06, .66, 1.1, "white-3")
        f.rect(.05, 1.16, .11, 1.38, "steel-1")
        f.rect(.05, .72, .11, 1.0, "steel-1")
        f.rect(.36, 1.38, .58, 1.44, "blue")
        s.box(-.33, -.32, 0, .33, .32, 1.55, "white+1", face=f, line=True)


def cupboard(s, x0, y0, x1, y1, z0, z1, c="cream", doors=2, drawers=False, top=None):
    w, h = x1 - x0, z1 - z0
    f = Front(w, h)
    for i in range(doors):
        a, b = w * i / doors + .03, w * (i + 1) / doors - .03
        zt = h - .04 - (.2 if drawers else 0)
        f.rect(a, .05, b, zt, lighter(c, 1))
        f.line([(b, .05), (b, zt)], lighter(c, -2))
        f.line([(a, .05), (b, .05)], lighter(c, -2))
        f.rect(b - .17, zt - .14, b - .07, zt - .09, "steel-1")
        if drawers:
            f.rect(a, h - .2, b, h - .04, lighter(c, 1))
            f.line([(a, h - .2), (b, h - .2)], lighter(c, -2))
            f.rect((a + b) / 2 - .07, h - .14, (a + b) / 2 + .07, h - .1, "steel-1")
    s.box(x0, y0, z0, x1, y1, z1, c, face=f, top=top, line=False)


BOOKS = ("red", "blue", "green", "yellow", "wood", "violet+1", "cream", "navy+1", "orange", "sky-1", "red-1", "olive")


def books(s, x0, x1, y, z, seed=0, d=.2, h=.27, gap=9):
    """A row of books with their backs to the viewer. y is the wall behind."""
    f = Front(x1 - x0, h * 1.25)
    x, i = 0.0, seed * 5 + 1
    while x < x1 - x0 - .03:
        i += 1
        if i % gap == 0:
            x += .14
            continue
        w = (.05, .08, .05, .06, .09)[i % 5]
        q = h * (1, .84, .92, 1, .78, .96, .88)[i % 7]
        c = BOOKS[(i * 7 + seed) % 12]
        f.rect(x, 0, min(x + w, x1 - x0), q, c)
        f.line([(x, 0), (x, q)], lighter(c, 1))
        if i % 4 == 0:
            f.rect(x, q * .7, x + w, q * .8, "@763")
        x += w + .005
    return f


def bookcase(s, x, y, w, h, yaw=0, shelves=5, seed=1, d=.3, c="wood", gap=9):
    """A bookcase against a wall behind it."""
    with s.push(x, y, 0, yaw):
        f = Front(w, h)
        f.rect(0, 0, w, h, "dwood-2")
        sp = (h - .12) / shelves
        for i in range(shelves):
            z = .08 + sp * i
            b = books(s, .07, w - .07, 0, z, seed * 3 + i, d, sp * .8, gap)
            f.marks += [shifted(m, .07, z) for m in b.marks]
            f.rect(0, z - .05, w, z, lighter(c, 1))
        f.rect(0, 0, .07, h, c)
        f.rect(w - .07, 0, w, h, c)
        s.quad((0, -d, 0), (w, 0, 0), (0, 0, h), c, f)
        s.quad((0, 0, 0), (0, -d, 0), (0, 0, h), lighter(c, -1))
        s.quad((w, 0, 0), (0, -d, 0), (0, 0, h), lighter(c, -1))
        s.box(-.04, -d - .04, h, w + .04, 0, h + .08, c)


def rug(s, x0, y0, x1, y1, a="red", b="cream", c="navy+1"):
    w, d = x1 - x0, y1 - y0
    f = Front(w, d)
    f.rect(.1, .1, w - .1, d - .1, b)
    f.rect(.2, .2, w - .2, d - .2, c)
    f.rect(.34, .3, w - .34, d - .3, a)
    n = max(1, round(w / .8))
    for i in range(n):
        cx = .34 + (w - .68) * (i + .5) / n
        q = min(.32, d * .24)
        f.poly([(cx - q, d / 2), (cx, d / 2 + q), (cx + q, d / 2), (cx, d / 2 - q)], b)
        f.poly([(cx - q * .55, d / 2), (cx, d / 2 + q * .55), (cx + q * .55, d / 2), (cx, d / 2 - q * .55)], c)
    s.quad((x0, y0, .012), (w, 0, 0), (0, d, 0), a, f, shadow=False)
