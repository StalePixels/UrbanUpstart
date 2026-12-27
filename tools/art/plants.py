"""Trees, bushes and grass, drawn pixel by pixel at the size they have in the picture."""
import math
import random

import numpy as np

from palette import CODES, NAMES
from pix import line_points


def ramp(name):
    return CODES[NAMES.index(name)]


class Cell:
    def __init__(self, w, h):
        self.a = np.full((max(1, h), max(1, w)), -1, int)
        self.ys, self.xs = np.mgrid[0:max(1, h), 0:max(1, w)] + .5

    def disc(self, x, y, rx, ry, c, only=None):
        m = ((self.xs - x) / max(rx, .5)) ** 2 + ((self.ys - y) / max(ry, .5)) ** 2 <= 1
        if only is not None:
            m &= only
        self.a[m] = c
        return m

    def line(self, p, q, w, c, light=None, dark=None):
        for x, y in line_points(int(p[0]), int(p[1]), int(q[0]), int(q[1])):
            steep = abs(q[1] - p[1]) >= abs(q[0] - p[0])
            for k in range(w):
                xx, yy = (x + k - w // 2, y) if steep else (x, y + k - w // 2)
                if 0 <= xx < self.a.shape[1] and 0 <= yy < self.a.shape[0]:
                    self.a[yy, xx] = light if (w > 1 and k == 0 and light is not None) else dark if (w > 2 and k == w - 1 and dark is not None) else c


def flip(a, side):
    return a[:, ::-1] if side > 0 else a


_done = {}


def kept(key, f):
    if key not in _done:
        _done[key] = f()
    return _done[key]


def leafy(h, seed=1, c="leaf", side=-1, wide=1.0, shade=0, trunk="bark", stem=.34):
    """A round tree h metres high. side: where the light comes from, -1 left, 1 right. shade: steps darker."""
    def make(k):
        H = max(6, int(h * k))
        W = int(H * 1.02 * wide)

        def f():
            r = random.Random(seed)
            g, b = ramp(c), ramp(trunk)
            q = Cell(W, H)
            cx = W / 2
            w = max(1, round(H * .055))
            q.line((cx, H - 1), (cx, H * .45), w, b[3 - min(shade, 2)], b[5 - shade], b[2])
            for s, t, u in ((-1, .62, .22), (1, .56, .2), (-1, .5, .12)):
                q.line((cx, H * t), (cx + s * W * u, H * (t - .17)), max(1, w // 2), b[3 - min(shade, 2)])
            cl = []
            for i in range(13):
                a = i * 2.4 + seed
                d = math.sqrt((i + .5) / 13)
                cl.append((cx + math.cos(a) * d * W * .33, H * (.5 - stem * .4) + math.sin(a) * d * H * .24, H * r.uniform(.1, .15)))
            cl.sort(key=lambda p: (p[1] * -.3 + abs(p[0] - cx) * -.6))
            for x, y, R in cl:                                # each clump: shade, body, light
                far = (x - cx) / (W * .4) * .5 + (y - H * .36) / (H * .3) * .5
                t = 3 - shade + (1 if far < -.22 else -1 if far > .3 else 0)
                t = max(1, min(5, t))
                for j in range(7):
                    a = j * math.pi * 2 / 7 + x
                    q.disc(x + math.cos(a) * R * .9, y + math.sin(a) * R * .72, R * .42, R * .36, g[t - 1])
                q.disc(x, y, R * 1.05, R * .85, g[t - 1])
                m = q.a == g[t - 1]
                q.disc(x - R * .22, y - R * .2, R * .86, R * .66, g[t])
                q.disc(x - R * .4, y - R * .38, R * .46, R * .3, g[t + 1])
            return flip(q.a, side)
        return kept(("leafy", h, seed, c, side, wide, shade, stem, H), f), W / 2, H
    return make


def bare(h, seed=1, c="bark", side=-1, shade=0, thick=.075, spread=.55):
    """A dead tree."""
    def make(k):
        H = max(6, int(h * k))
        W = int(H * 1.25)

        def f():
            r = random.Random(seed)
            b = [ramp(c)[max(0, i - shade)] for i in range(8)]
            q = Cell(W, H)
            out = []

            def grow(x, y, a, L, w, n):
                if n == 0 or L < 3.6:
                    return
                a1 = a + r.uniform(-.14, .14)
                x1, y1 = x + math.cos(a1) * L * .55, y + math.sin(a1) * L * .55
                a2 = a1 + r.uniform(-.25, .25)
                x2, y2 = x1 + math.cos(a2) * L * .45, y1 + math.sin(a2) * L * .45
                out.append((w, (x, y), (x1, y1)))
                out.append((max(1, w * .85), (x1, y1), (x2, y2)))
                for s in (-1, 1):
                    grow(x2, y2, a2 + s * r.uniform(spread * .6, spread * 1.2) + (0.06 if a2 > -1.57 else -.06), L * r.uniform(.68, .84), w * .62, n - 1)
                if n > 3:
                    grow(x1, y1, a1 + r.choice((-1, 1)) * r.uniform(.7, 1.1), L * .52, w * .42, n - 2)
            w0 = max(1.6, H * thick)
            grow(W / 2, H, -math.pi / 2 + .04, H * .29, w0, 6 if H > 26 else 5)
            for w, p, z in sorted(out, key=lambda t: t[0]):
                n = max(1, int(round(w)))
                q.line(p, z, n, b[3] if n > 1 else b[2], b[5], b[1])
            n = int(round(w0))
            if n > 2:
                for s in (-1, 1):
                    q.line((W / 2 + s * n * .3, H - n), (W / 2 + s * n * .95, H - 1), max(1, n // 2), b[3], b[5] if s < 0 else None)
            return flip(q.a, side)
        return kept(("bare", h, seed, c, side, shade, thick, spread, H), f), W / 2, H
    return make


def conifer(h, seed=1, c="pine", side=-1, shade=0):
    def make(k):
        H = max(6, int(h * k))
        W = int(H * .56) | 1

        def f():
            g, b = ramp(c), ramp("bark")
            q = Cell(W, H)
            cx = W / 2
            q.line((cx, H - 1), (cx, H * .8), max(1, H // 16), b[3], b[4])
            n = max(4, H // 7)
            for i in range(n):                                # tiers, from the lowest up
                t = i / (n - 1)
                yb, w = H * (.9 - .74 * t), W * .5 * (1 - t) ** .9 + 1.5
                yt = yb - H * .2 * (1 - t * .3)
                for x in range(W):
                    u = (x + .5 - cx) / w
                    if abs(u) > 1:
                        continue
                    saw = 1 if (x // 2) % 2 else 0
                    y0, y1 = yt + (yb - yt) * abs(u), yb - abs(u) * 1.5 + saw + (1 if abs(u) > .6 else 0)
                    tone = 4 if u < -.3 else 3 if u < .3 else 2
                    for y in range(int(max(0, y0)), int(min(H, y1 + 1))):
                        q.a[y, x] = g[max(0, tone - shade - (1 if y > y1 - 1.5 else 0))]
            return flip(q.a, side)
        return kept(("con", h, seed, c, side, shade, H), f), W / 2, H
    return make


def bush(w, h, seed=1, c="leaf", side=-1, shade=0):
    def make(k):
        W, H = max(6, int(w * k)), max(4, int(h * k))

        def f():
            g = ramp(c)
            q = Cell(W, H)
            r = random.Random(seed)
            n = max(3, int(W / H * 2.6))
            q.disc(W / 2, H, W * .47, H * .7, g[max(0, 2 - shade)])
            for i in range(n * 2):
                x = W * (.1 + .8 * ((i * 5 + 2) % (n * 2)) / (n * 2 - 1))
                e = 1 - abs(x / W - .5) * 1.1
                y = H * (1 - (.62 if i < n else .3) * e)
                R = H * r.uniform(.24, .34)
                t = max(1, 3 - shade - (0 if i < n else 1) + (1 if x < W * .4 and i < n else 0))
                q.disc(x, y, R * 1.1, R, g[t - 1])
                q.disc(x - R * .2, y - R * .22, R * .85, R * .7, g[t])
                q.disc(x - R * .35, y - R * .42, R * .42, R * .28, g[t + 1])
            return flip(q.a, side)
        return kept(("bush", w, h, seed, c, side, shade, W, H), f), W / 2, H
    return make


TUFTS = ["b...a/ab.a./.aba./.abb.", "..a../b.a.b/.bab./.bbb.", "a..b/ab.b/.abb/.bb.", "b..a./.b.a.b/.bbabb/..bbb.", ".b.a/.bab/.bb."]


def tuft(c="grass", i=0, big=1, shade=0):
    """A few blades of grass in two colours."""
    g = ramp(c)

    def make(k):
        rows = TUFTS[i % 5].split("/")
        a = np.full((len(rows) * big, max(map(len, rows)) * big), -1, int)
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != ".":
                    a[y * big:(y + 1) * big, x * big:(x + 1) * big] = g[(6 if ch == "a" else 5) - shade] if big == 1 else g[(5 if ch == "a" else 3) - shade]
        return a, a.shape[1] / 2, a.shape[0]
    return make


def tufts(s, x0, y0, x1, y1, n, c="grass", seed=1, z=0, shade=0, far=60):
    """Tufts spread evenly over a field, fewer where it is far away."""
    for i in range(n):
        x = x0 + (x1 - x0) * ((i * .6180340 + seed * .37) % 1)
        y = y0 + (y1 - y0) * (((i + .5) / n) ** 1.6)
        d = (s.pt((x, y, z)) - s.eye) @ s.fwd
        if 1.5 < d < far:
            s.sprite((x, y, z), tuft(c, i + seed, 2 if d < 3.2 else 1, shade))
