"""The people of Scarthorpe, drawn in pixels. Each has a few flat colours with one step of light and one of shade."""


def outline(px, box, codes, line="001"):
    """A dark edge round what has been drawn inside the box, where it differs from the picture under it."""
    import numpy as np
    x0, y0, x1, y1 = box
    h, w = px.q.shape
    d = np.zeros((h, w), bool)
    d[max(0, y0):y1, max(0, x0):x1] = (px.q != codes)[max(0, y0):y1, max(0, x0):x1]
    p = np.pad(d, 1)
    e = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~d
    px.q[e] = int(line, 8)


class Figure:
    """Shapes at an offset, with an outline round the whole figure at the end."""

    def __init__(self, px, x, y):
        self.px, self.x, self.y, self.under = px, x, y, px.q.copy()

    def poly(self, c, *pts):
        self.px.poly([(self.x + a, self.y + b) for a, b in pts], c)

    def oval(self, c, x, y, rx, ry):
        self.px.oval(self.x + x, self.y + y, rx, ry, c)

    def rect(self, c, x0, y0, x1, y1):
        self.px.rect(self.x + x0, self.y + y0, self.x + x1, self.y + y1, c)

    def line(self, c, *pts, w=1):
        for a, b in zip(pts, pts[1:]):
            self.px.line(self.x + a[0], self.y + a[1], self.x + b[0], self.y + b[1], c, w)

    def grid(self, x, y, rows, key):
        self.px.grid(self.x + x, self.y + y, rows, key)

    def done(self, line="001"):
        outline(self.px, (0, 0, 256, 72), self.under, line)


def fan(px, x, y):
    """The football fan, 62 pixels high: cropped hair, red shirt, denim jacket, rolled jeans, big boots, hands on hips.
    x: his middle. y: the ground."""
    f = Figure(px, x, y - 62)
    dn, dl, dd = "124", "235", "012"                         # denim
    sk, sl, sd = "643", "754", "532"
    # legs
    f.poly(dn, (-9, 32), (0, 32), (-2, 53), (-10, 53))
    f.poly(dn, (0, 32), (9, 32), (11, 53), (3, 53))
    f.poly(dd, (-3, 34), (0, 34), (-3, 53), (-5, 53))
    f.poly(dd, (6, 33), (9, 32), (11, 53), (8, 53))
    f.poly(dl, (-8, 33), (-6, 33), (-8, 50), (-9, 50))
    f.poly(dl, (1, 34), (3, 34), (5, 50), (4, 50))
    f.rect("346", -10, 51, -3, 53)
    f.rect("346", 3, 51, 10, 53)
    # boots
    for s in (-1, 1):
        a = -10 if s < 0 else 3
        f.rect("300", a, 54, a + 7, 60)
        f.poly("300", (a - (3 if s < 0 else 0), 57), (a + 8 + (3 if s > 0 else 0), 57), (a + 8 + (3 if s > 0 else 0), 61), (a - (3 if s < 0 else 0), 61))
        f.rect("500", a + 1, 55, a + 2, 58)
        f.rect("664", a + 4, 54, a + 5, 57)
        f.rect("110", a - (3 if s < 0 else 0), 61, a + 7 + (3 if s > 0 else 0), 61)
    # body: shirt, then the open jacket
    f.poly("500", (-7, 14), (7, 14), (7, 32), (-7, 32))
    f.poly("300", (3, 14), (7, 14), (7, 32), (4, 32))
    f.rect("776", -1, 15, 0, 31)
    f.rect("110", -8, 31, 7, 32)
    f.rect("763", -1, 31, 1, 32)
    f.poly(dn, (-11, 14), (-4, 12), (-5, 33), (-10, 33))
    f.poly(dn, (4, 12), (11, 14), (10, 33), (5, 33))
    f.poly(dl, (-11, 14), (-7, 13), (-8, 24), (-10, 24))
    f.poly(dd, (8, 14), (11, 14), (10, 33), (7, 33))
    f.rect("763", -7, 19, -6, 20)                              # badges
    f.rect("776", -7, 23, -6, 24)
    # arms, hands on hips
    f.poly(dn, (-11, 14), (-7, 16), (-14, 25), (-9, 30), (-11, 33), (-19, 25))
    f.poly(dl, (-11, 14), (-9, 15), (-17, 25), (-19, 25))
    f.poly(dn, (11, 14), (7, 16), (14, 25), (9, 30), (11, 33), (19, 25))
    f.poly(dd, (11, 14), (12, 16), (19, 25), (11, 33), (10, 31), (16, 25))
    f.rect(sk, -10, 29, -7, 32)
    f.rect(sd, 7, 29, 10, 32)
    # neck and head
    f.rect(sd, -3, 10, 3, 14)
    f.oval(sk, .5, 5.5, 6, 7)
    f.poly(sl, (-5, 3), (-1, 1), (-2, 9), (-4, 9))
    f.poly(sd, (4, 2), (6.4, 4), (5.5, 9), (2.5, 12), (3, 7))
    f.rect(sk, -7, 5, -6, 7)
    f.rect(sd, 7, 5, 7, 7)
    f.poly("421", (-5.4, 3), (-4, -.6), (0, -2), (4.5, -.8), (6.6, 3), (5, 1.6), (-3.6, 1.6))      # hair cut to the bone
    f.line("100", (-4, 3), (-1, 4))                            # brows drawn down
    f.line("100", (2, 4), (5, 3))
    f.rect("777", -4, 5, -2, 5)
    f.rect("777", 2, 5, 4, 5)
    f.rect("001", -3, 5, -2, 5)
    f.rect("001", 2, 5, 3, 5)
    f.rect(sd, 0, 6, 1, 8)
    f.line("300", (-2, 10), (3, 10))
    f.done()


def sergeant(px, x, y):
    """The police sergeant behind his counter, from the waist up, 58 pixels high. x: his middle. y: the counter top."""
    f = Figure(px, x, y - 58)
    n, l, d = "013", "124", "001"
    sk, sl, sd = "643", "754", "532"
    f.poly(n, (-24, 58), (-24, 38), (-19, 29), (-8, 25), (8, 25), (19, 29), (24, 38), (24, 58))
    f.poly(l, (-24, 40), (-19, 29), (-9, 25.5), (-14, 32), (-19, 42), (-20, 58), (-24, 58))
    f.poly(d, (24, 58), (24, 40), (19, 30), (16, 36), (18, 58))
    f.line(d, (-15, 40), (-15, 57))                            # sleeves
    f.line(d, (15, 40), (15, 57))
    f.poly("345", (-5, 25), (5, 25), (0, 33))                  # collar, tie
    f.poly("001", (-1.5, 26), (1.5, 26), (1, 34), (-1, 34))
    f.line(d, (-6, 25), (-1, 34))
    f.line(d, (6, 25), (1, 34))
    f.line(d, (0, 34), (0, 57))
    for i in range(4):                                         # silver buttons
        f.rect("666", 2, 38 + i * 5, 3, 39 + i * 5)
    for a in (-12, 7):                                         # pockets
        f.rect(d, a, 40, a + 6, 40)
        f.rect(l, a, 41, a + 6, 42)
    for i in range(3):                                         # three stripes on each arm
        for s in (-1, 1):
            f.line("666", (s * 23, 44 + i * 3), (s * 20, 46 + i * 3), (s * 17, 44 + i * 3))
    f.rect("666", -18, 30, -14, 31)                            # shoulder numbers
    f.rect("666", 14, 30, 18, 31)
    # head
    f.rect(sd, -7, 20, 7, 26)
    f.poly(sk, (-10, 9), (10, 9), (11, 16), (9, 23), (4, 27), (-4, 27), (-9, 23), (-11, 16))
    f.poly(sl, (-10, 11), (-5, 11), (-6, 20), (-9, 21), (-10.5, 16))
    f.poly(sd, (10, 9), (11, 16), (9, 23), (4, 27), (3, 25), (7, 20), (7, 10))
    f.rect(sk, -13, 13, -11, 18)
    f.rect(sd, 11, 13, 13, 18)
    f.rect("333", -11, 9, -10, 14)                             # grey hair under the cap
    f.rect("333", 10, 9, 11, 14)
    f.line("222", (-8, 12), (-3, 13))
    f.line("222", (3, 13), (8, 12))
    f.rect("777", -7, 14, -4, 15)
    f.rect("777", 4, 14, 7, 15)
    f.rect("001", -6, 14, -5, 15)
    f.rect("001", 5, 14, 6, 15)
    f.poly("632", (-2, 14), (2, 14), (3, 20), (-3, 20))        # nose
    f.rect("754", -1, 15, 0, 17)
    f.poly("444", (-8, 22), (-4, 19.5), (0, 20.5), (4, 19.5), (8, 22), (7, 24), (0, 22.6), (-7, 24))    # moustache
    f.rect("666", -5, 20, -2, 20)
    f.rect("421", -3, 24, 3, 24)
    # cap
    f.poly(n, (-14, 1), (-9, -2), (9, -2), (14, 1), (11, 6), (-11, 6))
    f.poly(l, (-14, 1), (-9, -2), (0, -2), (-4, 2), (-12, 3))
    f.rect("001", -11, 5, 11, 8)
    for i in range(-10, 11, 4):                                # the chequered band
        f.rect("777", i, 5, i + 1, 6)
        f.rect("777", i + 2, 7, i + 3, 8) if i < 10 else None
    f.poly("000", (-11, 9), (11, 9), (9, 11.4), (-9, 11.4))
    f.rect("333", -7, 9, 1, 9)
    f.poly("677", (-2.4, 0), (2.4, 0), (2.4, 3), (0, 5), (-2.4, 3))    # badge
    f.rect("235", -1, 1, 0, 2)
    f.done("000")


def officer(px, x, y):
    """The airport officer behind his desk, side on, one hand held out to the left. x: his middle. y: the desk top."""
    f = Figure(px, x, y - 57)
    n, l, d = "013", "125", "001"
    sk, sl, sd = "643", "754", "532"
    # body, turned to the left
    f.poly(n, (-13, 57), (-13, 38), (-10, 29), (-3, 26), (9, 26), (16, 31), (19, 42), (19, 57))
    f.poly(d, (19, 57), (19, 42), (16, 31), (12, 28), (13, 40), (13, 57))
    f.poly(l, (-13, 38), (-10, 29), (-3, 26), (-5, 32), (-9, 40), (-9, 57), (-13, 57))
    f.poly("777", (-8, 27), (0, 26), (-5, 37))
    f.poly("500", (-6, 28), (-3, 28), (-4, 38), (-6, 36))
    f.line(d, (1, 26), (-4, 38), (-5, 56))
    for i in range(3):
        f.rect("763", -8, 42 + i * 5, -7, 43 + i * 5)
    f.rect("763", 6, 29, 14, 30)                               # shoulder bars
    f.rect("763", 7, 32, 14, 32)
    # far arm lies on the desk; near arm reaches out
    f.poly(n, (4, 34), (12, 36), (4, 46), (-12, 46), (-28, 43), (-28, 37), (-12, 39), (-1, 38))
    f.poly(l, (4, 34), (0, 38), (-12, 39), (-28, 37), (-28, 39), (-12, 41), (2, 40))
    f.poly(d, (12, 36), (4, 46), (-12, 46), (-28, 43), (-28, 41.6), (-12, 44), (3, 44))
    f.rect("763", -27, 38, -26, 42)
    f.rect("763", -24, 38, -23, 42)
    f.rect("777", -31, 38, -29, 42)
    f.poly(sk, (-31, 37.6), (-38, 37), (-47, 38), (-47, 40), (-39, 40.4), (-46, 42), (-44, 43.6), (-37, 43), (-31, 42.6))    # the open hand
    f.line(sl, (-33, 38), (-46, 38))
    f.line(sd, (-39, 40), (-45, 41))
    f.poly(sk, (-34, 38), (-39, 34), (-37, 33), (-32, 37))      # thumb
    # head, looking left
    f.rect(sd, -3, 20, 7, 27)
    f.poly(sk, (-9, 8), (8, 8), (9, 18), (5, 24), (-3, 26), (-7, 24), (-8, 20), (-9, 17))
    f.poly(sd, (3, 9), (8, 8), (9, 18), (5, 24), (0, 25), (3, 20))
    f.poly(sk, (-9, 13), (-13, 18), (-12, 19), (-8, 19))        # nose
    f.line(sl, (-9, 13), (-12, 17))
    f.rect(sd, 2, 14, 5, 18)                                   # ear
    f.rect(sk, 2, 14, 4, 16)
    f.poly("210", (3, 8), (9, 8), (10, 16), (7, 20), (6, 13), (3, 12))    # hair
    f.line("210", (-8, 11), (-4, 11))
    f.rect("777", -8, 13, -6, 14)
    f.rect("001", -8, 13, -8, 14)
    f.poly("210", (-11, 20), (-4, 19), (-2, 22), (-10, 22))     # moustache
    f.rect("421", -8, 23, -5, 23)
    # peaked cap
    f.poly(n, (-12, 0), (-6, -3), (7, -2), (13, 2), (10, 7), (-9, 7))
    f.poly(l, (-12, 0), (-6, -3), (2, -2.4), (-3, 1), (-10, 3))
    f.rect("001", -9, 5, 9, 7)
    f.rect("763", -9, 5, 9, 5)
    f.poly("000", (-9, 8), (-2, 8), (-8, 10.6), (-15, 11), (-14, 9.4))
    f.rect("763", -8, 0, -6, 3)
    f.done("000")
