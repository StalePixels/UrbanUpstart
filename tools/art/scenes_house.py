"""Our house (11, 12, 21, 22, 31, 32) and the yard behind it (1, 2)."""
import math

import numpy as np

from places import Shot, place
from plants import *
from rooms import *
from scenes_grime import outdoor
from sky import SUN, Sky
from town import *

DIAMOND = ["..a..", ".aba.", "..a.."]
ROSE = [".a.", "aba", ".c."]


@place(22)
def hall():
    """Looks west: the front door ahead, the kitchen on the left, the living room on the right."""
    s = indoors(270, 98, 31, sky=Sky("west"))
    W, D, Hh = 5.0, 4.6, 2.75
    room(s, W, D, Hh, "blue", "cream", "white", "white", left=(2.2, 3.05, 0, 2.02), right=(2.4, 3.25, 0, 2.02), rail=.95,
         marks=lambda f, w, h: (f.rect(0, 0, w, .95, "blue-1"), f.stamps(DIAMOND, {"a": "blue+1", "b": "sky"}, .5, .42, (0, 1.05, w, h - .2))), floormarks=tiles("cream", "navy", .42))
    f = Front(1.6, 2.72)                                      # the front door: solid and blue, with a fan light
    f.rect(0, 0, 1.6, 2.72, "blue")
    f.arch(0, 0, 1.6, 2.7, "white+1", .72)
    f.arch(.2, 2.0, 1.4, 2.56, "@774", .1)
    for a in (-.62, -.32, 0, .32, .62):
        f.line([(.8, 2.1), (.8 + a, 2.1 + .48 - abs(a) * .42)], "white+1")
    f.rect(.2, 2.0, 1.4, 2.12, "white+1")
    f.door(.25, 0, 1.1, 2.0, "blue-1", None, panels=3)
    f.rect(.33, 1.42, .47, 1.5, "@763")
    s.quad((1.7, D - .03, 0), (1.6, 0, 0), (0, 0, 2.72), "white", f)
    for side, at, a, b, c, fl in (("l", 0, 2.2, 3.05, "yellow", "wood"), ("r", W, 2.4, 3.25, "red", "wood-1")):
        frame(s, side, at, a, b, 0, 2.02)
        k = -1 if side == "l" else 1
        s.quad((at + k * 1.7, 1, 0), (0, 4, 0), (0, 0, 2.7), c, step=1)
        s.quad((at, 4.4, 0), (k * 1.7, 0, 0), (0, 0, 2.7), c)
        s.ground(*sorted((at, at + k * 1.7))[:1], 1, sorted((at, at + k * 1.7))[1], 4.4, fl)
        s.light((at + k * .9, 2.6, 2.1), .9, shadow=False)
    for i in range(9):                                        # the stairs, on the right
        y0, z = 2.0 - i * .25, .19 * i
        s.box(3.95, y0 - .25, z, W, y0, z + .19, "white-1", top="wood")
        s.box(4.12, y0 - .26, z + .19, W - .12, y0 + .012, z + .2, "red")
        s.quad((4.12, y0 + .012, z), (W - .24 - 4.0, 0, 0), (0, 0, .19), "red-1")
        s.bar((4.0, y0 - .12, z + .19), (4.0, y0 - .12, z + 1.0), "white", .05)
    s.box(3.93, 1.98, 0, 4.07, 2.12, 1.2, "wood-1", line=True)
    s.ball((4.0, 2.05, 1.27), .09, "wood+1")
    s.bar((4.0, 2.05, 1.08), (4.0, -.2, 2.79), "wood-1", .09)
    s.look_from(2.35, .1, 1.5)
    pendant(s, 2.5, 2.5, Hh, .42, 3.0)
    return Shot(s)


@place(21)
def landing():
    """Looks south: the red room through its door, and the stairs down on the left."""
    s = indoors(180, 80, 8, sky=Sky("west"))
    W, D, Hh = 5.6, 4.0, 2.6
    x1, y1 = 1.75, 3.2
    room(s, W, D, Hh, "sky", "navy+1", "white", "white", back=(2.7, 3.55, 0, 2.02), right=(1.5, 2.7, .9, 2.05), marks=stripes("sky+1", .36, .16))
    s.surf.remove(s.floor)                                    # its floor has the stair well in it
    s.ground(x1, -1.5, W, D, "navy+1")
    s.ground(0, y1, x1, D, "navy+1")
    for i in range(11):
        z, y = -.19 * (i + 1), y1 - .25 * (i + 1)
        s.quad((0, y + .25, z), (x1, 0, 0), (0, 0, .19), "wood-1")
        s.quad((0, y, z), (x1, 0, 0), (0, .25, 0), "wood")
        s.quad((.2, y + .24, z), (x1 - .5, 0, 0), (0, 0, .19), "red-1")
        s.quad((.2, y, z + .01), (x1 - .5, 0, 0), (0, .25, 0), "red")
    s.quad((x1, -1.5, -3), (0, y1 + 1.5, 0), (0, 0, 3), "sky")
    s.quad((0, -1.5, -3), (0, y1 + 1.5, 0), (0, 0, 3), "sky", step=-1)
    for i in range(7):                                        # banisters on the far side only: the steps stay in view
        x = .1 + i * .25
        s.bar((x, y1, 0), (x, y1, .9), "white", .05)
    s.box(0, y1 - .05, .88, x1, y1 + .05, .97, "wood", line=True)
    s.box(x1 - .08, y1 - .08, 0, x1 + .08, y1 + .08, 1.12, "white", line=True)
    s.ball((x1, y1, 1.2), .1, "white+1")
    frame(s, "b", D, 2.7, 3.55, 0, 2.02)
    s.quad((1.6, D + 2.0, 0), (3.6, 0, 0), (0, 0, 2.6), "red")
    s.quad((4.4, D, 0), (0, 2, 0), (0, 0, 2.6), "red-1")
    s.quad((2.3, D, 0), (0, 2, 0), (0, 0, 2.6), "red-1")
    s.ground(1.6, D, 5.2, D + 2, "red-2")
    s.light((3.0, D + 1.0, 2.1), 1.4, shadow=False)
    lf = Front(.85, 2.02)
    lf.door(0, 0, .85, 2.02, "white", None, letterbox=False)
    with s.push(2.7, D - .02, 0, -58):                        # the door stands open toward us
        s.quad((0, 0, 0), (.85, 0, 0), (0, 0, 2.02), "white", lf)
    window(s, "r", W, 1.5, 2.7, .9, 2.05)
    curtains(s, "r", W, 1.5, 2.7, .7, 2.2, "cream", .2)
    s.look_from(2.75, -.7, 1.95)
    s.light((3.4, 1.8, 2.2), 3.2)
    return Shot(s)


@place(11)
def red_room():
    """Looks east: the little window beside the plant, the door to the landing in the left wall."""
    s = indoors(90, 96, 30, sky=Sky("east"))
    W, D, Hh = 5.4, 3.7, 2.55
    room(s, W, D, Hh, "red", "red-2", "pink", "red-1", back=(2.45, 3.35, 1.15, 1.95), rail=.85,
         marks=lambda f, w, h: (f.rect(0, 0, w, .85, "red-1"), f.stamps(DIAMOND, {"a": "red-1", "b": "red+1"}, .52, .44, (0, .95, w, h - .15))))
    window(s, "b", D, 2.45, 3.35, 1.15, 1.95, "grid", "white+1")
    curtains(s, "b", D, 2.45, 3.35, 1.05, 2.06, "cream+1", .16, "yellow")
    door(s, "l", 0, 1.7, c="red+1", glass=.42, step=0)
    f = Front(1.1, .74)
    for a in (.06, .58):
        f.rect(a, .07, a + .46, .68, "wood+1")
        f.line([(a, .07), (a + .46, .07)], "wood-2")
    f.rect(.44, .36, .5, .42, "@763")
    f.rect(.6, .36, .66, .42, "@763")
    s.box(3.8, D - .5, 0, 4.9, D - .02, .74, "wood", face=f, line=True)
    s.box(3.74, D - .56, .74, 4.96, D - .02, .8, "wood+1", bottom=True)
    plant(s, 4.35, D - .28, .8, 1.15, "white")
    s.look_from(2.5, -.5, 1.42)
    pendant(s, 3.2, 1.9, Hh, .34, 3.2, "pink")
    return Shot(s)


@place(12)
def kitchen():
    """Looks north: the door to the hall in the far wall, the fridge beside it."""
    s = indoors(0, 96, 30, sky=Sky("west"))
    W, D, Hh = 5.4, 3.6, 2.55
    room(s, W, D, Hh, "yellow", "cream", "cream", "yellow-1", left=(1.2, 2.5, 1.05, 2.05), floormarks=tiles("cream", "tile", .4), cornice=False)

    def tile(f, w, h):
        for i in range(1, int(h / .2) + 1):
            f.line([(0, i * .2), (w, i * .2)], "white-1")
        for i in range(1, int(w / .2) + 1):
            f.line([(i * .2, 0), (i * .2, h)], "white-1")
        f.courses(["..d....", ".....d.", "d......"], {"d": "sky+2"}, .2, .2, None, (2, 2))
        return f
    s.quad((2.45, D - .01, 0), (W - 2.45, 0, 0), (0, 0, 1.4), "white+1", tile(Front(W - 2.45, 1.4), W - 2.45, 1.4))
    s.quad((W - .01, -1.5, 0), (0, D + 1.5, 0), (0, 0, 1.4), "white", tile(Front(D + 1.5, 1.4), D + 1.5, 1.4))
    door(s, "b", D, 1.35, c="yellow-1", glass=.42)
    fridge(s, 2.95, D - .36)
    cupboard(s, 3.4, D - .56, 5.4, D, 0, .86, "cream", 3, True)
    s.box(3.36, D - .6, .86, W, D, .92, "concrete+1", bottom=True)
    cupboard(s, 3.6, D - .34, 5.3, D, 1.55, 2.2, "cream", 3)
    s.box(0, .85, 0, .58, 2.8, .86, "cream")
    s.box(0, .8, .86, .64, 2.85, .92, "steel+1")
    s.ground(.1, 1.5, .52, 2.25, "steel-2", z=.93, shadow=False)
    s.bar((.08, 1.88, .92), (.08, 1.88, 1.2), "white+1", .05)
    s.bar((.08, 1.88, 1.2), (.3, 1.88, 1.18), "white+1", .05)
    window(s, "l", 0, 1.2, 2.5, 1.05, 2.05)
    curtains(s, "l", 0, 1.2, 2.5, 1.5, 2.15, "red+1", .3)
    with s.push(5.05, 2.05, 0, 90):                           # the cooker
        w = Front(.62, .9)
        w.rect(.06, .12, .56, .6, "black+1")
        w.rect(.12, .2, .5, .5, "wood-2")
        w.rect(.08, .62, .54, .67, "steel+1")
        for i in range(4):
            w.rect(.08 + i * .13, .73, .16 + i * .13, .81, "black+1")
        s.box(-.31, -.31, 0, .31, .31, .9, "white+1", face=w, line=True)
        s.ground(-.28, -.28, .28, .28, "black+2", z=.905)
    s.look_from(2.55, -.5, 1.5)
    pendant(s, 2.6, 1.7, Hh, .3, 3.4)
    return Shot(s)


@place(32)
def living():
    """Looks south: the hall door stands ajar in the far wall on the left, the window with its curtains is to the right of it."""
    s = indoors(180, 96, 28, sky=Sky("south", town=.8))
    W, D, Hh = 6.2, 3.9, 2.65
    room(s, W, D, Hh, "red-1", "wood-1", "cream", "wood", back=(3.5, 5.2, .9, 2.1), marks=flowers(ROSE, {"a": "orange+1", "b": "yellow+2", "c": "olive+1"}, .55, .42))
    window(s, "b", D, 3.5, 5.2, .9, 2.1)
    curtains(s, "b", D, 3.5, 5.2, .7, 2.25, "red+1", .2)
    frame(s, "b", D, 1.45, 2.4, 0, 2.05, "wood+1")            # the doorway, and the blue hall through it
    s.quad((1.45, D - .012, 0), (.95, 0, 0), (0, 0, 2.05), "blue", shadow=False)
    s.quad((1.45, D - .014, 0), (.95, 0, 0), (0, 0, .5), "cream-1", shadow=False)
    lf = Front(.95, 2.05)
    lf.door(0, 0, .95, 2.05, "wood", None, letterbox=False)
    with s.push(1.45, D - .03, 0, 42):
        s.quad((0, 0, 0), (.95, 0, 0), (0, 0, 2.05), "wood", lf)
    door(s, "l", 0, 1.35, c="wood")
    s.box(W - .34, 1.6, 0, W, 3.1, 1.12, "sand")              # the fireplace
    s.box(W - .42, 1.5, 1.12, W, 3.2, 1.2, "wood", bottom=True)
    g = Front(.8, .78)
    g.rect(0, 0, .8, .78, "black")
    g.poly([(.12, .1), (.68, .1), (.6, .34), (.5, .3), (.42, .46), (.32, .3), (.2, .36)], "@610")
    g.poly([(.2, .1), (.6, .1), (.52, .24), (.42, .32), (.3, .22)], "@740")
    g.poly([(.3, .1), (.5, .1), (.42, .2)], "@773")
    for i in range(1, 6):
        g.line([(i * .133, .06), (i * .133, .24)], "iron")
    s.quad((W - .35, 2.75, 0), (0, -.8, 0), (0, 0, .78), "black", g)
    s.light((W - .8, 2.35, .4), 1.0, shadow=False)
    sofa(s, 3.9, 2.9, 0, "olive")
    s.look_from(3.1, -.7, 1.55)
    s.light((3.1, .6, 2.3), 3.0, shadow=False)
    return Shot(s)


@place(31)
def store():
    """Looks north: the door to the living room in the left wall, junk all over the floor."""
    s = indoors(0, 82, 15, sky=Sky("north"))
    W, D, Hh = 5.2, 3.5, 2.5
    room(s, W, D, Hh, "mint-1", "wood-1", "concrete", "olive-1", back=(3.7, 4.5, 1.55, 2.1), floormarks=boards("wood-1"), cornice=False,
         marks=lambda f, w, h: (f.poly([(w * .3, h), (w * .46, h), (w * .42, h - .5), (w * .36, h - .35)], "mint-2"), f.poly([(0, .15), (w * .22, .15), (w * .1, .55), (0, .7)], "mint-2")))
    window(s, "b", D, 3.7, 4.5, 1.55, 2.1, "sash", "olive+1")
    door(s, "l", 0, 1.6, c="olive+1")
    for z in (.5, 1.05, 1.6):
        s.box(.5, D - .4, z - .05, 2.95, D - .02, z, "wood", bottom=True)
    for x in (.5, 1.7, 2.9):
        s.box(x, D - .42, 0, x + .06, D - .36, 1.95, "wood+1")
    papers = ((1.2, 1.1, 10), (2.0, 1.7, 50), (3.0, 1.2, 80), (3.7, 1.9, 25), (1.6, 2.4, 70), (2.7, 2.3, 15), (4.4, 1.3, 40), (.8, 1.9, 5), (3.3, 2.7, 60), (2.4, 1.0, 35), (4.6, 2.3, 75), (1.9, 2.9, 20))
    for i, (x, y, a) in enumerate(papers):
        with s.push(x, y, .01 + i * .003, a):
            f = Front(.46, .34)
            for q in range(3):
                f.line([(.05, .08 + q * .09), (.4, .08 + q * .09)], "white-2")
            s.quad((-.23, -.17, 0), (.46, 0, 0), (0, .34, 0), ("white", "cream+1", "yellow+2", "white-1")[i % 4], f, shadow=False)
    for i, (x, y, k) in enumerate(((3.9, 2.6, .8), (1.5, 2.2, .62), (2.9, 1.7, .6), (4.5, 1.7, .5))):      # rubbish: broken brick, bits of wood
        with s.push(x, y, 0, 40 * i, k):
            for j, (a, b, z, t) in enumerate(((0, 0, 0, 10), (.45, .15, 0, 50), (-.45, .1, 0, 80), (.15, -.3, 0, 30), (-.25, -.28, 0, 140), (.08, .08, .16, 60), (-.2, .1, .16, 15), (.85, 0, 0, 70), (-.85, -.1, 0, 20))):
                with s.push(a, b, z, t):
                    s.box(-.2, -.1, 0, .2, .1, .16, ("wood", "cream", "stone-1", "brick", "wood+1", "white-1")[(i + j) % 6])
    s.look_from(2.5, -.7, 2.1)
    pendant(s, 2.75, 1.9, Hh, .5, 3.0, bare=True)
    return Shot(s)


def back_front(w, h):
    f = Front(w, h)
    f.bricks("obrick")
    f.rect(0, 0, w, .35, "dbrick-1")
    return f


@place(1)
def bins():
    """Looks north at the back wall of the house: the board fence comes up to it on the left, the bins stand to the right,
    the second farther back than the first."""
    s = outdoor((.7, -5.3, 1.4), 354, 152, 28, 128, shade_step=0, sun_step=1)
    f = back_front(12, 5.6)
    f.window(3.3, 3.5, 1.2, 1.4, "sash", lintel="stone", curtain="red")
    f.window(5.4, 1.15, 1.5, 1.35, "sash", lintel="stone", curtain="cream", lit=1)
    f.pipe(4.85, 0, 5.6, w=.14)
    with s.push(-3.1, 1.2):
        building(s, 12, 6, 5.6, "obrick", f)
    s.ground(-20, -14, 20, 1.2, "path", face=flags(40, 15.2, size=.8))
    with s.push(-3.0, 1.2, 0, 180):                                # the fence, from the corner of the house toward us
        for i in range(12):
            s.box(-.03, i * .42, 0, 0, i * .42 + .4, 1.9, "wood" if i % 3 else "wood-1")
            s.box(0, i * .42 + .16, .5, .05, i * .42 + .4, .62, "wood-1")
        s.box(-.05, 0, 1.9, .06, 5.1, 1.98, "wood+1")
    dustbin(s, .35, -1.15, .38, 1.02)
    dustbin(s, 2.0, .1, .38, 1.02)
    return Shot(s)


@place(2)
def back():
    """Looks north at the back of the house: it fills the left, its corner is right of the middle, the land is open beyond."""
    s = outdoor((0, -9.0, 1.65), 0, 140, 42, 128, shade_step=0, sun_step=1)
    f = back_front(12, 5.8)
    f.window(6.7, 3.3, 1.9, 1.5, "cross", lintel="stone", curtain="cream", lit=1)
    f.window(2.4, 3.3, 1.4, 1.5, "sash", lintel="stone", curtain="sky")
    f.window(4.6, .95, 1.4, 1.4, "sash", lintel="stone", curtain="red")
    f.window(8.4, .95, 1.5, 1.4, "sash", lintel="stone", curtain="yellow+1")
    f.pipe(11.3, 0, 5.8)
    side = back_front(8, 5.8)
    side.window(3.2, 3.3, 1.1, 1.4, "sash", lintel="stone")
    with s.push(-10.4, 3.6, 0, 20):
        building(s, 12, 8, 5.8, "obrick", f, side)
        chimney(s, 11.4, 4, 8.0, "obrick", 3)
        aerial(s, 11.4, 4, 9.0)
    s.ground(-90, -40, 90, 120, "grass")
    s.ground(-60, -3.0, 60, -.9, "path", z=.02, face=flags(120, 2.1))
    s.sprite((16, 20, 0), leafy(8, 12, "leaf", -1))
    tufts(s, 2, 1, 14, 14, 26, "grass", 3)
    return Shot(s)
