#!/usr/bin/env python3
"""Plays the release as a player gets it, and compares its pictures.

usage: test/pictures.py

The SD card gets only the NEX, in a folder, and the NextZXOS browser starts it.
The first start downloads the TAP. Then, on two copies of that card, one run plays the list `win`, with GRAPH
to the original pictures and back at several locations, and one shows every
location. At each command the top 72 lines of Layer 2, through its palette,
must be art/enhanced/NNN.png, and the text and state of `win` must be those of
the original. Build first: make release. Needs PIL. The exit status is 0 when all is right.
"""
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys

os.environ['BUILD_TYPE'] = 'release'
import play  # noqa: E402
from PIL import Image  # noqa: E402

FOLDER = os.path.join(play.OUT, 'pictures')
IMAGES = os.path.join(play.IMAGES, 'pictures')
GRAPH_EVERY = 12                # commands of `win` between two uses of GRAPH


def level(c):
    """An 8-bit channel as the Next's 3 bits."""
    return (c * 7 + 127) // 255


def wanted(name, lines):
    with Image.open(name) as im:
        im = im.convert('RGB')
        assert im.size == (256, lines), name
        px = im.tobytes()
    return [(level(px[i]), level(px[i + 1]), level(px[i + 2])) for i in range(0, len(px), 3)]


def shown(run, n, lines):
    with open(os.path.join(run, f'dump-{n:03d}-ram.bin'), 'rb') as f:
        ram = f.read(256 * lines)
    with open(os.path.join(run, f'dump-{n:03d}-pal.bin'), 'rb') as f:
        pal = f.read()
    rgb = [(pal[2 * i] >> 5, pal[2 * i] >> 2 & 7, (pal[2 * i] & 3) << 1 | pal[2 * i + 1] & 1) for i in range(256)]
    with open(os.path.join(run, f'dump-{n:03d}-regs.txt')) as f:
        regs = f.read()
    return [rgb[i] for i in ram], regs


def session(name, scenario, cmds, image=None):
    """Runs a list. Returns its log and the run folder."""
    folder = os.path.join(FOLDER, name)
    os.makedirs(folder, exist_ok=True)
    listing, log = os.path.join(folder, 'list'), os.path.join(folder, 'log')
    with open(listing, 'w') as f:
        f.write(''.join(c + '\n' for c in cmds))
    scn = os.path.join(play.HERE, 'scenarios', scenario + '.scn')
    env = dict(os.environ, UU_LOG=log, UU_CMDS=listing, UU_NEX=play.NEX, UU_PICTURES='1',
               PINESY_HARNESS_PROBE=os.path.join(play.HERE, 'ours.lua'),
               PINESY_HARNESS_RUNS=os.path.join(folder, 'runs'), PINESY_HARNESS_IMAGES=os.path.join(IMAGES, name))
    cmd = [sys.executable, os.path.join(play.HARNESS, 'run.py'), scn] + (['--image', image] if image else ['--keep-image'])
    with open(os.path.join(folder, 'out'), 'w') as f:
        subprocess.run(cmd, env=env, stdout=f, stderr=f)
    return log, os.path.realpath(os.path.join(folder, 'runs', scenario, 'latest'))


def check(name, log, run):
    """The lines of the report, and True when every picture is right."""
    enhanced, original, wrong = {}, set(), []
    with open(log) as f:
        text = f.read()
    for n, what, pos in re.findall(r'^SHOT (\d+) (\w+) (\d+)$', text, re.M):
        n, pos = int(n), int(pos)
        if what == 'title':
            continue
        lines = 192 if what == 'loading' else 72
        png = os.path.join(play.TOP, 'art', 'loading/screen.png' if what == 'loading' else f'enhanced/{pos:03d}.png')
        got, regs = shown(run, n, lines)
        want = wanted(png, lines)
        bad = sum(a != b for a, b in zip(got, want))
        if what == 'original':
            original.add(pos)
            if not bad:
                wrong.append(f'shot {n}, location {pos}: GRAPH left the enhanced picture')
        elif bad:
            wrong.append(f'shot {n}, {what}, location {pos}: {bad} pixels differ')
        if what == 'enhanced':
            enhanced[pos] = enhanced.get(pos, 0) + 1
        if n == 1:
            first = ' '.join(regs.split())
    whole = text.endswith('DONE\n')
    lines = [f'{name}: complete: {whole}, enhanced pictures compared: '
             f'{sum(enhanced.values())} at {len(enhanced)} locations, original shown at {sorted(original)}',
             f'  registers at the loading screen: {first}'] + ['  ' + w for w in wrong]
    return whole and not wrong, lines, set(enhanced)


def main():
    if os.path.isdir(FOLDER):
        shutil.rmtree(FOLDER)
    log, run = session('player', 'player', [])
    card = os.path.realpath(os.path.join(run, 'sd.img'))
    good, lines, _ = check('first start', log, run)
    print(*lines, sep='\n', flush=True)

    with open(os.path.join(play.HERE, 'lists', 'win.cmd')) as f:
        win = f.read().splitlines()
    graph = []
    for i, c in enumerate(win, 1):
        graph += [c] + (['%graph'] if i % GRAPH_EVERY == 0 and i < len(win) else [])
    # Flag 86 says that the player moved. LOOK does not draw the picture.
    tour = []
    for part in ('tour1', 'tour2'):
        with open(os.path.join(play.HERE, 'lists', part + '.cmd')) as f:
            for c in f.read().splitlines():
                tour += ['=86 1', c.replace('LOOK', 'HELP')]
    jobs = {'win': graph, 'tour': tour}
    copies = {}
    for name in jobs:
        copies[name] = os.path.join(IMAGES, name + '.img')
        subprocess.run(['cp', '-c', card, copies[name]], check=True)
    os.remove(card)
    try:
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            runs = {n: pool.submit(session, n, 'again', c, copies[n]) for n, c in jobs.items()}
            runs = {n: r.result() for n, r in runs.items()}
    finally:
        for path in copies.values():
            os.remove(path)
    seen = set()
    for name, (log, run) in runs.items():
        ok, lines, places = check(name, log, run)
        good = good and ok
        seen |= places
        print(*lines, sep='\n', flush=True)
    all_places = {int(p[:3]) for p in os.listdir(os.path.join(play.TOP, 'art', 'enhanced')) if p[:3].isdigit()}
    print(f'locations with a picture that were not seen: {sorted(all_places - seen)}')
    same, lines = play.logs_equal('win', play.original('win', os.path.join(play.HERE, 'lists', 'win.cmd')), runs['win'][0])
    print(*lines, sep='\n')
    return not (good and same and seen == all_places)


if __name__ == '__main__':
    sys.exit(main())
