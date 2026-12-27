#!/usr/bin/env python3
"""Tests of the program itself, with pinesy-harness.

usage: test/run.py [JOB ...]

  keys       the title, the input line, its history, GRAPH, SAVE and LOAD
  first      the download from the real server, then a run with no download

With no JOB, all of them, at the same time. Build first: make. The exit status
is 0 when all passed.
"""
import concurrent.futures
import os
import subprocess
import sys

import play

JOBS = {'keys': ['keys'], 'first': ['first', 'second']}


def job(name):
    folder = os.path.join(play.OUT, 'jobs', name)
    os.makedirs(folder, exist_ok=True)
    env = dict(os.environ, UU_NEX=play.NEX, UU_TAP=play.TAP, UU_LOG=os.path.join(folder, 'log'),
               PINESY_HARNESS_PROBE='', PINESY_HARNESS_RUNS=os.path.join(folder, 'runs'),
               PINESY_HARNESS_IMAGES=os.path.join(play.IMAGES, name))
    image, lines, good = None, [], True
    if name == 'keys':
        env['UU_GRAPH'] = '{GRAPH}'
        env['PINESY_HARNESS_PROBE'] = os.path.join(play.HERE, 'keys.lua')
    try:
        for i, scenario in enumerate(JOBS[name]):
            last = i + 1 == len(JOBS[name])
            cmd = [sys.executable, os.path.join(play.HARNESS, 'run.py'),
                   os.path.join(play.HERE, 'scenarios', scenario + '.scn')]
            cmd += (['--image', image] if image else []) + ([] if last else ['--keep-image'])
            run = subprocess.run(cmd, env=env, capture_output=True, text=True)
            with open(os.path.join(folder, scenario + '.out'), 'w') as f:
                f.write(run.stdout + run.stderr)
            lines += ['  ' + x for x in run.stdout.splitlines() if x.startswith(('expect', 'check'))]
            good = good and run.returncode == 0 and not any('DIFFER' in x for x in lines)
            if not last:
                image = os.path.realpath(os.path.join(folder, 'runs', scenario, 'latest', 'sd.img'))
    finally:
        if image:
            os.remove(image)
    if name == 'keys':
        with open(env['UU_LOG']) as f:
            lines = ['  ' + x for x in f.read().splitlines()]
        good = good and lines[-1] == '  DONE' and not any('FAIL' in x for x in lines)
    return good, [f'{name}: {"passed" if good else "FAILED"}'] + lines


def main():
    failed = False
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for good, lines in pool.map(job, sys.argv[1:] or JOBS):
            print(*lines, sep='\n', flush=True)
            failed |= not good
    return failed


if __name__ == '__main__':
    sys.exit(main())
