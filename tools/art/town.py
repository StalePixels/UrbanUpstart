"""The parts of the town. Each builds itself in the local frame of a Scene: x to the right, y away, z up.
A building has its front at y = 0 and runs back from there. All colours are names from palette.py."""
import math

import numpy as np

from palette import lighter
from pix import Face, Scene, heading, unit

# A drawing of odd bricks, repeated over a wall: d darker, D darkest, l lighter.
ODD = ["....ll..........d.......",
       "........d...............",
       "..d.........ll......d...",
       "............d.......dd..",
       ".....l..............l...",
       "................d.......",
       "d.....dd................",
       "......l......d......ll..",
       ".................l......",
       ".dd........l............"]
BLOCKS = ["..d.....l...",
          "......d.....",
          ".l........d.",
          "....l......."]


class Front(Face):
    """The front of a building."""

    def bricks(self, c, bw=.46, bh=.2, box=None, rows=ODD, least=(3, 2)):
        self.courses(rows, {"d": lighter(c, -1), "D": lighter(c, -2), "l": lighter(c, 1)}, bw, bh, box, least)

    def window(self, x, z, w, h, kind="sash", frame="white", lit=0, curtain=None, sill="stone", lintel=None, blind=0):
        """A window with its lower left corner at x, z. lit: light from the room."""
        if lintel:
            self.rect(x - .14, z + h, x + w + .14, z + h + .24, lintel)
            self.rect(x - .14, z + h - .02, x + w + .14, z + h + .04, lighter(lintel, -2))
        t = min(.1, w * .1)
        self.rect(x, z, x + w, z + h, frame)
        a, b, c, d = x + t, z + t, x + w - t, z + h - t
        if lit:
            self.rect(a, b, c, d, "@763")
            self.rect(a, b + (d - b) * .45, c, d, "@774")
        else:
            self.rect(a, b, c, d, "glass")
            self.poly([(a, d), (a + (c - a) * .62, d), (a, b + (d - b) * .3)], "glass+1")
            self.poly([(a, d), (a + (c - a) * .3, d), (a, b + (d - b) * .66)], "glass+2")
        if curtain:
            q = (c - a) * .27
            m = b + (d - b) * .4
            for s in (0, 1):
                e, i, j = (a, a + q * 1.35, a + q * .7) if s == 0 else (c, c - q * 1.35, c - q * .7)
                self.poly([(e, d), (i, d), (j, m), (a + q if s == 0 else c - q, b), (e, b)], lighter(curtain, 1) if lit else curtain)
                f = a + q * .4 if s == 0 else c - q * .4
                self.line([(f, d), (f, b)], lighter(curtain, 0 if lit else -1))
        if blind:
            self.rect(a, d - (d - b) * blind, c, d, "cream")
        if kind == "sash":
            self.rect(a, z + h * .5 - t * .4, c, z + h * .5 + t * .4, frame)
            self.rect(x + w / 2 - t * .3, b, x + w / 2 + t * .3, d, frame)
        elif kind == "cross":
            self.rect(x + w / 2 - t * .4, b, x + w / 2 + t * .4, d, frame)
            self.rect(a, z + h * .66 - t * .4, c, z + h * .66 + t * .4, frame)
        elif kind == "metal":
            n = max(2, round(w / .7))
            for i in range(1, n):
                self.rect(x + w * i / n - .03, b, x + w * i / n + .03, d, frame)
        elif kind == "grid":
            nx, nz = max(2, round(w / .5)), max(2, round(h / .5))
            for i in range(1, nx):
                self.line([(x + w * i / nx, b), (x + w * i / nx, d)], frame)
            for i in range(1, nz):
                self.line([(a, z + h * i / nz), (c, z + h * i / nz)], frame)
        elif kind == "broken":
            cx, cz, p, q = (a + c) / 2, (b + d) / 2, (c - a) / 2, (d - b) / 2
            self.poly([(cx - p * .6, cz + q * .2), (cx - p * .2, cz + q * .7), (cx + p * .1, cz + q * .3), (cx + p * .7, cz + q * .5), (cx + p * .3, cz - q * .1), (cx + p * .5, cz - q * .7), (cx - p * .1, cz - q * .4), (cx - p * .5, cz - q * .6)], "black")
        elif kind == "boarded":
            for i in range(4):
                za = z + h * i / 4
                k = (.05, -.04, .03, -.05)[i]
                self.poly([(x - .08, za + k), (x + w + .08, za - k), (x + w + .08, za - k + h * .235), (x - .08, za + k + h * .235)], ("wood", "wood-1", "wood+1", "wood")[i])
                self.line([(x - .08, za + k), (x + w + .08, za - k)], "wood-3")
        if sill:
            self.rect(x - .12, z - .15, x + w + .12, z, sill)
            self.rect(x - .12, z - .22, x + w + .12, z - .15, lighter(sill, -3))

    def door(self, x, z, w, h, c="blue", frame="white", glass=0, panels=2, knob="@763", lit=0, letterbox=True):
        """A panelled door with its lower left corner at x, z."""
        if frame:
            self.rect(x - .12, z, x + w + .12, z + h + .12, frame)
        self.rect(x, z, x + w, z + h, c)
        self.rect(x, z, x + .05, z + h, lighter(c, 1))
        top = z + h - .12
        if glass:
            g = h * glass
            self.rect(x + .12, top - g, x + w - .12, top, "@774" if lit else "glass")
            if not lit:
                self.poly([(x + .12, top), (x + w * .6, top), (x + .12, top - g * .7)], "glass+2")
            top -= g + .12
        ph = (top - z - .1) / max(panels, 1)
        for i in range(panels):
            for s in ((0, 1) if w > .7 else (0,)):
                xx = x + .12 + s * (w - .12) / 2
                ww = (w - .36) / 2 if w > .7 else w - .24
                z0, z1 = z + .12 + i * ph, z + .02 + (i + 1) * ph
                self.rect(xx, z0, xx + ww, z1, lighter(c, -1))
                self.line([(xx, z0), (xx + ww, z0)], lighter(c, 1))
        if knob:
            self.rect(x + w - .16, z + h * .46, x + w - .07, z + h * .46 + .09, knob)
        if letterbox:
            self.rect(x + w * .3, z + h * .43, x + w * .7, z + h * .43 + .06, "@652")

    def pipe(self, x, z0, z1, c="iron", w=.12):
        self.rect(x, z0, x + w, z1, c)
        self.line([(x + w * .2, z0), (x + w * .2, z1)], lighter(c, 2))
        n = int((z1 - z0) / 1.8) + 1
        for i in range(n):
            self.rect(x - .05, z0 + .4 + i * 1.8, x + w + .05, z0 + .5 + i * 1.8, lighter(c, -1))


def wallmarks(c, w, h, bw=.46, bh=.2, rows=ODD, least=(3, 2)):
    f = Front(w, h)
    f.bricks(c, bw, bh, None, rows, least)
    return f


def roofmarks(c, w, h, course=.34):
    """Rows of slates."""
    f = Front(w, h)
    n = int(h / course)
    for i in range(1, n + 1):
        f.line([(0, i * course), (w, i * course)], lighter(c, -1))
    f.courses(["...l.....d....", ".d......l.....", ".....d......l."], {"d": lighter(c, -1), "l": lighter(c, 1)}, .42, course, None, (3, 2))
    return f


def slates(s, o, u, v, c="slate"):
    U, V = np.linalg.norm(u), np.linalg.norm(v)
    s.quad(o, u, v, c, roofmarks(c, U, V))


def chimney(s, x, y, z, c="brick", pots=2, w=.9, d=.6, h=1.3):
    s.box(x - w / 2, y - d / 2, z - .9, x + w / 2, y + d / 2, z + h, c)
    s.box(x - w / 2 - .1, y - d / 2 - .1, z + h - .2, x + w / 2 + .1, y + d / 2 + .1, z + h, lighter(c, -1))
    for i in range(pots):
        q = x - w / 2 + w * (i + .5) / pots
        s.cyl((q, y, z + h), (q, y, z + h + .55), .13, "tile", shadow=False)


def aerial(s, x, y, z, h=1.5):
    s.bar((x, y, z), (x, y, z + h), "iron+1", .03)
    s.bar((x - .5, y, z + h - .1), (x + .5, y, z + h - .1), "iron+1", .02)
    for i in range(4):
        s.bar((x - .45 + i * .3, y, z + h - .32), (x - .45 + i * .3, y, z + h + .12), "iron+1", .02)


def building(s, w, d, h, c, front=None, side=None, roof="slate", rise=2.2, over=.25, flat=False, gable=False, parapet=.5, wallc=None, coping="stone"):
    """Four walls and a roof. flat: a flat roof with a parapet. gable: the gable is to the front."""
    wc = wallc or c
    sm = side or wallmarks(wc, d, h)
    s.quad((0, 0, 0), (w, 0, 0), (0, 0, h), c, front)
    s.quad((w, d, 0), (-w, 0, 0), (0, 0, h), wc, wallmarks(wc, w, h))
    s.quad((w, 0, 0), (0, d, 0), (0, 0, h), wc, sm)
    s.quad((0, d, 0), (0, -d, 0), (0, 0, h), wc, sm)
    if flat:
        s.quad((0, 0, h - parapet), (w, 0, 0), (0, d, 0), "tar")
        s.box(-.08, -.1, h - .16, w + .08, .2, h + .08, coping)
        s.box(-.08, .2, h - .16, .14, d, h + .08, coping)
        s.box(w - .14, .2, h - .16, w + .08, d, h + .08, coping)
        return
    if gable:
        zz = h - rise * over / (w / 2)
        s.tri((0, 0, h), (w, 0, h), (w / 2, 0, h + rise), wc)
        s.tri((w, d, h), (0, d, h), (w / 2, d, h + rise), wc)
        slates(s, (-over, d + over, zz), (0, -d - 2 * over, 0), (w / 2 + over, 0, h + rise - zz), roof)
        slates(s, (w + over, -over, zz), (0, d + 2 * over, 0), (-w / 2 - over, 0, h + rise - zz), roof)
    else:
        zz = h - rise * over / (d / 2)
        s.tri((w, 0, h), (w, d, h), (w, d / 2, h + rise), wc)
        s.tri((0, d, h), (0, 0, h), (0, d / 2, h + rise), wc)
        slates(s, (-.05, -over, zz), (w + .1, 0, 0), (0, d / 2 + over, h + rise - zz), roof)
        slates(s, (w + .05, d + over, zz), (-w - .1, 0, 0), (0, -d / 2 - over, h + rise - zz), roof)
        s.box(-.05, d / 2 - .1, h + rise - .06, w + .05, d / 2 + .1, h + rise + .1, "tile-1")
        s.box(-.03, -over - .08, zz - .12, w + .03, -over + .02, zz + .03, "iron", shadow=False)


def flags(w, h, c="path", size=.9):
    """The joints of paving stones."""
    f = Front(w, h)
    for i in range(1, int(h / size) + 1):
        f.line([(0, i * size), (w, i * size)], lighter(c, -1))
    for r in range(int(h / size) + 1):
        for i in range(int(w / size) + 1):
            x = (i + (.5 if r % 2 else 0)) * size
            if x < w:
                f.line([(x, r * size), (x, min(h, (r + 1) * size))], lighter(c, -1))
    return f


CRACK = [(0, 0), (.4, .5), (.2, 1.1), (.8, 1.7), (.6, 2.4), (1.3, 3.0)]


def road_marks(w, h, centre=None, dash=True, seed=0):
    """Mended places, cracks, a drain and the white line. The road runs along v."""
    f = Front(w, h)
    for i in range(int(h / 9) + 1):
        y = i * 9 + (seed * 3) % 5
        x = w * ((.16, .62, .3, .72, .46)[(i + seed) % 5])
        f.poly([(x, y), (x + 1.5, y + .1), (x + 1.4, y + 1.6), (x + .1, y + 1.5)], "tar-1")
        x = w * ((.7, .2, .55, .12, .8)[(i + seed) % 5])
        k = 1 if i % 2 else -1
        f.line([(x + a * k, y + 3 + b) for a, b in CRACK], "tar-2")
    if dash:
        c = w / 2 if centre is None else centre
        y = 0.0
        while y < h:
            f.rect(c - .07, y, c + .07, y + 2, "white")
            y += 4
    return f


def lamp(s, x, y, side=1, h=5.4, on=True):
    """A concrete street lamp with an orange light, its arm toward side."""
    s.bar((x, y, .1), (x, y, h), "concrete", .15)
    s.bar((x, y, .1), (x, y, 1.2), "concrete", .26)
    s.bar((x, y, h), (x + side * 1.0, y, h + .25), "concrete", .1)
    s.bar((x + side * .9, y, h + .25), (x + side * 1.6, y, h + .25), "iron+2", .16)
    s.bar((x + side * .95, y, h + .12), (x + side * 1.55, y, h + .12), "@752" if on else "steel", .1)


def lights_on(i):
    """Which houses have a light on: about one in three."""
    return i % 3 == 1 or i % 7 == 4


DOORS = ["blue", "red", "green", "yellow-1", "violet", "navy+1", "orange-1"]
CURTAINS = ["cream", "red+1", "sky", "orange", "mint-1", None, "pink"]


def house_front(c="brick", w=5, h=5.6, seed=0, boarded=0, lit=None):
    """Front of a two-up, two-down house."""
    f = Front(w, h)
    f.bricks(c)
    lit = lights_on(seed) if lit is None else lit
    flip = seed % 2
    dx = .55 if not flip else w - 1.45
    wx = 2.35 if not flip else .7
    f.rect(0, 0, w, .3, "dbrick-1")
    f.rect(0, 2.95, w, 3.1, lighter(c, -1))
    k = "boarded" if boarded else "sash"
    f.window(wx, .95, 1.75, 1.6, k, lintel="stone", curtain=CURTAINS[seed % 7], lit=lit and not boarded)
    f.window(wx + .2, 3.55, 1.25, 1.5, k if boarded > 1 else "sash", lintel="stone", curtain=CURTAINS[(seed * 3 + 2) % 7], lit=(seed % 5 == 2) and not boarded)
    f.window(dx - .05, 3.55, 1.0, 1.5, "sash", lintel="stone", curtain=CURTAINS[(seed * 5 + 1) % 7])
    f.rect(dx - .2, 2.25, dx + 1.1, 2.72, "stone")
    f.door(dx, .16, .9, 2.0, DOORS[seed % 7], glass=(0, .3, .35)[seed % 3])
    f.rect(dx - .2, 0, dx + 1.1, .16, "concrete+1")
    f.pipe(w - .22 if not flip else .12, 0, h)
    return f


def terrace(s, n, c="brick", w=5, d=7, h=5.6, seed=0, boarded=(), roof="slate"):
    """A row of n houses, from x = 0 to the right."""
    for i in range(n):
        with s.push(i * w):
            building(s, w, d, h, c, house_front(c, w, h, seed + i, 2 if i in boarded else 0, False if i in boarded else None), None, roof, 2.1)
            chimney(s, w - .1, d / 2, h + 2.1, c, 2 + (seed + i) % 3)
            if (seed + i) % 3 != 1:
                aerial(s, w - .1, d / 2, h + 3.2)


def works_front(c, w, h, seed=0, doors=(), far=False):
    """A warehouse front with small panes, some broken. far: plain panes, for a building a long way off."""
    f = Front(w, h)
    f.bricks(c)
    f.rect(0, 0, w, .5, "dbrick-2")
    n = int(w / 3.4)
    p = w / n
    kinds = ("grid", "broken", "grid", "grid", "boarded", "grid", "grid", "broken")
    j = seed
    for fl in range(int((h - 1) / 3)):
        z = 1.3 + fl * 3
        for i in range(n):
            x = p * i + p / 2 - .95
            j += 1
            if fl == 0 and i in doors:
                f.rect(x - .4, 0, x + 2.3, 3.1, "stone-1")
                f.rect(x - .25, 0, x + 2.15, 2.95, "green")
                for q in range(1, 8):
                    f.line([(x - .25 + q * .3, 0), (x - .25 + q * .3, 2.95)], "green-2")
                f.rect(x + .9, 0, x + 1.0, 2.95, "green-3")
                continue
            if far:
                f.rect(x - .1, z - .15, x + 2.0, z + 1.75, "stone-1")
                f.rect(x, z, x + 1.9, z + 1.55, "@763" if j % 9 == 0 else ("wood-1" if j % 8 == 4 else "glass" if j % 3 else "glass+1"))
                continue
            f.window(x, z, 1.9, 1.55, kinds[j % 8], "steel", lintel="stone-1", lit=j % 9 == 0 and kinds[j % 8] == "grid", sill="stone-1")
    f.rect(0, h - .4, w, h - .12, "stone-1")
    f.pipe(w - .3, 0, h)
    return f


# --- vehicles and street furniture --------------------------------------------

def extrude(s, pts, y0, y1, face, c, strips, line=True):
    """A body with the outline pts (x, z), clockwise from the lower left, from y0 to y1. face: marks of its flank."""
    a = s.poly([(x, y0, z) for x, z in [pts[0]] + pts[:0:-1]], c, line=line)
    b = s.poly([(x, y1, z) for x, z in pts], c, line=line)
    if face:
        for q in (a, b):
            for m in face.marks:                              # from x, z of the body to the surface
                conv = lambda u, v, q=q, y=(y0 if q is a else y1): tuple(((s.pt((u, y, v)) - q.o) @ q.eu, (s.pt((u, y, v)) - q.o) @ q.ev))
                if m[0] in ("poly", "line"):
                    q.marks.append((m[0], [conv(u, v) for u, v in m[1]]) + tuple(m[2:]))
                elif m[0] == "text" and q is a:
                    q.marks.append(("text",) + conv(m[1], m[2]) + tuple(m[3:]))
    for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
        m = strips[i] if isinstance(strips, (list, tuple)) else strips
        if m:
            s.quad((p[0], y0, p[1]), (0, y1 - y0, 0), (q[0] - p[0], 0, q[1] - p[1]), m, line=line)


def wheel(s, x, y, r=.32, w=.18, hub="steel"):
    s.cyl((x, y - w / 2, r), (x, y + w / 2, r), r, "black+1")
    for q in (-1, 1):
        s.cyl((x, y + q * w / 2, r), (x, y + q * (w / 2 + .015), r), r * .58, hub)


def car(s, c="red"):
    """A tired family saloon of the 1970s. It points to the left, 4.1 m long, 1.6 m wide."""
    pts = [(0, .3), (0, .62), (.08, .8), (1.05, .9), (1.52, 1.38), (2.85, 1.4), (3.3, .94), (4.0, .88), (4.1, .6), (4.05, .3)]
    f = Face(4.1, 1.1)
    f.rect(0, .3, 4.1, .44, lighter(c, -1))
    f.poly([(1.16, .92), (1.58, 1.3), (2.12, 1.32), (2.12, .92)], "glass")
    f.poly([(2.22, .92), (2.22, 1.32), (2.8, 1.33), (3.16, .92)], "glass")
    f.poly([(1.3, 1.02), (1.6, 1.3), (1.84, 1.31), (1.55, .92), (1.3, .92)], "glass+2")
    f.poly([(2.4, 1.32), (2.64, 1.32), (2.42, .92), (2.24, .92)], "glass+2")
    f.line([(1.12, .4), (1.12, .92)], lighter(c, -2))
    f.line([(2.17, .4), (2.17, 1.32)], lighter(c, -2))
    f.line([(0.05, .74), (4.05, .74)], "steel+2")
    for x in (.72, 3.3):
        f.oval(x - .42, -.1, x + .42, .74, "black")
    d = lighter(c, -1)
    extrude(s, pts, 0, 1.6, f, c, [c, c, c, "glass+1", c, "glass", c, d, d, None])
    for x in (.72, 3.3):
        wheel(s, x, .08)
        wheel(s, x, 1.52)
    s.box(-.1, -.02, .34, .02, 1.62, .46, "steel+1")
    s.box(4.06, -.02, .34, 4.18, 1.62, .46, "steel+1")
    s.box(-.015, .3, .52, .0, 1.3, .72, "black+1")
    for y in (.2, 1.4):
        s.box(-.04, y - .11, .5, .0, y + .11, .72, "@776")
        s.box(4.08, y - .14, .55, 4.12, y + .14, .72, "@600")


def van(s, c="white", text="MILK", ink="blue", band="sky"):
    """A high-roofed delivery van. It points to the left, 4.4 m long, 1.8 m wide."""
    pts = [(0, .35), (0, .95), (.5, 1.15), (.95, 1.9), (1.25, 2.25), (4.4, 2.25), (4.4, .35)]
    f = Face(4.4, 1.9)
    f.rect(0, .35, 4.4, .5, lighter(c, -1))
    f.rect(0, .66, 4.4, .9, band)
    f.poly([(.74, 1.24), (1.05, 1.84), (1.62, 1.84), (1.62, 1.24)], "glass")
    f.poly([(.92, 1.24), (1.22, 1.84), (1.44, 1.84), (1.12, 1.24)], "glass+2")
    for x in (.68, 1.72):
        f.line([(x, .45), (x, 1.98)], lighter(c, -2))
    f.rect(1.48, 1.02, 1.64, 1.08, "iron")
    if text:
        f.text(3.05, 1.5, text, .7, ink)
    for x in (.92, 3.5):
        f.oval(x - .44, -.08, x + .44, .8, "black")
    b = Front(1.8, 1.9)
    b.rect(0, .31, 1.8, .55, band)
    b.line([(.9, 0), (.9, 1.9)], lighter(c, -2))
    b.rect(.2, 1.05, .8, 1.6, "glass")
    b.rect(1.0, 1.05, 1.6, 1.6, "glass")
    d = lighter(c, -1)
    extrude(s, pts, 0, 1.8, f, c, [c, c, "glass+1", c, c, None, d])
    s.quad((4.4, 0, .35), (0, 1.8, 0), (0, 0, 1.9), c, b, line=True)
    for x in (.92, 3.5):
        wheel(s, x, .1, .34)
        wheel(s, x, 1.7, .34)
    s.box(-.1, 0, .36, .02, 1.8, .5, "steel")
    for y in (.28, 1.52):
        s.box(-.04, y - .13, .62, .0, y + .13, .88, "@776")
    s.box(-.01, .6, .62, .0, 1.2, .86, "black+1")


def lorry(s, c="red", text="J.JONES.", L=7.2):
    """A box lorry. It points to the left, 2.3 m wide, 3.2 m high."""
    cab = [(0, .5), (0, 1.35), (.12, 1.5), (.3, 2.35), (1.75, 2.4), (1.75, .5)]
    f = Face(1.75, 1.9)
    f.rect(0, .5, 1.75, .74, lighter(c, -1))
    f.poly([(.34, 1.48), (.46, 2.2), (1.4, 2.22), (1.4, 1.48)], "glass")
    f.poly([(.6, 1.48), (.74, 2.2), (1.06, 2.2), (.88, 1.48)], "glass+2")
    f.line([(.26, .8), (.26, 1.5), (.4, 2.28)], lighter(c, -2))
    f.line([(1.5, .6), (1.5, 2.3)], lighter(c, -2))
    f.rect(1.2, 1.26, 1.4, 1.32, "steel+1")
    f.oval(.95 - .58, -.12, .95 + .58, 1.08, "black")
    d = lighter(c, -1)
    extrude(s, cab, 0, 2.2, f, c, [c, c, "glass+1", c, d, None])
    b = Front(L - 1.95, 2.35)
    w = L - 1.95
    b.rect(0, 0, w, .14, c)
    b.rect(0, 2.2, w, 2.35, c)
    for i in range(1, int(w / .9)):
        b.line([(i * w / int(w / .9), .14), (i * w / int(w / .9), 2.2)], "cream-1")
    b.rect(w * .08, .4, w * .92, 2.05, "cream")
    b.text(w / 2, 1.3, text, .98, lighter(c, -1))
    b.rect(w * .2, .48, w * .8, .56, lighter(c, -1))
    s.box(1.95, -.05, .95, L, 2.25, 3.3, "cream", face=b, line=True)
    s.box(1.6, .2, .62, L, 2.0, .95, "black+1")
    for x in (.95, L - 1.4):
        wheel(s, x, .14, .48, .28, "red-1")
        wheel(s, x, 2.06, .48, .28, "red-1")
    s.box(-.14, 0, .42, .02, 2.2, .66, "steel+1")
    s.box(-.02, .55, .85, .0, 1.65, 1.2, "black+1")
    for y in (.24, 1.96):
        s.box(-.06, y - .15, .72, .0, y + .15, 1.0, "@776")


def phonebox(s):
    """A red telephone kiosk, .92 m square, its door to the front."""
    def side(door):
        f = Front(.92, 2.0)
        f.rect(.12, .36, .8, 1.94, "red-2")
        for r in range(6):
            z = .4 + r * .26
            for a, b in ((.14, .24), (.29, .63), (.68, .78)):
                f.rect(a, z, b, z + .2, "@775")
                if r > 2:
                    f.rect(a, z, b, z + .2, "@776")
        if door:
            f.rect(.82, .98, .88, 1.14, "@763")
        return f
    s.box(-.54, -.54, 0, .54, .54, .1, "concrete-2")
    s.box(-.46, -.46, .1, .46, .46, 2.1, "red", face=side(True), sideface=side(False), line=True)
    t = Front(1.0, .28)
    t.rect(.06, .05, .94, .23, "@776")
    s.box(-.5, -.5, 2.1, .5, .5, 2.38, "red", face=t, sideface=t, line=True)
    s.box(-.44, -.44, 2.38, .44, .44, 2.46, "red-1")
    s.ball((0, 0, 2.44), (.42, .42, .17), "red")


def fence(s, x0, x1, y=0, h=2.9, posts=3.5, z=0, c="iron+2", span=17):
    """The tall fence: chain link on concrete posts with cranked tops and two strands of barbed wire. A diamond of
    the mesh is always about span pixels wide, so that it stays a set of clear lines and never becomes a pattern."""
    n = max(1, int(round((x1 - x0) / posts)))
    d = max(1.0, (s.pt(((x0 + x1) / 2, y, z)) - s.eye) @ s.fwd)
    m = span * d / s.f
    rows = max(1, int(round((h - .1) / m)))
    m = (h - .1) / rows
    if rows > 1 or m < 3:
        cols = int((x1 - x0) / m) + 1
        for i in range(-rows, cols + 1):                      # wires both ways, cut at the ends
            for up in (1, -1):
                t0, t1 = max(0, -i), min(rows, (x1 - x0) / m - i)
                if t1 <= t0:
                    continue
                za, zb = (t0, t1) if up > 0 else (rows - t0, rows - t1)
                s.bar((x0 + (i + t0) * m, y, z + .06 + za * m), (x0 + (i + t1) * m, y, z + .06 + zb * m), c, 0)
    for zz in (.06, h - .02):
        s.bar((x0, y - .01, z + zz), (x1, y - .01, z + zz), c, .03)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        s.box(x - .08, y - .02, z, x + .08, y + .14, z + h, "concrete")
        s.bar((x, y, z + h), (x, y - .38, z + h + .46), "concrete", .11)
    for t in (.5, 1):
        s.bar((x0, y - .38 * t, z + h + .46 * t), (x1, y - .38 * t, z + h + .46 * t), c, .02)
        for i in range(int((x1 - x0) / m * 1.0) + 1):         # its barbs
            x = x0 + (i + .5 * (t < 1)) * m
            if x < x1:
                s.bar((x - .06, y - .38 * t, z + h + .46 * t + .07), (x + .06, y - .38 * t, z + h + .46 * t - .07), c, 0)


def broken_wall(s, x0, x1, y, h, c="brick", d=.35, seed=0):
    """A brick wall with every course drawn; its top has lost bricks."""
    w = x1 - x0
    n = max(4, int(w / .9))
    drop = (0, .22, 0, .44, .22, 0, 0, .22, .66, .22, 0, .44)
    top = []
    for i in range(n):
        z = h - drop[(i + seed) % 12]
        top += [(w * i / n, z), (w * (i + 1) / n, z)]
    f = Front(w, h)
    for r in range(1, int(h / .22) + 1):
        f.line([(0, r * .22), (w, r * .22)], lighter(c, -1))
    for r in range(int(h / .22) + 1):
        for i in range(int(w / .5) + 1):
            x = i * .5 + (.25 if r % 2 else 0)
            f.line([(x, r * .22), (x, r * .22 + .22)], lighter(c, -1))
    f.bricks(c, .5, .22)
    for u, v in ((.2, .5), (.68, .62)):                       # cracks
        f.line([(w * u + a * .5, h * v - b * .28) for a, b in CRACK], lighter(c, -3))
    s.poly([(x0, y, 0), (x1, y, 0)] + [(x0 + a, y, b) for a, b in top[::-1]], c, f)
    for (a, b), (p, q) in zip(top, top[1:]):
        s.quad((x0 + a, y, b), (0, d, 0), (p - a, 0, q - b), lighter(c, 1))
    for x in (x0, x1):
        s.quad((x, y, 0), (0, d, 0), (0, 0, h - .22), c)


def rubble(s, x, y, k=1.0, bricks=True):
    """A heap of rubbish: bricks, bits of wood, a bent tin."""
    with s.push(x, y, 0, 0, k):
        cs = ("brick", "stone", "dbrick", "brick+1", "wood+1", "stone-1")
        for i, (a, b, z, t) in enumerate(((0, 0, 0, 10), (.55, .2, 0, 50), (-.55, .1, 0, 80), (.2, -.35, 0, 30), (-.3, -.3, 0, 140), (.1, .1, .2, 60), (.45, .1, .2, 120), (-.25, .1, .2, 15), (.1, 0, .4, 95), (1.1, 0, 0, 70), (-1.1, -.1, 0, 20), (.8, -.4, 0, 110))):
            with s.push(a, b, z, t):
                s.box(-.22, -.12, 0, .22, .12, .2, cs[i % 6], line=True)
        s.bar((-.9, -.2, .05), (.3, .2, .75), "wood+1", .1)
        s.cyl((.95, -.5, 0), (1.1, -.4, .3), .12, "steel+1", line=True)


def brickwall(s, x0, x1, y, h, c="brick", d=.25, z=0, cope=True):
    s.box(x0, y, z, x1, y + d, z + h, c, face=wallmarks(c, x1 - x0, h), sideface=None)
    if cope:
        s.box(x0 - .04, y - .06, z + h, x1 + .04, y + d + .06, z + h + .12, "stone")


def signpost(s, x, y, w, h, z, c, face, posts=2, post="iron+1"):
    """A board on posts, its face to the front."""
    s.box(x - w / 2, y, z, x + w / 2, y + .05, z + h, c, face=face, line=False)
    for i in range(posts):
        px = x if posts == 1 else x - w * .32 + i * w * .64
        s.bar((px, y + .08, 0), (px, y + .08, z), post, .1)


def pole(s, x, y, h=7.5, yaw=0, to=()):
    """A telegraph pole. to: points that its wires go to."""
    s.bar((x, y, 0), (x, y, h), "wood-1", .2)
    a = math.radians(yaw)
    dx, dy = math.cos(a), -math.sin(a)
    for z in (h - .5, h - 1.1):
        s.bar((x - .8 * dx, y - .8 * dy, z), (x + .8 * dx, y + .8 * dy, z), "wood-2", .1)
    for p in to:
        for t in (-.7, .7):
            wire(s, (x + t * dx, y + t * dy, h - .4), (p[0] + t * dx, p[1] + t * dy, p[2]))


def wire(s, a, b, sag=.4, c="iron", n=8, w=.012):
    a, b = np.array(a, float), np.array(b, float)
    pts = [a + (b - a) * i / n - np.array([0, 0, sag * 4 * (i / n) * (1 - i / n)]) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        s.bar(p, q, c, w)


def dustbin(s, x, y, r=.3, h=.85, lid=True):
    """A round metal bin with ribs, a lid and handles."""
    n = 14
    s.cyl((x, y, 0), (x, y, h), r * .88, "steel-1", r, bands=[(0, .07, "steel-2"), (h * .5, h * .5 + .05, "steel+1"), (h - .06, h, "steel+1")], line=True)
    toward = math.atan2(s.eye[1] - s.pt((x, y, 0))[1], s.eye[0] - s.pt((x, y, 0))[0]) + math.radians(s.frame[3])
    for i in range(-3, 4):                                    # ribs on the near side
        a = toward + i * .4
        s.bar((x + math.cos(a) * r * .9, y + math.sin(a) * r * .9, .1), (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, h - .08), "steel-2", .02)
    if lid:
        s.cyl((x, y, h), (x, y, h + .06), r * 1.12, "steel+1", line=True)
        s.cyl((x, y, h + .06), (x, y, h + .18), r * 1.02, "steel", r * .42, line=True)
        s.bar((x - .1, y, h + .24), (x + .1, y, h + .24), "steel-2", .05)
    for q in (-1, 1):
        s.bar((x + q * r * 1.02, y, h * .72), (x + q * r * 1.2, y, h * .72), "steel-2", .05)


def paperscraps(s, pts, z=.14):
    """A few pieces of litter: (x, y, colour)."""
    for i, (x, y, c) in enumerate(pts):
        with s.push(x, y, z, i * 47):
            s.quad((-.12, -.08, .012), (.24, 0, 0), (.04, .17, 0), c, shadow=False)


def ribbon(s, pts, c, edge=None, z=.03):
    """A path on the ground: (x, y, width) points, the bend made of short straight parts."""
    n = len(pts)
    q = []
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for k in range(8):
            t = k / 8
            q.append(tuple(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3) for a, b, d, e in zip(p0, p1, p2, p3)))
    q.append(pts[-1])
    side = []
    for i, (x, y, w) in enumerate(q):
        a, b = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        side.append((x - dy / L * w / 2, y + dx / L * w / 2, x + dy / L * w / 2, y - dx / L * w / 2, dy / L, dx / L))
    for a, b in zip(side, side[1:]):
        if edge:
            e = .14
            s.poly([(a[0] - a[4] * e, a[1] + a[5] * e, z - .01), (a[2] + a[4] * e, a[3] - a[5] * e, z - .01), (b[2] + b[4] * e, b[3] - b[5] * e, z - .01), (b[0] - b[4] * e, b[1] + b[5] * e, z - .01)], edge, shadow=False)
        s.poly([(a[0], a[1], z), (a[2], a[3], z), (b[2], b[3], z), (b[0], b[1], z)], c, shadow=False)


def bench(s, x, y, yaw=0, c="wood", iron="iron+1"):
    with s.push(x, y, 0, yaw):
        for a in (-.8, .8):
            s.bar((a, -.25, 0), (a, -.25, .45), iron, .07)
            s.bar((a, .2, 0), (a, .28, .9), iron, .07)
        s.box(-.95, -.3, .42, .95, .2, .49, c, bottom=True)
        for z in (.58, .76):
            s.quad((-.95, .22 + z * .06, z), (1.9, 0, 0), (0, 0, .13), c, shadow=True)


def railings(s, x0, x1, y=0, h=1.3, c="iron", gap=.2, z=0):
    """Iron railings with points."""
    d = (s.pt(((x0 + x1) / 2, y, z)) - s.eye) @ s.fwd
    while gap * s.f / max(d, 1) < 2.6:
        gap *= 1.4
    for zz in (.2, h - .2):
        s.bar((x0, y, z + zz), (x1, y, z + zz), c, .04)
    n = int((x1 - x0) / gap)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        s.bar((x, y, z), (x, y, z + h), c, .02)


def park_lamp(s, x, y, h=3.2, on=True):
    """An old iron lamp with a glass head."""
    s.bar((x, y, 0), (x, y, h), "iron+1", .1)
    s.box(x - .1, y - .1, 0, x + .1, y + .1, .5, "iron+1")
    s.box(x - .16, y - .16, h, x + .16, y + .16, h + .42, "@774" if on else "steel+1")
    s.box(x - .22, y - .22, h + .42, x + .22, y + .22, h + .5, "iron")
