"""The colours. Every one is a Next colour, written as three digits 0 to 7: red, green, blue.

A ramp is eight steps from dark to light. Step 4 is the colour of the thing in plain light. Light and shade
move a surface up and down its ramp, so a picture can only hold the colours written here.

A colour in a scene is one of:
    "brick"      step 4 of the ramp
    "brick-2"    two steps darker;  "brick+1" is one step lighter
    "@763"       this colour in any light: lamps, lit windows, screens, letters
"""

RAMPS = {
    # masonry
    "brick":    "100 201 301 411 521 632 743 764",
    "dbrick":   "100 101 201 211 311 422 533 644",
    "obrick":   "100 200 310 421 531 642 753 764",
    "ybrick":   "110 210 321 432 542 653 763 775",
    "stone":    "111 222 333 443 554 665 776 777",
    "sand":     "110 221 332 443 553 664 775 776",
    "concrete": "001 112 222 333 444 555 666 777",
    "slate":    "001 011 112 123 234 345 456 567",
    "tile":     "100 200 301 310 421 532 643 754",
    # ground
    "tar":      "000 001 111 112 223 334 445 556",
    "path":     "111 112 223 333 444 554 665 776",
    "grass":    "010 010 020 131 241 352 463 673",
    "dry":      "100 210 321 431 542 653 763 774",
    "mud":      "100 100 210 211 321 432 543 654",
    "water":    "001 001 012 012 123 234 345 567",
    # plants
    "leaf":     "010 010 011 021 131 242 353 573",
    "goldleaf": "010 110 120 231 341 452 563 774",
    "pine":     "001 001 010 011 022 133 244 355",
    "bark":     "100 100 111 211 322 433 543 654",
    # wood and paint
    "wood":     "100 100 210 310 421 532 643 754",
    "dwood":    "000 100 100 110 210 321 432 543",
    "red":      "100 100 200 300 500 611 722 744",
    "blue":     "001 001 002 013 124 235 346 567",
    "navy":     "000 000 001 002 012 123 234 345",
    "sky":      "001 012 023 134 245 356 467 577",
    "green":    "000 010 010 021 032 143 254 465",
    "olive":    "010 110 120 221 331 442 553 664",
    "yellow":   "100 210 310 420 640 750 762 774",
    "orange":   "100 200 300 410 520 630 741 763",
    "cream":    "110 321 432 543 654 765 776 777",
    "white":    "112 223 334 445 556 667 777 777",
    "mint":     "011 122 233 344 455 566 677 777",
    "pink":     "101 201 312 423 534 645 756 767",
    "violet":   "001 001 101 112 213 324 435 546",
    "black":    "000 000 000 000 001 111 112 223",
    "iron":     "000 000 001 111 112 223 334 445",
    "steel":    "001 112 122 233 344 455 566 677",
    "rust":     "100 100 200 210 310 421 532 643",
    "skin":     "100 200 310 421 532 643 754 765",
    "glass":    "000 001 001 012 013 124 235 356",
}
NAMES = list(RAMPS)
CODES = [[int(c, 8) for c in RAMPS[n].split()] for n in NAMES]
for _n, _c in RAMPS.items():
    assert len(_c.split()) == 8, _n

_seen = {}


def colour(s):
    """(ramp number, step) for a ramp colour, or (-1, code) for a fixed one."""
    if s not in _seen:
        if s[0] == "@":
            _seen[s] = (-1, int(s[1:], 8))
        else:
            k = 0
            n = s
            for sign in "+-":
                if sign in s:
                    n, d = s.split(sign)
                    k = int(d) if sign == "+" else -int(d)
            _seen[s] = (NAMES.index(n), 4 + k)
    return _seen[s]


def lighter(s, k):
    """The same colour k steps lighter, or darker when k is negative."""
    r, t = colour(s)
    if r < 0:
        return s
    t += k - 4
    return NAMES[r] + ("%+d" % t if t else "")
