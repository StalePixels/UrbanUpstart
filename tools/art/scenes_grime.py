"""Grime Street, one model seen from ten places. It runs north along x = 0; location 3 is at y = 0 and each
location to the north is 40 m on."""
import math

import numpy as np

from pix import Scene, heading
from places import Shot, place
from sky import SUN, Sky
from plants import *
from town import *


def outdoor(at, yaw, f=150, horizon=40, cx=128, sky=None, **k):
    return Scene(at, yaw, f, horizon, cx, sun=k.pop("sun", SUN), sky=sky or Sky(), **k)


def west(s, y, x=-6):
    return s.push(x, y, yaw=270)


def east(s, y, x=6):
    return s.push(x, y, yaw=90)


def bank_front():
    W = 16
    f = Front(W, 7.6)
    f.rect(0, 0, W, .75, "stone-2")
    f.rect(0, .75, W, .85, "stone+1")
    for r in range(1, 7):                                    # stone joints in the piers
        f.line([(0, .85 + r * .5), (W, .85 + r * .5)], "stone-1")
    for x in (.25, 5.45, 9.65, 14.85):                       # flat columns
        f.rect(x, .85, x + .9, 4.15, "stone+1")
        f.rect(x + .7, .85, x + .9, 4.15, "stone-1")
        f.rect(x - .12, 3.85, x + 1.02, 4.15, "stone+2")
        f.rect(x - .12, 3.77, x + 1.02, 3.86, "stone-1")
        f.rect(x - .12, .85, x + 1.02, 1.12, "stone+1")
    f.rect(0, 4.15, W, 4.3, "stone+2")
    f.rect(0, 4.07, W, 4.15, "stone-2")
    f.rect(0, 4.3, W, 5.2, "navy")
    f.rect(0, 4.3, W, 4.4, "navy-1")
    f.rect(0, 5.2, W, 5.35, "stone+2")
    f.rect(0, 5.35, W, 5.45, "stone-1")
    f.text(W / 2, 4.77, "GRABIT AND RUNS BANK", .7, "@763", None)
    for x0 in (1.55, 10.85):                                 # steel shutters, down
        f.rect(x0 - .2, 1.2, x0 + 3.8, 3.75, "stone+1")
        f.rect(x0 - .05, 1.3, x0 + 3.65, 3.62, "steel-3")
        z = 1.4
        while z < 3.5:
            f.rect(x0 + .06, z, x0 + 3.54, z + .1, "steel")
            z += .2
        f.rect(x0 + .06, 3.42, x0 + 3.54, 3.56, "steel+1")
        f.rect(x0 + 1.65, 1.36, x0 + 1.95, 1.5, "steel+2")
        f.rect(x0 - .3, 1.08, x0 + 3.9, 1.22, "stone+2")
        f.rect(x0 - .3, 1.0, x0 + 3.9, 1.08, "stone-2")
    f.arch(6.62, .1, 9.38, 4.05, "stone+1", .55)             # the door, in an arch
    f.arch(6.85, .1, 9.15, 3.85, "stone-2", .55)
    f.arch(7.0, .1, 9.0, 3.7, "wood-1", .55)
    for x in (7.0, 8.05):
        for z0, z1 in ((.35, 1.15), (1.35, 2.3)):
            f.rect(x + .18, z0, x + .8, z1, "wood-2")
            f.line([(x + .18, z0), (x + .8, z0)], "wood")
    f.rect(7.95, .1, 8.05, 3.7, "wood-3")
    f.rect(6.85, 1.5, 9.15, 2.35, "@777")
    f.text(8, 1.92, "CLOSED", .5, "@600")
    for i in range(6):                                       # upper windows
        f.window(1.25 + i * 2.5, 5.85, 1.0, 1.3, "sash", "stone+2", sill="stone+1")
    f.rect(0, 7.35, W, 7.6, "stone+1")
    return f


def shop_front():
    """Arthur's bookshop: a green front, two windows of books, the light on."""
    f = Front(10, 6)
    f.bricks("brick")
    f.rect(.2, 0, 9.8, 3.05, "green")
    f.rect(.2, 0, 9.8, .55, "green-1")
    for x0, x1 in ((.55, 4.15), (5.85, 9.45)):
        f.rect(x0 - .12, .55, x1 + .12, 2.9, "green+2")
        f.rect(x0, .65, x1, 2.8, "@763")
        f.rect(x0, .65, x1, .82, "wood-1")
        i = int(x0)
        for z in (.82, 1.5, 2.16):
            f.rect(x0, z, x1, z + .56, "@752")
            x = x0 + .08
            while x < x1 - .12:                               # the books, each a clear upright block
                i += 1
                if i % 9 == 0:
                    x += .24
                    continue
                w, h = (.14, .2, .14, .14, .2)[i % 5], (.44, .5, .38, .48, .42, .5, .36)[i % 7]
                c = ("@400", "@124", "@142", "@740", "@311", "@313", "@765", "@500", "@235", "@031")[(i * 7) % 10]
                f.rect(x, z, min(x + w, x1), z + h, c)
                x += w
            f.rect(x0, z - .06, x1, z, "wood-2")
        for q in (1, 2):
            xx = x0 + (x1 - x0) * q / 3
            f.rect(xx - .05, .65, xx + .05, 2.8, "green+2")
    f.rect(4.35, .1, 5.65, 2.95, "green-2")
    f.door(4.55, .15, .9, 2.15, "red", "green+2", glass=.5, lit=1, letterbox=False)
    f.rect(4.55, 2.5, 5.45, 2.85, "@774")
    f.rect(0, 3.0, 10, 3.9, "green-1")
    f.rect(0, 3.9, 10, 4.02, "@652")
    f.rect(0, 2.92, 10, 3.02, "@652")
    f.text(5, 3.46, "ARTHUR'S BOOKS", .7, "@774", "green-3")
    for i, x in enumerate((.9, 4.3, 7.7)):
        f.window(x, 4.4, 1.4, 1.4, "sash", lintel="stone", curtain=("cream", "red+1", None)[i], lit=(0, 1, 0)[i])
    f.pipe(9.75, 0, 6)
    return f


def our_front():
    """Our house: a blue front door with a fan light."""
    f = Front(10, 5.9)
    f.bricks("brick")
    f.rect(0, 0, 10, .35, "dbrick-1")
    f.window(.9, .95, 2.4, 1.6, "cross", lintel="stone", curtain="red", lit=1)
    f.window(6.8, .95, 2.2, 1.5, "sash", lintel="stone", curtain="yellow+1")
    f.window(1.2, 3.6, 1.6, 1.5, "sash", lintel="stone", curtain="sky")
    f.window(4.3, 3.6, 1.3, 1.5, "sash", lintel="stone", curtain="cream")
    f.window(7.1, 3.6, 1.5, 1.5, "sash", lintel="stone", curtain="red", lit=1)
    f.rect(4.2, .16, 5.8, 2.95, "white")
    f.arch(4.5, 2.2, 5.5, 2.8, "@774", .1)
    f.door(4.5, .16, 1.0, 2.0, "blue", None)
    f.pipe(9.7, 0, 5.9)
    return f


def nameplate(s, x, z, text, w=2.6, h=.6):
    """A white street name on a wall at y = 0 of the frame."""
    f = Front(w, h)
    f.rect(0, 0, w, h, "black")
    f.rect(.06, .06, w - .06, h - .06, "@777")
    if text:
        f.text(w / 2, h / 2, text, h * .8, "@001")
    s.quad((x, -.04, z), (w, 0, 0), (0, 0, h), "@777", f, shadow=False)


def corner_side(w, h):
    """The end wall of the corner building: red brick, two rows of windows."""
    f = wallmarks("brick", w, h)
    for z in (1.4, 4.4, 7.4):
        for x in (2.0, 6.2, 10.4):
            f.window(x, z, 2.2, 1.7, "cross", "white", lintel="stone", lit=(x == 6.2 and z == 4.4))
    return f


def grime(s, a, b):
    """The street between y = a and y = b."""
    s.ground(-3.5, a, 3.5, b, "tar", face=road_marks(7, b - a, seed=int(a / 40)))
    cuts = {-1: [(35.5, 44.5), (116.3, 119.2), (157, 163), (192, 208)], 1: [(-3, 3), (152, 162), (192, 208)]}
    for side in (-1, 1):
        y = a
        for c, d in [q for q in cuts[side] if q[1] > a and q[0] < b] + [(b, b)]:
            if c > y:
                x0, x1 = sorted((side * 3.5, side * 6))
                s.ground(x0, y, x1, c, "path", z=.13, face=flags(2.5, c - y))
                k = side * 3.5
                s.box(min(k, k + side * .2), y, 0, max(k, k + side * .2), c, .14, "concrete")
            y = max(y, d)

    def on(p, q):
        return q > a and p < b
    if on(14, 34):
        with west(s, 14):
            terrace(s, 4, seed=40)
    if on(35, 45):
        s.ground(-60, 35.5, -3.5, 44.5, "tar")
    for y0, n, sd in ((45, 6, 3), (85, 6, 11)):
        if on(y0, y0 + n * 5):
            with west(s, y0):
                terrace(s, n, seed=sd)
    if on(75, 85):
        with west(s, 75):
            building(s, 10, 8, 6, "brick", shop_front(), None, rise=2.3)
            chimney(s, 9.7, 4, 8.3, "brick", 3)
            chimney(s, .3, 4, 8.3, "brick", 2)
            s.box(4.3, -.35, 0, 5.7, 0, .2, "concrete")
    if on(115, 120):
        s.ground(-40, 115, -6, 119.4, "mud", z=.1)
    if on(119, 139):
        with west(s, 119.2):
            building(s, 20, 9, 7.5, "dbrick", works_front("dbrick", 20, 7.5, 1), None, rise=2.4)
    if on(140, 157):
        with west(s, 140.4):
            side = Front(12, 7.6)
            for r in range(1, 14):
                side.line([(0, r * .52), (12, r * .52)], "stone-1")
            side.rect(0, 0, 12, .75, "stone-2")
            building(s, 16, 12, 7.6, "stone", bank_front(), side, flat=True)
            cut = Front(5.6, 7.6)                             # the side wall slants away at the corner, with the servicetill in it
            for r in range(1, 14):
                cut.line([(0, r * .52), (5.6, r * .52)], "stone-2")
            cut.rect(0, 0, 5.6, .75, "stone-2")
            cut.rect(0, 4.15, 5.6, 4.3, "stone+1")
            cut.rect(0, 5.2, 5.6, 5.35, "stone+1")
            cut.rect(1.4, 1.0, 4.0, 2.6, "navy")
            cut.rect(1.8, 1.7, 3.3, 2.35, "@142")
            s.quad((16, 0, 0), (4.0, 4.0, 0), (0, 0, 7.6), "stone-1", cut)
            for i in range(3):
                s.box(6.5 - .3 * i, -1.0 + .32 * i, 0, 9.5 + .3 * i, 0, .15 * (3 - i) + .13, "stone")
    if on(157, 163):
        s.ground(-60, 157, -3.5, 163, "path", z=.1, face=flags(56.5, 6))
    if on(163, 192):                                          # a lawn on the corner
        s.ground(-60, 163, -6, 191.7, "grass", z=.14)
    if on(192, 208):
        s.ground(-90, 193, -3.5, 207, "tar")
        s.ground(3.5, 193, 90, 207, "tar")
        for y0 in (191.7, 207):
            s.ground(-90, y0, -6, y0 + 1.4, "path", z=.12)
            s.ground(6, y0, 90, y0 + 1.4, "path", z=.12)
    if on(208, 262):
        with west(s, 208.4):
            building(s, 26, 14, 10.4, "brick", works_front("brick", 26, 10.4, 7, (2, 5)), corner_side(14, 10.4), flat=True)
        with west(s, 236):
            building(s, 26, 14, 7.4, "brick", works_front("brick", 26, 7.4, 9, (1, 6)), rise=3)
    if on(268, 300):
        with west(s, 268):
            terrace(s, 5, "dbrick", seed=60, boarded=(1, 3, 4))
    if on(6, 76):
        with east(s, 75):
            terrace(s, 14, seed=20)
    if on(-25, -4):
        with east(s, -4):
            terrace(s, 4, seed=70)
    if on(75, 85):
        with east(s, 85):
            building(s, 10, 8, 5.9, "brick", our_front(), rise=2.3)
            chimney(s, 9.7, 4, 8.2, "brick", 3)
            s.box(4.2, -.5, 0, 5.8, 0, .28, "concrete+1")
    if on(85, 152):
        with east(s, 150):
            terrace(s, 13, seed=80)
    if on(152, 162):
        s.ground(3.5, 153, 60, 161, "tar")
    if on(163, 192):
        with east(s, 191.5):
            building(s, 28, 10, 7, "brick", works_front("brick", 28, 7, 12), flat=True)
            f = Front(1.1, 2.3)                               # a door that stands open to the street
            f.door(0, 0, 1.1, 2.3, "red+1", None, letterbox=False)
            s.quad((4.5, -.02, 0), (1.5, 0, 0), (0, 0, 2.6), "stone", shadow=False)
            s.quad((4.7, -.03, 0), (1.1, 0, 0), (0, 0, 2.4), "black", shadow=False)
            with s.push(5.8, -.04, 0, 128):
                s.quad((0, 0, 0), (1.1, 0, 0), (0, 0, 2.3), "red+1", f)
    if on(208, 272):
        with east(s, 236):
            building(s, 27.6, 14, 7.4, "violet+1", works_front("violet+1", 28, 7.4, 14, (2,)), wallmarks("violet+1", 14, 7.4), rise=3)
        with east(s, 268):
            building(s, 30, 14, 9.8, "dbrick", works_front("dbrick", 30, 9.8, 15, (4,)), flat=True)
    if on(272, 330):
        s.ground(6, 268, 90, 330, "grass", z=.1)
    if on(300, 440):
        s.ground(-120, 300, -6, 460, "dry", z=.05)
        s.ground(6, 330, 120, 460, "dry", z=.05)


@place(43)
def g43():
    s = outdoor((5.6, 151.0, 1.75), 270, 118, 46, 128, shade_step=0, sun_step=2)
    grime(s, 118, 200)
    lamp(s, -3.8, 164.8, 1)
    return Shot(s)


@place(13)
def g13():
    s = outdoor((1.0, 36.5, 1.75), 356, 138, 41, 134)
    grime(s, 25, 170)
    for x, y, d in ((-3.9, 55, 1), (3.9, 50, -1), (3.9, 80, -1), (-3.9, 92, 1)):
        lamp(s, x, y, d)
    return Shot(s)


@place(3)
def g03():
    """Looks west over the road: the round bus stop on the left, the shelter to the right of it, the park behind."""
    s = outdoor((5.4, 0, 1.7), 270, 148, 36, 128, shade_step=0, sun_step=2)
    s.ground(-3.5, -40, 5.8, 40, "tar", face=None)
    for i in range(-10, 10):                                  # the line in the middle runs across the view
        s.ground(-2.0, i * 2.6, -1.8, i * 2.6 + 1.4, "white", z=.006, shadow=False)
    s.ground(-6, -40, -3.5, 40, "path", z=.13, face=flags(2.5, 80))
    s.box(-3.7, -40, 0, -3.5, 40, .14, "concrete")
    s.ground(-120, -90, -6, 90, "grass", z=.05)
    s.ground(-120, -90, -34, 90, "grass-1", z=.06, shadow=False)
    with west(s, -40, -6.4):
        brickwall(s, 0, 80, .6, .9)
    for x, y, h, sd in ((-15, -13, 9, 1), (-22, -3, 10, 2), (-17, 8.5, 9, 3), (-30, 14, 11, 4), (-34, -16, 12, 5)):
        s.sprite((x, y, 0), leafy(h, sd, "goldleaf", 1))
    g = "blue"
    with west(s, .9, -4.1):                                    # the shelter
        for x in (0, 1.3, 2.6, 3.9):
            s.box(x - .05, 1.36, .13, x + .05, 1.46, 2.35, g)
        for x in (0, 3.9):
            s.box(x - .05, 0, .13, x + .05, .1, 2.35, g)
        s.quad((0, 1.4, .13), (3.9, 0, 0), (0, 0, 1.3), "navy")
        s.box(-.25, -.25, 2.32, 4.15, 1.6, 2.52, "steel+1", front="blue+1", bottom=True)
        s.box(.4, 1.0, .5, 3.5, 1.3, .6, "wood+1", bottom=True)
        for x in (.6, 3.3):
            s.bar((x, 1.1, .13), (x, 1.1, .5), g, .08)
    s.bar((-3.95, -.7, .13), (-3.95, -.7, 2.3), "steel+1", .1)

    def words(px):
        x, y, k = px.at((-5.5, 2.85, .98))
        px.text(x, round(y) - 2, "RING 54321", "776", small=True, centre=True)
        x, y, k = px.at((-3.95, -.7, 2.62))                   # the round sign on its pole
        x, y = round(x), round(y)
        px.oval(x + .5, y + .5, 9.5, 9.5, "001")
        px.oval(x + .5, y + .5, 8.5, 8.5, "600")
        px.oval(x + .5, y + .5, 5.6, 5.6, "777")
        px.rect(x - 9, y - 3, x + 9, y + 4, "013")
        px.text(x + 1, y - 2, "BUS", "777", small=True, centre=True)
    return Shot(s, words)


@place(23)
def g23():
    s = outdoor((5.6, 79.6, 1.75), 270, 134, 41, 128, shade_step=0, sun_step=2)
    grime(s, 55, 112)
    lamp(s, -3.9, 89.0, 1)
    s.sprite((-4.6, 72.6, .13), conifer(4.6, 3, side=1))
    s.cyl((-4.6, 72.6, .13), (-4.6, 72.6, .4), .45, "dbrick")
    return Shot(s)


@place(33)
def g33():
    s = outdoor((1.6, 117.4, 1.75), 278, 138, 42, 124, shade_step=0, sun_step=2)
    grime(s, 95, 150)
    f = Front(4.0, 1.25)                                     # the name on its board, over the mouth of the alley
    f.rect(0, 0, 4.0, 1.25, "black+1")
    f.oval(.1, .06, .9, 1.19, "@252")
    f.oval(3.1, .06, 3.9, 1.19, "@252")
    f.rect(.5, .06, 3.5, 1.19, "@252")
    s.quad((-5.9, 115.7, 2.95), (0, 4.0, 0), (0, 0, 1.25), "black+1", f)
    s.quad((-46, 105, 0), (0, 25, 0), (0, 0, 4.4), "dbrick-1", wallmarks("dbrick-1", 25, 4.4))
    lamp(s, -3.9, 128, 1)

    def words(px):
        for t, z in (("CUT THROAT", 3.84), ("ALLEY", 3.32)):
            x, y, k = px.at((-5.9, 117.7, z))
            px.text(x, round(y) - 2, t, "001", small=True, centre=True)
    return Shot(s, words)


def beacon(s, x, y):
    """A crossing beacon: a striped post with an orange globe."""
    for i in range(6):
        s.bar((x, y, .13 + i * .42), (x, y, .55 + i * .42), "@777" if i % 2 else "@001", .13)
    s.ball((x, y, 2.85), .22, "@740")


@place(53)
def g53():
    s = outdoor((.9, 181.5, 1.75), 1, 128, 41, 128)
    grime(s, 160, 262)
    for i in range(6):
        s.ground(-3.3 + i * 1.2, 186.4, -2.68 + i * 1.2, 189.2, "white", z=.006, shadow=False)
    beacon(s, -3.9, 186)
    for y in (192.6, 207.4):
        for i in range(7):
            s.ground(-3.4 + i, y, -2.8 + i, y + .16, "white", z=.006, shadow=False)
    for x in range(-60, 60, 4):
        if abs(x) > 4:
            s.ground(x, 199.94, x + 2, 200.06, "white", z=.006, shadow=False)
    lamp(s, -3.9, 212, 1)
    lamp(s, 3.9, 224, -1)
    return Shot(s)


@place(63)
def g63():
    s = outdoor((5.4, 231.4, 1.75), 311, 138, 40, 136, shade_step=0, sun_step=2)
    grime(s, 205, 290)
    with west(s, 236.2, -1.0):
        lorry(s, L=8.4)
    lamp(s, -3.9, 249, 1)
    return Shot(s)


TELEPHONE = "aaa.aa.a..aa.aa..a.a.aaa.aaa.aa/.a..a..a..a..a.a.a.a.a.a.a.a.a./.a..aa.a..aa.aa..aaa.a.a.a.a.aa/.a..a..a..a..a...a.a.a.a.a.a.a./.a..aa.aa.aa.a...a.a.aaa.a.a.aa"


def kiosk(px, x, y):
    """The red telephone box from the front, 35 x 66 pixels. x: its left edge. y: the ground."""
    r = px.rect
    r(x - 2, y - 2, x + 36, y, "223")
    r(x, y - 61, x + 34, y - 2, "100")
    r(x + 1, y - 60, x + 33, y - 3, "500")
    r(x + 1, y - 60, x + 2, y - 3, "611")
    r(x + 32, y - 60, x + 33, y - 3, "300")
    r(x + 2, y - 62, x + 32, y - 61, "300")                        # the domed roof
    r(x + 5, y - 64, x + 29, y - 63, "500")
    r(x + 9, y - 65, x + 25, y - 65, "611")
    r(x + 1, y - 59, x + 33, y - 51, "776")                        # the word over the door
    px.grid(x + 2, y - 57, TELEPHONE, {"a": "100"})
    r(x + 1, y - 50, x + 33, y - 50, "300")
    r(x + 4, y - 48, x + 30, y - 8, "200")
    for j in range(4):                                             # four rows of three panes, the light on inside
        for i in range(3):
            a, b = x + 5 + i * 9, y - 47 + j * 10
            r(a, b, a + 7, b + 8, "775")
            r(a, b, a + 7, b + 2, "777")
            px.line(a + 1, b + 7, a + 3, b + 5, "763")
    r(x + 31, y - 28, x + 31, y - 25, "763")


@place(73)
def g73():
    """Looks east over the road: two blocks of old houses on the left with a gap between them, the phone box on the right."""
    s = outdoor((-7.4, 280, 1.7), 90, 146, 41, 128)
    s.ground(-12, 200, 3.5, 360, "tar")
    for i in range(-10, 12):
        s.ground(1.1, 280 + i * 2.6, 1.32, 281.4 + i * 2.6, "white", z=.006, shadow=False)
    s.box(3.5, 200, 0, 3.7, 360, .14, "concrete")
    s.ground(3.7, 200, 6.4, 360, "path", z=.13, face=flags(2.7, 160))
    s.ground(6.4, 200, 120, 360, "grass", z=.1)
    for y0, w, sd, br in ((298.6, 10, 94, 0), (286.4, 9, 91, 2)):
        with s.push(8.4, y0, .1, 90):
            f = house_front("dbrick", 5, 6.0, sd, br, not br)
            g = Front(w, 6.0)
            g.bricks("dbrick", box=(5, 0, w, 6))
            g.marks += f.marks
            g.window(6.2, .95, 1.75, 1.6, "sash", lintel="stone", curtain="cream", lit=br == 2)
            g.window(6.4, 3.55, 1.25, 1.5, "sash", lintel="stone", curtain="red")
            building(s, w, 7, 6.0, "dbrick", g, wallmarks("dbrick", 7, 6.0), "slate", 2.2)
            chimney(s, w - .6, 3.5, 8.2, "dbrick", 3)
    s.sprite((30, 262, .1), bare(7.5, 4))
    lamp(s, 4.1, 286.9, -1)
    tufts(s, 6.8, 262, 16, 280, 26, "grass", 5, .1)
    return Shot(s, lambda px: kiosk(px, 197, 65))


@place(83)
def g83():
    s = outdoor((.8, 309, 1.75), 356, 150, 38, 128)
    grime(s, 300, 440)
    ys = (330, 345, 362, 392, 425)
    for y, y2 in zip(ys, ys[1:]):
        pole(s, 7.4, y, 7, to=[(7.4, y2, 6.6)])
    s.sprite((-9.2, 324, 0), bare(8.5, 1))
    s.sprite((-15, 356, 0), bare(8, 3))
    s.sprite((14, 352, 0), bare(7.5, 5))
    tufts(s, -26, 314, -6.3, 350, 50, "dry", 2, .05)
    tufts(s, 6.3, 314, 26, 350, 44, "dry", 3, .05)
    with west(s, 330, -6.2):
        brickwall(s, 0, 9, 0, .9, "dbrick")
        brickwall(s, 11, 13, 0, .5, "dbrick", cope=False)
    with s.push(4.9, 317.4, .13, 356):
        s.quad((-1.15, 0, .7), (2.3, 0, 0), (0, 0, .56), "@777")
        for x in (-.8, .8):
            s.bar((x, .05, 0), (x, .05, .7), "iron+2", .1)
    lamp(s, -3.9, 327, 1, on=False)

    def words(px):
        x, y, k = px.at((4.9, 317.4, 1.11))
        px.text(x, round(y) - 2, "GRIME ST", "001", small=True, centre=True)
    return Shot(s, words)


@place(93)
def g93():
    """Looks north up the last of the road: the sun goes down at its end, the barrier is across it, the sign stands on the right."""
    s = outdoor((0, 354.8, 1.7), 0, 122, 37, 116, sky=Sky("west", town=0, hills=.45, sun_at=(0, 4.0, 21, "751")), sun=heading(-24, 18), shade_step=0)
    grime(s, 340, 367)
    s.ground(-6, 367, 6, 460, "dry", z=.02)
    s.ground(-3.5, 367, 3.5, 460, "tar", z=.03)
    for i in range(20):
        s.ground(-.07, 356 + i * 4, .07, 358.4 + i * 4, "white", z=.04, shadow=False)
    n = 20                                                        # the hill on the right
    s.poly([(8, 420, -1), (80, 420, -1)] + [(80 - 72 * i / n, 420, 11.5 * max(0, math.sin(math.pi * (.5 + .5 * i / n))) ** .8) for i in range(n + 1)], "dry-1", shadow=False, lit=False)
    tufts(s, -30, 361, -6.4, 390, 44, "dry", 2, .05)
    tufts(s, 6.4, 366, 26, 390, 30, "dry", 6)
    y = 363.6
    s.cyl((-4.7, y, 0), (-4.7, y, 1.75), .3, "iron+1", line=True)  # the post on the left
    s.ball((-4.7, y, 1.75), (.3, .3, .2), "iron+2")
    b = Front(9.4, .36)
    for i in range(0, 13, 2):
        b.rect(i * .72, 0, i * .72 + .72, .36, "red+1")
    s.box(-4.4, y - .1, 1.15, 5.0, y - .02, 1.51, "white+1", face=b)
    f = Front(2.9, 1.9)
    f.rect(0, 0, 2.9, 1.9, "@001")
    f.rect(.09, .09, 2.81, 1.81, "@776")
    with s.push(7.4, 362.6):
        signpost(s, 0, 0, 2.9, 1.9, 1.0, "@776", f, post="wood-1")
        s.bar((-1.5, .1, .02), (1.5, .1, .02), "wood-1", .08)

    def words(px):
        for i, t in enumerate(("NONE", "SHALL", "PASS")):
            x, y, k = px.at((7.4, 362.6, 2.52 - .6 * i))
            px.text(x, round(y) - 3, t, "100", centre=True)
    return Shot(s, words)
