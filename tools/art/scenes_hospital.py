"""The hospital: 7 to 10, 17 to 20, 27 to 30, 37 to 40. One building: white upper walls, a blue line on the floor,
tubes of light. The lower wall changes from ward to ward, and each place has its own shape, by its exits, and its
own things on the walls. There are no written signs."""
import math

import numpy as np

from pix import tidy
from places import Shot, place
from plants import *
from rooms import *
from sky import SUN, Sky
from town import *

HH = 2.7


# --- the lower wall: one finish for each place ---------------------------------

def painted(c, top=1.12, rail=None, line=None):
    """Plain paint with a dark line on it. rail: the colour of a hand rail."""
    def look(f, w, h):
        f.rect(0, 0, w, top, c)
        f.rect(0, top, w, top + .08, line or lighter(c, -2))
        f.rect(0, 0, w, .15, lighter(c, -2))
        if rail:
            f.rect(0, top - .28, w, top - .2, rail)
            f.line([(0, top - .3), (w, top - .3)], lighter(c, -2))
    return look


def tiled(c, top=1.4, size=.3, band=None):
    """Square tiles, with one band of another colour."""
    def look(f, w, h):
        f.rect(0, 0, w, top, c)
        for i in range(1, int(top / size) + 1):
            f.line([(0, i * size), (w, i * size)], lighter(c, -1))
        for i in range(1, int(w / size) + 1):
            f.line([(i * size, 0), (i * size, top)], lighter(c, -1))
        if band:
            f.rect(0, top - 2 * size, w, top - size, band)
        f.rect(0, top, w, top + .07, lighter(c, -2))
        f.rect(0, 0, w, .15, lighter(c, -3))
    return look


def bricked(c, top=2.7):
    """Painted brick, up to the ceiling."""
    def look(f, w, h):
        f.courses(BLOCKS, {"d": "white", "l": "white+2"}, .62, .24, None, (4, 2))
        f.rect(0, 0, w, .5, c)
        f.rect(0, .5, w, .58, lighter(c, -2))
        f.rect(0, 0, w, .12, lighter(c, -2))
    return look


def panelled(c, top=1.2, step=.8):
    """Boards in frames."""
    def look(f, w, h):
        f.rect(0, 0, w, top, c)
        for i in range(int(w / step) + 1):
            f.rect(i * step + .08, .26, min(w, (i + 1) * step - .08), top - .14, lighter(c, -1))
            f.line([(i * step + .08, .26), (min(w, (i + 1) * step - .08), .26)], lighter(c, 1))
        f.rect(0, top, w, top + .08, lighter(c, 1))
        f.rect(0, 0, w, .15, lighter(c, -2))
    return look


def striped(a, b):
    """A white wall with two thin lines of colour."""
    def look(f, w, h):
        f.rect(0, .95, w, 1.1, a)
        f.rect(0, .78, w, .86, b)
        f.rect(0, 0, w, .22, "steel-1")
        f.rect(0, .22, w, .28, "steel-3")
        for i in range(1, int(w / 2.1) + 1):
            f.line([(i * 2.1, .28), (i * 2.1, h)], "white-1")
    return look


class Ward:
    """Walls of the hospital, laid out one by one."""

    def __init__(self, yaw, x=0.0, y=0.0, z=1.5, f=100, horizon=31, cx=128, turn=0, look=None):
        self.look = look or painted("mint-1")
        self.s = Scene((0, 0, 1.5), yaw + turn, f, horizon, cx, base=-1, sky=Sky("west"))
        self.s.frame = (0., 0., 0., float(yaw), 1.)
        self.s.look_from(x, y, z)
        self.s.levels = (.22, .62)

    def wall(self, x0, y0, x1, y1, step=0, marks=None, h=HH, z0=0.0):
        """A wall from x0,y0 to x1,y1."""
        L = math.hypot(x1 - x0, y1 - y0)
        f = Front(L, h - z0)
        if z0 == 0:
            self.look(f, L, h)
            f.rect(0, h - .3, L, h - .2, "white-1")                      # a pipe under the ceiling
        if marks:
            marks(f, L, h)
        return self.s.quad((x0, y0, z0), (x1 - x0, y1 - y0, 0), (0, 0, h - z0), "white+1", f, step=step, group=-20 - int(abs(x1 - x0) > abs(y1 - y0)) - 2 * (step + 5))

    def floor(self, x0, y0, x1, y1, lines=(), glow=(), step=0):
        """lines: the blue line, as (x0, y0, x1, y1). glow: light from the tubes on the floor."""
        f = Front(x1 - x0, y1 - y0)
        for a in glow:
            f.rect(a[0] - x0, a[1] - y0, a[2] - x0, a[3] - y0, "steel+2")
        for a in lines:
            f.rect(min(a[0], a[2]) - x0 - .06, min(a[1], a[3]) - y0 - .06, max(a[0], a[2]) - x0 + .06, max(a[1], a[3]) - y0 + .06, "sky-1")
        self.s.ground(x0, y0, x1, y1, "steel+1", face=f, step=step)

    def ceiling(self, x0, y0, x1, y1, tubes=(), step=0):
        f = Front(x1 - x0, y1 - y0)
        for a in tubes:
            f.rect(a[0] - x0 - .1, a[1] - y0 - .06, a[2] - x0 + .1, a[3] - y0 + .06, "white+2")
            f.rect(a[0] - x0, a[1] - y0, a[2] - x0, a[3] - y0, "@777")
            if step > -2:
                self.s.light(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, HH - .35), 1.5, shadow=False)
        self.s.quad((x0, y0, HH), (x1 - x0, 0, 0), (0, y1 - y0, 0), "white", f, step=step)

    def corridor(self, w, y0, y1, tubes=2.4, line=True, step=0):
        """Floor and ceiling of a straight corridor, with a tube of light at each step."""
        n = max(1, int((y1 - y0) / tubes))
        ts = [y0 + (i + .6) * (y1 - y0) / n for i in range(n)]
        self.floor(-w / 2, y0, w / 2, y1, [(w * .22, y0, w * .22, y1)] if line else (), [(-.45, t - .45, .45, t + .45) for t in ts], step)
        self.ceiling(-w / 2, y0, w / 2, y1, [(-.12, t - .6, .12, t + .6) for t in ts], step)

    def sides(self, w, y0, y1, left=(), right=(), marks=(None, None), steps=(-1, 0)):
        """The two long walls. left, right: openings as (from, to). Each opening shows a short side corridor."""
        for k, side, holes, st in ((0, -1, left, steps[0]), (1, 1, right, steps[1])):
            x = side * w / 2
            y = y0
            for a, b in list(holes) + [(y1, y1)]:
                if a > y:
                    def draw(f, L, h, y=y, k=k):
                        if marks[k]:
                            marks[k](f, L, h, y)
                    self.wall(x, y, x, a, st, draw)
                if b > a:
                    q = x + side * 3.2
                    self.wall(x, a, q, a, st)
                    self.wall(x, b, q, b, 0 if side < 0 else 0)
                    self.wall(q, a, q, b, st)
                    c, d = sorted((x, q))
                    self.floor(c, a, d, b, [(c, (a + b) / 2, d, (a + b) / 2)])
                    self.ceiling(c, a, d, b)
                y = b


def radiator(s, x0, x1, y, side="b"):
    n = int((x1 - x0) / .14)
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        s.box(a, y - .12, .16, a + (x1 - x0) / n * .7, y - .02, .82, "cream+1")


def swing_doors(f, x, w=1.7, h=2.1, c="mint+1", glass="@357"):
    """Double doors with round windows."""
    f.rect(x - w / 2 - .1, 0, x + w / 2 + .1, h + .1, "steel-1")
    for a, b in ((x - w / 2, x - .02), (x + .02, x + w / 2)):
        f.rect(a, 0, b, h, c)
        m = (a + b) / 2
        f.rect(m - .14, 1.2, m + .14, 1.86, "steel-1")
        f.rect(m - .08, 1.26, m + .08, 1.8, glass)
        f.rect(a, .1, b, .4, "steel+1")


def ward_door(f, x, w=.9, h=2.05, c="sky", glass=True):
    f.rect(x - .08, 0, x + w + .08, h + .08, "steel-1")
    f.rect(x, 0, x + w, h, c)
    f.rect(x, .08, x + w, .34, "steel+1")
    if glass:
        f.rect(x + w * .3, 1.2, x + w * .7, 1.8, "steel-1")
        f.rect(x + w * .36, 1.26, x + w * .64, 1.74, "@467")
    f.rect(x + w * .8, .98, x + w * .9, 1.12, "@763")


# --- what the building itself has on its walls. u: metres along the wall --------

def rad(f, u, w=1.2):
    """A radiator."""
    n = int(w / .14)
    f.rect(u - .04, .12, u + w + .04, .84, "steel-2")
    for i in range(n):
        x = u + i * w / n
        f.rect(x, .16, x + w / n * .66, .8, "cream+1")


def bay(f, u, w=1.8, c="sky"):
    """A bed bay with its curtain drawn, on a rail."""
    f.rect(u - .1, 2.12, u + w + .1, 2.18, "steel-1")
    f.rect(u, .3, u + w, 2.12, c)
    n = max(3, int(w / .3))
    for i in range(n):
        x = u + i * w / n
        f.rect(x, .3, x + w / n * .4, 2.12, lighter(c, -1))
        f.rect(x + w / n * .7, .3, x + w / n * .85, 2.12, lighter(c, 1))
    f.rect(u, .3, u + w, .38, lighter(c, -2))


def pane(f, u, w=1.2, z=1.25, h=1.0, c="cream"):
    """A window with curtains, the evening in it."""
    f.window(u, z, w, h, "cross", "white+1", curtain=c, sill="white")


def pipes(f, u, c="cream"):
    """Two heating pipes from floor to ceiling."""
    for x in (u, u + .26):
        f.rect(x, 0, x + .14, HH, c)
        f.rect(x, 0, x + .04, HH, lighter(c, 1))
        f.rect(x + .1, 0, x + .14, HH, lighter(c, -2))
        for z in (.5, 1.5, 2.3):
            f.rect(x - .04, z, x + .18, z + .08, lighter(c, -2))


# --- the places -----------------------------------------------------------------
# A door is drawn only where the player can go.

@place(7)
def h07():
    """Dead end. Looks south: green and white tiles, a high window, a radiator under it, heating pipes."""
    w = Ward(180, 0, -.6, 1.5, 104, 31, look=tiled("mint", 1.5, .3, "green+1"))
    w.s.sky = Sky("south", town=1.2)
    w.corridor(3.0, -1.2, 4.4)
    w.sides(3.0, -1.2, 4.4, marks=(lambda f, L, h, y: rad(f, 2.4, 1.6), lambda f, L, h, y: pipes(f, 2.6)))
    s = w.s
    w.wall(-1.5, 4.4, -.6, 4.4)
    w.wall(.6, 4.4, 1.5, 4.4)
    w.wall(-.6, 4.4, .6, 4.4, h=1.72)
    w.wall(-.6, 4.4, .6, 4.4, z0=2.3)
    window(s, "b", 4.4, -.6, .6, 1.72, 2.3, "grid", "white+1")
    radiator(s, -.7, .7, 4.4)
    return Shot(s)


@place(8)
def h08():
    """Dead end. Looks east: bed bays along the left with their curtains drawn, windows on the right."""
    w = Ward(90, -.3, -.8, 1.55, 104, 31, look=painted("sky-1", 1.2))
    w.corridor(3.6, -1.4, 4.8)
    w.sides(3.6, -1.4, 4.8, marks=(lambda f, L, h, y: (bay(f, 1.6, 2.0, "mint+1"), bay(f, 3.9, 1.9, "mint+1")), lambda f, L, h, y: (pane(f, 2.1, 1.2, 1.4, .95), pane(f, 4.1, 1.2, 1.4, .95))))
    w.wall(-1.8, 4.8, 1.8, 4.8, 0, lambda f, L, h: rad(f, 1.0, 1.6))
    return Shot(w.s)


@place(9)
def h09():
    """A maze: looks north down a white brick corridor that others cross. Lines on the floor go every way."""
    w = Ward(0, 0, -.8, 1.5, 96, 31, look=bricked("sky"))
    w.floor(-1.4, -1.4, 1.4, 13, [(.62, -1.4, .62, 13), (-1.4, 4.0, .62, 4.0), (.62, 2.3, 1.4, 2.3), (.62, 6.7, 1.4, 6.7)], [(-.45, 1.2, .45, 2.1), (-.45, 6.6, .45, 7.5), (-.45, 10, .45, 10.9)])
    w.ceiling(-1.4, -1.4, 1.4, 13, [(-.12, 1.0, .12, 2.2), (-.12, 6.0, .12, 7.2), (-.12, 10, .12, 11.2)])
    s = w.s
    s.ground(-.7, -1.4, -.58, 9.0, "red+1", z=.004, shadow=False)      # a red line too, that turns away
    s.ground(-1.4, 8.9, -.58, 9.02, "red+1", z=.004, shadow=False)
    s.ground(.3, -1.4, .42, 6.5, "yellow+1", z=.004, shadow=False)
    s.ground(.3, 6.4, 1.4, 6.52, "yellow+1", z=.004, shadow=False)
    w.sides(2.8, -1.4, 13, left=((3.3, 4.7), (8.2, 9.6)), right=((1.6, 3.0), (6.0, 7.4)), marks=(lambda f, L, h, y: rad(f, 2.0, 1.6) if y < 0 else None, None))
    w.wall(-1.4, 13, 1.4, 13, 0, lambda f, L, h: swing_doors(f, L / 2))
    return Shot(s)


@place(10)
def h10():
    """Dead end. Looks south: boards on the lower wall, a tall window with its curtains almost shut."""
    w = Ward(180, .2, -.8, 1.5, 104, 31, look=panelled("wood", 1.2, .9))
    w.corridor(3.4, -1.4, 4.2)
    w.sides(3.4, -1.4, 4.2, marks=(None, lambda f, L, h, y: pipes(f, 3.0, "steel")))
    w.wall(-1.7, 4.2, 1.7, 4.2)
    s = w.s
    f = Front(1.5, 1.1)
    f.window(0, 0, 1.5, 1.1, "cross", "white+1", sill=None)
    on_wall(s, "b", 4.2, -.75, .75, 1.35, 2.45, "white+1", f)
    curtains(s, "b", 4.2, -.75, .75, 1.25, 2.55, "red+1", .36, "steel")
    return Shot(s)


@place(17)
def h17():
    """Looks north: the long window of the nurses' office on the right, its blind down and the light on; a corridor to the
    west on the left; swing doors ahead."""
    w = Ward(0, -.2, -.8, 1.55, 98, 31, look=painted("sand", 1.05, "wood"))
    w.corridor(3.6, -1.4, 9.5)

    def rgt(f, L, h, y):
        f.rect(2.0, .95, 6.1, 2.2, "steel-1")
        f.rect(2.1, 1.05, 6.0, 2.1, "@763")
        for i in range(9):
            f.rect(2.1, 1.12 + i * .11, 6.0, 1.17 + i * .11, "@652")
        for x in (3.4, 4.75):
            f.rect(x, 1.05, x + .08, 2.1, "steel-1")
        f.rect(1.9, .82, 6.2, .97, "wood+1")
    w.sides(3.6, -1.4, 9.5, left=((3.2, 5.0),), marks=(lambda f, L, h, y: rad(f, 2.2, 1.6) if y < 0 else None, rgt))
    w.wall(-1.8, 9.5, 1.8, 9.5, 0, lambda f, L, h: swing_doors(f, L / 2, 1.9))
    return Shot(w.s)


@place(18)
def h18():
    """Looks west along a white corridor with windows on the left, the evening in them and on the wall across."""
    w = Ward(270, 0, -.8, 1.5, 98, 31, look=painted("mint-1", .95))
    w.corridor(3.0, -1.4, 12)
    s = w.s
    holes = ((1.4, 2.6), (3.8, 5.0), (6.2, 7.4), (8.6, 9.8))
    y = -1.4
    for a, b in holes + ((12, 12),):                            # the window wall, in parts
        if a > y:
            w.wall(-1.5, y, -1.5, a, -1)
        if b > a:
            w.wall(-1.5, a, -1.5, b, -1, h=.95)
            w.wall(-1.5, a, -1.5, b, -1, z0=2.15)
            window(s, "l", -1.5, a, b, .95, 2.15, "cross", "white+1")
            s.quad((-1.45, a + .1, .012), (1.3, .35, 0), (0, b - a - .2, 0), "cream+2", shadow=False)
        y = b

    def lit(f, u):                                               # the light of the windows lies on the wall
        for a in (0, .54):
            f.poly([(u + a, 1.15 - a * .1), (u + a + .46, 1.1 - a * .1), (u + a + .46, 1.56 - a * .1), (u + a, 1.61 - a * .1)], "cream+2")
            f.poly([(u + a, 1.7 - a * .1), (u + a + .46, 1.65 - a * .1), (u + a + .46, 2.1 - a * .1), (u + a, 2.16 - a * .1)], "cream+2")
    w.wall(1.5, -1.4, 1.5, 12, 0, lambda f, L, h: [lit(f, u) for u in (2.3, 4.7, 7.1, 9.5)])
    w.wall(-1.5, 12, 1.5, 12, 0, lambda f, L, h: swing_doors(f, L / 2))
    return Shot(s)


@place(19)
def h19():
    """Looks south down the long white corridor: tube after tube to the doors at its end."""
    w = Ward(180, 0, -.8, 1.45, 84, 30, look=striped("red+1", "sky"))
    w.corridor(2.6, -1.4, 26, 2.6)
    w.wall(-1.3, 26, 1.3, 26, 0, lambda f, L, h: swing_doors(f, L / 2))
    w.sides(2.6, -1.4, 26, marks=(lambda f, L, h, y: [rad(f, 2.4 + i * 5.2, 1.4) for i in range(4)], None))
    return Shot(w.s)


@place(20)
def h20():
    """Looks north through swing doors that stand open; blue tiles, windows on the right."""
    w = Ward(0, .1, -.8, 1.5, 100, 31, look=tiled("sky+1", 1.2, .3))
    w.corridor(3.8, -1.4, 4.4, 2.6)
    s = w.s
    w.sides(3.8, -1.4, 4.4, marks=(lambda f, L, h, y: rad(f, 3.0, 1.6), lambda f, L, h, y: (pane(f, 2.4, 1.1, 1.42, .95, "yellow+2"), pane(f, 4.1, 1.1, 1.42, .95, "yellow+2"))))
    w.wall(-1.9, 4.4, -.85, 4.4, 0)
    w.wall(.85, 4.4, 1.9, 4.4, 0)
    w.wall(-.85, 4.4, .85, 4.4, 0, z0=2.15)
    for x, yaw in ((-.85, -68), (.85, 68)):                     # the open doors
        f = Front(.85, 2.1)
        f.rect(0, .1, .85, .4, "steel+1")
        f.oval(.22, 1.3, .62, 1.74, "steel-1")
        f.oval(.27, 1.35, .57, 1.69, "@467")
        with s.push(x, 4.4, 0, yaw):
            s.quad((0, 0, 0), (.85 if x < 0 else -.85, 0, 0), (0, 0, 2.1), "mint+1", f)
    w.floor(-1.4, 4.4, 1.4, 11, [(.6, 4.4, .6, 11)], [(-.4, 6, .4, 7), (-.4, 9, .4, 10)], -1)
    w.ceiling(-1.4, 4.4, 1.4, 11, [(-.12, 6, .12, 7.2), (-.12, 9, .12, 10)], -1)
    w.wall(-1.4, 4.4, -1.4, 11, -2)
    w.wall(1.4, 4.4, 1.4, 11, -1)
    w.wall(-1.4, 11, 1.4, 11, -1)
    return Shot(s)


@place(27)
def h27():
    """Looks south: olive tiles, bed bays on the right with yellow curtains, orange doors at the end."""
    w = Ward(180, -.1, -.8, 1.5, 98, 31, look=tiled("olive+2", 1.2, .3))
    w.corridor(3.2, -1.4, 10)
    w.sides(3.2, -1.4, 10, marks=(lambda f, L, h, y: (pane(f, 2.2, 1.1, 1.42, .95, "orange+1"), pane(f, 5.0, 1.1, 1.42, .95, "orange+1"), pane(f, 7.8, 1.1, 1.42, .95, "orange+1")),
                                  lambda f, L, h, y: [bay(f, 1.7 + i * 2.6, 2.1, "yellow+1") for i in range(4)]))
    w.wall(-1.6, 10, 1.6, 10, 0, lambda f, L, h: swing_doors(f, L / 2, c="orange+1"))
    return Shot(w.s)


@place(28)
def h28():
    """Dead end. Looks east: pink walls, a wide window with the dark sky in it, a radiator under it."""
    w = Ward(90, .1, -.8, 1.55, 104, 31, look=painted("pink", 1.12))
    w.s.sky = Sky("east", town=1.3)
    w.corridor(3.4, -1.4, 4.4)
    s = w.s
    w.sides(3.4, -1.4, 4.4, marks=(lambda f, L, h, y: pipes(f, 3.4), lambda f, L, h, y: rad(f, 2.4, 1.8)))
    w.wall(-1.7, 4.4, -.9, 4.4, 0)
    w.wall(.9, 4.4, 1.7, 4.4, 0)
    w.wall(-.9, 4.4, .9, 4.4, 0, h=1.2)
    w.wall(-.9, 4.4, .9, 4.4, 0, z0=2.25)
    window(s, "b", 4.4, -.9, .9, 1.2, 2.25, "cross", "white+1")
    curtains(s, "b", 4.4, -.9, .9, 1.1, 2.38, "violet+2", .17, "steel")
    radiator(s, -.8, .8, 4.4)
    return Shot(s)


@place(29)
def h29():
    """The empty room with one bed. Looks north: the bed in the middle, doors to the east and west."""
    s = Scene((0, 0, 1.6), 0, 92, 24, 128, base=-1, sky=Sky("north", town=1.0))
    s.levels = (.22, .62)
    w = Ward.__new__(Ward)
    w.s = s
    w.look = painted("mint-1", 1.12, "wood+1")
    s.look_from(0, -.9, 1.7)
    X, D = 3.3, 4.0
    w.floor(-X, -1.5, X, D, (), [(-.6, 1.4, 2.6, 2.6)])
    w.ceiling(-X, -1.5, X, D, [(-2.4, 1.4, -.6, 1.6), (.6, 1.4, 2.4, 1.6)])
    w.wall(-X, -1.5, -X, D, -1, lambda f, L, h: ward_door(f, 3.6, c="sky"))
    w.wall(X, -1.5, X, D, -1, lambda f, L, h: ward_door(f, 3.6, c="sky"))
    a, b = .9, 2.4
    w.wall(-X, D, a, D)
    w.wall(b, D, X, D)
    w.wall(a, D, b, D, h=1.05)
    w.wall(a, D, b, D, z0=2.2)
    window(s, "b", D, a, b, 1.05, 2.2, "cross", "white+1")
    curtains(s, "b", D, a, b, .85, 2.35, "mint-1", .2, "steel")
    with s.push(-1.15, 1.7, 0, 30):                             # the bed, its foot toward us on the left
        s.box(-.6, .05, .5, .6, 2.05, .62, "steel-1", line=True)
        s.box(-.58, .07, .62, .58, 2.03, .84, "white+2", line=True)
        s.box(-.61, .05, .62, .61, 1.3, .88, "sky", line=True)
        s.box(-.62, 1.2, .7, .62, 1.45, .9, "white+2", line=True)
        s.box(-.4, 1.55, .84, .4, 1.95, 1.0, "white+2", line=True)
        for y, h in ((0, .95), (2.1, 1.25)):                      # both ends are arches of steel tube
            p = [(-.66, 0), (-.66, h - .22), (-.5, h - .06), (-.25, h + .03), (0, h + .06), (.25, h + .03), (.5, h - .06), (.66, h - .22), (.66, 0)]
            for m_, n_ in zip(p, p[1:]):
                s.bar((m_[0], y, m_[1]), (n_[0], y, n_[1]), "steel+1", .06)
            s.bar((-.66, y, .52), (.66, y, .52), "steel+1", .05)
            for x in (-.24, .24):
                s.bar((x, y, .52), (x, y, h + .02), "steel+1", .04)
    return Shot(s)


@place(30)
def h30():
    """In the elbow of a corridor, looking north-east: it goes on to the east, windows along its north side."""
    w = Ward(0, -.2, .45, 1.55, 98, 31, turn=27, look=painted("orange+2", 1.0, None, "orange"))
    s = w.s
    w.floor(-1.7, -1.6, 1.7, 4.2, [(.4, -1.6, .4, 2.6)], [(-.6, 1.8, .6, 2.8)])
    w.ceiling(-1.7, -1.6, 1.7, 4.2, [(-.12, 1.6, .12, 2.9)])
    w.floor(1.7, 1.0, 13, 4.2, [(.4, 2.6, 13, 2.6)], [(3.4, 2.2, 4.6, 3), (6.6, 2.2, 7.8, 3), (9.8, 2.2, 11, 3)])
    w.ceiling(1.7, 1.0, 13, 4.2, [(3.4, 2.5, 4.8, 2.7), (6.6, 2.5, 7.8, 2.7), (9.8, 2.5, 11, 2.7)])
    w.wall(-1.7, -1.6, -1.7, 4.2, -1)
    w.wall(-1.7, 4.2, 13, 4.2, 0, lambda f, L, h: [(pane(f, 1.0 + i * 2.9, 1.3, 1.25, 1.05, "sky+1"), rad(f, 1.0 + i * 2.9, 1.3)) for i in range(5)])
    w.wall(13, 1.0, 13, 4.2, -1, lambda f, L, h: swing_doors(f, L / 2))
    w.wall(1.7, 1.0, 13, 1.0, -1)
    w.wall(1.7, -1.6, 1.7, 1.0, -1)
    return Shot(s)


@place(37)
def h37():
    """In the elbow of a corridor, looking south-west: doors to the south, close by; the corridor goes on to the west."""
    w = Ward(180, -.2, .3, 1.55, 98, 31, turn=25, look=panelled("olive+1", 1.15, .7))
    s = w.s
    w.floor(-1.7, -1.6, 1.7, 4.0, [(-.6, -1.6, -.6, 2.4)], [(-.5, 1.8, .5, 2.8)])
    w.ceiling(-1.7, -1.6, 1.7, 4.0, [(-.12, 1.6, .12, 2.9)])
    w.floor(1.7, .8, 12, 4.0, [(-.6, 2.4, 12, 2.4)], [(3.4, 2.0, 4.6, 2.8), (6.8, 2.0, 8, 2.8)])
    w.ceiling(1.7, .8, 12, 4.0, [(3.0, 2.4, 4.4, 2.6), (6.6, 2.4, 8, 2.6), (9.8, 2.4, 11, 2.6)])
    w.wall(-1.7, -1.6, -1.7, 4.0, -1)
    w.wall(-1.7, 4.0, 12, 4.0, 0, lambda f, L, h: (swing_doors(f, 1.5, 1.8, c="red+1"), [pane(f, 3.7 + i * 2.8, 1.3, 1.4, .95, "olive+2") for i in range(3)]))
    w.wall(12, .8, 12, 4.0, -1, lambda f, L, h: swing_doors(f, L / 2))
    w.wall(1.7, .8, 12, .8, -1)
    w.wall(1.7, -1.6, 1.7, .8, -1)
    return Shot(s)


@place(38)
def h38():
    """Looks west down a long violet corridor to yellow doors, windows along the right."""
    w = Ward(270, -.1, -.8, 1.5, 100, 31, look=painted("violet+2", 1.1, None, "yellow+1"))
    w.corridor(3.2, -1.4, 17, 2.8)
    w.sides(3.2, -1.4, 17, marks=(None, lambda f, L, h, y: [pane(f, 2.1 + i * 3.2, 1.3, 1.3, 1.0, "cream") for i in range(5)]))
    w.wall(-1.6, 17, 1.6, 17, 0, lambda f, L, h: swing_doors(f, L / 2, 2.0, 2.0, "yellow+1", "@763"))
    return Shot(w.s)


@place(39)
def h39():
    """The entrance hall. Looks north: the glass main doors with the lawn and the road outside, a corridor to each side."""
    w = Ward(0, 0, -1.2, 1.6, 98, 31)
    s = w.s
    w.look = panelled("wood+1", 1.3, 1.0)
    s.sky = Sky("north", town=.9)
    X, D = 4.2, 4.8
    w.floor(-X, -1.8, X, D, [(-X, .8, X, .8)], [(-1.4, 1.6, 1.4, 3.4)])
    w.ceiling(-X, -1.8, X, D, [(-1.4, 1.4, 1.4, 1.65), (-1.4, 3.4, 1.4, 3.65)])
    w.wall(-X, -1.8, -X, 1.4, -1)
    w.wall(-X, 3.4, -X, D, -1)
    w.wall(-X - 2, 3.4, -X, 3.4, 0)
    w.wall(-X - 2, 1.4, -X - 2, 3.4, -1)
    w.floor(-X - 2, 1.4, -X, 3.4)
    w.ceiling(-X - 2, 1.4, -X, 3.4)
    w.ceiling(X, 1.4, X + 2, 3.4)
    w.wall(X, -1.8, X, 1.4, -1)
    w.wall(X, 3.4, X, D, -1)
    w.wall(X, 3.4, X + 2, 3.4, 0)
    w.wall(X + 2, 1.4, X + 2, 3.4, -1)
    w.floor(X, 1.4, X + 2, 3.4)
    w.wall(-X, D, -1.5, D, 0, lambda f, L, h: rad(f, .6, 1.4))
    w.wall(1.5, D, X, D, 0, lambda f, L, h: rad(f, .7, 1.4))
    w.wall(-1.5, D, 1.5, D, 0, z0=2.3)
    for x in (-1.5, -.75, 0, .75, 1.5):                            # the glass doors
        s.box(x - .05, D - .05, 0, x + .05, D + .05, 2.3, "steel", bottom=True)
    s.box(-1.5, D - .05, 2.2, 1.5, D + .05, 2.32, "steel", bottom=True)
    s.box(-1.5, D - .05, 0, 1.5, D + .05, .12, "steel")
    for x in (-.14, .14):
        s.bar((x, D - .1, .85), (x, D - .1, 1.35), "yellow+1", .05)
    s.ground(-60, D + .1, 60, 90, "grass", z=-.1)                  # outside
    s.ground(-1.6, D + .1, 1.6, 16, "path", z=-.05)
    s.ground(-60, 16, 60, 21, "tar", z=-.04)
    s.sprite((-4.2, 24, 0), leafy(7, 3, "leaf", -1))
    return Shot(s)


@place(40)
def h40():
    """Dead end. Looks west: a passage that is not used. The paint peels and one tube has failed."""
    w = Ward(270, .2, -.8, 1.5, 104, 31, look=painted("mint-2", 1.2))
    w.floor(-1.6, -1.4, 1.6, 2.2, [(.7, -1.4, .7, 2.2)], [(-.5, .6, .5, 1.6)])
    w.floor(-1.6, 2.2, 1.6, 4.8, [(.7, 2.2, .7, 4.8)], step=-2)
    w.ceiling(-1.6, -1.4, 1.6, 2.2, [(-.12, .4, .12, 1.7)])
    w.ceiling(-1.6, 2.2, 1.6, 4.8, step=-2)
    s = w.s

    def peel(f, L, h):                                            # paint that has come away, the brick under it
        f.poly([(1.6, 1.5), (2.1, 1.36), (2.6, 1.55), (2.9, 1.9), (2.5, 2.3), (1.9, 2.25), (1.55, 1.9)], "sand-1")
        f.poly([(1.8, 1.6), (2.3, 1.52), (2.65, 1.85), (2.3, 2.15), (1.85, 2.05)], "brick")
        for z in (1.72, 1.92):
            f.line([(1.84, z), (2.55, z)], "brick-2")
        f.line([(2.1, 1.55), (2.1, 1.72)], "brick-2")
        f.line([(2.3, 1.72), (2.3, 1.92)], "brick-2")
        f.line([(2.05, 1.92), (2.05, 2.1)], "brick-2")
        f.poly([(3.0, 2.5), (3.1, 1.5), (3.2, .9), (3.28, 1.5), (3.36, 2.5)], "white-1")

    def bottles(f, L, h):
        f.poly([(2.4, 2.5), (2.75, 2.5), (2.7, 2.0), (2.6, 1.6), (2.52, 2.05)], "white-1")
    w.wall(-1.6, -1.4, -1.6, 2.2, -1, peel)
    w.wall(1.6, -1.4, 1.6, 2.2, 0, bottles)
    w.wall(-1.6, 2.2, -1.6, 4.8, -3)
    w.wall(1.6, 2.2, 1.6, 4.8, -2)
    w.wall(-1.6, 4.8, 1.6, 4.8, -2)
    s.box(-.14, 2.6, HH - .1, .14, 3.9, HH - .02, "steel-1", bottom=True)      # the dead tube, loose at one end
    s.bar((0, 3.9, HH - .1), (.2, 3.1, HH - .55), "white", .07)
    return Shot(s)
