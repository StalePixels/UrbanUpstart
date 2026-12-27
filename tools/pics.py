#!/usr/bin/env python3
"""Makes the pictures that go after the program in the NEX file.

usage: pics.py pack OUTDIR PNG...    art/enhanced/NNN.png -> OUTDIR/NNN.pic
       pics.py join OUT PIC...       NNN.pic -> OUT

A PNG has an 8-bit palette. NNN is the location, 001 to 100, and its picture
is 256x72.

A .pic file is the palette, 512 bytes in the 9-bit form, then the length of
each stream, 2 bytes, then the streams, one for each 8K of pixels from the
top. A stream is zx7. When zx7 does not make it smaller, it is the pixels as
they are, and bit 15 of its length is set.

The joined file is the .pic files, then a table. SPO/OGE's data comes after it in
the NEX. The table has 101 places of 4 bytes, for locations 0 to 100. A place is
a negative offset from the end of the joined file, or 0 for no picture.

zx7 runs in z88dk's Docker image, $Z88DK_IMAGE or z88dk/z88dk:latest.
"""
import os
import re
import struct
import subprocess
import sys
import tempfile

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP = os.path.join(TOP, 'lib', 'gitinit2gameshit', 'tools', 'sp.py')
IMAGE = os.environ.get('Z88DK_IMAGE', 'z88dk/z88dk:latest')
PAGE = 8192


def read(path):
    with open(path, 'rb') as f:
        return f.read()


def write(path, data):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


def convert(png, width, height):
    """The indexes of a PNG and its palette, as sp.py gfx makes them."""
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'picture.spr')
        run = subprocess.run([sys.executable, SP, 'gfx', 'sprites', png, '--cell', f'{width}x{height}', '--out', out],
                             capture_output=True, text=True)
        if run.returncode:
            sys.exit(f'{png}: {(run.stderr or run.stdout).strip()}')
        pixels, palette = read(out), read(os.path.join(tmp, 'picture.nxp'))
    if len(pixels) != width * height:
        sys.exit(f'{png}: not {width}x{height}')
    for i in sorted(set(pixels)):
        if palette[2 * i] == 0xE3:
            sys.exit(f'{png}: index {i} has the colour that Layer 2 does not show (0xE3)')
    return pixels, palette


def pack(jobs):
    """Writes the .pic files. jobs: (path, pixels, palette)."""
    with tempfile.TemporaryDirectory() as tmp:
        for n, (_, pixels, _) in enumerate(jobs):
            for at in range(0, len(pixels), PAGE):
                write(os.path.join(tmp, f'{n}_{at // PAGE}'), pixels[at:at + PAGE])
        # One container for all the streams, on every core that Docker has.
        subprocess.run(['docker', 'run', '--rm', '--user', f'{os.getuid()}:{os.getgid()}', '-v', f'{tmp}:/w', '-w', '/w',
                        IMAGE, 'sh', '-c', 'ls | xargs -P "$(nproc)" -n 1 z88dk-zx7 > /dev/null'], check=True)
        for n, (path, pixels, palette) in enumerate(jobs):
            lengths, streams = b'', b''
            for at in range(0, len(pixels), PAGE):
                plain = pixels[at:at + PAGE]
                data = read(os.path.join(tmp, f'{n}_{at // PAGE}.zx7'))
                flag = 0
                if len(data) >= len(plain):
                    data, flag = plain, 0x8000
                lengths += struct.pack('<H', len(data) | flag)
                streams += data
            write(path, palette + lengths + streams)
            print(f'{path}: {512 + len(lengths) + len(streams)} bytes')


def main():
    args = sys.argv[1:]
    if len(args) >= 3 and args[0] == 'pack':
        jobs = []
        for png in args[2:]:
            name = re.fullmatch(r'(\d{3})\.png', os.path.basename(png))
            if not name or not 1 <= int(name[1]) <= 100:
                sys.exit(f'{png}: the name is not a location, 001.png to 100.png')
            jobs.append((os.path.join(args[1], name[1] + '.pic'), *convert(png, 256, 72)))
        pack(jobs)
    elif len(args) >= 3 and args[0] == 'join':
        table, body = [0] * 101, b''
        end = 4 * len(table) + sum(os.path.getsize(pic) for pic in args[2:])
        for pic in args[2:]:
            name = os.path.splitext(os.path.basename(pic))[0]
            table[int(name)] = len(body) - end
            body += read(pic)
        write(args[1], body + struct.pack('<101i', *table))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
