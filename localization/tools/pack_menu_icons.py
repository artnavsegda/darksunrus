#!/usr/bin/env python3
"""Pack the Russian title-menu word pictures into RESOURCE.GFF's ICONs.

The title menu's words are ICON 2048-2051, four frames each (normal, lit,
disabled, pressed), drawn from palette 1001. The yuan-ti mod uses true-colour
PNGs; the DOS engine needs the same words as indexed SSI image frames.

Usage:
  python3 pack_menu_icons.py --gff RESOURCE.GFF --pngdir mods/Russian/ICON --out RESOURCE_menu.GFF
"""
import os
import argparse
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GFF_CAT = os.environ.get(
    'GFF_CAT', '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/repos/opends/target/release/gff-cat')
ICONS = (2048, 2049, 2050, 2051)


def palette(path):
    data = Path(path).read_bytes()
    rgb = np.zeros((256, 3), np.int32)
    for i in range(256):
        for c in range(3):
            v = data[i * 3 + c]
            rgb[i, c] = (v << 2) | (v >> 4)
    return rgb


def rle(data):
    out = bytearray()
    i = 0
    while i < len(data):
        j = i + 1
        while j < len(data) and data[j] == data[i] and j - i < 128:
            j += 1
        if j - i >= 4:
            out.append(((j - i - 1) << 1) | 1)
            out.append(data[i])
            i = j
            continue
        k = i
        lit = bytearray()
        while k < len(data) and len(lit) < 128:
            if k + 3 < len(data) and data[k] == data[k + 1] == data[k + 2] == data[k + 3]:
                break
            lit.append(data[k])
            k += 1
        out.append((len(lit) - 1) << 1)
        out.extend(lit)
        i = k
    return bytes(out)


def indexed(image, pal):
    a = np.array(image.convert('RGBA'))
    h, w = a.shape[:2]
    rgb = a[:, :, :3].astype(np.int32)
    opaque = a[:, :, 3] >= 128
    idx = np.zeros((h, w), np.uint8)
    if opaque.any():
        px = rgb[opaque]
        # 256 palette rows; nearest by squared distance
        d = ((px[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2)
        idx[opaque] = d.argmin(axis=1).astype(np.uint8)
    return idx, opaque


def frame_bytes(idx, opaque):
    h, w = idx.shape
    out = bytearray(struct.pack('<HH', w, h))
    for y in range(h):
        xs = np.where(opaque[y])[0]
        if len(xs) == 0:
            continue
        out.append(y)
        segments = []
        start = xs[0]
        end = start
        for x in xs[1:]:
            if x == end + 1:
                end = x
            else:
                segments.append((start, idx[y, start:end + 1]))
                start = end = x
        segments.append((start, idx[y, start:end + 1]))
        for n, (sx, data) in enumerate(segments):
            emit_run(out, sx, data, last=(n == len(segments) - 1))
    out.append(0xFF)
    return bytes(out)


def emit_run(out, x, data, last):
    chunks = []
    pos = 0
    while pos < len(data):
        size = min(255, len(data) - pos)
        while size > 1 and len(rle(data[pos:pos + size])) > 255:
            size -= 1
        chunks.append((pos, size, rle(data[pos:pos + size])))
        pos += size
    for n, (off, size, comp) in enumerate(chunks):
        flags = 0x80 if last and n == len(chunks) - 1 else 0
        xx = x + off
        if xx >= 256:
            xx -= 256
            flags |= 0x01
        out += bytes((xx, flags, size, len(comp))) + comp


def container(frames):
    header = 4 + 2 + 4 * len(frames)
    offsets = []
    at = header
    for f in frames:
        offsets.append(at)
        at += len(f)
    out = bytearray(struct.pack('<IH', at, len(frames)))
    for o in offsets:
        out += struct.pack('<I', o)
    for f in frames:
        out += f
    return bytes(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gff', required=True)
    ap.add_argument('--pngdir', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--palette', default=None)
    args = ap.parse_args()
    pal_path = args.palette or '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/pal1001.bin'
    pal = palette(pal_path)
    cur = args.gff
    for icon in ICONS:
        frames = []
        folder = Path(args.pngdir) / str(icon)
        sizes = []
        for n in range(4):
            p = folder / f'{n}.png'
            if p.exists():
                im = Image.open(p)
                idx, opaque = indexed(im, pal)
                frames.append(frame_bytes(idx, opaque))
                sizes.append(im.size)
            else:
                # The original 1x1 disabled frame: one transparent pixel.
                frames.append(frame_bytes(np.zeros((1, 1), np.uint8), np.zeros((1, 1), bool)))
                sizes.append((1, 1))
        data = container(frames)
        tmp = f'/tmp/icon-{icon}.bin'
        Path(tmp).write_bytes(data)
        out = cur if cur != args.gff else args.out
        r = subprocess.run([GFF_CAT, 'replace', cur, 'ICON', str(icon), tmp, '-o', out],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(r.stderr)
        print(f'ICON {icon}: {sizes}, {len(data)} bytes')
        cur = out
    print('wrote', cur)


if __name__ == '__main__':
    main()
