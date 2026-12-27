"""The phone box (72), the police station (81, 91), the wasteland (82, 92), the cellar and the old house (84, 94, 95, 96)."""
import math

import numpy as np

from palette import lighter
from people import sergeant
from pix import tidy
from places import Shot, place
from plants import *
from rooms import *
from scenes_civic import view
from scenes_edge import old_house
from sky import SUN, Sky
from town import *


@place(72)
def in_phone_box():
    """Inside the kiosk, looking at the telephone. Panes on both sides show the street."""
    s = view(68, 0, 0, 1.55, 150, 40, sky=Sky("east", town=.9))
    s.ground(-200, -5, 200, 200, "grass")
    with s.push(-26, 46, 0, 10):
        terrace(s, 5, "dbrick", seed=90, boarded=(0, 2))
    s.sprite((13, 30, 0), bare(8, 4))
    s.sprite((24, 40, 0), leafy(9, 6, "leaf", -1))

    def kiosk(px):
        r, L = px.rect, px.line
        red, lt, dk, vd = "500", "611", "300", "200"
        # panes at the far left and right, the back wall between them
        for x0, x1 in ((0, 66), (189, 255)):
            r(x0, 0, x1, 4, red)
            r(x0, 67, x1, 71, red)
            for x in ((0, 3), (30, 34), (62, 66)) if x0 == 0 else ((189, 193), (221, 225), (252, 255)):
                r(x[0], 0, x[1], 71, red)
                r(x[0], 0, x[0], 71, lt)
                r(x[1], 0, x[1], 71, dk)
            for y in (22, 45):
                r(x0, y, x1, y + 2, red)
                r(x0, y, x1, y, lt)
                r(x0, y + 2, x1, y + 2, dk)
        for x, y in ((8, 8), (39, 28), (198, 8), (230, 50)):                    # shine on the glass
            for i in range(3):
                L(x + i * 5, y + 11, x + 9 + i * 5, y + 1, "777") if i < 2 else None
        r(67, 0, 188, 71, "654")                                                 # the back board, cream
        r(67, 0, 69, 71, "432")
        r(186, 0, 188, 71, "543")
        r(67, 0, 188, 5, dk)
        r(67, 6, 188, 6, vd)
        r(70, 7, 185, 7, "765")
        # the telephone: the handset lies across the top, the dial is under it
        k, h, m = "001", "334", "112"
        px.poly([(120, 27), (164, 27), (168, 31), (171, 50), (166, 55), (118, 55), (113, 50), (116, 31)], k)
        px.poly([(121, 28), (163, 28), (167, 32), (169.6, 49.6), (165, 54), (119, 54), (114.4, 49.6), (117, 32)], m)
        px.poly([(121, 28), (128, 28), (119.6, 53), (118, 53), (114.8, 49.6), (117.4, 32)], h)
        r(127, 23, 131, 28, k)                                                   # the cradle
        r(153, 23, 157, 28, k)
        px.poly([(102, 24), (106, 17), (116, 13), (168, 13), (178, 17), (182, 24), (182, 29), (166, 29), (163, 22), (121, 22), (118, 29), (102, 29)], k)
        px.poly([(103.4, 24), (107, 18), (116, 14.4), (168, 14.4), (177, 18), (180.6, 24), (180.6, 27.8), (167, 27.8), (164, 20.6), (120, 20.6), (117, 27.8), (103.4, 27.8)], m)
        L(108, 18, 116, 15, "556")
        L(116, 15, 166, 15, "556")
        L(104, 24, 107, 19, "556")
        o_ = px.oval
        o_(142, 41, 13.5, 12, k)
        o_(142, 41, 12.6, 11.2, "667")
        o_(142, 41, 11.6, 10.2, h)
        for i in range(10):
            a = math.radians(-58 - i * 28)
            x, y = 142 + math.cos(a) * 8.6, 41 + math.sin(a) * 7.4
            o_(x, y, 2.0, 2.0, k)
        o_(142, 41, 4.6, 4.2, "777")
        o_(142, 41, 2.2, 2.0, "600")
        r(110, 58, 174, 71, k)                                                   # the coin box
        r(111, 59, 173, 71, "223")
        r(111, 59, 173, 61, "445")
        L(111, 62, 173, 62, k)
        o_(122.5, 67.5, 5.4, 4.6, k)                                             # its button
        o_(122.5, 67.5, 4.4, 3.8, "667")
        r(121, 66, 121, 69, "112")
        r(124, 66, 124, 69, "112")
        r(144, 65, 163, 66, "000")
        r(144, 67, 163, 67, "556")
        for i in range(8):                                                       # the cord
            L(105 + (i % 2) * 2, 29 + i * 4, 105 + ((i + 1) % 2) * 2, 33 + i * 4, k, 2)
    return Shot(s, kiosk)


@place(81)
def police_station():
    """The front office, looking north-east: the sergeant behind the counter, the street door on the left."""
    s = Scene((0, 0, 1.36), 45, 100, 48, 112, base=-1, lamps=(.14, .5, 1.6), sky=None)
    s.frame = (0., 0., 0., 45., 1.)
    X, D, Hh = 4.2, 5.0, 2.9
    lino = Front(2 * X, D + 2)
    tiles("cream", "navy+1", .6)(lino, 2 * X, D + 2)
    s.ground(-X, -2, X, D, "cream", face=None)
    s.surf[-1].marks += lino.marks

    def wall(f, w):
        f.rect(0, 0, w, 1.25, "navy+1")
        f.rect(0, 1.25, w, 1.34, "white+1")
        f.rect(0, 0, w, .16, "navy-1")
        return f
    b = wall(Front(2 * X, Hh), 2 * X)
    s.quad((-X, D, 0), (2 * X, 0, 0), (0, 0, Hh), "cream+1", b)
    for side in (-1, 1):
        s.quad((side * X, -2, 0), (0, D + 2, 0), (0, 0, Hh), "cream+1", wall(Front(D + 2, Hh), D + 2), step=-1 if side < 0 else 0)
    s.quad((-X, -2, Hh), (2 * X, 0, 0), (0, D + 2, 0), "white")
    door(s, "b", D, -3.6, .95, 2.1, "blue", "white", glass=.42)
    s.cyl((-2.4, D - .3, 2.45), (-2.4, D - .3, 2.75), .2, "@247", .24, shadow=False)      # the blue lamp
    s.cyl((-2.4, D - .3, 2.75), (-2.4, D - .3, 2.85), .27, "iron", .1, shadow=False)
    f = Front(3.5, 1.1)                                                          # the desk, a panel in its front
    f.rect(.2, 0, 3.3, .82, "red-2")
    f.rect(.3, 0, 3.2, .72, "red-1")
    s.box(-.35, 1.55, 0, 3.15, 2.05, 1.1, "red", face=f, line=True)
    s.box(-.45, 1.48, 1.1, 3.25, 2.12, 1.17, "red+1", line=True)
    for x in (-1.6, 2.4):
        s.box(x - .7, 2.4, Hh - .07, x + .7, 2.65, Hh - .02, "@777", bottom=True)
        s.light((x, 2.5, Hh - .3), 3.4, shadow=False)

    def hand(px):
        a, b2, k = px.at(s.pt((1.35, 2.05, 1.17)))
        sergeant(px, round(a), round(b2) + 1)
        x, y, k = px.at(s.pt((.0, 1.8, 1.17)))                                    # the bell, at the left end of the desk
        px.grid(round(x) - 6, round(y) - 6, ".....aa...../.....aa...../...bbbbbb.../..bcccbbbb../.bbccbbbbbb./.bbbbbbbbbd./aaaaaaaaaaaa", {"a": "530", "b": "750", "c": "776", "d": "640"})
    return Shot(s, hand)


@place(91)
def cell():
    """A police cell, looking north: a barred window high up, a bunk on chains."""
    s = indoors(0, 100, 30, sky=Sky("night", town=.0, hills=0, stars=True, clouds=False), base=-2, lamps=(.12, .4, 1.2, 3.2))
    W, D, Hh = 5.0, 3.6, 2.8

    def bricks(f, w, h):
        for i in range(1, int(h / .24) + 1):
            f.line([(0, i * .24), (w, i * .24)], "slate-1")
        for r in range(int(h / .24) + 1):
            for i in range(int(w / .6) + 1):
                x = i * .6 + (.3 if r % 2 else 0)
                f.line([(x, r * .24), (x, r * .24 + .24)], "slate-1")
        f.courses(BLOCKS, {"d": "slate-1", "l": "slate+1"}, .6, .24, None, (3, 2))
    room(s, W, D, Hh, "slate", "concrete-1", "slate-1", "slate-2", back=(2.0, 3.1, 1.75, 2.35), marks=bricks, cornice=False)
    s.box(1.88, D - .12, 1.62, 3.22, D, 1.75, "concrete+1", bottom=True)
    for i in range(5):
        x = 2.0 + 1.1 * (i + .5) / 5
        s.bar((x, D + .05, 1.75), (x, D + .05, 2.35), "iron+3", .06)
    s.quad((2.1, D - .9, .012), (1.2, 0, 0), (.25, .7, 0), "slate+2", shadow=False)       # moonlight on the floor
    for i in range(1, 5):
        s.quad((2.1 + i * .24, D - .9, .014), (.06, 0, 0), (.25, .7, 0), "slate", shadow=False)
    s.box(0, 1.2, .5, .85, 3.3, .6, "wood", bottom=True, line=True)              # the bunk
    s.box(.02, 1.22, .6, .82, 3.26, .72, "olive", line=True)
    s.box(.04, 2.75, .72, .8, 3.22, .86, "white", line=True)
    for y in (1.35, 3.1):
        s.bar((.82, y, .55), (.02, y, 1.35), "iron+3", .035)
    f = Front(.95, 2.1)                                                           # the iron door, in the right wall
    f.rect(0, 0, .95, 2.1, "steel-1")
    f.rect(.06, 0, .89, 2.04, "steel")
    f.rect(.3, 1.4, .66, 1.66, "iron")
    for i in range(4):
        f.rect(.34 + i * .09, 1.42, .38 + i * .09, 1.64, "steel+1")
    f.rect(.25, .85, .7, 1.05, "steel-1")
    f.rect(.74, .9, .84, 1.2, "iron+1")
    for z in (.15, 1.2, 1.95):
        for x in (.1, .82):
            f.rect(x, z, x + .05, z + .05, "steel+2")
    on_wall(s, "r", W, 1.7, 2.65, 0, 2.1, "steel", f, .02)
    s.look_from(2.5, -.7, 1.55)
    s.bar((2.55, 1.6, Hh), (2.55, 1.6, Hh - .25), "iron", .03)
    s.cyl((2.55, 1.6, Hh - .3), (2.55, 1.6, Hh - .16), .2, "iron+1", .1, shadow=False)
    s.ball((2.55, 1.6, Hh - .33), .08, "@775", shadow=False)
    s.light((2.55, 1.6, Hh - .4), 1.9)
    return Shot(s)


DRY = "dry"


def waste(s, seed=0):
    s.ground(-300, -6, 300, 300, "dry")
    for x, y, w, d, c in ((-14, 9, 16, 2.4, "dry-1"), (4, 14, 26, 3.4, "dry+1"), (-40, 22, 40, 6, "dry+1"), (6, 27, 50, 8, "dry-1"), (-60, 44, 70, 16, "dry-1")):
        s.poly([(x + seed, y, .01), (x + seed + w, y + d * .2, .01), (x + seed + w * .9, y + d, .01), (x + seed + w * .3, y + d * .8, .01)], c, shadow=False)


def pylon(s, x, y, h=20, c="steel-1", to=None):
    for a in (-1, 1):
        s.bar((x + a * 2.2, y, 0), (x + a * .5, y, h * .7), c, .1)
        s.bar((x + a * .5, y, h * .7), (x, y, h), c, .1)
        for z, w in ((h * .62, 4), (h * .76, 3.2), (h * .9, 2.2)):
            s.bar((x, y, z + .8), (x + a * w, y, z), c, .08)
            s.bar((x, y, z), (x + a * w, y, z), c, .08)
    for i in range(5):
        a, b = h * .7 * i / 5, h * .7 * (i + 1) / 5
        p, q = 2.2 - 1.7 * i / 5, 2.2 - 1.7 * (i + 1) / 5
        s.bar((x - p, y, a), (x + q, y, b), c, .05)
        s.bar((x + p, y, a), (x - q, y, b), c, .05)
    if to:
        for z, w in ((h * .62, 4), (h * .76, 3.2)):
            for a in (-1, 1):
                wire(s, (x + a * w, y, z), (to[0] + a * w, to[1], z), 2.2, "steel-1")


@place(82)
def wasteland_road():
    """Looks west: dry ground, a road that goes to Grime Street."""
    s = view(270, 0, 0, 1.7, 148, 36, shade_step=0, sky=Sky("west", town=.9))
    waste(s, 4)
    ribbon(s, [(.2, 1.4, 3.7), (-4.1, 7, 3.7), (-12.6, 18, 3.7), (-26.4, 36, 3.8), (-60, 80, 4.4)], "tar", "tar-2", .03)
    ribbon(s, [(.2, 1.4, .14), (-4.1, 7, .14), (-12.6, 18, .14), (-26.4, 36, .14), (-60, 80, .3)], "white", None, .045)
    pylon(s, 14, 52, 20, to=(34, 24))
    pylon(s, -14, 92, 20, to=(14, 52))
    s.sprite((9.6, 21, 0), bare(6.4, 11, "bark", -1))
    tufts(s, 1, 6, 14, 26, 40, "dry", 6)
    return Shot(s, lambda px: [px.grid(x, y, "a...a/.a.a./..a..", {"a": "223"}) for x, y in ((90, 12), (99, 16))])


@place(92)
def wasteland():
    """Looks north: nothing but dry land, a dead tree, pylons, the hills."""
    s = view(8, 0, 0, 1.6, 148, 42, shade_step=0, sky=Sky("north", town=.0, hills=1.5))
    waste(s, -3)
    for i, (x, y) in enumerate(((-7, 30), (-20, 58), (-36, 96))):
        nxt = ((-20, 58), (-36, 96), (-60, 150))[i]
        pylon(s, x + 22, y + 6, 20, to=(nxt[0] + 22, nxt[1] + 6))
    s.sprite((-6.2, 13, 0), bare(8.2, 9, "bark", -1))
    for x, y, r in ((4.6, 7.2, .5), (5.6, 7.6, .3), (-1.6, 9.8, .34), (9.2, 13, .7), (-9.6, 8.4, .4), (1.8, 17, .5)):
        s.ball((x, y, r * .45), (r * 1.5, r, r * .9), "stone-1", line=True)
    for i, x in enumerate((-4.4, -2.6, -.8, 1.0)):                                 # what is left of a fence
        s.bar((x, 20, 0), (x + (0, .3, -.1, .5)[i], 20, (1.2, 1.0, 1.3, .7)[i]), "wood-1", .14)
    s.bar((-4.4, 20, .9), (-2.4, 20, .6), "wood-1", .07)
    s.poly([(1.4, 5.0, .02), (2.6, 5.6, .02), (2.2, 6.4, .02), (3.4, 7.4, .02), (3.1, 7.5, .02), (1.9, 6.5, .02), (2.2, 5.7, .02), (1.2, 5.1, .02)], "dry-2", shadow=False)       # cracks in the ground
    s.poly([(-4.4, 5.4, .02), (-3.4, 6.0, .02), (-3.8, 7.0, .02), (-2.8, 8.0, .02), (-3.1, 8.1, .02), (-4.1, 7.0, .02), (-3.7, 6.1, .02), (-4.6, 5.5, .02)], "dry-2", shadow=False)
    tufts(s, -14, 5.4, 14, 30, 60, "dry", 4)
    return Shot(s, lambda px: [px.grid(x, y, "a....a/.a..a./..aa..", {"a": "112"}) for x, y in ((150, 12), (163, 8), (171, 15))])


def cellar_walls(s, W, D, Hh, back=None, seed=0):
    """Damp stone walls, low, with beams."""
    c = "stone-1"

    def stones(f, w, h):
        for r in range(int(h / .34) + 1):
            f.line([(0, r * .34), (w, r * .34)], lighter(c, -1))
            for i in range(int(w / .8) + 1):
                x = i * .8 + ((r * 3 + seed) % 4) * .2
                f.line([(x, r * .34), (x, r * .34 + .34)], lighter(c, -1))
        f.courses(BLOCKS, {"d": lighter(c, -1), "l": lighter(c, 1)}, .8, .34, None, (3, 2))
        f.poly([(0, 0), (w, 0), (w, .22), (w * .84, .3), (w * .7, .16), (w * .5, .34), (w * .33, .2), (w * .16, .4), (0, .3)], "olive-2")          # damp
    room(s, W, D, Hh, c, "mud", "dwood", lighter(c, -1), back=back, marks=stones, cornice=False)
    for i in range(4):
        y = .3 + i * (D - .3) / 3.4
        s.box(0, y, Hh - .22, W, y + .2, Hh, "wood-1", bottom=True)


@place(84)
def cellar():
    """The south end of the cellar, looking south: bare stone, and a low arch into the dark on the right."""
    s = indoors(180, 100, 29, base=-2, lamps=(.12, .6, 1.8, 5.0))
    W, D, Hh = 6.0, 4.2, 2.4
    cellar_walls(s, W, D, Hh)
    f = Front(1.3, .8)
    s.quad((4.55, D - .02, .0), (1.45, 0, 0), (0, 0, 1.5), "stone-2", (lambda g: (g.arch(.02, 0, 1.43, 1.48, "stone", .45), g.arch(.18, 0, 1.27, 1.32, "black", .45), g.poly([(.18, 0), (1.27, 0), (1.27, .5)], "mud-1"), g)[-1])(f))
    s.light((3.0, -.4, 2.0), 2.6, shadow=False)
    s.light((3.6, 1.4, 2.0), 2.2, shadow=False)
    s.look_from(3.0, -.7, 1.55)

    def web(px):
        for t, (x0, z0, r) in enumerate(((.0, Hh, 1.0),)):                              # a cobweb in the corner
            a, b, _ = px.at(s.pt((W, D, Hh - .24)))
            a, b = round(a), round(b)
            for dx, dy in ((-16, 1), (-13, 8), (-6, 13), (0, 15)):
                px.line(a, b, a + dx, b + dy, "444")
            for q in (.45, .8):
                p = [(a + dx * q, b + dy * q) for dx, dy in ((-16, 1), (-13, 8), (-6, 13), (0, 15))]
                for u, v in zip(p, p[1:]):
                    px.line(*u, *v, "444")
    return Shot(s, web)


@place(94)
def cellar_ladder():
    """The north end of the cellar, looking north: the ladder goes up to a hatch, and daylight falls down it."""
    s = indoors(0, 100, 30, base=-2, lamps=(.12, .6, 1.8, 5.0))
    W, D, Hh = 6.0, 4.0, 2.4
    cellar_walls(s, W, D, Hh, seed=2)
    x0, x1, y0, y1 = .45, 1.65, 2.2, 3.6
    s.quad((x0, y0, Hh - .23), (x1 - x0, 0, 0), (0, y1 - y0, 0), "@577", shadow=False)   # the hatch
    s.quad((x0 + .1, y0 + .1, Hh - .235), (x1 - x0 - .5, 0, 0), (0, y1 - y0 - .2, 0), "@677", shadow=False)
    for p in ((x0 - .08, y0, x0, y1), (x1, y0, x1 + .08, y1), (x0 - .08, y1, x1 + .08, y1 + .08)):
        s.box(p[0], p[1], Hh - .3, p[2], p[3], Hh - .2, "wood+1", bottom=True)
    for x in (.75, 1.35):                                                             # the ladder
        s.bar((x, 2.6, 0), (x, 3.4, Hh), "wood+1", .08)
    for i in range(8):
        z = .22 + i * .29
        s.bar((.75, 2.6 + .8 * z / Hh, z), (1.35, 2.6 + .8 * z / Hh, z), "wood+2", .06)
    s.quad((.4, 1.9, .012), (1.7, 0, 0), (0, 1.2, 0), "mud+2", shadow=False)           # light on the floor
    s.light((1.2, 2.8, Hh - .1), 3.6, shadow=False)
    s.light((3.4, -.3, 2.0), 1.2, shadow=False)
    s.look_from(3.0, -.7, 1.5)
    return Shot(s)


@place(95)
def old_room():
    """Inside the deserted house, looking east: bare boards, torn paper, a ladder that goes down a hole in the floor."""
    s = indoors(90, 98, 24, sky=Sky("east", town=.8), base=-2, lamps=(.14, .45, 1.3, 3.0))
    W, D, Hh = 6.2, 4.0, 2.7

    def torn(f, w, h):
        f.courses(["d...d...", "..d...d."], {"d": "violet+1"}, .26, .3, None, (3, 2))
        for i in range(int(w / 1.55) + 1):
            x = .3 + i * 1.55
            f.poly([(x, h), (x + .7, h), (x + .6, h - .7), (x + .35, h - 1.3), (x + .25, h - .6)], "sand-1")
            f.poly([(x + .6, h - .7), (x + .85, h - .95), (x + .35, h - 1.3)], "violet+3")
        f.poly([(w * .55, .15), (w * .72, .15), (w * .7, .9), (w * .62, 1.2), (w * .56, .8)], "sand-1")
        f.poly([(w * .6, .3), (w * .68, .3), (w * .67, .7), (w * .62, .9)], "brick-1")
    room(s, W, D, Hh, "violet+2", "wood-1", "concrete", "wood-1", back=(3.6, 4.9, .95, 2.15), marks=torn, floormarks=boards("wood-1", .3), cornice=False)
    window(s, "b", D, 3.6, 4.9, .95, 2.15, "cross", "white-1")
    for z, k in ((1.1, .1), (1.6, -.08)):
        s.quad((3.45, D - .05, z), (1.6, 0, k), (0, 0, .24), "wood")
    x0, x1, y0, y1 = .35, 1.75, 1.7, 3.5                                               # the hole, in the left corner
    s.quad((x0, y0, .015), (x1 - x0, 0, 0), (0, y1 - y0, 0), "black", shadow=False)
    s.quad((x0, y1 - .01, -.5), (x1 - x0, 0, 0), (0, 0, .5), "stone-3", shadow=False)
    for a in ((x0 - .1, y0 - .1, x1 + .1, y0), (x0 - .1, y1, x1 + .1, y1 + .1), (x0 - .1, y0, x0, y1), (x1, y0, x1 + .1, y1)):
        s.box(a[0], a[1], 0, a[2], a[3], .06, "wood+1")
    for x in (.8, 1.4):
        s.bar((x, 2.7, .02), (x, 3.15, 1.15), "wood+2", .08)
    for i in range(4):
        z = .14 + i * .29
        s.bar((.8, 2.7 + .45 * z / 1.15, z), (1.4, 2.7 + .45 * z / 1.15, z), "wood+2", .06)
    with s.push(x1 + .12, y0, 0, 0):                                                      # the hatch, thrown back
        s.quad((0, 0, .06), (0, y1 - y0, 0), (.55, 0, 1.1), "wood", line=True)
        for i in range(1, 4):
            s.bar((0, i * .4, .07), (.55, i * .4, 1.17), "wood-2", .03)
    s.quad((3.4, 1.7, .012), (1.4, .1, 0), (-.7, 1.7, 0), "wood+1", shadow=False)
    s.box(W - .4, 1.2, 0, W, 2.7, 1.15, "stone-1")                                          # a cold hearth
    s.quad((W - .41, 2.4, 0), (0, -.9, 0), (0, 0, .8), "black")
    s.box(W - .5, 1.1, 1.15, W, 2.8, 1.24, "stone")
    s.look_from(3.1, -.7, 1.75)
    s.light((4.2, 2.9, 1.9), 2.6, shadow=False)
    s.light((2.6, -.4, 2.3), 2.2, shadow=False)

    def web(px):
        a, b, _ = px.at(s.pt((0, D, Hh)))
        a, b = round(a), round(b)
        rays = ((18, 1), (15, 8), (8, 14), (0, 17))
        for dx, dy in rays:
            px.line(a, b, a + dx, b + dy, "666")
        for q in (.4, .75):
            p = [(a + dx * q, b + dy * q) for dx, dy in rays]
            for u, v in zip(p, p[1:]):
                px.line(*u, *v, "666")
    return Shot(s, web)


@place(96)
def old_building():
    """Looks north at the deserted house: slates gone, windows boarded, the rusty door in front of us."""
    s = view(0, .3, -1.6, 1.6, 92, 52, shade_step=0, sky=Sky("north", town=.6))
    s.ground(-200, -5, 200, 200, "dry")
    ribbon(s, [(-.2, 1, 3.4), (.1, 5, 2.7), (0, 9, 2.2), (0, 12.2, 1.9)], "sand-1", "dry-2")
    with s.push(-4.5, 12.6):
        old_house(s)
    s.box(-1.1, 11.9, 0, 1.1, 12.6, .16, "stone-1")
    for a, b, h in ((-16, -6.4, 1.1), (6.2, 15, 1.0)):
        s.box(a, 10.6, 0, b, 10.9, h, "dbrick", face=wallmarks("dbrick", b - a, h))
        s.box(a, 10.55, h, b - 2, 10.95, h + .1, "stone-1")
    s.poly([(-6.4, 10.6, 0), (-5.6, 10.6, 0), (-6.0, 10.6, .5), (-6.4, 10.6, 1.1)], "dbrick")
    s.sprite((-9.4, 13.5, 0), bare(9, 9, "bark", 1))
    s.sprite((10.4, 16, 0), bare(9.5, 6, "bark", -1))
    s.sprite((-3.6, 11.9, 0), bush(2.2, 1.0, 3, "goldleaf", -1, 1))
    s.sprite((3.7, 11.8, 0), bush(1.7, .8, 6, "goldleaf", -1, 1))
    with s.push(3.6, 10.4, 0, 24):                                                # one gate, off its hinge
        railings(s, 0, 2.0, 0, 1.5, "rust-1", .3)
    tufts(s, -12, 5, 12, 12, 46, "dry", 7)

    def hand(px):
        for x, y in ((60, 9), (74, 5), (196, 11)):
            px.grid(x, y, "a...a/.a.a./..a..", {"a": "112"})
    return Shot(s, hand)
