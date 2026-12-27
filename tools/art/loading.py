#!/usr/bin/env python3
"""Makes art/loading/screen.png: the original loading screen with rich colour.

It reads the screen from original/URBANUPS.TAP and holds nothing of it. The drawing and the letters stay
pixel for pixel; each region (sky, city, smoke, sun, land, wall, bricks, letters, name plate) gets its own Next
colours, with light from the low sun. The result has shapes of the original, so it does not go into git.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np

from make import save
from pix import tidy

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
W, H = 256, 192
C = lambda s: int(s, 8)


def screen(tap):
    """The colour 0 to 7 of each pixel of the first 6912-byte block in the tape."""
    with open(tap, "rb") as f:
        d = f.read()
    i = 0
    while i < len(d):
        n = d[i] | d[i + 1] << 8
        if n == 6914 and d[i + 2] == 255:
            s = d[i + 3:i + 3 + 6912]
            break
        i += n + 2
    else:
        raise SystemExit("no screen in " + tap)
    out = np.zeros((H, W), int)
    for y in range(H):
        a = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2
        for x in range(W):
            at = s[6144 + (y >> 3) * 32 + (x >> 3)]
            out[y, x] = at & 7 if s[a + (x >> 3)] >> (7 - (x & 7)) & 1 else at >> 3 & 7
    return out


def parts(m, diagonal=False):
    """Numbers the connected parts of a mask: (labels, sizes)."""
    lab = np.full(m.shape, -1, int)
    sizes = []
    step = [(0, 1), (0, -1), (1, 0), (-1, 0)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if diagonal else [])
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x] >= 0:
            continue
        n = len(sizes)
        lab[y, x] = n
        todo, k = [(y, x)], 0
        while todo:
            a, b = todo.pop()
            k += 1
            for dy, dx in step:
                c, d = a + dy, b + dx
                if 0 <= c < H and 0 <= d < W and m[c, d] and lab[c, d] < 0:
                    lab[c, d] = n
                    todo.append((c, d))
        sizes.append(k)
    return lab, np.array(sizes)


def move(m, dy, dx, fill=False):
    out = np.full_like(m, fill)
    out[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
    return out


def near(m, r, across):
    """Places with the mask within r on both sides."""
    a = b = np.zeros_like(m)
    for i in range(1, r + 1):
        a = a | move(m, 0, i) if across else a | move(m, i, 0)
        b = b | move(m, 0, -i) if across else b | move(m, -i, 0)
    return a & b


def main():
    s = screen(os.path.join(ROOT, "original", "URBANUPS.TAP"))
    s[s == 4] = 6
    ys, xs = np.mgrid[0:H, 0:W]
    black, blue, red, cyan, yellow, grey = (s == k for k in (0, 1, 2, 5, 6, 7))
    q = np.zeros((H, W), int)

    # what each black part is: a line on the wall, the smoke, or a shadow on the land
    lab, size = parts(black, True)
    ink, smoke, shadow = (np.zeros((H, W), bool) for _ in range(3))
    for i in range(len(size)):
        m = lab == i
        rim = np.zeros((H, W), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            rim |= move(m, dy, dx)
        rim &= ~m
        n = [(rim & k).sum() for k in (yellow | red, cyan, grey | blue)]
        [ink, smoke, shadow][int(np.argmax(n))][m] = True
    shadow |= ink & (ys < 48) & (xs > 71) & (ys > 30)
    ink &= ~shadow

    # the sun: the grey part above the land
    sky_grey = grey & (ys < 32)
    sun = (float(xs[sky_grey].mean()), float(ys[sky_grey].mean())) if sky_grey.any() else (230, 17)
    r = np.hypot(xs - sun[0], ys - sun[1])

    # sky, in bands, with rings of light
    bands = ["245", "346", "356", "457", "467", "567", "677", "776", "775", "764", "763"]
    edges = [3, 6, 9, 12, 15, 18, 21, 24, 27, 30]
    sky = np.array([C(b) for b in bands])[np.searchsorted(edges, ys, side="right")]
    for d, c in ((24, "776"), (18, "775"), (14, "774")):
        sky[r < d] = C(c)
    q[cyan] = sky[cyan]
    q[sky_grey] = C("777")
    q[sky_grey & (r > 8.2)] = C("775")

    # the city: three depths, a lit edge toward the sun, windows
    lab, size = parts(blue)
    for i in range(len(size)):
        m = lab == i
        cx = xs[m].mean()
        t = i % 3
        q[m] = C(("113", "013", "224")[t])
        lit = m & ~move(blue, 0, -1 if cx < sun[0] else 1)
        q[lit] = C("545" if t else "434")
        q[m & ~move(blue, 1, 0) & ~lit] = C("335")
    inner = blue.copy()
    for dy, dx in ((0, 2), (0, -2), (2, 0), (-2, 0)):
        inner &= move(blue, dy, dx)
    pane = (xs % 5 < 2) & (ys % 5 < 2) & ((xs // 5 * 3 + ys // 5 * 2) % 5 < 2)
    whole = pane & inner
    for y in range(0, H, 5):
        for x in range(0, W - 1, 5):
            if whole[y:y + 2, x:x + 2].all():
                q[y:y + 2, x:x + 2] = C("763")
    q[cyan & (ys > 14) & (near(blue, 2, True) | near(blue, 2, False))] = C("435")

    # smoke: lit from the side of the sun
    q[smoke] = C("112")
    inside = smoke & move(smoke, 0, -3) & move(smoke, -2, 0)
    q[smoke & ~inside] = C("323")
    q[smoke & ~(move(smoke, 0, -1) & move(smoke, -1, 0))] = C("533")

    # the land in bands, its shadows two steps down
    land = grey & ~sky_grey
    lands = ["764", "753", "653", "643", "542", "532", "432"]
    darks = ["423", "422", "322", "321", "221", "211", "210"]
    k = np.searchsorted([36, 41, 48, 57, 68, 80], ys, side="right")
    q[land] = np.array([C(c) for c in lands])[k][land]
    q[shadow] = np.array([C(c) for c in darks])[k][shadow]
    lab, size = parts(land)
    for i in np.nonzero(size < 200)[0]:                       # the tops of the broken bricks
        q[lab == i] = C("765")

    # the wall: arcs of light round the sun
    wall = np.array([C(c) for c in ("776", "775", "764", "763", "753", "653", "642", "542")])
    arc = np.searchsorted([62, 88, 114, 140, 168, 198, 230], np.hypot((xs - sun[0]), (ys - sun[1]) * 1.05), side="right")
    q[yellow] = wall[arc][yellow]
    open_ = cyan | land | shadow | blue
    edge = yellow & (move(open_, 0, -1) | move(open_, 1, 0) | move(open_, 1, -1))
    q[edge] = C("777")
    under = yellow & ~edge & (move(edge, 1, -1) | move(edge, 0, -1) | move(edge, 1, 0))
    q[under] = C("776")

    # bricks: each its own tone, a light top, a dark foot; the plaster round them has an edge
    mortar = yellow & (near(red, 2, True) | near(red, 2, False))
    q[mortar] = C("432")
    lab, size = parts(red)
    for i in range(len(size)):
        m = lab == i
        q[m] = C(("521", "421", "532", "511", "422")[i * 3 % 5])
        if size[i] > 24:
            q[m & ~move(red, 1, 0)] = C("643")
            q[m & ~move(red, -1, 0)] = C("310")
            q[m & ~move(red, 0, 1) & move(red, 1, 0) & move(red, -1, 0)] = C("632")
    bare = yellow & ~mortar
    for dy, dx in ((1, 0), (0, -1)):                         # the shade of the plaster on the bricks
        q[red & move(bare, dy, dx)] = C("300")
    q[bare & (move(red, 0, 1) | move(red, 1, 0)) & ~edge] = C("776")

    # paint on the wall: letters with a lit upper edge and a shade beside them; cracks are thinner and brown
    lab, size = parts(ink, True)
    for i in range(len(size)):
        m = lab == i
        h, w = np.ptp(ys[m]) + 1, np.ptp(xs[m]) + 1
        big = size[i] > 60 and h > 14 and w > 10 and not (xs[m].min() < 8 or xs[m].max() > 247)
        if big and not (ys[m].min() > 150 and w > 60) and ys[m].min() > 25:
            q[move(m, 1, 1) & yellow & ~mortar] = C("531")
            q[m] = C("102")
            q[m & ~move(m, 1, 0)] = C("413")
        else:
            q[m] = C("100") if xs[m].min() < 8 and h < 12 or xs[m].max() > 240 or size[i] > 90 else C("210")

    # the name plate: white enamel inside its frame
    lab, size = parts(ink, True)
    plates = [i for i in range(len(size)) if np.ptp(xs[lab == i]) > 60 and ys[lab == i].min() > 150]
    if plates:
        m = np.isin(lab, plates)
        x0, x1, y0, y1 = xs[m].min(), xs[m].max(), ys[m].min(), ys[m].max()
        box = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)
        out, todo = np.zeros((H, W), bool), []                # what the wall reaches from outside is not plate
        for y in range(y0 - 1, y1 + 2):
            for x in range(x0 - 1, x1 + 2):
                if (y in (y0 - 1, y1 + 1) or x in (x0 - 1, x1 + 1)) and not ink[y, x]:
                    out[y, x] = True
                    todo.append((y, x))
        while todo:
            a, b = todo.pop()
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if y0 - 1 <= c <= y1 + 1 and x0 - 1 <= d <= x1 + 1 and not out[c, d] and not ink[c, d]:
                    out[c, d] = True
                    todo.append((c, d))
        face = box & yellow & ~out
        q[face] = C("777")
        q[face & (ys > (y0 + y1) / 2 + 2)] = C("667")
        q[box & ink] = C("013")
        q[move(m, 1, 1) & yellow & out] = C("531")
    clean = tidy(q)
    q = np.where(ink | mortar, q, clean)
    n = save(q, os.path.join(ROOT, "art", "loading", "screen.png"))
    print("art/loading/screen.png, %d colours" % n)


if __name__ == "__main__":
    main()
