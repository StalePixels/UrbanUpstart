#!/usr/bin/env python3
"""Plays command lists in the original and in our program, and compares.

usage: test/play.py LIST ...

LIST is a file in test/lists without its .cmd, one command to a line. "@n" in
front of a command puts the player at location n first, with no hazard near.
"=n v" gives flag n the value v. At each command the
text rows, every line that scrolled up, the flags, the record of the location
and the random seed must be equal. Build first: make. With
BUILD_TYPE=release in the environment, the release build plays. The original's log is kept in build/test/original/
for as long as the list does not change. The exit status is 0 when all agree.
"""
import concurrent.futures
import itertools
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
OUT = os.path.join(TOP, 'build', 'test')
TAP = os.path.join(TOP, 'original', 'URBANUPS.TAP')
NEX = os.path.join(TOP, 'build', os.environ.get('BUILD_TYPE', 'debug'), 'UrbanUpstart.nex')


def setting(name, what):
    if not os.environ.get(name):
        sys.exit(f'set {name} to {what}')
    return os.environ[name]


HARNESS = setting('PINESY_HARNESS', 'the folder of pinesy-harness')
IMAGES = setting('PINESY_HARNESS_IMAGES', 'a folder for the clones of the SD card')
FIRST_ROW, LAST_ROW = 10, 20            # row 21 is the input line


def original(name, cmds):
    pinesy = setting('PINESY', 'the Pinesy binary')
    folder = os.path.join(OUT, 'original', name)
    log, done = os.path.join(folder, 'log'), os.path.join(folder, 'list')
    with open(cmds) as f:
        text = f.read()
    if os.path.exists(done) and open(done).read() == text:
        return log
    roms = os.path.join(folder, 'roms', 'spectrum')
    os.makedirs(roms, exist_ok=True)
    for what, to in ((setting('UU_ROM', 'the ROM of the 48K Spectrum'), os.path.join(roms, 'spectrum.rom')), (TAP, os.path.join(folder, 'tape.tap'))):
        with open(what, 'rb') as f, open(to, 'wb') as g:
            g.write(f.read())
    env = dict(os.environ, UU_LOG=log, UU_CMDS=cmds, SDL_VIDEODRIVER='dummy')
    args = ['timeout', '-k', '5', '280', pinesy, '--', 'spectrum', '-rompath', os.path.join(folder, 'roms'),
            '-cass', os.path.join(folder, 'tape.tap'), '-video', 'none', '-sound', 'none', '-nothrottle',
            '-skip_gameinfo', '-autoboot_script', os.path.join(HERE, 'original.lua'), '-autoboot_delay', '0']
    for kind in ('cfg', 'nvram', 'snapshot'):
        args += [f'-{kind}_directory', os.path.join(folder, kind)]
    with open(os.path.join(folder, 'out'), 'w') as f:
        subprocess.run(args, env=env, stdout=f, stderr=f)
    if open(log).read().endswith('DONE\n'):
        with open(done, 'w') as f:
            f.write(text)
    return log


def ours(name, cmds):
    folder = os.path.join(OUT, 'ours', os.environ.get('BUILD_TYPE', 'debug'), name)
    os.makedirs(folder, exist_ok=True)
    log = os.path.join(folder, 'log')
    env = dict(os.environ, UU_LOG=log, UU_CMDS=cmds, UU_NEX=NEX, UU_TAP=TAP,
               PINESY_HARNESS_PROBE=os.path.join(HERE, 'ours.lua'),
               PINESY_HARNESS_RUNS=os.path.join(folder, 'runs'),
               PINESY_HARNESS_IMAGES=os.path.join(IMAGES, name))
    with open(os.path.join(folder, 'out'), 'w') as f:
        subprocess.run([sys.executable, os.path.join(HARNESS, 'run.py'), os.path.join(HERE, 'scenarios', 'play.scn')],
                       env=env, stdout=f, stderr=f)
    return log


def line_text(row, font):
    """32 characters: their codes, or the eight pixel rows of the original's."""
    if len(row) == 32:
        return row.decode('latin1')
    return ''.join(font.get(row[c::32], '?') for c in range(32))


def steps(log, font):
    out = []
    for line in open(log):
        key, _, value = line.rstrip('\n').partition(' ')
        if key == 'CMD':
            out.append({'CMD': value})
        elif key == 'SCR':
            s = bytes.fromhex(value)
            out[-1]['TEXT'] = [''.join(font.get(bytes(s[(r & 24) << 8 | y << 8 | (r & 7) << 5 | c] for y in range(8)), '?')
                                       for c in range(32)) for r in range(FIRST_ROW, LAST_ROW + 1)]
        elif key == 'TEXT':
            s = bytes.fromhex(value).decode('latin1')
            out[-1]['TEXT'] = [s[i * 32:i * 32 + 32] for i in range(LAST_ROW + 1 - FIRST_ROW)]
        elif key == 'LINES':
            # a scroll can write row 23 more than once, and a line then comes twice
            text = [line_text(bytes.fromhex(x), font) for x in value.split()]
            out[-1]['LINES'] = [x for x, _ in itertools.groupby(x for x in text if x.strip())]
        elif out:
            out[-1][key] = value
    return out


def compare(name):
    cmds = os.path.join(HERE, 'lists', name + '.cmd')
    if not os.path.exists(cmds):
        sys.exit(f'{cmds}: no such list')
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        a, b = pool.submit(original, name, cmds), pool.submit(ours, name, cmds)
        return logs_equal(name, a.result(), b.result())


def logs_equal(name, a, b):
    """Compares the two logs of a list. Returns the result and its report."""
    with open(setting('UU_ROM', 'the ROM of the 48K Spectrum'), 'rb') as f:
        rom = f.read()
    font = {rom[0x3D00 + 8 * i:0x3D08 + 8 * i]: chr(32 + i) for i in range(96)}
    whole = [open(x).read().endswith('DONE\n') for x in (a, b)]
    a, b = steps(a, font), steps(b, font)
    lines = []
    for i, (x, y) in enumerate(zip(a, b)):
        wrong = [k for k in ('CMD', 'SEED', 'VARS', 'ROOM', 'TEXT', 'LINES') if (i or k != 'LINES') and x.get(k) != y.get(k)]
        if wrong:
            lines.append(f'  step {i}, {x["CMD"]}: {" ".join(wrong)}')
            for k in wrong:
                p, q = x.get(k), y.get(k)
                if isinstance(p, list) and isinstance(q, list):
                    lines += [f'    |{u:32}|{v:32}|' for u, v in itertools.zip_longest(p, q, fillvalue='')]
                else:
                    lines += [f'    {p}', f'    {q}']
            break
    good = not lines and len(a) == len(b) and all(whole)
    return good, [f'{name}: {"equal" if good else "DIFFERENT"}, {len(a)} and {len(b)} steps, '
                  f'complete: {whole[0]} and {whole[1]}'] + lines


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    failed = False
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for good, lines in pool.map(compare, sys.argv[1:]):
            print(*lines, sep='\n', flush=True)
            failed |= not good
    return failed


if __name__ == '__main__':
    sys.exit(main())
