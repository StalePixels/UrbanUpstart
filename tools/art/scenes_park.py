"""The park and Leafy Lane (4, 5, 6, 14, 15, 16), the church and its graveyard (25, 26)."""
import math

import numpy as np

from places import Shot, place
from plants import *
from scenes_grime import outdoor
from sky import SUN, Sky
from town import *


@place(4)
def park_east():
    """Looks north-west over the lawns: the sun on the left, three fir trees across the view, the ground higher on the left."""
    s = outdoor((0, 0, 1.7), 336, 146, 40, 128, sky=Sky("north", town=.5, hills=.8), shade_step=0)
    s.frame = (0, 0, 0, 336, 1.)
    s.ground(-200, -5, 200, 200, "grass")
    s.ground(-200, 30, 200, 200, "grass-1", z=.01, shadow=False)
    s.poly([(-60, 26, 0), (-2, 26, 0), (-7, 26, 1.0), (-14, 26, 1.7), (-24, 26, 2.0), (-60, 26, 2.2)], "grass-1", shadow=False)
    s.poly([(-60, 20, 0), (-4, 20, 0), (-9, 20, .7), (-16, 20, 1.1), (-60, 20, 1.3)], "grass+1", shadow=False)
    ribbon(s, [(18, 10.6, 1.6), (8, 12.2, 1.6), (-1, 13.2, 1.6), (-9, 13.6, 1.6), (-30, 15, 1.8)], "sand", "sand-2")
    s.sprite((-6.3, 17.5, .6), conifer(8.2, 1, side=-1))
    s.sprite((1.4, 14.6, 0), conifer(6.4, 2, side=-1))
    s.sprite((9.6, 14.2, 0), conifer(6.6, 5, side=-1))
    for x, y, h, sd in ((-22, 40, 9, 3), (6, 48, 9, 4), (16, 46, 10, 6), (-9, 52, 9, 7)):
        s.sprite((x, y, 0), leafy(h, sd, "leaf", -1, shade=1))
    tufts(s, -12, 5, 14, 20, 34, "grass", 1)
    return Shot(s)


@place(5)
def park_path():
    """Looks west along the path, into the light."""
    s = outdoor((0, 0, 1.7), 272, 150, 36, 128, sky=Sky("west", town=.8), shade_step=-1, sun_step=1)
    s.frame = (0, 0, 0, 272, 1.)
    s.ground(-200, -5, 200, 220, "grass")
    s.ground(-200, 40, 200, 220, "grass+1", z=.01, shadow=False)
    ribbon(s, [(.6, 1, 2.6), (1.2, 5, 2.6), (3.0, 9, 2.6), (6.6, 16, 2.6), (13.5, 27, 2.6), (26, 46, 2.6), (46, 78, 3)], "sand", "sand-2")
    for x, y, h, sd, c in ((-8.5, 12, 9.5, 11, "goldleaf"), (-16, 24, 11, 12, "goldleaf"), (17.5, 21, 11, 13, "goldleaf"), (22, 32, 12, 14, "goldleaf"), (-28, 46, 12, 15, "goldleaf"), (17, 56, 12, 17, "goldleaf")):
        s.sprite((x, y, 0), leafy(h, sd, c, 1 if x < 0 else -1, shade=1 if y < 25 else 0))
        s.poly([(x - .5, y, .02), (x + .5, y, .02), (x + h * .4 + x * .3, y - h * .9, .02), (x - h * .4 + x * .3, y - h * .9, .02)], "grass-2", shadow=False)
    s.sprite((7.0, 9.0, 0), bush(2.4, 1.1, 3, "goldleaf", -1, 1))
    tufts(s, -14, 5, 14, 30, 44, "grass", 6)
    return Shot(s)


@place(6)
def swings():
    """Looks north-west at the swings, with the town behind."""
    s = outdoor((0, 0, 1.6), 325, 150, 40, 128, sky=Sky("west", town=.8))
    s.frame = (0, 0, 0, 325, 1.)
    s.ground(-200, -5, 200, 220, "grass")
    s.ground(-200, 34, 200, 220, "grass-1", z=.01, shadow=False)
    s.ground(-.9, 6.6, 5.6, 10.2, "tar", z=.02)               # the hard ground under the swings
    m = "red"
    x0, x1, y, h = -.2, 4.9, 8.4, 2.75
    for x in (x0, x1):
        for d in (-1.05, 1.05):
            s.bar((x + d * .42, y + d, 0), (x, y, h), m, .1)
        s.bar((x - .24, y - .6, 1.2), (x + .24, y + .6, 1.2), m, .06)
    s.bar((x0, y, h), (x1, y, h), m, .11)
    for i, (x, a) in enumerate(((1.4, .1), (3.4, -.3))):      # they still move
        yy, z = y + math.sin(a) * 2.2, h - math.cos(a) * 2.2
        for q in (-.24, .24):
            s.bar((x + q, y, h), (x + q, yy, z), "steel+1", .02)
        s.box(x - .3, yy - .12, z - .03, x + .3, yy + .12, z + .05, "wood+1", bottom=True)
    for x, y2, w_, h_, c_ in ((-20, 60, 60, 7.5, "grass-1"), (26, 54, 74, 11.5, "grass"), (-34, 50, 44, 5.5, "grass+1")):      # the hills round the park
        n = 24
        s.poly([(x - w_ / 2, y2, -.5), (x + w_ / 2, y2, -.5)] + [(x + w_ * (.5 - i / n), y2, h_ * math.sin(math.pi * i / n) ** .9) for i in range(n + 1)], c_, shadow=False, lit=False)
    for x, y2, q, sd in ((-14, 21, 10, 21), (-24, 34, 12, 22), (20, 32, 10, 23), (-9, 42, 9, 25)):
        s.sprite((x, y2, 0), leafy(q, sd, "leaf" if x > 0 else "goldleaf", -1))
    with s.push(-30, 48):
        railings(s, 0, 60, 0, 1.4, "iron+1", .4)
    tufts(s, -12, 4.6, 12, 30, 40, "grass", 9)
    return Shot(s)


@place(14)
def leafy_lane():
    """Looks west along the lane between dead trees, into the low sun."""
    s = outdoor((.7, 0, 1.7), 280, 150, 40, 128, sky=Sky("west", town=.8), shade_step=0)
    s.frame = (0, 0, 0, 270, 1.)
    s.ground(-200, -5, 200, 220, "dry-1")
    ribbon(s, [(-3.4, 1, 5.0), (-3.0, 5, 5.0), (-1.4, 10, 5.0), (2.2, 17, 5.0), (8.4, 27, 5.0), (17, 41, 5.0), (30, 64, 5.4)], "tar", "concrete")
    for x, y in ((-2.6, 6.4), (-.4, 9.4), (1.8, 14)):
        s.poly([(x, y, .04), (x + 1.1, y + .3, .04), (x + 1.4, y + .9, .04), (x + .3, y + .7, .04)], "tar-1", shadow=False)
    for i, (x, y, h, sd) in enumerate(((-6.6, 13.5, 8.4, 2), (4.4, 12.6, 7.8, 7), (-4.0, 27, 8.6, 9), (14.5, 25, 8.4, 4), (2.0, 42, 9, 11))):
        s.sprite((x, y, 0), bare(h, sd, "bark", 1 if x < 0 else -1, 1 if y < 20 else 0))
    with s.push(-20, 14, 0, 0):
        railings(s, 0, 14, 6, 1.1, "iron", .3)
    f = Front(2.7, .62)
    with s.push(6.2, 9.0, 0, 0):
        s.box(-1.7, 0, .75, 1.7, .06, 1.38, "@777")
        for x in (-.9, .9):
            s.bar((x, .1, 0), (x, .1, .75), "iron+1", .1)
    leaves = [(-1.6, 6.2), (1.2, 7.6), (-3.4, 7.0), (.2, 9.5), (-2.0, 11), (3.1, 10.4), (1.6, 13), (-4.2, 9), (-.6, 5.4), (2.2, 5.6)]
    paperscraps(s, [(x, y, ("rust+1", "orange", "yellow")[i % 3]) for i, (x, y) in enumerate(leaves)], .05)
    tufts(s, -16, 6, -3, 40, 30, "dry", 4)
    tufts(s, 3, 6, 16, 40, 26, "dry", 5)

    def words(px):
        x, y, k = px.at(s.pt((6.2, 9.0, 1.06)))
        px.text(x, round(y) - 2, "LEAFY LANE", "001", small=True, centre=True)
    return Shot(s, words)


@place(15)
def park_gate():
    """Looks west through the gates of the park."""
    s = outdoor((0, 0, 1.7), 262, 146, 40, 128, sky=Sky("west", town=.8), shade_step=0)
    s.frame = (0, 0, 0, 262, 1.)
    s.ground(-200, -5, 200, 220, "grass")
    s.ground(-60, -5, 60, 6.6, "path", z=.02, face=flags(120, 11.6))
    ribbon(s, [(0, 6.5, 3.4), (.4, 12, 3.2), (3, 20, 3), (2, 34, 3), (-6, 60, 3)], "sand", "sand-2")
    broken_wall(s, -14, -2.6, 8, 1.75, seed=3)
    broken_wall(s, 2.6, 14, 8, 1.75, seed=8)
    for x in (-2.6, 2.6):                                       # the gate piers with stone balls
        s.box(x - .42, 7.7, 0, x + .42, 8.55, 2.5, "brick", face=wallmarks("brick", .84, 2.5), line=False)
        s.box(x - .52, 7.6, 2.5, x + .52, 8.65, 2.68, "stone")
        s.ball((x, 8.12, 2.96), .3, "stone")
    for x, yaw in ((-2.15, 62), (2.15, -62)):                   # the gates stand open
        with s.push(x, 8.3, .1, -yaw):
            w = 1.9 if x < 0 else -1.9
            railings(s, min(0, w), max(0, w), 0, 1.75, "iron", .22)
    f = Front(3.6, .9)
    s.box(3.4, 7.86, 1.15, 6.7, 7.92, 2.25, "@774")
    s.quad((3.48, 7.84, 1.22), (3.14, 0, 0), (0, 0, .96), "@021")
    for x, y, h, sd in ((-10, 17, 10, 31), (10.5, 19, 10.5, 32), (-20, 30, 12, 33), (21, 32, 12, 34), (-9, 42, 12, 35), (13, 50, 12, 36)):
        s.sprite((x, y, 0), leafy(h, sd, "goldleaf", 1, shade=1 if y < 25 else 0))
    lamp(s, -9, 5.6, 1)

    def words(px):
        for t, z in (("SCARTHORPE", 1.92), ("PARK", 1.5)):
            x, y, k = px.at(s.pt((5.05, 7.84, z)))
            px.text(x, round(y) - 2, t, "774", small=True, centre=True)
    return Shot(s, words)


def church(s, c="slate", lit=False):
    """The empty church: a nave with a slate roof and a tower with a spire at its right end, the door in the tower. 17 m long."""
    n = Front(13, 4.6)
    for r in range(1, 9):
        n.line([(0, r * .52), (13, r * .52)], lighter(c, -1))
    for i in range(4):
        x = 1.6 + i * 2.9
        n.arch(x - .2, 1.2, x + 1.2, 3.75, lighter(c, 1), .55)
        n.arch(x, 1.35, x + 1.0, 3.55, "black", .55)
        n.line([(x + .5, 1.35), (x + .5, 3.5)], lighter(c, -1))
        if i == 2:                                              # one is boarded up
            for q in range(3):
                n.rect(x - .1, 1.6 + q * .6, x + 1.1, 1.9 + q * .6, "wood-2")
        n.rect(x + 1.65, 0, x + 2.1, 4.1, lighter(c, 1))        # buttresses
        n.rect(x + 1.98, 0, x + 2.1, 4.1, lighter(c, -1))
    with s.push(0, 0):
        building(s, 13, 6.5, 4.6, c, n, Front(1, 1), "slate-1", 3.4)
        s.bar((0, 3.25, 8), (0, 3.25, 9.1), "iron+2", .1)
        s.bar((-.4, 3.25, 8.7), (.4, 3.25, 8.7), "iron+2", .1)
    t = Front(4.4, 9.4)
    for r in range(1, 18):
        t.line([(0, r * .52), (4.4, r * .52)], lighter(c, -1))
    t.arch(1.1, 0, 3.3, 3.2, lighter(c, 1), .5)
    t.arch(1.35, 0, 3.05, 2.95, "wood-2", .5)
    t.rect(2.16, 0, 2.24, 2.9, "black")
    t.rect(0, 5.6, 4.4, 5.8, lighter(c, 1))
    t.oval(1.45, 3.9, 2.95, 5.4, lighter(c, 2))
    t.oval(1.6, 4.05, 2.8, 5.25, "black+2")
    t.line([(2.2, 4.65), (2.2, 5.1)], lighter(c, 2))
    t.line([(2.2, 4.65), (2.5, 4.5)], lighter(c, 2))
    for x in (.8, 2.5):
        t.arch(x, 6.4, x + 1.1, 8.6, "black", .6)
        for q in range(4):
            t.line([(x + .1, 6.6 + q * .45), (x + 1.0, 6.6 + q * .45)], lighter(c, -1))
    s.push(12.6, 0)
    s.box(0, -.8, 0, 4.4, 3.6, 9.4, c, face=t, sideface=None)
    s.box(-.15, -.95, 9.4, 4.55, 3.75, 9.75, lighter(c, 1))
    for i in range(3):
        for x0, y0 in ((-.15 + i * 1.9, -.95),):
            s.box(x0, y0, 9.75, x0 + .9, y0 + .3, 10.3, lighter(c, 1))
    a, b = (.2, -.5), (4.2, 3.3)
    top = (2.2, 1.4, 16.5)
    for p, q in (((a[0], a[1]), (b[0], a[1])), ((b[0], a[1]), (b[0], b[1])), ((b[0], b[1]), (a[0], b[1])), ((a[0], b[1]), (a[0], a[1]))):
        s.tri((p[0], p[1], 9.8), (q[0], q[1], 9.8), top, "slate-1")
    s.bar(top, (2.2, 1.4, 17.8), "yellow", .1)
    s.bar((1.7, 1.4, 17.2), (2.7, 1.4, 17.2), "yellow", .1)
    s.pop()


@place(16)
def park_west():
    """Looks north from the park, west side. The church is past the wall."""
    s = outdoor((0, 0, 1.7), 338, 146, 40, 128, sky=Sky("north", town=.6), shade_step=0)
    s.frame = (0, 0, 0, 338, 1.)
    s.ground(-200, -5, 200, 220, "grass")
    s.ground(-200, 27, 200, 220, "grass-1", z=.01, shadow=False)
    ribbon(s, [(2.6, 2, 2.2), (2.2, 6, 2.2), (.4, 12, 2.2), (1.6, 20, 2.2), (3.4, 27.5, 2.2)], "sand", "sand-2")
    ribbon(s, [(1.2, 8.2, 1.6), (7, 8.8, 1.6), (18, 9.4, 1.8), (60, 12, 2)], "sand", "sand-2", .025)
    brickwall(s, -40, 2, 27.5, 1.5)
    brickwall(s, 5, 50, 27.5, 1.5)
    for x in (2, 5):
        s.box(x - .3, 27.3, 0, x + .3, 27.9, 2.1, "brick")
        s.box(x - .4, 27.2, 2.1, x + .4, 28.0, 2.25, "stone")
    with s.push(3, 52, 0, 0, 1.0):
        church(s, "stone")
    s.sprite((-6.6, 17, 0), conifer(8.6, 4, side=-1))
    s.sprite((-.6, 15.5, 0), conifer(6.8, 6, side=-1))
    s.sprite((11.0, 15.4, 0), conifer(7.2, 7, side=-1))
    s.sprite((30, 40, 0), leafy(12, 44, "leaf", -1, shade=1))
    tufts(s, -14, 5, 14, 26, 44, "grass", 12)
    return Shot(s)


MOON = (80, 10, 7.5)


def evening(at, yaw, f=150, horizon=38, cx=128, **k):
    s = Scene(at, yaw, f, horizon, cx, sun=heading(MOON[0] - 38, 30), sun_step=0, shade_step=-1, sky=k.pop("sky", Sky("dusk", town=.8, stars=True, clouds=True, moon=MOON)), **k)
    s.frame = (at[0], at[1], 0, yaw, 1.)
    return s


def stone(s, x, y, w=.8, h=1.0, kind=0, lean=0, c="stone", face=None, d=.16):
    """A gravestone: round top, cross, or square."""
    with s.push(x, y, 0, 0):
        q = lean * h
        if kind == 1:
            s.box(-.09, 0, 0, .09, d, h * 1.3, c, line=False)
            s.box(-w / 2, 0, h * .78, w / 2, d, h * .98, c)
            return
        top = [(-w / 2 + q, h * .7)] + [(-w / 2 * math.cos(a) + q, h * .7 + math.sin(a) * h * .3) for a in np.linspace(.15, math.pi - .15, 8)] + [(w / 2 + q, h * .7)] if kind == 0 else [(-w / 2 + q, h), (w / 2 + q, h)]
        pts = [(-w / 2, 0)] + top + [(w / 2, 0)]
        s.poly([(a, d, b) for a, b in pts], lighter(c, -2))
        s.poly([(a, 0, b) for a, b in pts[::-1]], c)
        for p, z in zip(pts, pts[1:]):
            s.quad((p[0], 0, p[1]), (0, d, 0), (z[0] - p[0], 0, z[1] - p[1]), lighter(c, 1))


@place(25)
def graveyard():
    """Looks east at nightfall: one crumbling stone close to us, others behind, a dead tree, the moon."""
    s = evening((0, 0, 1.55), 90, 150, 36, 128)
    s.ground(-200, -5, 200, 220, "pine")
    s.ground(-200, 24, 200, 220, "pine-1", z=.01, shadow=False)
    # mist lies in low bands between the stones
    for y0, y1, x0, x1 in ((13, 14.2, -9, 7), (19, 21, 2, 20), (28, 31, -26, -4)):
        s.ground(x0, y0, x1, y1, "slate+1", z=.03, shadow=False)
    for i, (x, y, w, h, k, l) in enumerate(((-6.2, 9.5, .8, 1.0, 0, .12), (-3.2, 12.5, .7, .9, 1, 0), (6.4, 11, .8, 1.1, 1, 0), (9.2, 14, .8, 1.0, 0, -.1), (3.4, 16, .8, .9, 2, .06), (-9.5, 16, .8, 1.0, 1, 0), (-5.6, 20, .8, .9, 0, 0), (7.4, 22, .8, .9, 0, .1), (12.4, 21, .8, 1.0, 2, 0), (-13.5, 23, .8, 1.0, 0, 0), (0.6, 25, .8, 1, 0, 0), (-1.8, 19, .7, .9, 2, -.05))):
        stone(s, x, y, w, h, k, l, "slate" if y > 12 else "slate+1")
    with s.push(-1.3, 5.0):                                      # the crumbling one
        c = "concrete+1"
        pts = [(a * 1.14, b) for a, b in ((-.75, 0), (-.78, .95), (-.68, 1.28), (-.45, 1.52), (-.2, 1.6), (-.02, 1.66), (.1, 1.5), (.26, 1.56), (.36, 1.3), (.6, 1.22), (.56, .98), (.74, .86), (.75, 0))]
        s.poly([(a, .26, b) for a, b in pts], lighter(c, -2))
        f = s.poly([(a, 0, b) for a, b in pts[::-1]], c)
        for p, z in zip(pts, pts[1:]):
            s.quad((p[0], 0, p[1]), (0, .26, 0), (z[0] - p[0], 0, z[1] - p[1]), lighter(c, 1))
        s.box(-1.0, -.12, 0, 1.0, .4, .16, lighter(c, -1))
        s.box(1.1, -.3, 0, 1.36, -.06, .2, c, line=False)
        s.box(1.5, .1, 0, 1.68, .24, .13, lighter(c, 1))
        s.ground(-.8, -2.0, .8, -.15, "mud", z=.02)
    s.sprite((9.6, 13, 0), bare(6.6, 7, "slate", -1, 1))
    s.sprite((-15, 26, 0), bare(9, 3, "slate", 1, 2))
    with s.push(-40, 34):
        railings(s, 0, 90, 0, 1.6, "iron", .5)
    tufts(s, -12, 4.2, 12, 22, 40, "pine", 3)

    def carved(px):
        x, y, k = px.at(s.pt((-1.36, 5.0, 1.06)))
        x, y = round(x), round(y)
        px.rect(x - 1, y - 17, x, y - 10, "112")                    # a cross
        px.rect(x - 3, y - 15, x + 2, y - 14, "112")
        px.text(x, y - 7, "RIP", "112", centre=True)
        px.rect(x - 13, y + 3, x + 12, y + 3, "223")
        px.text(x, y + 6, "JOHN SMITH", "112", small=True, centre=True)
        for a, b in (((x + 15, y - 13), (x + 12, y - 8)), ((x + 12, y - 8), (x + 16, y - 4)), ((x + 16, y - 4), (x + 14, y + 1))):       # a crack
            px.line(*a, *b, "112")
        for a, b in (((x - 20, y + 20), (x - 14, y + 13)), ((x - 21, y + 10), (x - 17, y + 16))):                                 # ivy
            px.line(*a, *b, "021", 2)
    return Shot(s, carved)


@place(26)
def by_church():
    """Looks north-east at nightfall: the church, dark and empty. The graveyard is to the right."""
    s = evening((0, 0, 1.7), 58, 106, 59, 128, sky=Sky("dusk", town=.7, stars=True, moon=(88, 17, 7.5)))
    s.ground(-200, -5, 200, 220, "pine")
    ribbon(s, [(1.0, 2, 1.8), (1.6, 8, 1.8), (4.2, 14, 1.8), (6.0, 20.6, 1.8)], "slate+1", "slate-1")
    with s.push(-9.4, 22, 0, 8):
        church(s, "slate")
    s.sprite((-15.5, 19, 0), bare(9.5, 1, "slate", 1, 1))
    s.sprite((15.5, 21, 0), bare(9, 12, "slate", -1, 1))
    for i, (x, y, w, h, k, l) in enumerate(((9.5, 14, .8, 1.0, 0, .1), (12.2, 17, .8, 1.1, 1, 0), (6.4, 17.5, .7, .9, 0, -.08), (15.6, 15.5, .8, 1.0, 2, .08))):
        stone(s, x, y, w, h, k, l, "slate+1")
    with s.push(3.4, 11.5):
        railings(s, 0, 22, 0, 1.2, "iron", .3)
    with s.push(-26, 14.5):
        railings(s, 0, 15.5, 0, 1.2, "iron", .3)
    tufts(s, -12, 6, 16, 22, 34, "pine", 5)
    return Shot(s)