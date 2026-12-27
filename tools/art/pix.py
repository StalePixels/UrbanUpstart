"""Draws a scene in space straight into palette colours, one pixel at a time.

Space is in metres: x east, y north, z up. Yaw is a compass heading, 0 is north, 90 is east. Each pixel takes
the surface at its centre. Each surface has one colour from palette.py and a list of marks: windows, bricks,
letters. A mark is a shape on the surface, drawn in whole pixels and never thinner than one.
Light gives every pixel a whole number of steps up or down its ramp. Nothing mixes two colours.
"""
import math

import numpy as np

from letters import BIG, SMALL, bits
from palette import CODES, colour

W, H = 256, 72
np.seterr(all="ignore")


def unit(v):
    v = np.asarray(v, float)
    return v / np.sqrt((v * v).sum(-1, keepdims=True))


def heading(yaw, el=0.0):
    a, e = math.radians(yaw), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])


def inside(pts, X, Y):
    """Which points are in a polygon (even-odd)."""
    m = np.zeros(np.broadcast(X, Y).shape, bool)
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if y0 == y1:
            continue
        c = ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
        m ^= c
    return m


def line_points(x0, y0, x1, y1):
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    if n == 0:
        return [(x0, y0)]
    return [(int(math.floor(x0 + (x1 - x0) * i / n + .5)), int(math.floor(y0 + (y1 - y0) * i / n + .5))) for i in range(n + 1)]


class Surface:
    """A flat shape in space. pts: its corners in its own metres (u, v). o, eu, ev place it."""

    def __init__(self, o, eu, ev, pts, c, group, shadow=True, step=0, line=False, lit=True):
        self.o, self.eu, self.ev, self.pts = o, eu, ev, [tuple(map(float, p)) for p in pts]
        self.n = np.cross(eu, ev)
        self.c, self.group, self.shadow, self.step, self.line, self.lit = c, group, shadow, step, line, lit
        self.marks = []
        self.world = [o + eu * u + ev * v for u, v in self.pts]


class Scene:
    def __init__(self, at=(0, 0, 1.6), yaw=0, f=150, horizon=36, cx=128, sun=None, sun_step=1, shade_step=-1, side_step=-1, fill=None, sky=None, lamps=(.14, .34, .8, 1.9), base=-2):
        self.yaw, self.f, self.horizon, self.cx = yaw, f, horizon, cx
        self.fwd, self.right = heading(yaw), heading(yaw + 90)
        self.sun = None if sun is None else unit(sun)
        self.sun_step, self.shade_step, self.side_step = sun_step, shade_step, side_step
        self.fill = unit(fill) if fill is not None else unit(-self.right * .75 - self.fwd * .6 + np.array([0, 0, .55]))
        self.sky, self.levels, self.base = sky, lamps, base
        self.surf, self.round, self.lines, self.sprites, self.lights = [], [], [], [], []
        self.frame, self.stack, self.group = (0., 0., 0., 0., 1.), [], 0
        self.eye = np.array(at, float)

    # --- frames ---
    def push(self, x=0, y=0, z=0, yaw=0, scale=1.0):
        self.stack.append(self.frame)
        p = self.pt((x, y, z))
        self.frame = (p[0], p[1], p[2], self.frame[3] + yaw, self.frame[4] * scale)
        self.group += 1
        return self

    def pop(self):
        self.frame = self.stack.pop()
        self.group += 1

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.pop()

    def pt(self, p):
        x, y, z, yaw, k = self.frame
        a = math.radians(yaw)
        px, py = p[0] * k, p[1] * k
        return np.array([x + px * math.cos(a) + py * math.sin(a), y - px * math.sin(a) + py * math.cos(a), z + p[2] * k])

    def vec(self, v):
        return self.pt(v) - self.pt((0, 0, 0))

    def look_from(self, x, y, z=1.5, yaw=None):
        """Puts the eye at a point of the frame that is current."""
        self.eye = self.pt((x, y, z))

    # --- shapes ---
    def quad(self, o, u, v, c, face=None, **k):
        """A parallelogram from corner o along u and v. face: a Face, a picture of marks to fit on it."""
        O, U, V = self.pt(o), self.vec(u), self.vec(v)
        lu, lv = np.linalg.norm(U), np.linalg.norm(V)
        if lu < 1e-6 or lv < 1e-6:
            return None
        eu = U / lu
        n = np.cross(U, V)
        ev = unit(np.cross(n, eu)) if np.linalg.norm(n) > 1e-9 else V / lv
        a, b = float(V @ eu), float(V @ ev)
        s = Surface(O, eu, ev, [(0, 0), (lu, 0), (lu + a, b), (a, b)], c, k.pop("group", self.group), **k)
        if face is not None:
            q = self.frame[4]
            s.marks += [m if q == 1 else scale_mark(m, q) for m in face.marks]
        self.surf.append(s)
        return s

    def tri(self, a, b, d, c, **k):
        return self.poly([a, b, d], c, **k)

    def poly(self, pts, c, face=None, **k):
        """Any flat shape through the points."""
        P = [self.pt(p) for p in pts]
        eu = unit(P[1] - P[0])
        n = unit(np.cross(P[1] - P[0], P[2] - P[0]))
        ev = np.cross(n, eu)
        s = Surface(P[0], eu, ev, [((p - P[0]) @ eu, (p - P[0]) @ ev) for p in P], c, k.pop("group", self.group), **k)
        if face is not None:
            s.marks += face.marks
        self.surf.append(s)
        return s

    def ground(self, x0, y0, x1, y1, c, z=0, **k):
        return self.quad((x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), c, **k)

    def box(self, x0, y0, z0, x1, y1, z1, c, top=None, front=None, side=None, face=None, sideface=None, bottom=False, **k):
        """A box with its front at y0. face: marks for the front."""
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        w, d, h = x1 - x0, y1 - y0, z1 - z0
        self.quad((x0, y0, z0), (w, 0, 0), (0, 0, h), front or c, face, **k)
        self.quad((x1, y1, z0), (-w, 0, 0), (0, 0, h), c, **k)
        self.quad((x1, y0, z0), (0, d, 0), (0, 0, h), side or c, sideface, **k)
        self.quad((x0, y1, z0), (0, -d, 0), (0, 0, h), side or c, sideface, **k)
        self.quad((x0, y0, z1), (w, 0, 0), (0, d, 0), top or c, **k)
        if bottom:
            self.quad((x0, y1, z0), (w, 0, 0), (0, -d, 0), c, **k)

    def cyl(self, a, b, r, c, r2=None, bands=(), shadow=True, line=False, step=0):
        """A cylinder or cone. When it is thin on the picture it becomes a line. bands: (from, to, colour) along it."""
        k = self.frame[4]
        A, B = self.pt(a), self.pt(b)
        L = np.linalg.norm(B - A)
        r, r2 = r * k, (r if r2 is None else r2) * k
        self.round.append(dict(a=A, b=B, ax=(B - A) / L, L=L, r=r, k=(r2 - r) / L, c=c, bands=[(p * k, q * k, z) for p, q, z in bands],
                               group=self.group, shadow=shadow, ball=False, line=line, step=step))

    def ball(self, p, r, c, shadow=True, line=False, step=0):
        r = np.array((r, r, r) if np.isscalar(r) else r, float) * self.frame[4]
        self.round.append(dict(a=self.pt(p), r=r, c=c, group=self.group, shadow=shadow, ball=True, line=line, yaw=self.frame[3], step=step))

    def bar(self, a, b, c, w=0.0, step=0):
        """A thin straight thing, as a line of pixels: a wire, a post, a rail. w is its width in metres."""
        self.lines.append((self.pt(a), self.pt(b), c, w * self.frame[4], self.group, step))

    def sprite(self, p, make, bias=0.0):
        """A plant or a figure drawn in pixels. make(k) gives (rows of codes, -1 for a hole, foot x, foot y);
        k is pixels per metre at that place."""
        self.sprites.append((self.pt(p), make, bias, self.group))

    def light(self, p, power, reach=None, shadow=True, down=False):
        self.lights.append((self.pt(p), power, shadow, down))

    # --- from space to the picture ---
    def at(self, p):
        """x, y on the picture and pixels per metre."""
        d = np.asarray(p, float) - self.eye
        z = float(d @ self.fwd)
        return self.cx + float(d @ self.right) / z * self.f, self.horizon - float(d[2]) / z * self.f, self.f / z

    def project(self, P, near=.08):
        """A polygon in space as picture points, cut at the near plane."""
        q = [((p - self.eye) @ self.right, (p - self.eye)[2], (p - self.eye) @ self.fwd) for p in P]
        out = []
        for i, a in enumerate(q):
            b = q[(i + 1) % len(q)]
            if a[2] >= near:
                out.append(a)
            if (a[2] >= near) != (b[2] >= near):
                t = (near - a[2]) / (b[2] - a[2])
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, near))
        return [(self.cx + a[0] / a[2] * self.f, self.horizon - a[1] / a[2] * self.f) for a in out]

    def draw(self):
        ys, xs = np.mgrid[0:H, 0:W]
        self.D = self.fwd + ((xs + .5 - self.cx) / self.f)[..., None] * self.right + ((self.horizon - ys - .5) / self.f)[..., None] * np.array([0, 0, 1.0])
        self.Z = np.full((H, W), np.inf)                    # distance along the view direction
        self.I = np.full((H, W), -1, int)                   # which shape
        self.G = np.full((H, W), -1, int)
        self.R = np.full((H, W), -1, int)                   # ramp, or -1 for a fixed colour
        self.T = np.zeros((H, W), int)                      # step, or the fixed colour
        self.L = np.zeros((H, W), int)                      # steps of light
        self.edge = np.zeros((H, W), bool)
        if self.sky:
            self.T[:] = self.sky(self)
        for i, s in enumerate(self.surf):
            self._fill(i, s)
        n0 = len(self.surf)
        for i, q in enumerate(self.round):
            self._round(n0 + i, q)
        self._marks()
        self._light()
        self._bars()
        self._outline()
        self.code = self._codes()
        self._sprites()
        return self.code

    def _put(self, m, c):
        r, t = colour(c)
        self.R[m], self.T[m] = r, t

    def _fill(self, i, s):
        if (s.n @ (self.eye - s.o)) == 0:
            return
        P = self.project(s.world)
        if len(P) < 3:
            return
        a = np.array(P)
        x0, x1 = int(max(0, math.floor(a[:, 0].min()))), int(min(W, math.ceil(a[:, 0].max()) + 1))
        y0, y1 = int(max(0, math.floor(a[:, 1].min()))), int(min(H, math.ceil(a[:, 1].max()) + 1))
        if x0 >= x1 or y0 >= y1:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1]
        m = inside(P, xs + .5, ys + .5)
        z = ((s.o - self.eye) @ s.n) / (self.D[y0:y1, x0:x1] @ s.n)
        m &= (z > 0) & (z < self.Z[y0:y1, x0:x1] - 1e-6)
        sub = lambda A: A[y0:y1, x0:x1]
        sub(self.Z)[m], sub(self.I)[m], sub(self.G)[m] = z[m], i, s.group
        r, t = colour(s.c)
        sub(self.R)[m], sub(self.T)[m] = r, t

    def _hit(self, q, O, D):
        """Distance to a round shape for free rays, inf for a miss."""
        if q["ball"]:
            a = math.radians(q["yaw"])
            rot = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]).T
            o, d = (O - q["a"]) @ rot / q["r"], D @ rot / q["r"]
            A, B, C = (d * d).sum(-1), (o * d).sum(-1), (o * o).sum(-1) - 1
            e = B * B - A * C
            t = (-B - np.sqrt(np.maximum(e, 0))) / A
            return np.where((e > 0) & (t > 1e-3), t, np.inf)
        m = O - q["a"]
        dp, mp = D @ q["ax"], m @ q["ax"]
        dv, mv = D - dp[..., None] * q["ax"], m - mp[..., None] * q["ax"]
        rr, kd = q["r"] + q["k"] * mp, q["k"] * dp
        A, B, C = (dv * dv).sum(-1) - kd * kd, (dv * mv).sum(-1) - rr * kd, (mv * mv).sum(-1) - rr * rr
        e = B * B - A * C
        r = np.sqrt(np.maximum(e, 0))
        best = np.full(np.shape(A), np.inf)
        for t in ((-B - r) / A, (-B + r) / A):
            h = mp + t * dp
            best = np.where((e > 0) & (t > 1e-3) & (h >= 0) & (h <= q["L"]) & (t < best), t, best)
        for h, R in ((0, q["r"]), (q["L"], q["r"] + q["k"] * q["L"])):
            t = (h - mp) / dp
            p = mv + t[..., None] * dv
            best = np.where((t > 1e-3) & ((p * p).sum(-1) <= R * R) & (t < best), t, best)
        return best

    def _round(self, i, q):
        if q["ball"]:
            x, y, k = self.at(q["a"])
            if (q["a"] - self.eye) @ self.fwd < .1:
                return
            R = q["r"].max() * k + 2
            bx = (x - R, y - R, x + R, y + R)
        else:
            za, zb = (q["a"] - self.eye) @ self.fwd, (q["b"] - self.eye) @ self.fwd
            if min(za, zb) < .1:
                return
            xa, ya, ka = self.at(q["a"])
            xb, yb, kb = self.at(q["b"])
            ra, rb = q["r"] * ka, (q["r"] + q["k"] * q["L"]) * kb
            if 2 * max(ra, rb) < 2.6:                        # thin: a clean line
                q["thin"] = True
                self.lines.append((q["a"], q["b"], q["c"], q["r"] + (q["r"] + q["k"] * q["L"]), q["group"], q["step"]))
                return
            R = max(ra, rb) + 2
            bx = (min(xa, xb) - R, min(ya, yb) - R, max(xa, xb) + R, max(ya, yb) + R)
        x0, y0, x1, y1 = int(max(0, bx[0])), int(max(0, bx[1])), int(min(W, bx[2] + 1)), int(min(H, bx[3] + 1))
        if x0 >= x1 or y0 >= y1:
            return
        D = self.D[y0:y1, x0:x1]
        t = self._hit(q, np.broadcast_to(self.eye, D.shape), D)
        sub = lambda A: A[y0:y1, x0:x1]
        m = t < sub(self.Z) - 1e-6
        if not m.any():
            return
        sub(self.Z)[m], sub(self.I)[m], sub(self.G)[m] = t[m], i, q["group"]
        r, s = colour(q["c"])
        sub(self.R)[m], sub(self.T)[m] = r, s
        if not q["ball"] and q["bands"]:
            h = (self.eye + t[..., None] * D - q["a"]) @ q["ax"]
            for a, b, c in q["bands"]:
                k = m & (h >= a) & (h < b)
                r, s = colour(c)
                sub(self.R)[k], sub(self.T)[k] = r, s

    # --- marks on surfaces ---
    def _marks(self):
        for i, s in enumerate(self.surf):
            if not s.marks:
                continue
            vis = self.I == i
            if not vis.any():
                continue
            ww = lambda u, v: s.o + s.eu * u + s.ev * v
            front = abs(s.eu @ self.fwd) < .2 and abs(s.ev[2]) > .98
            for m in s.marks:
                kind = m[0]
                if kind == "poly":
                    P = self.project([ww(u, v) for u, v in m[1]])
                    if len(P) >= 3:
                        self._shape(P, m[2], vis, m[3] if len(m) > 3 else 0)
                elif kind == "line":
                    self._stroke([ww(u, v) for u, v in m[1]], m[2], m[3], vis)
                elif kind == "text":
                    self._text(s, ww, m, vis, front)
                elif kind == "stamps":
                    self._stamps(s, ww, m, vis)
                elif kind == "courses":
                    self._courses(s, ww, m, vis)

    def _shape(self, P, c, vis, least=0):
        """Fills a shape. When it is thinner than a pixel it is a line, so that no part of it breaks off.
        least: leave it out when it is smaller than this many pixels."""
        a = np.array(P)
        lo, hi = a.min(0), a.max(0)
        if least and (min(hi - lo) < 1.0 or max(hi - lo) < least):
            return
        if hi[0] < 0 or hi[1] < 0 or lo[0] > W or lo[1] > H:
            return
        if len(P) == 4:
            straight = all(min(abs(P[j][0] - P[j - 1][0]), abs(P[j][1] - P[j - 1][1])) < .35 for j in range(4))
            if straight:                                      # whole pixels, the same size for the same thing
                x0, y0 = int(math.floor(lo[0] + .5)), int(math.floor(lo[1] + .5))
                w, h = max(1, int(math.floor(hi[0] - lo[0] + .5))), max(1, int(math.floor(hi[1] - lo[1] + .5)))
                m = np.zeros((H, W), bool)
                m[max(0, y0):max(0, y0 + h), max(0, x0):max(0, x0 + w)] = True
                self._put(m & vis, c)
                return
            mid = [((P[j][0] + P[(j + 1) % 4][0]) / 2, (P[j][1] + P[(j + 1) % 4][1]) / 2) for j in range(4)]
            d1 = math.hypot(mid[0][0] - mid[2][0], mid[0][1] - mid[2][1])
            d2 = math.hypot(mid[1][0] - mid[3][0], mid[1][1] - mid[3][1])
            if min(d1, d2) < 1.3:
                p, q = (mid[1], mid[3]) if d1 < d2 else (mid[0], mid[2])
                self._run(p, q, c, vis)
                return
        ys, xs = np.mgrid[0:H, 0:W]
        self._put(inside(P, xs + .5, ys + .5) & vis, c)

    def _run(self, p, q, c, vis, w=1):
        def cl(v):
            return max(-900, min(1200, v))
        r, t = colour(c)
        steep = abs(q[1] - p[1]) > abs(q[0] - p[0])
        for x, y in line_points(math.floor(cl(p[0])), math.floor(cl(p[1])), math.floor(cl(q[0])), math.floor(cl(q[1]))):
            for k in range(w):
                xx, yy = (x + k - w // 2, y) if steep else (x, y + k - w // 2)
                if 0 <= xx < W and 0 <= yy < H and vis[yy, xx]:
                    self.R[yy, xx], self.T[yy, xx] = r, t

    def _stroke(self, P, c, w, vis):
        for a, b in zip(P, P[1:]):
            q = self.project([a, b])
            if len(q) < 2:
                continue
            z = max(.1, ((a + b) / 2 - self.eye) @ self.fwd)
            self._run(q[0], q[1], c, vis, max(1, int(round(w * self.f / z))))

    def _text(self, s, ww, m, vis, front):
        _, u, v, text, height, c, shade, fit = m
        x, y, k = self.at(ww(u, v))
        px = height * k
        r, t = colour(c)
        if front:
            small = px < 6.4
            b = bits(text, small)
            q = max(1, int(px / (5.6 if small else 7) + .15))
            if fit and b.shape[1] * q > fit * k:
                small, b, q = True, bits(text, True), max(1, int(fit * k / bits(text, True).shape[1]))
            x0, y0 = int(round(x - b.shape[1] * q / 2)), int(round(y - (b.shape[0] * q) / 2))
            for dx, dy, cc in (((q, q, shade),) if shade else ()) + ((0, 0, c),):
                rr, tt = colour(cc)
                for j, i in zip(*np.nonzero(b)):
                    yy, xx = y0 + j * q + dy, x0 + i * q + dx
                    a = slice(max(0, yy), max(0, yy + q)), slice(max(0, xx), max(0, xx + q))
                    w = vis[a]
                    self.R[a][w], self.T[a][w] = rr, tt
            return
        b = bits(text, False)
        h, n = b.shape
        e = height / 7
        if e * k < .95:                                       # too small to read: a plain stripe
            self._run(self.at(ww(u - n * e / 2, v))[:2], self.at(ww(u + n * e / 2, v))[:2], c, vis)
            return
        for j in range(h):
            i = 0
            while i < n:
                if b[j, i]:
                    i2 = i
                    while i2 < n and b[j, i2]:
                        i2 += 1
                    a0, a1 = u + (i - n / 2) * e, u + (i2 - n / 2) * e
                    v1 = v + (h / 2 - j) * e
                    P = self.project([ww(a0, v1), ww(a1, v1), ww(a1, v1 - e), ww(a0, v1 - e)])
                    if len(P) >= 3:
                        self._shape(P, c, vis)
                    i = i2
                else:
                    i += 1

    def _stamps(self, s, ww, m, vis):
        """A small drawing in whole pixels, repeated over the surface: wallpaper flowers."""
        _, rows, key, du, dv, box = m
        us, vs = [p[0] for p in s.pts], [p[1] for p in s.pts]
        u0, v0, u1, v1 = box or (min(us), min(vs), max(us), max(vs))
        for r in range(int((v1 - v0) / dv) + 1):
            for i in range(int((u1 - u0) / du) + 1):
                p = ww(u0 + (i + (.75 if r % 2 else .25)) * du, v0 + (r + .5) * dv)
                if (p - self.eye) @ self.fwd < .4:
                    continue
                x, y, k = self.at(p)
                x, y = int(round(x - len(rows[0]) / 2)), int(round(y - len(rows) / 2))
                if not (0 <= x and x + len(rows[0]) <= W and 0 <= y and y + len(rows) <= H) or not vis[y:y + len(rows), x:x + len(rows[0])].all():
                    continue
                for b, row in enumerate(rows):
                    for a, ch in enumerate(row):
                        if ch in key:
                            self.R[y + b, x + a], self.T[y + b, x + a] = colour(key[ch])

    def _courses(self, s, ww, m, vis):
        """Rows of bricks: a repeated drawing (rows of characters) laid on the surface from its lower left corner.
        Each character that is in key is one brick in that colour. Bricks that would be too small are left out."""
        _, rows, key, bw, bh, box, least = m
        us, vs = [p[0] for p in s.pts], [p[1] for p in s.pts]
        u0, v0, u1, v1 = box or (min(us), min(vs), max(us), max(vs))
        yy, xx = np.nonzero(vis)                              # far or slanted walls get bigger bricks, so that they stay clear
        zz = float(np.median(self.Z[vis]))
        k = self.f / zz
        mid = (float(np.median(xx)) - self.cx) / self.f
        slant = max(.05, abs(s.eu @ self.right - mid * (s.eu @ self.fwd))) if abs(s.ev[2]) > .5 else 1
        up = 1 if abs(s.ev[2]) > .5 else .3
        for g in (1, 2, 3):
            if bw * g * k * slant >= least[0] + .4:
                break
        for g2 in (1, 2, 3, 4):
            if bh * g2 * k * up >= least[1] - .3:
                break
        if g > 2:
            return
        bw, bh = bw * g, bh * g2
        nr, nc = len(rows), len(rows[0])
        for r in range(int((v1 - v0) / bh) + 1):
            row = rows[nr - 1 - r % nr]
            off = bw / 2 if r % 2 else 0
            for i in range(int((u1 - u0) / bw) + 1):
                ch = row[i % nc]
                if ch not in key:
                    continue
                a, b = u0 + i * bw - off, v0 + r * bh
                a2, b2 = min(a + bw, u1), min(b + bh, v1)
                a = max(a, u0)
                if a2 - a < bw * .4 or b2 - b < bh * .6:
                    continue
                p = ww((a + a2) / 2, (b + b2) / 2)
                z = (p - self.eye) @ self.fwd
                if z < .3:
                    continue
                k = self.f / z
                x, y = self.cx + ((p - self.eye) @ self.right) * k, self.horizon - (p - self.eye)[2] * k
                if not (-20 < x < W + 20 and -20 < y < H + 20):
                    continue
                here = abs(s.eu @ self.right - ((p - self.eye) @ self.right) / z * (s.eu @ self.fwd)) if abs(s.ev[2]) > .5 else 1
                if (a2 - a) * k * here < 2.2 or (b2 - b) * k * up < .8:
                    continue
                g = .55 / k                                   # the joint is one pixel
                P = self.project([ww(a, b), ww(a2 - g, b), ww(a2 - g, b2 - g), ww(a, b2 - g)])
                if len(P) >= 3:
                    self._shape(P, key[ch], vis)

    # --- light ---
    def _blocked(self, P, D, far, own):
        """Which points have something between them and the light."""
        out = np.zeros(len(P), bool)
        for i, s in enumerate(self.surf):
            if not s.shadow:
                continue
            den = D @ s.n
            t = ((s.o - P) @ s.n) / den
            ok = (t > 2e-3) & (t < far) & ~out & (own != i)
            j = np.nonzero(ok)[0]
            if not len(j):
                continue
            q = P[j] + t[j, None] * D[j] - s.o
            out[j] = inside(s.pts, q @ s.eu, q @ s.ev)
        for i, q in enumerate(self.round):
            if not q["shadow"]:
                continue
            j = np.nonzero(~out & (own != len(self.surf) + i))[0]
            if len(j):
                t = self._hit(q, P[j], D[j])
                out[j] = t < (far[j] if np.ndim(far) else far)
        return out

    def _light(self):
        j, i = np.nonzero(self.I >= 0)
        if not len(j):
            return
        own = self.I[j, i]
        P = self.eye + self.Z[j, i][:, None] * self.D[j, i]
        N = np.zeros((len(j), 3))
        n0 = len(self.surf)
        extra = np.zeros(len(j), int)
        for k in np.unique(own):
            m = own == k
            if k < n0:
                N[m] = self.surf[k].n
                extra[m] = self.surf[k].step
            else:
                q = self.round[k - n0]
                extra[m] = q["step"]
                if q["ball"]:
                    a = math.radians(q["yaw"])
                    rot = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]).T
                    N[m] = unit((P[m] - q["a"]) @ rot / q["r"] ** 2 @ rot.T)
                else:
                    v = P[m] - q["a"]
                    h = v @ q["ax"]
                    w = v - h[:, None] * q["ax"]
                    cap = np.sqrt((w * w).sum(-1)) < (q["r"] + q["k"] * h) - 1e-3
                    N[m] = np.where(cap[:, None], np.where(h[:, None] > q["L"] / 2, q["ax"], -q["ax"]), unit(w))
        toward = ((self.eye - P) * N).sum(-1) < 0
        N[toward] = -N[toward]
        P = P + N * 4e-3
        rnd = own >= n0
        f = N @ self.fill
        side = np.where(f > .42, 0, self.side_step)
        side[rnd] = np.where(f[rnd] > .45, 1, np.where(f[rnd] > -.15, 0, -1)) + (0 if self.side_step else 0)
        L = np.full(len(j), 0)
        if self.sun is not None:
            c = N @ self.sun
            lit = c > .06
            k = np.nonzero(lit)[0]
            lit[k] = ~self._blocked(P[k], np.broadcast_to(self.sun, (len(k), 3)), np.full(len(k), 200.), own[k])
            L = np.where(lit, self.sun_step + np.where(rnd & (c < .35), -1, 0), self.shade_step + side)
            self._sunlit = lit
        if self.lights or self.sun is None:
            E = np.zeros(len(j))
            for p, power, shadow, down in self.lights:
                d = p - P
                r = np.sqrt((d * d).sum(-1))
                d = d / r[:, None]
                c = np.maximum((N * d).sum(-1), 0)
                if down:
                    c = c * np.clip(d[:, 2] * 1.6, 0, 1)
                e = power * c / (r * r + .3)
                if shadow:
                    k = np.nonzero(e > self.levels[0] * .3)[0]
                    b = self._blocked(P[k], d[k], r[k] * .985, own[k])
                    e[k[b]] = 0
                E += e
            up = np.zeros(len(j), int)
            for v in self.levels:
                up += E > v
            if self.sun is None:
                L = self.base + up + np.where(rnd, side, np.where(f > .42, 0, 0))
            else:
                L = np.where(getattr(self, "_sunlit", np.zeros(len(j), bool)), L, np.maximum(L, self.shade_step - 1 + up))
        self.L[j, i] = L + extra
        self._clean_light()

    def _clean_light(self, least=7):
        """Joins very small patches of light or shade to the light round them, on the same surface."""
        seen = np.zeros((H, W), bool)
        for y in range(H):
            for x in range(W):
                if seen[y, x] or self.I[y, x] < 0:
                    continue
                i, l = self.I[y, x], self.L[y, x]
                patch, todo, near = [], [(y, x)], {}
                seen[y, x] = True
                while todo:
                    a, b = todo.pop()
                    patch.append((a, b))
                    for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= c < H and 0 <= d < W and self.I[c, d] == i:
                            if self.L[c, d] == l:
                                if not seen[c, d]:
                                    seen[c, d] = True
                                    todo.append((c, d))
                            else:
                                near[self.L[c, d]] = near.get(self.L[c, d], 0) + 1
                if len(patch) < least and near:
                    k = max(near, key=near.get)
                    for a, b in patch:
                        self.L[a, b] = k

    # --- thin things, outlines, plants ---
    def _bars(self):
        for a, b, c, w, g, step in self.lines:
            za, zb = (a - self.eye) @ self.fwd, (b - self.eye) @ self.fwd
            if max(za, zb) < .1:
                continue
            if min(za, zb) < .1:
                t = (.1 - za) / (zb - za)
                if za < .1:
                    a, za = a + (b - a) * t, .1
                else:
                    b, zb = a + (b - a) * t, .1
            xa, ya, ka = self.at(a)
            xb, yb, kb = self.at(b)
            if max(abs(xa), abs(xb), abs(ya), abs(yb)) > 3000:
                continue
            r, t = colour(c)
            n = max(int(max(abs(xb - xa), abs(yb - ya))), 1)
            steep = abs(yb - ya) > abs(xb - xa)
            pts = line_points(math.floor(xa), math.floor(ya), math.floor(xb), math.floor(yb))
            for i, (x, y) in enumerate(pts):
                q = i / max(1, len(pts) - 1)
                z = 1 / ((1 - q) / za + q / zb)
                px = max(1, int(round(w * self.f / z)))              # wider where it is nearer
                for k in range(px):
                    xx, yy = (x + k - px // 2, y) if steep else (x, y + k - px // 2)
                    if 0 <= xx < W and 0 <= yy < H and z < self.Z[yy, xx] + .06:
                        self.R[yy, xx], self.T[yy, xx], self.L[yy, xx] = r, t, step + (1 if px > 1 and k == 0 else 0) - (1 if px > 2 and k == px - 1 else 0)
                        self.I[yy, xx], self.G[yy, xx] = -2, g
                        self.Z[yy, xx] = min(z, self.Z[yy, xx])

    def _outline(self):
        """A dark edge on the shapes that ask for one."""
        want = np.zeros((H, W), bool)
        n0 = len(self.surf)
        for i, s in enumerate(self.surf):
            if s.line:
                want |= self.I == i
        for i, q in enumerate(self.round):
            if q["line"]:
                want |= self.I == n0 + i
        g = np.pad(self.G, 1, constant_values=-9)
        z = np.pad(np.where(np.isfinite(self.Z), self.Z, 1e6), 1, constant_values=0)
        e = np.zeros((H, W), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            g2, z2 = g[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx], z[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]
            e |= (g2 != self.G) & (z2 > self.Z + .02)
        e &= want & (self.R >= 0)
        self.L[e] = -3
        self.edge = e

    def _codes(self):
        out = self.T.copy()
        table = np.array(CODES)
        m = self.R >= 0
        out[m] = table[self.R[m], np.clip(self.T[m] + self.L[m], 0, 7)]
        return out

    def _sprites(self):
        for p, make, bias, g in sorted(self.sprites, key=lambda q: -((q[0] - self.eye) @ self.fwd)):
            z = (p - self.eye) @ self.fwd - bias
            if z < .2:
                continue
            x, y, k = self.at(p)
            a, fx, fy = make(k)
            x0, y0 = int(round(x - fx)), int(round(y - fy))
            for j in range(a.shape[0]):
                yy = y0 + j
                if not 0 <= yy < H:
                    continue
                for i in np.nonzero(a[j] >= 0)[0]:
                    xx = x0 + i
                    if 0 <= xx < W and z < self.Z[yy, xx]:
                        self.code[yy, xx] = a[j, i]
                        self.Z[yy, xx], self.I[yy, xx] = z, -3


# --- marks --------------------------------------------------------------------

def scale_mark(m, k):
    if m[0] in ("poly", "line"):
        return (m[0], [(u * k, v * k) for u, v in m[1]]) + tuple(x * k if (m[0] == "line" and i == 1) else x for i, x in enumerate(m[2:]))
    if m[0] == "stamps":
        return ("stamps", m[1], m[2], m[3] * k, m[4] * k, m[5] and tuple(q * k for q in m[5]))
    if m[0] == "text":
        return ("text", m[1] * k, m[2] * k, m[3], m[4] * k, m[5], m[6], m[7] and m[7] * k)
    return (m[0], m[1], m[2], m[3] * k, m[4] * k, m[5] and tuple(q * k for q in m[5]), m[6])


class Face:
    """Marks for one flat surface, in metres from its lower left corner. Later marks cover earlier ones."""

    def __init__(self, w, h):
        self.w, self.h, self.marks = w, h, []

    def rect(self, x0, z0, x1, z1, c, least=0):
        self.marks.append(("poly", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], c, least))

    def poly(self, pts, c, least=0):
        self.marks.append(("poly", pts, c, least))

    def oval(self, x0, z0, x1, z1, c, n=20, least=0):
        cx, cz, rx, rz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2
        self.marks.append(("poly", [(cx + math.cos(i * 2 * math.pi / n) * rx, cz + math.sin(i * 2 * math.pi / n) * rz) for i in range(n)], c, least))

    def arch(self, x0, z0, x1, z1, c, spring=.5):
        """An upright shape with a round top; its straight part ends at that share of the height."""
        zs = z0 + (z1 - z0) * spring
        cx, r = (x0 + x1) / 2, (x1 - x0) / 2
        self.marks.append(("poly", [(x0, z0), (x1, z0)] + [(cx + math.cos(a * math.pi / 14) * r, zs + math.sin(a * math.pi / 14) * (z1 - zs)) for a in range(15)], c, 0))

    def line(self, pts, c, w=0.0):
        self.marks.append(("line", pts, c, w))

    def text(self, x, z, s, height, c, shade=None, fit=None):
        """Letters with their middle at x, z."""
        self.marks.append(("text", x, z, s, height, c, shade, fit))

    def stamps(self, rows, key, du, dv, box=None):
        self.marks.append(("stamps", rows, key, du, dv, box))

    def courses(self, rows, key, bw, bh, box=None, least=(3, 2)):
        self.marks.append(("courses", rows, key, bw, bh, box, least))


# --- the finished picture ------------------------------------------------------

def tidy(q, rounds=3):
    """A single pixel that stands alone, left over where shapes meet, takes the colour next to it."""
    h, w = q.shape
    for _ in range(rounds):
        p = np.pad(q, 1, constant_values=-1)
        n = [p[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
        alone = ~np.any([a == q for a in n], 0)
        if not alone.any():
            break
        out = q.copy()
        for y, x in zip(*np.nonzero(alone)):
            c = [p[y + 1, x], p[y + 1, x + 2], p[y, x + 1], p[y + 2, x + 1]]
            c = [v for v in c if v >= 0]
            out[y, x] = max(c, key=c.count)
        q = out
    return q


class Pixels:
    """The picture for work pixel by pixel. Colours are three digits, or "." for none."""

    def __init__(self, code, scene=None):
        self.q, self.s = code, scene
        self.at = scene.at if scene else None

    def put(self, x, y, c):
        h, w = self.q.shape
        x, y = int(x), int(y)
        if 0 <= x < w and 0 <= y < h:
            self.q[y, x] = c if isinstance(c, (int, np.integer)) else int(c, 8)

    def grid(self, x, y, rows, key, flip=False):
        for j, r in enumerate(rows.split("/") if isinstance(rows, str) else rows):
            r = r[::-1] if flip else r
            for i, ch in enumerate(r):
                if ch in key:
                    self.put(x + i, y + j, key[ch])

    def text(self, x, y, s, c, small=False, shade=None, centre=False, gap=1):
        b = bits(s, small, gap)
        if centre:
            x = int(round(x - b.shape[1] / 2))
        for dx, cc in ((1, shade), (0, c)):
            if cc:
                for j, i in zip(*np.nonzero(b)):
                    self.put(x + i + dx, y + j + dx, cc)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.put(x, y, c)

    def line(self, x0, y0, x1, y1, c, w=1):
        for x, y in line_points(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))):
            for k in range(w):
                self.put(x + k, y, c) if abs(y1 - y0) >= abs(x1 - x0) else self.put(x, y + k, c)

    def poly(self, pts, c):
        ys, xs = np.mgrid[0:self.q.shape[0], 0:self.q.shape[1]]
        self.q[inside(pts, xs + .5, ys + .5)] = int(c, 8)

    def oval(self, x, y, rx, ry, c):
        ys, xs = np.mgrid[0:self.q.shape[0], 0:self.q.shape[1]]
        self.q[((xs + .5 - x) / rx) ** 2 + ((ys + .5 - y) / ry) ** 2 <= 1] = int(c, 8)
