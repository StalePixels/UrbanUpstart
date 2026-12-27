#!/usr/bin/env python3
"""Draws the Enhanced pictures: art/enhanced/NNN.png, one for each location.

    make.py [--out DIR] [NUMBER ...]      with no number: all of them

Needs PIL and numpy. README.md in this folder is the design.
"""
import argparse
import os
import sys
import time
from multiprocessing import Pool

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np
from PIL import Image

from pix import Pixels, tidy
from places import PLACES

LEVELS = (0, 36, 73, 109, 146, 182, 219, 255)       # the eight levels of a Next colour channel
SKIP = 227                                          # the Next treats this index as transparent


def save(q, path):
    """q: colour codes 0 to 511."""
    u, inv = np.unique(q, return_inverse=True)
    assert len(u) <= 255
    inv = inv.reshape(q.shape)
    inv = inv + (inv >= SKIP)
    pal = [0] * 768
    for i, c in enumerate(u):
        j = i + (i >= SKIP)
        pal[j * 3:j * 3 + 3] = [LEVELS[c >> 6], LEVELS[c >> 3 & 7], LEVELS[c & 7]]
    im = Image.fromarray(inv.astype(np.uint8), "P")
    im.putpalette(pal)
    im.save(path, bits=8)
    return len(u)


def paint(n, out):
    import scenes  # noqa: F401  fills PLACES
    t = time.time()
    shot = PLACES[n]()
    q = tidy(shot.scene.draw())
    px = Pixels(q, shot.scene)
    if shot.pixels:
        shot.pixels(px)
    k = save(px.q, os.path.join(out, "%03d.png" % n))
    return "%03d  %3d colours  %4.1f s  %d shapes" % (n, k, time.time() - t, len(shot.scene.surf))


def job(a):
    try:
        return paint(*a)
    except Exception:
        import traceback
        return "%03d FAILED\n%s" % (a[0], traceback.format_exc())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("numbers", nargs="*", type=int)
    ap.add_argument("--out", default=os.path.normpath(os.path.join(HERE, "..", "..", "art", "enhanced")))
    a = ap.parse_args()
    import scenes  # noqa: F401
    ns = a.numbers or sorted(PLACES)
    os.makedirs(a.out, exist_ok=True)
    with Pool(min(12, len(ns))) as p:
        for r in p.imap_unordered(job, [(n, a.out) for n in ns], 1):
            print(r, flush=True)


if __name__ == "__main__":
    main()
