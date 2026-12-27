#!/usr/bin/env python3
"""Checks finished pictures: size, palette, Next colours, single stray pixels, checkerboard patterns.

    check.py FILE ...
"""
import sys

import numpy as np
from PIL import Image

LEVELS = {0, 36, 73, 109, 146, 182, 219, 255}


def check(path):
    im = Image.open(path)
    q = np.asarray(im)
    pal = im.getpalette()
    used = np.unique(q)
    bad = [i for i in used if not set(pal[i * 3:i * 3 + 3]) <= LEVELS]
    h, w = q.shape
    p = np.pad(q.astype(int), 1, constant_values=-1)
    n = [p[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    alone = ~np.any([a == q for a in n], 0)
    a = q.astype(int)
    c = (a[:-1, :-1] == a[1:, 1:]) & (a[1:, :-1] == a[:-1, 1:]) & (a[:-1, :-1] != a[1:, :-1])        # 2 x 2 checker
    run = c[:, :-1] & c[:, 1:]                                                                      # three pixels or more
    run2 = c[:-1] & c[1:]
    ok = im.mode == "P" and im.info.get("transparency") is None and 227 not in used and not bad and len(used) <= 256
    return im.size, len(used), ok, np.argwhere(alone), int(run.sum() + run2.sum())


if __name__ == "__main__":
    for f in sys.argv[1:]:
        size, n, ok, alone, chk = check(f)
        print("%s %dx%d %3d colours %s  single pixels %d  checker %d  %s" % (
            f.split("/")[-1], size[0], size[1], n, "ok " if ok else "BAD", len(alone), chk, " ".join("%d,%d" % (x, y) for y, x in alone[:8])))
