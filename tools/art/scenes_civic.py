"""Shops, side streets and civic buildings: 24, 34, 35, 36, 42, 44 to 52, 54 to 56, 59 to 61, 64."""
import math

import numpy as np

from palette import colour, lighter
from people import fan
from pix import tidy
from places import Shot, place
from plants import *
from rooms import *
from scenes_grime import outdoor
from sky import SUN, Sky
from town import *


def view(yaw, x=0.0, y=0.0, z=1.7, f=150, horizon=38, cx=128, turn=0, **k):
    """An outdoor scene in a frame that is turned to the view: x to the right, y away."""
    s = outdoor((0, 0, z), yaw + turn, f, horizon, cx, **k)
    s.frame = (0., 0., 0., float(yaw), 1.)
    s.look_from(x, y, z)
    return s


def flag_path(s, x0, y0, x1, y1, z=.13):
    s.ground(x0, y0, x1, y1, "path", z=z, face=flags(x1 - x0, y1 - y0))


def cross_road(s, y0, y1, half=60, seed=0, dash=True):
    """A road that crosses the view, with its white line."""
    s.ground(-half, y0, half, y1, "tar")
    m = (y0 + y1) / 2
    if dash:
        for i in range(-half // 4, half // 4):
            s.ground(i * 4 + .6, m - .06, i * 4 + 2.6, m + .06, "white", z=.005, shadow=False)
    for i in range(-5, 6):
        x = i * 5.3 + seed
        s.poly([(x, y0 + (y1 - y0) * .2, .004), (x + 1.6, y0 + (y1 - y0) * .22, .004), (x + 1.4, y0 + (y1 - y0) * .36, .004), (x + .1, y0 + (y1 - y0) * .33, .004)], "tar-1", shadow=False)
    s.box(-half, y1, 0, half, y1 + .18, .14, "concrete")


@place(24)
def bookshop():
    """Inside, looking west: shelves to the ceiling, the counter."""
    s = indoors(270, 98, 30, sky=None)
    W, D, Hh = 6.0, 4.0, 2.7
    room(s, W, D, Hh, "olive", "wood-1", "cream", "wood", floormarks=boards("wood-1"), cornice=False)
    for i, x in enumerate((.05, 1.55, 3.05, 4.55)):
        bookcase(s, x, D, 1.4, 2.35, seed=i + 2, shelves=6)
    bookcase(s, .02, 1.0, 1.3, 2.35, -90, seed=8, shelves=6)
    bookcase(s, .02, 2.3, 1.3, 2.35, -90, seed=9, shelves=6)
    bookcase(s, W - .02, 3.6, 1.3, 2.35, 90, seed=11, shelves=6)
    bookcase(s, W - .02, 2.3, 1.3, 2.35, 90, seed=12, shelves=6)
    f = Front(1.9, .92)                                         # the counter
    for i in range(3):
        f.rect(.08 + i * .6, .1, .6 + i * .6, .78, "wood-2")
        f.line([(.08 + i * .6, .1), (.6 + i * .6, .1)], "wood+1")
    s.box(3.4, 2.1, 0, 5.3, 2.65, .92, "wood", face=f, line=True)
    s.box(3.32, 2.02, .92, 5.38, 2.72, .98, "wood+1", line=True)
    s.look_from(3.0, -.7, 1.6)
    pendant(s, 2.6, 1.7, Hh, .35, 3.4, "cream")
    return Shot(s)


@place(34)
def alley():
    """Looks west down Cut Throat Alley: high walls of blackened brick, a barred window, one lamp,
    a slit of evening at the end."""
    s = view(270, .1, 0, 1.6, 104, 41, side_step=-1, sun=None, sky=Sky("west", town=.8), base=-3, lamps=(.05, .3, 1.0, 2.6))
    w = 1.55

    def courses(f, c, y1):
        """Near us each course is a line and each brick has its joint."""
        for r in range(1, 14):
            f.line([(0, r * .3), (y1, r * .3)], lighter(c, -1))
        for r in range(14):
            for i in range(int(y1 / .8) + 1):
                y = i * .8 + (.4 if r % 2 else 0)
                if .9 < y < y1:
                    f.line([(y, r * .3), (y, r * .3 + .3)], lighter(c, -1))
    left, right = Front(30, 9), Front(30, 9)
    courses(left, "brick", 6.4)
    courses(right, "dbrick+1", 6.4)
    left.bricks("brick", .8, .3, (0, 0, 6.4, 3.9))
    right.bricks("dbrick+1", .8, .3, (0, 0, 6.4, 3.9))
    left.rect(1.45, .95, 2.75, 2.35, "stone-1")                        # the window, its light on, with bars
    left.rect(1.58, 1.08, 2.62, 2.22, "@752")
    left.rect(1.58, 1.08, 2.62, 1.5, "@641")
    for i in range(1, 5):
        left.rect(1.58 + i * .21 - .025, 1.08, 1.58 + i * .21 + .025, 2.22, "black")
    left.rect(1.58, 1.62, 2.62, 1.68, "black")
    left.pipe(3.5, 0, 9, "iron+1", .16)
    left.window(9.5, 3.2, 1.0, 1.4, "sash", "steel-1", lintel="stone-1", sill="stone-1")
    left.window(15, 3.2, 1.0, 1.4, "sash", "steel-1", lintel="stone-1", sill="stone-1")
    left.pipe(13.5, 0, 9)
    right.window(2.0, 1.2, 1.2, 1.3, "boarded", "stone-1", lintel="stone-1", sill="stone-1")
    right.pipe(4.4, 0, 9, "iron+1", .16)
    right.window(9.5, 3.2, 1.0, 1.4, "boarded", "steel-1", lintel="stone-1", sill="stone-1")
    right.pipe(7.2, 0, 9)
    for x, c, f, sd in ((-w, "brick", left, -1), (w, "dbrick+1", right, 0)):
        s.quad((x, 0, 0), (0, 30, 0), (0, 0, 9), c, f, step=sd)
        s.quad((x, 30, 0), (x * 10, 0, 0), (0, 0, 9), c)
    s.ground(-w, -2, w, 30, "path", face=flags(2 * w, 32, size=.75))
    s.ground(-.18, -2, .18, 30, "path-2", z=.005, shadow=False)
    s.ground(-60, 30, 60, 90, "dry", step=2)
    s.quad((-10, 33, 0), (20, 0, 0), (0, 0, 1.2), "dbrick", step=1)
    s.quad((-w + .02, 1.7, .012), (1.5, .5, 0), (0, 1.0, 0), "path+2", shadow=False)      # the window's light on the stones
    s.bar((-w, 8.0, 3.35), (-w + .7, 8.0, 3.5), "iron+1", .07)
    s.cyl((-w + .7, 8.0, 3.2), (-w + .7, 8.0, 3.45), .24, "iron+1", .08, shadow=False)
    s.ball((-w + .7, 8.0, 3.16), .12, "@775", shadow=False)
    s.light((-w + .75, 8.0, 3.0), 7.5, shadow=False)
    s.light((-.6, 1.6, 2.0), 1.7, shadow=False)
    s.light((0, .4, 3.6), 1.6, shadow=False)
    s.light((0, 31, 3), 14, shadow=False)

    def shape(px):                                                    # the dark shape at the foot of the picture, plain
        px.poly([(118, 72), (119, 66), (122, 60), (126, 56), (128, 51), (131, 49), (133, 50), (135, 54), (136, 60), (136, 72)], "001")
    return Shot(s, shape)


def floodlight(s, x, y, h=17):
    """A football ground's lamp tower."""
    c = "steel"
    for a in (-.9, .9):
        s.bar((x + a, y, 0), (x + a * .35, y, h), c, .16)
    n = 7
    for i in range(n):
        z0, z1 = h * i / n, h * (i + 1) / n
        a0, a1 = .9 - .55 * i / n, .9 - .55 * (i + 1) / n
        s.bar((x - a0, y, z0), (x + a1, y, z1), c, .05)
    s.box(x - 1.9, y - .1, h, x + 1.9, y + .15, h + 2.3, "iron+2")
    for i in range(4):
        for j in range(2):
            s.box(x - 1.65 + i * .88, y - .2, h + .25 + j * 1.05, x - 1.0 + i * .88, y - .1, h + .95 + j * 1.05, "@776")


def stand(s, x, y, w=34, yaw=0):
    """The back of a football stand."""
    with s.push(x, y, 0, yaw):
        f = Front(w, 7)
        for i in range(int(w / .8)):
            f.line([(i * .8, 0), (i * .8, 7)], "blue-1")
        f.rect(0, 5.6, w, 6.4, "white+1")
        s.box(0, 0, 0, w, 9, 7, "blue", face=f)
        s.quad((-.8, -1.4, 7.0), (w + 1.6, 0, 0), (0, 11, 2.6), "steel")
        s.quad((-.8, -1.42, 6.6), (w + 1.6, 0, 0), (0, 0, .5), "steel+1")


@place(35)
def ground_edge():
    """Looks west: the wall of Scarthorpe F.C., the stand and the lights behind it."""
    s = view(270, 4.2, 0, 1.7, 142, 44, shade_step=0, sky=Sky("west", town=.7), turn=0)
    s.ground(-90, -5, 90, 120, "dry")
    ribbon(s, [(-3.0, 3, 2.6), (-2.4, 7, 2.6), (-1.0, 12, 2.6), (2.0, 20, 2.6), (8, 32, 2.6), (20, 52, 3)], "sand", "sand-2")
    for x0, x1, y, h in ((-34, 6, 56, 6.4), (-16, 26, 64, 7.4)):      # low hills
        s.poly([(x0, y, 0), (x1, y, 0)] + [(x1 - (x1 - x0) * i / 18, y, h * max(0, math.sin(math.pi * i / 18)) ** .9) for i in range(19)], "dry-1" if x0 < -20 else "dry", shadow=False, lit=False)
    broken_wall(s, 1.8, 16.2, 11.5, 3.1, seed=5)
    s.quad((3.0, 11.46, .7), (11.0, 0, 0), (0, 0, 1.8), "blue-1")
    stand(s, 3, 26, 40)
    floodlight(s, 0, 24, 13)
    floodlight(s, -13, 62, 17)
    floodlight(s, 14, 62, 17)
    s.sprite((-7.5, 17, 0), bare(6.5, 5, "bark", 1))
    tufts(s, -14, 5, -2, 26, 26, "dry", 4)
    tufts(s, 1, 6, 12, 11, 14, "dry", 7)

    def name(px):
        x, y, k = px.at(s.pt((8.5, 11.5, 1.62)))
        px.text(x, round(y) - 8, "SCARTHORPE", "777", centre=True)
        px.text(x, round(y), "F.C.", "763", centre=True)
    return Shot(s, name)


@place(36)
def fan_waits():
    """At the football ground, looking west: the fan stands in the way."""
    s = view(270, 0, 0, 1.55, 130, 34, shade_step=0, sky=Sky("west", town=.7))
    s.ground(-90, -5, 90, 120, "dry")
    s.ground(-2.4, -5, 2.6, 60, "path", z=.02, face=flags(5, 65, size=1.0))
    f = wallmarks("brick", 30, 3.6)
    s.quad((2.9, 1, 0), (0, 30, 0), (0, 0, 3.6), "brick", f)
    s.box(2.85, 1, 3.6, 3.3, 31, 3.78, "stone")
    g = Front(14, 4.6)
    g.bricks("brick")
    for i in range(4):
        x = 1.2 + i * 2.6
        g.rect(x - .15, 0, x + 1.35, 2.7, "stone")
        g.rect(x, 0, x + 1.2, 2.5, "blue-2")
        for q in range(4):
            g.rect(x, .35 + q * .5, x + 1.2, .45 + q * .5, "steel")
        g.rect(x + .35, 2.76, x + .85, 3.1, "white+1")
    g.rect(0, 3.5, 14, 3.7, "stone")
    g.rect(0, 3.42, 14, 3.5, "brick-2")
    for i in range(6):
        g.rect(.7 + i * 2.2, 3.85, 1.7 + i * 2.2, 4.25, "glass+1")
    s.quad((-11.5, 19, 0), (14, 0, 0), (0, 0, 4.6), "brick", g)
    s.box(-11.6, 18.9, 4.6, 2.6, 19.4, 4.8, "stone")
    stand(s, -14, 25, 30)
    floodlight(s, -10.5, 23, 11)
    with s.push(-6, 8.4):                                          # a heap of bricks and rubble
        for i, (x, y, z, a) in enumerate(((0, 0, 0, 10), (.6, .2, 0, 50), (-.6, .1, 0, 80), (.2, -.4, 0, 30), (-.3, -.3, 0, 140), (.1, .1, .22, 60), (.5, .1, .22, 120), (-.3, .1, .22, 15), (.1, 0, .44, 95), (1.2, 0, 0, 70), (-1.2, -.1, 0, 20))):
            with s.push(x, y, z, a):
                s.box(-.24, -.13, 0, .24, .13, .22, ("brick", "brick+1", "dbrick", "stone")[i % 4], line=True)
    tufts(s, -14, 5, -2.8, 18, 26, "dry", 9)

    def by_hand(px):
        # big painted letters on the wall at the right, larger as they come nearer
        def glyph(rows, y0, y1, z0, z1):
            for a, b in rows:
                p, q = [px.at(s.pt((2.89, y1 + (y0 - y1) * u, z0 + (z1 - z0) * v))) for u, v in (a, b)]
                px.line(p[0], p[1], q[0], q[1], "777", 2)
        R = [((0, 0), (0, 1)), ((0, 1), (1, .85)), ((1, .85), (0, .5)), ((0, .5), (1, 0))]
        U = [((0, 1), (0, .1)), ((0, .1), (1, 0)), ((1, 0), (1, 1))]
        Lx = [((0, 1), (0, 0)), ((0, 0), (1, 0))]
        E = [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((0, .5), (.8, .5)), ((0, 0), (1, 0))]
        Ox = [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (0, 0))]
        K = [((0, 0), (0, 1)), ((0, .5), (1, 1)), ((0, .5), (1, 0))]
        ys = [9.6, 7.9, 6.6, 5.6]
        for g_, a in zip((R, U, Lx, E), ys):
            glyph(g_, a - .22 * a * .55, a, 1.7, 2.9)
        for g_, a in zip((Ox, K), (6.6, 5.2)):
            glyph(g_, a - .8, a, .5, 1.45)
        fan(px, 118, 70)
    return Shot(s, by_hand)


@place(42)
def yellow_wall():
    """Looks south-east at a long dull yellow wall; the street turns north beside it."""
    s = view(140, 0, 0, 1.7, 126, 45, shade_step=0, sky=Sky("south", town=.8), turn=0)
    flag_path(s, -40, 7.2, 40, 10.5)
    cross_road(s, 0, 7.0, 60, 2)
    f = Front(60, 3.7)
    f.bricks("ybrick", .5, .22)
    f.rect(0, 0, 60, .35, "ybrick-2")
    for i in range(12):                                             # flat piers
        x = i * 5 + 1.2
        f.rect(x, 0, x + .8, 3.7, "ybrick+1")
        f.rect(x + .68, 0, x + .8, 3.7, "ybrick-1")
    for x, d in ((22.6, 1.5), (22.95, 2.3), (23.3, 1.1), (33.0, 1.9), (33.4, 1.3), (36.8, 2.1), (37.1, 1.2)):      # rust runs down
        f.rect(x, 3.7 - d, x + .18, 3.7, "ybrick-1")
    f.poly([(28.3, 1.1), (30.0, 1.3), (30.2, 2.3), (29.1, 2.7), (28.1, 2.1)], "stone")          # old plaster, fallen
    f.poly([(28.6, 1.3), (29.8, 1.5), (29.9, 2.2), (29.1, 2.45), (28.5, 2.0)], "brick")
    s.quad((-30, 10.5, 0), (60, 0, 0), (0, 0, 3.7), "ybrick", f)
    s.box(-30, 10.4, 3.7, 30, 10.9, 3.9, "stone")
    for i in range(60):                                             # broken glass along the top
        x = -9 + i * .31
        s.tri((x, 10.6, 3.9), (x + .2, 10.6, 3.9), (x + (.05 if i % 2 else .16), 10.6, 4.14), "@365" if i % 3 else "@577", shadow=False)
    lamp(s, -4.4, 7.8, 1)
    s.sprite((3.4, 10.2, .1), bush(1.7, 1.2, 4, "leaf", 1))
    s.sprite((-7.5, 10.2, .1), bush(1.3, .8, 7, "leaf", 1))
    building_far = [(-26, 26, 14, 6.4), (-9, 30, 12, 7.2), (6, 27, 16, 6.2)]
    for i, (x, y, w, h) in enumerate(building_far):
        with s.push(x, y):
            building(s, w, 8, h, "dbrick" if i % 2 else "brick", works_front("brick", w, h, i, far=True), rise=2.4)
            chimney(s, w - 1, 4, h + 2.4, "brick", 3)
    return Shot(s)


@place(44)
def servicetill():
    """Close to the machine in the side wall of the bank."""
    s = view(180, 0, 0, 1.45, 150, 34, shade_step=0, sun=None, sky=None, base=0)
    s.levels = (9e9,)
    f = Front(9, 4)
    for r in range(9):
        f.line([(0, r * .5), (9, r * .5)], "stone-1")
        for i in range(9):
            x = i * 1.1 + (.55 if r % 2 else 0)
            f.line([(x, r * .5), (x, r * .5 + .5)], "stone-1")
    f.courses(BLOCKS, {"d": "stone-1", "l": "stone+1"}, 1.1, .5, None, (3, 2))
    s.quad((-4.5, 2.6, -.4), (9, 0, 0), (0, 0, 4), "stone", f)

    def machine(px):
        r, t = px.rect, px.text
        r(56, 1, 199, 71, "112")                                   # the steel surround
        r(58, 2, 197, 71, "455")
        r(58, 2, 197, 3, "677")
        r(58, 2, 59, 71, "566")
        r(196, 4, 197, 71, "233")
        r(62, 5, 193, 17, "013")                                   # the name
        t(128, 8, "SERVICETILL", "763", centre=True)
        r(62, 21, 139, 55, "122")                                  # the screen, set back
        r(64, 23, 137, 53, "010")
        r(66, 25, 135, 51, "021")
        t(101, 28, "PLEASE INSERT", "263", small=True, centre=True)
        t(101, 35, "YOUR CARD", "263", small=True, centre=True)
        r(80, 45, 121, 47, "131")
        r(82, 46, 119, 46, "263")
        px.poly([(66, 25), (78, 25), (66, 37)], "132")
        for i, x in enumerate((69, 88, 107, 126)):                 # keys under the screen
            r(x, 58, x + 7, 61, "233")
            r(x, 58, x + 7, 59, "677")
        r(145, 21, 192, 31, "233")                                 # the card slot with its light
        r(147, 23, 190, 29, "344")
        r(152, 26, 178, 27, "000")
        r(183, 25, 186, 27, "270")
        r(145, 35, 192, 66, "122")                                 # the keypad
        r(146, 36, 191, 65, "344")
        k = "123456789"
        for j in range(4):
            for i in range(3):
                x, y = 149 + i * 14, 38 + j * 7
                r(x, y, x + 10, y + 5, "112")
                c = "677" if j < 3 else ("600", "677", "142")[i]
                r(x, y, x + 9, y + 4, c)
                if j < 3 or i == 1:
                    px.text(x + 3 + (i == 0 and j == 0), y, k[j * 3 + i] if j < 3 else "0", "001", small=True)
        r(66, 65, 137, 71, "001")                                  # the drawer for the notes
        r(68, 66, 135, 67, "233")
        for x in (60, 194):
            for y in (6, 68):
                r(x, y, x + 1, y + 1, "233")
        r(206, 14, 243, 40, "012")                                 # the bank's plate
        r(207, 15, 242, 39, "013")
        t(225, 18, "GRABIT", "763", small=True, centre=True)
        t(225, 25, "AND RUNS", "763", small=True, centre=True)
        t(225, 32, "BANK", "763", small=True, centre=True)
    return Shot(s, machine)


@place(45)
def poster():
    """Amputation Road, looking south at the wall with the poster for the match."""
    s = view(185, 0, 0, 1.7, 150, 40, shade_step=0, sky=Sky("south", town=.8))
    cross_road(s, 0, 5.2, 60, 1)
    flag_path(s, -40, 5.4, 40, 8.0)
    f = Front(50, 3.9)
    f.bricks("brick", .5, .22)
    f.rect(0, 0, 50, .4, "dbrick")
    s.quad((-25, 8, 0), (50, 0, 0), (0, 0, 3.9), "brick", f)
    s.box(-25, 7.9, 3.9, 25, 8.4, 4.1, "stone")
    for x in (-8.6, 9.2):
        s.box(x, 7.7, 0, x + .8, 8.0, 4.3, "brick+1")
        s.box(x - .1, 7.6, 4.3, x + .9, 8.1, 4.5, "stone")
    for i in range(5):
        with s.push(-34 + i * 15, 26):
            terrace(s, 2, "brick", w=6, h=6, seed=i * 3 + 100)
    lamp(s, 6.6, 6.0, -1)

    def sheet(px):
        w, l, d = "776", "777", "554"
        x, y = 88, 4                                                # 80 x 54, its edges torn
        px.poly([(x + 1, y + 2), (x + 20, y), (x + 41, y + 2), (x + 79, y), (x + 80, y + 14), (x + 78, y + 17), (x + 80, y + 31), (x + 79, y + 44), (x + 70, y + 46), (x + 66, y + 54), (x + 44, y + 52), (x + 24, y + 54), (x + 2, y + 53), (x, y + 36), (x + 3, y + 33), (x, y + 28)], "111")
        px.poly([(x, y + 1), (x + 20, y - 1), (x + 41, y + 1), (x + 78, y - 1), (x + 79, y + 13), (x + 77, y + 16), (x + 79, y + 30), (x + 78, y + 43), (x + 69, y + 45), (x + 65, y + 53), (x + 43, y + 51), (x + 23, y + 53), (x + 1, y + 52), (x - 1, y + 35), (x + 2, y + 32), (x - 1, y + 27)], w)
        px.poly([(x + 78, y - 1), (x + 66, y), (x + 75, y + 9), (x + 79, y + 11)], d)          # a corner hangs down
        px.poly([(x + 66, y), (x + 75, y + 9), (x + 64, y + 9)], "665")
        px.poly([(x + 1, y + 52), (x + 13, y + 52.5), (x - .5, y + 40)], d)
        px.text(x + 34, y + 3, "BIG GAME", "500", centre=True)
        px.rect(x + 5, y + 12, x + 61, y + 12, "500")
        px.text(x + 39, y + 15, "SCARTHORPE", "013", centre=True)
        px.text(x + 39, y + 23, "V", "001", centre=True)
        px.text(x + 39, y + 31, "VICTIMS F.C.", "013", centre=True)
        px.text(x + 30, y + 42, "TODAY", "500", centre=True)
        px.oval(x + 57, y + 45.5, 4.4, 4.4, "001")
        px.oval(x + 57, y + 45.5, 3.4, 3.4, "777")
        px.rect(x + 56, y + 44, x + 57, y + 46, "001")
    return Shot(s, sheet)


HILLS = ((-46, 40, 96, 7.6, "dry-1"), (34, 44, 84, 9.4, "dry-1"), (-8, 36, 60, 6.0, "dry"), (62, 34, 60, 6.6, "dry"))


def country_road(s, hills=HILLS, dash="white"):
    """Amputation Road out of town: it runs across the view, low hills behind it, a white line along it."""
    s.ground(-300, -4, 300, 300, "dry")
    for x, y, w, h, c in hills:
        n = 26
        s.poly([(x - w / 2, y, -.5), (x + w / 2, y, -.5)] + [(x + w * (.5 - i / n), y, h * max(0, math.sin(math.pi * i / n)) ** .9) for i in range(n + 1)], c, shadow=False, lit=False)
    s.ground(-300, 2.6, 300, 9.4, "tar", z=.02)
    for i in range(-14, 15):
        s.ground(i * 2.6, 6.0, i * 2.6 + 1.5, 6.2, dash, z=.03, shadow=False)
    s.box(-300, 9.4, 0, 300, 9.62, .16, "concrete+2")
    for x, y in ((-7.4, 4.2), (-2.2, 7.6), (3.8, 4.4), (8.8, 7.4)):
        s.poly([(x, y, .025), (x + 1.7, y + .1, .025), (x + 1.5, y + .8, .025), (x + .2, y + .7, .025)], "tar-1", shadow=False)


@place(46)
def parked_car():
    """Amputation Road, looking north: a car stands on the left of the road, open hills behind."""
    s = view(0, 0, 0, 1.7, 142, 30, shade_step=0, sky=Sky("north", town=.7, hills=.8))
    country_road(s)
    with s.push(-5.6, 7.0):
        car(s, "orange")
    s.sprite((19, 26, 0), bare(6.4, 2))
    tufts(s, -14, 10.2, 16, 26, 44, "dry", 3)
    return Shot(s)


@place(47)
def empty_road():
    """The same road with nothing on it, looking north. Two hills meet to the left of the middle."""
    s = view(0, 0, 0, 1.7, 142, 30, shade_step=0, sky=Sky("north", town=.5, hills=.5))
    country_road(s, ((-38, 40, 76, 9.6, "dry-1"), (34, 40, 84, 9.4, "dry-1"), (-34, 32, 60, 5.4, "dry"), (30, 32, 70, 5.8, "dry")))
    for i, x in enumerate((-26, -9, 8, 25)):                              # wires go west with the road
        pole(s, x, 17.0, 5.0, 90, to=[(x + 17, 17.0, 4.6)])
    tufts(s, -14, 10.2, 16, 26, 50, "dry", 7)
    return Shot(s)


@place(48)
def keep_tidy():
    """The same road, looking north at the sign, to the right of the middle, under the larger hill."""
    s = view(0, .3, 0, 1.7, 142, 32, shade_step=0, sky=Sky("north", town=.6, hills=.7))
    country_road(s, ((-40, 42, 90, 7.4, "dry-1"), (26, 38, 92, 11.6, "dry-1"), (-30, 32, 60, 4.6, "dry")))
    for x in (.2, 5.0):
        s.box(x - .09, 11.2, 0, x + .09, 11.38, 3.9, "wood")
    s.box(-1.0, 11.05, 1.35, 6.2, 11.2, 3.95, "@021")
    s.quad((-.86, 11.04, 1.47), (6.92, 0, 0), (0, 0, 2.36), "@142")
    tufts(s, -14, 10.2, 16, 26, 44, "dry", 4)

    def words(px):
        x, y, k = px.at(s.pt((2.6, 11.04, 2.65)))
        x, y = round(x), round(y)
        px.text(x + 12, y - 12, "KEEP", "777", centre=True)
        px.text(x + 12, y - 3, "BRITAIN", "777", centre=True)
        px.text(x + 12, y + 6, "TIDY", "774", centre=True)
        g2 = ".aaa......./.aaa......./.aaa......./..a......../.aaaaa...../aaaaaaaa.../aaaa..aa.b./aaaa....bbb/.aaa...bbbb/.aaa...b.b./.a.a...bbb./.a.a...b.b./.a.a...bbb./.a..a..b.b./aa..aa.bbb."
        px.rect(x - 41, y - 12, x - 28, y + 12, "142")
        px.grid(x - 40, y - 9, g2, {"a": "777", "b": "774"})
    return Shot(s, words)


def hospital_front():
    """Three floors of green panels and glass."""
    f = Front(34, 10.6)
    f.rect(0, 0, 34, 10.6, "mint")
    for fl in range(3):
        z = .5 + fl * 3.4
        f.rect(0, z + 1.0, 34, z + 2.7, "glass+1")
        for i in range(17):
            x = i * 2
            if (i * 5 + fl * 3) % 7 == 0:
                f.rect(x, z + 1.0, x + 2, z + 2.7, "@774")
            elif (i * 3 + fl) % 5 == 0:
                f.rect(x, z + 1.0, x + 2, z + 2.7, "glass+3")
            f.rect(x + .1, z - .1, x + 1.9, z + .85, "mint-1" if (i + fl) % 4 else "mint+1")
        for i in range(18):
            f.rect(i * 2 - .08, z - .3, i * 2 + .08, z + 2.9, "white+1")
        f.rect(0, z + 2.7, 34, z + 3.1, "white+1")
        f.rect(0, z + 1.85, 34, z + 1.95, "white+1")
    return f


@place(49)
def outside_hospital():
    """Looks south at the hospital across its lawn."""
    s = view(180, 0, 0, 1.7, 126, 48, shade_step=0, sky=Sky("south", town=.8), turn=-6)
    s.ground(-200, -5, 200, 200, "grass")
    s.ground(-60, -4, 60, 4.4, "tar")
    s.box(-60, 4.4, 0, 60, 4.6, .14, "concrete")
    flag_path(s, -60, 4.6, 60, 6.6)
    s.quad((-2.4, 6.6, .03), (4.8, 0, 0), (1.0, 17, 0), "path", flags(4.8, 17))
    s.quad((-34, 18, .02), (60, 0, 0), (0, 4.4, 0), "tar", shadow=False)
    with s.push(-15, 24):
        building(s, 34, 12, 10.6, "mint", hospital_front(), Front(1, 1), flat=True, coping="white")
        s.box(12.4, -3.4, 3.0, 19.8, 0, 3.5, "white+1", bottom=True)
        for x in (12.7, 19.5):
            s.box(x - .12, -3.2, 0, x + .12, -3.0, 3.0, "white")
        d = Front(6, 3)
        d.rect(0, 0, 6, 3, "@774")
        for i in range(5):
            d.rect(i * 1.5 - .06, 0, i * 1.5 + .06, 3, "white+1")
        d.rect(0, 2.2, 6, 2.32, "white+1")
        s.quad((13.1, -.05, 0), (6, 0, 0), (0, 0, 3), "@774", d)
        s.box(24, 3, 10.6, 29, 8, 12.4, "mint-1")
        s.box(5, 4, 10.6, 8, 7, 12.0, "white")
    s.box(2.6, 9.4, .5, 7.8, 9.55, 2.1, "@024")
    for x in (3.1, 7.3):
        s.bar((x, 9.5, 0), (x, 9.5, .5), "steel", .12)
    s.sprite((14.5, 15, 0), leafy(7.6, 8, "leaf", 1))
    s.sprite((-14.5, 14, 0), leafy(7.6, 9, "leaf", 1))
    tufts(s, -14, 7, 14, 17, 24, "grass", 2)

    def words(px):
        x, y, k = px.at(s.pt((5.2, 9.4, 1.3)))
        px.text(x, round(y) - 3, "HOSPITAL", "777", centre=True)
    return Shot(s, words)


def hill_shape(s, cx, y, w, h, c, z0=0.0):
    """A round hill as a set of flat bands of land, each one step different."""
    n = 28
    pts = [(cx + w * (i / n - .5), y, z0 + h * math.sin(math.pi * i / n) ** 1.25) for i in range(n + 1)]
    s.poly([(cx - w / 2, y, z0 - 1)] + pts + [(cx + w / 2, y, z0 - 1)], c, shadow=False, lit=False)


@place(50)
def hill_foot():
    """Looks west at the hill: the path winds up it to the top."""
    s = view(270, 0, 0, 1.7, 142, 60, shade_step=0, sun_step=0, side_step=0, sky=Sky("west", town=.6))
    s.ground(-200, -5, 200, 300, "grass")

    def hill(px):
        yb = 63

        def top(x):                                                  # the line of the hill
            u = (x - 134) / 118
            return 11 + 52 * (abs(u) ** 1.9 if abs(u) < 1 else 1)
        for x in range(256):
            t = top(x)
            for y in range(max(0, round(t)), yb + 9):
                d = y - t
                c = "573" if d < 1 else "463"
                if d >= 3 + 3 * math.sin(x / 19):
                    c = "352"
                if d > 15 + 4 * math.sin(x / 23 + 1) and x > 96 + d * .6:
                    c = "241"
                if x > 176 + 5 * math.sin(y / 5) - (y - 20) * .2 and d > 5:
                    c = "241"
                if y > yb + 2 + 1.5 * math.sin(x / 26):
                    c = "352"
                px.put(x, y, c)
        for x0, y0, w in ((40, 46, 16), (70, 33, 13), (92, 50, 18), (150, 40, 16), (186, 52, 20), (170, 27, 10), (112, 26, 11), (22, 60, 15)):      # folds in the land
            for i in range(w):
                y = y0 + round(2 * math.sin(i / w * 3.1))
                if y > top(x0 + i) + 3:
                    px.put(x0 + i, y, "241" if x0 < 150 else "131")
        P = [(118, 72, 15), (112, 66, 11), (126, 60, 8), (160, 55, 6), (176, 49, 5), (158, 43, 4), (124, 39, 3.6), (106, 34, 3), (118, 29, 2.4), (138, 25, 2), (142, 20, 1.6), (136, 15, 1.3), (134, 12, 1.2)]
        q = []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for k in range(30):
                t = k / 30
                q.append([.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3) for a, b, d, e in zip(p0, p1, p2, p3)])
        for edge in (1, 0):
            for x, y, w in q[::1]:
                r = w / 2 + (.9 if edge and w > 2.2 else 0)
                for a in range(int(x - r), int(x + r) + 1):
                    px.put(a, y, "332" if edge else "664")
                    if w > 5:
                        px.put(a, y + 1, "332" if edge else "664")
        px.q = tidy(px.q)
        a, fx, fy = bare(9, 1, "bark", 1)(4.6)
        for j, i in zip(*np.nonzero(a >= 0)):
            px.put(int(56 - fx) + i, int(66 - fy) + j, int(a[j, i]))
        for x, y in ((30, 68), (78, 69), (150, 68), (196, 67), (222, 69), (240, 64), (12, 66), (92, 62)):
            px.grid(x, y - 3, "b...a/ab.a./.aba.", {"a": "573", "b": "131"})
    return Shot(s, hill)


@place(51)
def town_hall():
    """The Town Hall, large, in the last light: two wings with hipped roofs, each with a small door, the middle part between
    them with the great door and a row of chimneys. The sun is red on the right; the path bends away to the left."""
    s = view(90, 0, 0, 1.7, 116, 50, shade_step=0, sky=Sky("west", town=.0, hills=.6, clouds=False, sun_at=(132, 14.5, 7.5, "500")))
    s.ground(-200, -5, 200, 200, "grass")
    s.ground(-200, 40, 200, 200, "grass-1", z=.01, shadow=False)
    ribbon(s, [(-9.5, 4, 3.0), (-7.4, 7, 3.0), (-3.4, 12, 3.0), (-.6, 17, 3.0), (0, 22, 3.0)], "sand", "sand-2", .04)

    def wall(w, h, xs, door, big=False):
        f = Front(w, h)
        for r in range(1, int(h / .5) + 1):
            f.line([(0, r * .5), (w, r * .5)], "sand-1")
        f.rect(0, 0, w, .7, "stone-1")
        for i, x in enumerate(xs):
            for z in (1.2, 4.6):
                if z < 2 and door - 1.6 < x < door + 1.0 + big:
                    continue
                f.rect(x - .15, z - .15, x + 1.45, z + 1.95, "sand+2")
                f.rect(x, z, x + 1.3, z + 1.8, "@763" if (i * 3 + int(z)) % 5 == 1 else "glass+1")
                f.rect(x + .6, z, x + .7, z + 1.8, "sand+1")
                f.rect(x, z + .85, x + 1.3, z + .95, "sand+1")
        f.rect(0, 3.7, w, 3.95, "sand+2")
        f.rect(0, h - .5, w, h, "sand+2")
        f.rect(0, h - .6, w, h - .5, "sand-2")
        if big:
            f.arch(door - 1.9, 0, door + 1.9, 4.5, "sand+2", .5)
            f.arch(door - 1.5, 0, door + 1.5, 4.1, "wood-1", .5)
            f.rect(door - .05, 0, door + .05, 4.0, "wood-3")
            for q in (-1.25, .25):
                f.rect(door + q, .4, door + q + 1.0, 1.6, "wood")
                f.rect(door + q, 1.8, door + q + 1.0, 2.6, "wood")
            f.rect(door - .35, 1.65, door - .15, 1.85, "@763")
            f.rect(door + .15, 1.65, door + .35, 1.85, "@763")
        else:
            f.arch(door - .8, 0, door + .8, 2.7, "sand+2", .55)
            f.arch(door - .55, 0, door + .55, 2.4, "wood", .55)
        return f

    def hipped(x0, x1, y0, y1, h, rise):
        i = 2.6
        a, b = (x0 - .3, y0 - .3, h), (x1 + .3, y0 - .3, h)
        c, d = (x1 + .3, y1 + .3, h), (x0 - .3, y1 + .3, h)
        p, q, r, t = (x0 + i, y0 + i, h + rise), (x1 - i, y0 + i, h + rise), (x1 - i, y1 - i, h + rise), (x0 + i, y1 - i, h + rise)
        front = s.poly([a, b, q, p], "slate")
        for k in range(1, 5):
            z = k / 5
            front.marks.append(("line", [(z * i * 1.05, z * 3.7), (x1 - x0 + .6 - z * i * 1.05, z * 3.7)], "slate-1", 0))
        for u in (.3, .5, .7):
            front.marks.append(("line", [((x1 - x0 + .6) * u, 0), (i + (x1 - x0 - 2 * i) * u + .3, 3.8)], "slate-1", 0))
        s.poly([b, c, r, q], "slate", step=-1)
        s.poly([d, a, p, t], "slate", step=-1)
        s.poly([p, q, r, t], "slate+1")
    for x0, x1, m in ((-15, -5, 5.0), (5, 15, 5.0)):
        w = wall(10, 7.6, (.6, 2.5, 6.2, 8.1), m)
        s.box(x0, 22, 0, x1, 32, 7.6, "sand", face=w)
        hipped(x0, x1, 22, 32, 7.6, 2.9)
    s.box(-5, 23.2, 0, 5, 31, 6.9, "sand", face=wall(10, 6.9, (.5, 2.2, 6.5, 8.2), 5, True))
    s.box(-5.0, 23.1, 6.9, 5.0, 23.5, 7.2, "sand+2")
    s.box(-1.8, 25, 6.9, 1.8, 26.2, 8.9, "brick", line=False)                 # the chimneys, four in a row
    s.box(-1.95, 24.9, 8.9, 1.95, 26.3, 9.15, "brick-1")
    for i in range(4):
        s.cyl((-1.35 + i * .9, 25.6, 9.15), (-1.35 + i * .9, 25.6, 10.0), .24, "tile", shadow=False)
    for x in (-2.6, 2.6):
        park_lamp(s, x, 20.4, 3.0)
    tufts(s, -16, 7, 18, 20, 40, "grass", 5)
    return Shot(s)


@place(52)
def civic_street():
    """Civic Street, looking north-east: it comes from the far left in a long bend and leaves on the right. A fir tree stands
    on the left; the Town Hall shows far off."""
    s = view(50, 0, 0, 1.7, 146, 30, sky=Sky("east", town=.5, hills=.9))
    s.ground(-200, -5, 200, 300, "grass")
    s.ground(-200, 46, 200, 300, "grass-1", z=.01, shadow=False)
    p = [(-22, 60, 5.4), (-15.5, 40, 5.4), (-8.2, 24, 5.4), (-1.6, 14.6, 5.4), (5.4, 10.2, 5.4), (14, 8.2, 5.4), (30, 7.0, 5.4)]
    ribbon(s, p, "tar", "concrete+1", .03)
    ribbon(s, [(x, y, .16) for x, y, w in p], "white", None, .05)
    s.sprite((-6.9, 10.4, 0), conifer(6.4, 3, side=1))
    for i, (x, y) in enumerate(((-3.6, 23.5), (4.0, 16.5), (15.5, 13.8))):
        lamp(s, x, y, -1, 5)
    with s.push(20, 92):                                              # the Town Hall
        for x0, w, h in ((-14, 9, 7.6), (5, 9, 7.6), (-5, 10, 6.8)):
            f = Front(w, h)
            for i in range(3):
                for z in (1.4, 4.4):
                    f.rect(1.1 + i * w / 3.4, z, 2.5 + i * w / 3.4, z + 1.7, "@763" if (i + int(z)) % 3 == 0 else "glass+1")
            s.box(x0, 0, 0, x0 + w, 8, h, "sand+1", face=f)
            if w < 10:
                s.poly([(x0 - .3, -.2, h), (x0 + w + .3, -.2, h), (x0 + w - 2.4, 2.4, h + 3), (x0 + 2.4, 2.4, h + 3)], "slate")
        s.box(-1.8, 2, 6.8, 1.8, 3, 9.6, "brick")
    for x, y, h, sd in ((-1, 62, 9, 3), (6, 70, 10, 4), (42, 60, 11, 5), (50, 74, 11, 6)):
        s.sprite((x, y, 0), leafy(h, sd, "leaf", -1, shade=1))
    with s.push(3.6, 6.6, 0):
        s.quad((-1.2, 0, .55), (2.4, 0, 0), (0, 0, .5), "@777")
        for x in (-.85, .85):
            s.bar((x, .05, 0), (x, .05, .55), "iron+2", .1)
    tufts(s, -12, 6, -3, 18, 20, "grass", 2)
    tufts(s, -4, 28, 20, 44, 20, "grass", 5)

    def words(px):
        x, y, k = px.at(s.pt((3.6, 6.6, .8)))
        px.text(x, round(y) - 2, "CIVIC ST", "001", small=True, centre=True)
    return Shot(s, words)


@place(54)
def chip_shop():
    """Looks north at Alf's chip shop, lit and steamy."""
    s = view(0, 0, 0, 1.7, 150, 41, shade_step=0, sky=Sky("north", town=.9))
    cross_road(s, 0, 4.4, 60, 1)
    flag_path(s, -40, 4.6, 40, 8.4)
    f = Front(9.4, 6.2)
    f.bricks("brick")
    f.rect(0, 0, 9.4, 3.1, "sky")
    f.rect(0, 0, 9.4, .7, "sky-2")
    f.rect(.4, .75, 3.7, 2.85, "white+1")
    f.rect(.52, .87, 3.58, 2.75, "@774")
    f.rect(.52, .87, 3.58, 1.45, "@763")
    f.rect(.7, 1.45, 3.4, 1.75, "steel+1")                          # the range inside
    f.rect(.7, 1.7, 3.4, 1.8, "white+2")
    for x in (1.0, 2.4):
        f.rect(x, 1.8, x + .7, 1.98, "steel-1")
    f.rect(2.0, .87, 2.12, 2.75, "white+1")
    f.rect(4.0, 0, 5.5, 2.95, "white+1")
    f.door(4.15, .1, 1.2, 2.3, "red", None, glass=.6, lit=1, panels=1, letterbox=False)
    f.rect(4.15, 2.5, 5.35, 2.85, "@774")
    f.rect(5.8, .75, 9.0, 2.85, "white+1")                          # the second window
    f.rect(5.92, .87, 8.88, 2.75, "@774")
    f.rect(5.92, .87, 8.88, 1.45, "@763")
    f.rect(7.34, .87, 7.46, 2.75, "white+1")
    f.rect(0, 3.0, 9.4, 4.1, "red-1")
    f.rect(0, 4.0, 9.4, 4.12, "@774")
    f.rect(0, 2.98, 9.4, 3.1, "@774")
    f.text(4.7, 3.55, "ALF'S FISH 'N CHIPS", .56, "@774", "red-3")
    for x in (1.2, 4.0, 6.8):
        f.window(x, 4.6, 1.4, 1.4, "sash", lintel="stone", curtain="cream", lit=x == 4.0)
    with s.push(-4.7, 8.4):
        building(s, 9.4, 8, 6.2, "brick", f, rise=2.2)
        chimney(s, 8.8, 4, 8.4, "brick", 3)
    with s.push(-29.7, 8.4):
        terrace(s, 5, seed=31)
    with s.push(4.7, 8.4):
        terrace(s, 5, "dbrick", seed=44, boarded=(1,))
    lamp(s, -5.9, 5.2, 1)
    for x in (-3.9, -2.2, -.3, 1.6):
        s.quad((x, 6.0, .135), (1.5, 0, 0), (.2, 2.3, 0), "yellow+2", shadow=False)

    def cat(px):
        x, y, k = px.at(s.pt((-3.0, 8.4, 2.35)))                      # a fish painted on the glass
        px.grid(round(x) - 9, round(y) - 4, "....bbbbbb......./..bbbbbbbbbb...b/.bwbbbbbbbbbb.bb/bbbbbbcbbcbbbbbb/bbbbbcbbcbbcbbbb/.bbbbbbbbbbbb.bb/..bbbbbbbbbb...b/....bbbbbb.......", {"b": "235", "c": "346", "w": "777"})
    return Shot(s, cat)


@place(55)
def muck_alley():
    """Muck Alley, looking west over the road: a house with two windows on the left, a lower one in the middle with a step in
    its roof, a wire from there to the house on the right, and between those two the alley runs back into the dark."""
    s = view(270, 0, 0, 1.7, 142, 47, shade_step=0, sun_step=1, sky=Sky("west", town=.9))
    s.ground(-60, -4, 60, 11.4, "tar")
    s.box(-60, 11.4, 0, 60, 11.6, .14, "concrete")
    flag_path(s, -40, 11.6, 40, 13.6)
    s.ground(-60, 13.6, 60, 60, "path-1", z=.1)
    f = Front(7, 7.4)                                                   # the left house
    f.bricks("brick")
    f.rect(0, 0, 7, .35, "dbrick-1")
    for x, l in ((1.6, 1), (4.2, 0)):
        f.window(x, 4.0, 1.35, 1.35, "sash", lintel="stone-1", curtain="cream", lit=l)
    f.door(2.9, .1, .95, 2.05, "green", "stone-1")
    f.pipe(.5, 0, 7.4)
    with s.push(-13.6, 13.7):
        building(s, 7, 9, 7.4, "brick", f, wallmarks("brick", 9, 7.4), rise=2.4)
    g = Front(9.6, 3.9)                                                 # the low one, its roof flat at the front
    g.bricks("dbrick")
    g.rect(0, 0, 9.6, .35, "dbrick-2")
    g.window(1.0, 1.0, 1.5, 1.3, "boarded", lintel="stone-1", sill="stone-1")
    g.window(6.6, 1.0, 1.5, 1.3, "broken", lintel="stone-1", sill="stone-1")
    g.rect(3.7, 0, 5.5, 2.5, "stone-2")
    g.rect(3.85, 0, 5.35, 2.35, "green-1")
    for i in range(1, 5):
        g.line([(3.85 + i * .3, 0), (3.85 + i * .3, 2.35)], "green-3")
    with s.push(-5.3, 13.7):
        s.box(0, 0, 0, 9.6, 6.4, 3.9, "dbrick", top="tar+1", face=g, sideface=wallmarks("dbrick", 6.4, 3.9))
        s.box(-.08, -.1, 3.9, 9.7, .2, 4.05, "stone-1")
        h = Front(3.2, 4.2)
        h.bricks("dbrick")
        h.window(1.0, 1.0, 1.2, 1.4, "sash", lintel="stone-1", lit=1)
        s.box(0, 1.6, 3.9, 3.2, 6.4, 8.1, "dbrick", top="tar", face=h)
        chimney(s, 1.4, 4, 8.1, "dbrick", 2)
    k = Front(8, 7.8)                                                   # the right house
    k.bricks("brick")
    k.rect(0, 0, 8, .35, "dbrick-1")
    k.window(1.2, 4.2, 1.3, 1.4, "sash", lintel="stone-1", curtain="red")
    k.window(1.2, 1.1, 1.5, 1.3, "sash", lintel="stone-1", lit=1)
    k.pipe(.3, 0, 7.8)
    with s.push(8.6, 13.2):
        building(s, 8, 7, 7.8, "brick", k, wallmarks("brick", 7, 7.8), rise=2.4)
    s.poly([(4.5, 11.6, .15), (8.2, 11.6, .15), (15.5, 46, .15), (13.0, 46, .15)], "tar-2", shadow=False)      # the alley
    wire(s, (4.3, 14.6, 3.95), (8.4, 14.2, 4.1), .5, "iron")
    lamp(s, -6.0, 11.9, 1)
    return Shot(s)


@place(56)
def alley_end():
    """The end of Muck Alley, looking west: a wire fence between two walls, no way on."""
    s = view(270, 0, 0, 1.6, 132, 41, shade_step=-1, sun_step=1, sky=Sky("west", town=1.0))
    s.ground(-60, -3, 60, 90, "dry")
    s.ground(-3.0, -3, 3.0, 9.4, "path-1", z=.01, face=flags(6, 12.4, "path-1", .8))
    for side, c in ((-1, "dbrick"), (1, "brick")):
        f = Front(12, 6.4)
        f.bricks(c)
        f.window(7.2, 3.2, 1.3, 1.5, "boarded", lintel="stone-1", sill="stone-1")
        f.window(5.0, 1.0, 1.4, 1.4, "broken" if side > 0 else "sash", lintel="stone-1", sill="stone-1")
        f.pipe(9.0, 0, 6.4)
        s.quad((side * 3.0, -2, 0), (0, 12, 0), (0, 0, 6.4), c, f, step=0)
        s.box(side * 3.0, 10, 0, side * 9, 10.4, 6.4, c)
        s.quad((side * 3.0, 10, 0), (side * 6, 0, 0), (0, 0, 6.4), c, wallmarks(c, 6, 6.4))
    fence(s, -3, 3, 9.4, 3.0, 3.0, c="steel+1")
    with s.push(3, 24, 0, 0):
        building(s, 14, 8, 5, "dbrick", works_front("dbrick", 14, 5, 5), rise=2)
        chimney(s, 3, 4, 7, "dbrick", 3)
    s.sprite((-5, 20, 0), bare(7, 3))
    return Shot(s)


@place(59)
def offices():
    """Looks north up at the office block: glass, concrete and a name."""
    s = view(0, 1.4, -5, 1.7, 128, 62, shade_step=0, sky=Sky("north", town=.8))
    s.ground(-200, -9, 200, 200, "path", face=None)
    for i in range(-10, 11):
        s.quad((i * 2.2, -8, .01), (.05, 0, 0), (0, 24, 0), "path-1", shadow=False)
    for j in range(-3, 8):
        s.ground(-40, j * 2.4, 40, j * 2.4 + .06, "path-1", z=.012, shadow=False)
    W_, H_ = 24, 26
    f = Front(W_, H_)
    f.rect(0, 0, W_, H_, "concrete")
    for fl in range(7):
        z = 4.2 + fl * 3.0
        f.rect(.5, z, W_ - .5, z + 1.9, "glass+1")
        for i in range(12):
            x = .5 + i * (W_ - 1) / 12
            q = (i * 7 + fl * 5) % 11
            if q in (0, 4):
                f.rect(x, z, x + (W_ - 1) / 12, z + 1.9, "@763")
            elif q in (2, 7, 9):
                f.rect(x, z, x + (W_ - 1) / 12, z + 1.9, "glass+3")
            elif q == 5:
                f.rect(x, z + .8, x + (W_ - 1) / 12, z + 1.9, "cream")
        for i in range(13):
            x = .5 + i * (W_ - 1) / 12
            f.rect(x - .1, z - .1, x + .1, z + 2.0, "concrete+2")
        f.rect(0, z + 1.9, W_, z + 2.0, "concrete-2")
    f.rect(1.0, 7.1, W_ - 1.0, 13.4, "navy-1")                        # the name, on the front of the building
    f.rect(.8, 6.9, W_ - .8, 7.1, "concrete+2")
    f.rect(.8, 13.4, W_ - .8, 13.6, "concrete+2")
    f.rect(0, 0, W_, 3.9, "@763")
    f.rect(0, 0, W_, .4, "stone-1")
    f.rect(2, .4, 8.4, 2.6, "@774")
    for i in range(13):
        f.rect(i * 2 - .16, 0, i * 2 + .16, 3.9, "steel-1")
    f.rect(0, 3.0, W_, 3.3, "steel-1")
    f.rect(9.6, 0, 14.4, 3.0, "glass+2")
    f.rect(11.9, 0, 12.1, 3.0, "steel+1")
    with s.push(-10, 17):
        s.quad((0, 0, 0), (W_, 0, 0), (0, 0, H_), "concrete", f)
        s.quad((0, 14, 0), (0, -14, 0), (0, 0, H_), "concrete", Front(14, H_))
        s.quad((W_, 0, 0), (0, 14, 0), (0, 0, H_), "concrete-1")
        s.box(8.2, -3.2, 3.2, 15.8, 0, 3.8, "concrete+2", bottom=True)
        for x in (8.5, 15.5):
            s.box(x - .15, -3.0, 0, x + .15, -2.7, 3.2, "steel")
    for x in (4.4, 11.5):
        s.cyl((x, 10.6, 0), (x, 10.6, .7), .9, "concrete+1", 1.0, line=True)
        s.sprite((x, 10.5, .65), bush(1.9, 1.0, int(x), "leaf", -1))
    lamp(s, -11.5, 9.6, 1)

    def words(px):
        for t, z in (("GRINDSTONE", 11.2), ("OFFICES", 9.0)):
            x, y, k = px.at(s.pt((2.0, 17, z)))
            px.text(x, round(y) - 3, t, "777", centre=True)
    return Shot(s, words)


@place(60)
def well():
    """The top of the hill, looking east: the old well, and all of the town below."""
    s = view(82, 0, 0, 1.8, 146, 27, shade_step=-1, sky=Sky("east", town=1.2, hills=.9, lift=-1.6))
    s.ground(-90, -6, 90, 15, "grass", z=0)
    s.poly([(-90, 15, 0), (90, 15, 0), (90, 30, -8), (-90, 30, -8)], "grass-1")

    def edge(px):                                                    # the hill climbs to the right; the town is below on the left
        keep = {int(c, 8) for c in ("463", "352", "241", "573", "131", "673")}
        for x in range(256):
            y0 = 43 - 41 * min(1, max(0, x / 214)) ** .62 + 1.2 * math.sin(x / 13)
            for y in range(max(0, round(y0)), 48):
                if s.I[y, x] == -1 or int(px.q[y, x]) in keep or s.Z[y, x] > 14:
                    if s.I[y, x] != -3:
                        px.q[y, x] = int("573" if y - y0 < 2 else "463" if y - y0 < 9 + 3 * math.sin(x / 21) else "352", 8)
    with s.push(2.4, 7.6):
        n = 16
        R, h = 1.25, 1.0
        s.cyl((0, 0, 0), (0, 0, h), R, "stone", bands=[(h - .16, h, "stone+1")], line=True)
        s.cyl((0, 0, h), (0, 0, h + .01), R * .74, "black", shadow=False)
        for r in range(3):                                           # its stones
            for i in range(n):
                a = (i + (r % 2) * .5) * 2 * math.pi / n
                x, y = math.cos(a) * R * 1.003, math.sin(a) * R * 1.003
                if y < -.15:
                    s.bar((x, y, .02 + r * .28), (x, y, .3 + r * .28), "stone-2", .01)
            for i in range(24):
                a, b = math.pi + i * math.pi / 24, math.pi + (i + 1) * math.pi / 24
                s.bar((math.cos(a) * R * 1.003, math.sin(a) * R * 1.003, .28 + r * .28), (math.cos(b) * R * 1.003, math.sin(b) * R * 1.003, .28 + r * .28), "stone-2", .01)
        for x in (-1.15, 1.15):
            s.box(x - .08, -.08, .8, x + .08, .08, 2.35, "wood", line=True)
        s.bar((-1.15, 0, 1.95), (1.15, 0, 1.95), "wood+1", .14)
        s.bar((-1.6, 0, 1.95), (-1.1, 0, 1.95), "iron+1", .07)              # the handle, on the left
        s.bar((-1.6, 0, 1.95), (-1.6, 0, 1.6), "iron+1", .07)
        s.bar((-1.6, 0, 1.6), (-1.85, 0, 1.6), "iron+1", .07)
        s.bar((0, 0, 1.9), (0, 0, 1.0), "sand", .04)
    ribbon(s, [(-9, 2.4, 1.4), (-4.4, 5.4, 1.4), (-1.6, 6.6, 1.3), (.4, 6.0, 1.4), (2.2, 5.7, 1.6)], "sand", "sand-2")
    s.sprite((-5.6, 9.4, 0), bare(4.6, 8, "bark", -1))
    tufts(s, -9, 4, 10, 13, 36, "grass", 4)
    return Shot(s, edge)


@place(61)
def town_hall_inside():
    """The hall inside, looking east: a clock, arches, marble columns and a wide staircase."""
    s = Scene((0, 0, 1.7), 90, 104, 45, 128, base=-1, lamps=(.12, .45, 1.2), sky=None)
    s.frame = (0., 0., 0., 90., 1.)
    X, D, Hh = 7.0, 10.0, 5.2
    b = Front(2 * X, Hh)
    b.rect(0, 0, 2 * X, 1.0, "wood")
    for i in range(14):
        b.rect(i + .12, .2, i + .88, .84, "wood-1")
    b.rect(0, 1.0, 2 * X, 1.1, "wood+1")
    for x in (1.0, 10.6):
        b.arch(x - .25, 0, x + 2.65, 3.4, "cream+2", .55)
        b.arch(x, 0, x + 2.4, 3.2, "wood-1", .55)
        b.arch(x + .12, 0, x + 2.28, 3.08, "violet-1", .55)                 # the dark room beyond, light on its floor
        b.poly([(x + .12, 0), (x + 2.28, 0), (x + 2.28, .9 if x < 5 else .1), (x + .12, .1 if x < 5 else .9)], "cream")
        a_, b_ = (x + .12, x + .95) if x < 5 else (x + 1.45, x + 2.28)          # the leaf, swung back
        b.poly([(a_, 0), (b_, .3 if x < 5 else 0), (b_, 2.7 if x < 5 else 2.0), (a_, 2.0 if x < 5 else 2.7)], "wood")
        b.poly([(a_ + .14, .5), (b_ - .14, .55), (b_ - .14, 1.8), (a_ + .14, 1.75)], "wood-1")
    b.oval(6.1, 3.35, 7.9, 5.15, "wood")
    b.oval(6.25, 3.5, 7.75, 5.0, "@777")
    for a in range(12):
        q = a * math.pi / 6
        b.line([(7 + math.sin(q) * .56, 4.25 + math.cos(q) * .56), (7 + math.sin(q) * .64, 4.25 + math.cos(q) * .64)], "@001")
    b.line([(7, 4.25), (7, 4.75)], "@001", .05)
    b.line([(7, 4.25), (7.32, 4.1)], "@001", .05)
    s.quad((-X, D, 0), (2 * X, 0, 0), (0, 0, Hh), "pink", b)
    for side in (-1, 1):
        f = Front(D + 1, Hh)
        f.rect(0, 0, D + 1, 1.0, "wood")
        f.rect(0, 1.0, D + 1, 1.1, "wood+1")
        s.quad((side * X, -1, 0), (0, D + 1, 0), (0, 0, Hh), "pink", f, step=0 if side > 0 else -1)
    fl = Front(2 * X, D + 1)
    tiles("violet+1", "violet-1", 1.0)(fl, 2 * X, D + 1)
    s.ground(-X, -1, X, D, "cream+1", face=None)
    s.surf[-1].marks += tiles("cream", "violet", 1.0).__call__(fl, 0, 0) or [m for m in fl.marks]
    s.quad((-X, -1, Hh), (2 * X, 0, 0), (0, D + 1, 0), "cream+1")
    for i in range(6):                                                # the staircase in the middle
        z, y = i * .2, 7.4 + i * .42
        s.box(-1.7 - (.1 if i == 0 else 0), y, z, 1.7 + (.1 if i == 0 else 0), D, z + .2, "stone+1")
        s.quad((-.95, y - .01, z), (1.9, 0, 0), (0, 0, .2), "red-1")
        s.quad((-.95, y, z + .205), (1.9, 0, 0), (0, .42, 0), "red")
    g = Front(3.0, 2.3)
    g.arch(0, 0, 3.0, 2.3, "cream+2", .5)
    g.arch(.2, 0, 2.8, 2.1, "wood-2", .5)
    s.quad((-1.5, D - .02, 1.2), (3, 0, 0), (0, 0, 2.1), "cream+2", None)
    s.surf[-1].marks += [("poly", [(.2, 0), (2.8, 0), (2.8, 1.9), (.2, 1.9)], "violet-1", 0), ("poly", [(.5, 0), (2.5, 0), (2.5, 1.0), (.5, 1.0)], "violet", 0), ("poly", [(1.0, 0), (2.0, 0), (2.0, 1.5), (1.0, 1.5)], "@763", 0)]
    for x in (-1.85, 1.85):
        s.box(x - .16, 7.3, 0, x + .16, 7.62, 1.2, "stone+2", line=True)
        s.ball((x, 7.46, 1.34), .18, "yellow+1")
        s.bar((x, 7.5, 1.05), (x, 9.9, 2.2), "stone+2", .14)
        for i in range(1, 6):
            s.bar((x, 7.5 + i * .42, i * .2), (x, 7.5 + i * .42, 1.05 + i * .2), "stone+1", .07)
    for side in (-1, 1):                                              # columns
        for y in (3.8, 7.0):
            x = side * 3.9
            s.box(x - .42, y - .42, 0, x + .42, y + .42, .3, "stone+1", line=False)
            s.cyl((x, y, .3), (x, y, Hh - .4), .3, "mint", bands=[(0, .12, "stone+2"), (Hh - .82, Hh - .7, "yellow+1")])
            s.box(x - .42, y - .42, Hh - .4, x + .42, y + .42, Hh, "stone+2")
    for x in (0,):                                                    # the chandelier
        s.bar((x, 5.4, Hh), (x, 5.4, 4.5), "yellow", .05)
        for a in range(8):
            q = a * math.pi / 4
            s.bar((x, 5.4, 4.3), (x + math.cos(q) * .8, 5.4 + math.sin(q) * .8, 4.45), "yellow", .05)
            s.ball((x + math.cos(q) * .8, 5.4 + math.sin(q) * .8, 4.58), .1, "@777", shadow=False)
        s.light((x, 5.4, 4.2), 9, shadow=False)
        s.light((x, 1.5, 4.2), 5, shadow=False)
    return Shot(s)


@place(64)
def in_chip_shop():
    """Inside Alf's: the steel range, the prices, and the door to the back that is not quite shut."""
    s = indoors(0, 104, 33, sky=None, base=-1)
    W, D, Hh = 6.4, 3.8, 2.6

    def tile(f, w, h):
        for i in range(1, int(h / .3) + 1):
            f.line([(0, i * .3), (w, i * .3)], "white")
        for i in range(1, int(w / .3) + 1):
            f.line([(i * .3, 0), (i * .3, h)], "white")
        f.rect(0, 1.5, w, 1.62, "sky")
    room(s, W, D, Hh, "white+1", "tile", "cream+1", "sky-1", marks=tile, cornice=False, floormarks=tiles("tile", "cream", .45))
    # the back door, ajar on the dark
    s.quad((4.95, D - .02, 0), (1.1, 0, 0), (0, 0, 2.15), "sky-1")
    s.quad((5.05, D - .03, 0), (.9, 0, 0), (0, 0, 2.05), "black", lit=False)
    with s.push(5.05, D - .05, 0, 72):
        f = Front(.88, 2.05)
        f.door(0, 0, .88, 2.05, "sky", None, letterbox=False)
        s.quad((0, 0, 0), (.88, 0, 0), (0, 0, 2.05), "sky", f)
    # the range
    f = Front(4.0, 1.05)
    f.rect(0, 0, 4, .12, "steel-3")
    f.rect(0, .12, 4, 1.05, "steel+1")
    for i in range(4):
        f.rect(.1 + i, .24, .92 + i, .82, "steel")
        f.rect(.18 + i, .7, .84 + i, .76, "steel-2")
        f.rect(.46 + i, .4, .58 + i, .52, ("@600", "@142", "@600", "@763")[i])
    f.rect(0, .9, 4, 1.0, "red")
    s.box(.5, 1.9, 0, 4.5, 2.7, 1.05, "steel+1", face=f, line=True)
    s.box(.45, 1.82, 1.05, 4.55, 2.4, 1.1, "white+2", line=True)
    g = Front(2.2, .8)                                               # the hot glass case with fish in it
    g.rect(.05, .05, 2.15, .74, "@763")
    g.rect(.05, .05, 2.15, .24, "@752")
    for i in range(3):
        x = .24 + i * .62
        g.poly([(x, .16), (x + .1, .26), (x + .34, .26), (x + .46, .18), (x + .34, .1), (x + .1, .1)], "@630")
        g.poly([(x + .1, .22), (x + .3, .22), (x + .3, .26), (x + .1, .26)], "@741")
    g.line([(1.1, .05), (1.1, .74)], "@777")
    s.box(.5, 1.95, 1.1, 2.7, 2.6, 1.9, "steel+1", face=g, line=True)
    s.quad((.62, 1.94, 1.3), (.1, 0, 0), (.25, 0, .5), "@777")
    for x in (3.2, 4.2):                                         # hoods and pipes
        s.cyl((x, 3.2, 1.8), (x, 3.2, 2.6), .14, "steel", line=True)
    m = Front(2.7, .8)                                                # the board, on the back wall above the range
    h = Front(1.8, .5)                                                # the steel hood over the range
    h.rect(0, 0, 1.8, .08, "steel-1")
    h.rect(.2, .2, 1.6, .26, "steel+2")
    s.poly([(2.8, 2.9, 1.95), (4.6, 2.9, 1.95), (4.3, 2.9, 2.45), (3.1, 2.9, 2.45)], "steel+1", h, line=True)
    s.look_from(3.1, -.7, 1.6)
    for x in (1.6, 4.4):
        s.box(x - .7, 1.4, Hh - .08, x + .7, 1.55, Hh - .02, "@777", bottom=True)
        s.light((x, 1.5, Hh - .2), 2.2, shadow=False)
    return Shot(s)