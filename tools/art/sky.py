"""The sky and the far land, the same from every place. The sun is low in the north-west.
The sky is a set of flat bands; clouds and far roofs are flat shapes."""
import math

import numpy as np

from pix import H, W, heading, inside

SUN_YAW, SUN_EL = 302, 20
SUN = heading(SUN_YAW, SUN_EL)

# bands from the horizon up, then: cloud (light, middle, shade), far hills, near hills, far roofs, their windows
SKIES = {
    "west": ("753 763 764 774 775 776 777 677 577 567 467 457 357", "777 765 654", "654", "543", "433", "763"),
    "north": ("764 765 775 776 777 677 577 567 467 457 357 347", "777 766 655", "555", "444", "334", "763"),
    "east": ("766 767 667 567 467 457 357 347 247 246 236", "777 767 557", "446", "335", "234", "763"),
    "south": ("777 677 577 567 467 457 357 347 247 246", "777 667 556", "455", "344", "234", "763"),
    "dusk": ("634 524 413 313 213 113 112 012 002 001 001", "313 203 102", "102", "001", "001", "752"),
    "rain": ("445 445 444 334 334 333 223 223 223", "334 223 222", "334", "333", "223", "553"),
    "dull": ("666 666 665 555 555 455 445 445 444", "666 555 444", "555", "444", "333", "554"),
    "night": ("213 113 112 012 002 001 001 001", "112 012 001", "001", "001", "000", "752"),
}
EDGES = (1.6, 3.6, 6.0, 8.8, 12, 15.6, 19.6, 24, 29, 34.5, 41, 48, 56)

# (heading, height, width, thickness) in degrees
CLOUDS = [(262, 13, 15, 3.2), (284, 19, 22, 4.0), (318, 12, 17, 3.0), (338, 18, 20, 4.4), (355, 10, 13, 2.4), (12, 16, 19, 4.2), (34, 11, 16, 3.0),
          (52, 19, 22, 4.6), (76, 12, 18, 3.4), (97, 17, 20, 4.2), (121, 11, 15, 2.8), (143, 18, 22, 4.4), (168, 12, 17, 3.2), (192, 17, 20, 4.0),
          (214, 11, 15, 2.8), (238, 18, 20, 4.2)]


def _roofs():
    """Far roofs: (heading, width, height, kind)."""
    kinds = "ghggfhgsghfgghgsfghg"
    out, a, i = [], 0.0, 0
    while a < 360:
        w = (3.2, 2.2, 4.4, 2.6, 5.2, 1.8, 3.6, 2.8)[i % 8]
        h = (1.5, 2.1, 1.2, 1.8, 2.5, 1.4, 2.0)[i % 7]
        out.append((a, w, h, kinds[i % len(kinds)]))
        a += w + (0, .6, 0, 1.4, 0, .4)[i % 6]
        i += 1
    return out


ROOFS = _roofs()
STACKS = [(236, 7.6), (242, 6.4), (262, 5.4), (322, 6.6), (337, 5.2), (14, 6.4), (31, 5), (52, 5.6), (86, 6.6), (118, 5.6), (164, 6.4), (201, 5)]
TOWERS = [272, 278, 284]


class Sky:
    """kind: a name in SKIES, or None to choose by the direction of the view. town: height of the far roofs, 0 for none."""

    def __init__(self, kind=None, town=1.0, hills=1.0, clouds=True, stars=False, moon=None, sun=True, lift=0, sun_at=None):
        self.sun_at = sun_at                                      # (heading, height, radius in pixels, colour) for a sun of its own
        self.kind, self.town, self.hills, self.clouds, self.stars, self.moon, self.sun, self.lift = kind, town, hills, clouds, stars, moon, sun, lift

    def __call__(self, s):
        k = self.kind
        if k is None:
            y = s.yaw % 360
            k = "west" if 235 <= y < 335 else "north" if y >= 335 or y < 35 else "east" if y < 135 else "south"
        bands, cloud, far, near, roof, win = SKIES[k]
        bands = [int(c, 8) for c in bands.split()]
        cl = [int(c, 8) for c in cloud.split()]
        q = np.empty((H, W), int)
        hy = s.horizon - math.tan(math.radians(self.lift)) * s.f
        yof = lambda el: hy - math.tan(math.radians(el)) * s.f
        for y in range(H):
            el = math.degrees(math.atan((hy - y - .5) / s.f))
            q[y] = bands[min(sum(el > e for e in EDGES), len(bands) - 1)]

        def xof(az):
            d = (az - s.yaw + 180) % 360 - 180
            return s.cx + math.tan(math.radians(d)) * s.f if abs(d) < 75 else None
        ys, xs = np.mgrid[0:H, 0:W] + .5
        if self.sun_at:
            az, el, rad, c = self.sun_at
            x, y = xof(az % 360), yof(el)
            for f, t in ((1.7, "775"), (1.3, "774"), (1.0, c)):
                q[np.hypot(xs - x, ys - y) < rad * f] = int(t, 8)
        elif k in ("west", "north", "south", "east") and self.sun:
            x = xof(SUN_YAW)
            if x is not None:                                 # the sun is drawn a little lower than its light, to be in the picture
                y = yof(9)
                r = np.hypot(xs - x, ys - y)
                for d, c in ((27, "775"), (19, "774"), (12.5, "773"), (7.5, "777")):
                    rr = d * s.f / 150
                    m = r < rr
                    q[m] = int(c, 8)
        if self.stars:
            for i in range(46):
                x, y = (i * 97 + 13) % 251 + 2, (i * 53 + i * i * 7) % int(max(8, hy - 14)) + 1
                q[y, x] = int("667" if i % 3 else "777", 8)
                if i % 5 == 0:
                    q[y, x + 1] = q[y + 1, x] = q[y, x - 1] = q[max(0, y - 1), x] = int("335", 8)
        if self.clouds:
            for i, (az, el, w, h) in enumerate(CLOUDS):
                x = xof(az)
                if x is not None:
                    self._cloud(q, x, yof(el), w / 57.3 * s.f, h / 57.3 * s.f, cl, i, xs, ys)
        if self.moon:
            az, el, rad = self.moon
            x, y = xof(az), yof(el)
            for f, c in ((2.0, "113"), (1.5, "224"), (1.0, "776")):
                if k == "night" and f > 1:
                    c = {"113": "012", "224": "113"}[c]
                q[np.hypot(xs - x, ys - y) < rad * f] = int(c, 8)
            for dx, dy, f in ((-.35, -.2, .26), (.3, .3, .3), (.15, -.45, .16)):
                q[np.hypot(xs - x - dx * rad, ys - y - dy * rad) < rad * f] = int("765", 8)
        # hills: two ranges, their height a sum of slow waves
        for amp, base, f1, f2, c in ((2.4, 4.6, .11, .047, far), (1.7, 2.7, .083, .031, near)):
            if not self.hills:
                continue
            for x in range(W):
                az = s.yaw + math.degrees(math.atan((x + .5 - s.cx) / s.f))
                a = math.radians(az % 360)
                e = (base + amp * (.6 * math.sin(6 * a + base) + .4 * math.sin(11 * a + 2 * base))) * self.hills
                q[int(max(0, round(yof(e)))):, x] = int(c, 8)
        if self.town:
            rc, wc = int(roof, 8), int(win, 8)
            t = self.town

            def shape(pts):
                q[inside(pts, xs, ys)] = rc
            for i, (az, w, h, kind) in enumerate(ROOFS):
                x0, x1 = xof(az), xof(az + w)
                if x0 is None or x1 is None or x1 < 0 or x0 > W or x1 < x0:
                    continue
                x0, x1 = round(x0), round(x1)
                y, yb = round(yof(h * t)), H
                if kind == "g":
                    yr = round(yof((h + .9) * t))
                    shape([(x0, yb), (x0, y), ((x0 + x1) / 2, yr), (x1, y), (x1, yb)])
                elif kind == "h":
                    yr = round(yof((h + .7) * t))
                    shape([(x0, yb), (x0, y), (x0 + 2, yr), (x1 - 2, yr), (x1, y), (x1, yb)])
                    shape([(x1 - 4, yb), (x1 - 4, yr - 2), (x1 - 2, yr - 2), (x1 - 2, yb)])
                elif kind == "s":
                    n = 3
                    for j in range(n):
                        a, b = x0 + (x1 - x0) * j / n, x0 + (x1 - x0) * (j + 1) / n
                        shape([(a, yb), (a, round(yof((h + .8) * t))), (b, y), (b, yb)])
                else:
                    shape([(x0, yb), (x0, y), (x1, y), (x1, yb)])
                if k in ("dusk", "night") and i % 3 == 0 and x1 - x0 > 5 and yof(0) - y > 5:
                    yy = y + 2 if kind == "f" else y + 1
                    q[yy:yy + 2, x0 + 2:x0 + 4] = wc
            for az, h in STACKS:
                x = xof(az)
                if x is not None:
                    x, w = round(x), max(2, round(s.f / 90))
                    y = round(yof(h * t))
                    if x >= 0:
                        q[max(0, y):, x:x + w] = rc
                        q[max(0, y):max(0, y + 1), max(0, x - 1):x + w + 1] = rc
            for az in TOWERS:
                x = xof(az)
                if x is None:
                    continue
                u = s.f / 57.3 * 2.2 * t
                y, yb = yof(4.6 * t), yof(0) + 2
                h = yb - y
                shape([(x - u, yb), (x - u * .72, yb - h * .45), (x - u * .62, yb - h * .75), (x - u * .7, y), (x + u * .7, y), (x + u * .62, yb - h * .75), (x + u * .72, yb - h * .45), (x + u, yb)])
        return q

    @staticmethod
    def _cloud(q, x, y, w, h, cl, i, xs, ys):
        """A long flat-bottomed cloud: a light top, a body, a shaded foot."""
        lobes = (((-.42, .2, .34), (-.18, .62, .5), (.1, .95, .62), (.34, .5, .46), (.52, .16, .3)),
                 ((-.5, .15, .3), (-.28, .5, .44), (-.02, .7, .5), (.2, 1.0, .56), (.42, .4, .42)),
                 ((-.44, .4, .42), (-.16, .9, .58), (.14, .6, .5), (.4, .25, .38), (.58, .1, .24)))[i % 3]

        def body(dy, k=1.0):
            m = np.zeros(q.shape, bool)
            for a, b, r in lobes:
                m |= ((xs - x - a * w) / (r * w * .42 * k)) ** 2 + ((ys - y + b * h * .4 + dy) / (r * h * 1.1 * k)) ** 2 < 1
            return m
        flat = ys < y + h * .16
        a = body(0) & flat
        b = body(-h * .42) & a
        c = body(-h * .95) & a
        q[a], q[b], q[c] = cl[0], cl[1], cl[2]
        for d, e, n in ((-.85, .35, .3), (.8, .5, .26)):     # thin streaks at the sides
            m = (np.abs(xs - x - d * w) < n * w) & (np.abs(ys - y - e * h + (h * .2)) < .8)
            q[m] = cl[1] if d > 0 else cl[0]
