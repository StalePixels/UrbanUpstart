#!/usr/bin/env python3
"""Writes a list of random commands for test/play.py, with the words of the TAP.

usage: test/random_list.py SEED COUNT > test/lists/NAME.cmd
"""
import os
import random
import sys

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAM, END = 0x1BFC, 0x1BFC + 24114


def words():
    """Word number: its words."""
    with open(os.path.join(TOP, 'original', 'URBANUPS.TAP'), 'rb') as f:
        tap = f.read()
    found, at = {}, PROGRAM
    while at < END:
        line = tap[at] << 8 | tap[at + 1]
        size = tap[at + 2] | tap[at + 3] << 8
        body = tap[at + 4:at + 4 + size]
        at += 4 + size
        if 9965 <= line <= 9990:
            for item in body.split(b'"')[1::2]:
                if len(item) > 1 and item != b'zz' and item != b'NORTH':
                    found.setdefault(item[0], []).append(item[1:].decode('latin1'))
    return found


def main():
    rnd, count = random.Random(int(sys.argv[1])), int(sys.argv[2])
    vocabulary = words()
    tape = (51, 52)                             # SAVE and LOAD
    verbs = [w for n, ws in vocabulary.items() if 34 <= n < 90 and n not in tape for w in ws]
    moves = [w for n, ws in vocabulary.items() if 34 <= n <= 41 for w in ws]
    objects = [w for n, ws in vocabulary.items() if 90 <= n <= 112 for w in ws]
    others = [w for n, ws in vocabulary.items() if n >= 120 for w in ws]
    places = [11, 12, 22, 29, 36, 39, 44, 45, 51, 64, 68, 72, 73, 74, 81, 86, 89, 96, 98]
    out = []
    while len(out) < count:
        kind = rnd.random()
        if kind < 0.08:
            out.append(f'@{rnd.choice(places)} LOOK')
        elif kind < 0.2:
            out.append(f'={rnd.randint(90, 112)} {rnd.choice([0, 0, 0, 101, rnd.randint(1, 100)])}')
        elif kind < 0.26:
            out.append(f'={rnd.randint(61, 69)} 0')
        elif kind < 0.32:
            out.append(f'={rnd.choice([73, 74, 76, 79, 80, 81, 82, 87])} {rnd.randint(0, 1)}')
        elif kind < 0.5:
            out.append(rnd.choice(moves))
        else:
            line = [rnd.choice(verbs)]
            for _ in range(rnd.choice([0, 1, 1, 1, 2, 3])):
                line.append(rnd.choice(objects if rnd.random() < 0.65 else others))
            if rnd.random() < 0.05:
                line.insert(rnd.randint(0, len(line)), rnd.choice(['1001', '77722', '999', '54321', 'QQ']))
            line = ' '.join(line)
            if len(line) <= 30 and all(32 <= ord(c) <= 90 for c in line):
                out.append(line)
    print('\n'.join(out))


if __name__ == '__main__':
    main()
