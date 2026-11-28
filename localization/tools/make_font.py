#!/usr/bin/env python3
"""Build the Russian FONT 100 from the thin 5x7 Cyrillic BDF.

The original Dark Sun font is 9 px tall with a 1 px drop shadow
(foreground 254, shadow 20, offset +1/+1).  The CP866 8x8 font used
earlier is 2 px bold at this size, so Ж/Ш/Щ visually merge.  This
builder uses the 1 px 5x7 Cyrillic glyphs and adds the same shadow.

Usage:
  python3 work/make_font.py --bdf /tmp/5x7.bdf \
      --gff original/RESOURCE.GFF --out build/RESOURCE.GFF
"""
import os
import argparse
import re
import struct
import subprocess
import sys

sys.path.insert(0, '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/repos/yuan-ti/src')
from gff import GffFile

FG = 254
SHADOW = 20
HEIGHT = 9
GFF_CAT = os.environ.get(
    'GFF_CAT', '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/repos/opends/target/release/gff-cat')

# game glyph code -> Cyrillic display character (inverse of cyrillic_rules.txt)
GLYPH_TO_RU = {
    'A': 'А', 'a': 'а', 'B': 'Б', 'b': 'б', 'C': 'В', 'c': 'в',
    'D': 'Г', 'd': 'г', 'E': 'Д', 'e': 'д', 'F': 'Е', 'f': 'е',
    'G': 'Ё', 'g': 'ё', 'H': 'Ж', 'h': 'ж', 'I': 'З', 'i': 'з',
    'J': 'И', 'j': 'и', 'K': 'Й', 'k': 'й', 'L': 'К', 'l': 'к',
    'M': 'Л', 'm': 'л', 'N': 'М', 'n': 'м', 'O': 'Н', 'o': 'н',
    'P': 'О', 'p': 'о', 'Q': 'П', 'q': 'п', 'R': 'Р', 'r': 'р',
    'S': 'С', 's': 'с', 'T': 'Т', 't': 'т', 'U': 'У', 'u': 'у',
    'V': 'Ф', 'v': 'ф', 'W': 'Х', 'w': 'х', 'X': 'Ц', 'x': 'ц',
    'Y': 'Ч', 'y': 'ч', 'Z': 'Ш', 'z': 'ш', '%': 'Щ', '}': 'щ',
    '[': 'Ъ', '~': 'ъ', ']': 'Ы', '@': 'ы', '^': 'Ь', '"': 'ь',
    '`': 'Э', '+': 'э', '{': 'Ю', '#': 'ю', '|': 'Я', '/': 'я',
}


def parse_bdf(path):
    txt = open(path, encoding='latin-1').read()
    out = {}
    for block in re.findall(r'STARTCHAR.*?ENDCHAR', txt, re.S):
        m = re.search(r'ENCODING (\d+)', block)
        if not m:
            continue
        code = int(m.group(1))
        bb = re.search(r'BBX (\d+) (\d+) (-?\d+) (-?\d+)', block)
        w, h, xo, yo = map(int, bb.groups())
        bm = re.search(r'BITMAP\n(.*?)ENDCHAR', block, re.S).group(1)
        rows = []
        for line in bm.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            v = int(line, 16)
            rows.append([bool(v & (0x80 >> i)) for i in range(w)])
        out[code] = (w, rows)
    return out


def add_dots(rows, y=0, cols=(1, 3)):
    """Place a diaeresis on an all-zero row above the letter."""
    while len(rows) <= y:
        rows.append([False] * len(rows[0]))
    for c in cols:
        if c < len(rows[y]):
            rows[y][c] = True


def render_glyph(rows, top=0, shadow=True, dx=1, dy=1):
    """NxM source rows -> (width, 9 rows of palette values) with optional shadow."""
    if not rows:
        return 1, [0] * HEIGHT
    w = len(rows[0])
    width = w + max(0, dx) if shadow else w
    canvas = [[0] * width for _ in range(HEIGHT)]
    ink = []
    for y, row in enumerate(rows):
        for x, on in enumerate(row):
            if on:
                ink.append((x, y + top))
    if shadow:
        for x, y in ink:
            sx, sy = x + dx, y + dy
            if 0 <= sy < HEIGHT and 0 <= sx < width:
                canvas[sy][sx] = SHADOW
    for x, y in ink:
        if y < HEIGHT:
            canvas[y][x] = FG
    return width, [v for row in canvas for v in row]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bdf', required=True)
    ap.add_argument('--gff', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--top', type=int, default=0,
                    help='row offset for the BDF bitmap inside the 9px cell')
    ap.add_argument('--shadow', action='store_true',
                    help='add a drop shadow')
    ap.add_argument('--shadow-dx', type=int, default=1)
    ap.add_argument('--shadow-dy', type=int, default=1)
    args = ap.parse_args()

    bdf = parse_bdf(args.bdf)
    g = GffFile.create(open(args.gff, 'rb').read())
    font = g.get_resource_data('FONT', 100)
    if font[2] != HEIGHT:
        raise SystemExit(f'unexpected font height {font[2]}')
    offs = [struct.unpack_from('<H', font, 264 + i * 2)[0] for i in range(256)]

    def old_glyph(code):
        o = offs[code]
        w = struct.unpack_from('<H', font, o)[0]
        return w, font[o + 2:o + 2 + w * HEIGHT]

    new = {}
    missing = []
    for code_s, ru in GLYPH_TO_RU.items():
        code = ord(code_s)
        u = ord(ru)
        if u not in bdf:
            missing.append(ru)
            new[code] = old_glyph(code)
            continue
        w, rows = bdf[u]
        rows = [list(r) for r in rows]
        width, pixels = render_glyph(rows, top=args.top, shadow=args.shadow, dx=args.shadow_dx, dy=args.shadow_dy)
        new[code] = (width, bytes(pixels))

    if missing:
        print('missing in BDF:', ''.join(missing), file=sys.stderr)

    # keep every non-Cyrillic glyph as in the original
    for code in range(256):
        if code not in new:
            new[code] = old_glyph(code)

    out = bytearray(font[:776])
    offs_new = []
    for code in range(256):
        offs_new.append(len(out))
        w, pix = new[code]
        out += struct.pack('<H', w) + pix
    for i, o in enumerate(offs_new):
        struct.pack_into('<H', out, 264 + i * 2, o)

    body_path = args.out + '.font'
    open(body_path, 'wb').write(out)
    r = subprocess.run([GFF_CAT, 'replace', args.gff, 'FONT', '100', body_path,
                        '-o', args.out], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    print(f'wrote {args.out}: {len(out)} bytes, {len(GLYPH_TO_RU)} Cyrillic glyphs')


if __name__ == '__main__':
    main()
