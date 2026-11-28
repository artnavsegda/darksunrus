#!/usr/bin/env python3
"""Bake the Russian intro/ending card drafts into CINE.GFF.

Each draft is quantized to the palette that the cinematic uses for that BMP,
encoded as a one-frame BMP resource, and replaces the original chunk.

Usage:
  python3 bake_cine.py <CINE.GFF> <draft-dir> <out.GFF>
"""
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from cine_order import encode_frame, rle  # noqa: E402

# BMP id -> (draft file, palette id)
MAPPING = [
    (1, 'ru-ssi-draft.png', 1),
    (2, 'ru-adnd-draft.png', 2),
    (3, 'ru-title-draft.png', 3),
    (10, None, 8),
    (11, None, 8),
    (14, 'credits-draft/ru-en-cine100-050.png', 10),
    (15, 'credits-draft/ru-en-cine100-070.png', 10),
    (16, 'credits-draft/ru-en-cine100-080.png', 10),
    (17, 'credits-draft/ru-en-cine100-090.png', 10),
    (18, 'credits-draft/ru-en-cine100-110.png', 10),
    (19, 'credits-draft/ru-en-cine100-120.png', 10),
    (20, 'credits-draft/ru-en-cine100-140.png', 10),
]


VICTORY = [
    "ТЫ ПОДНИМАЕШЬ ПОГИБЕЛЬ ДРАКОНОВ",
    "НАД РАЗБИТЫМ ТЕЛОМ КРАКСИСА.",
    "ОСТАТКИ ЕГО АРМИИ БЕГУТ,",
    "И ТАК НАЧИНАЕТСЯ ЛЕГЕНДА....",
]
PROPHECY = [
    "ОНИ ПРИДУТ ИЗ ПУСТЫНИ,",
    "НЕСЯ ДРЕВНИЕ АРТЕФАКТЫ.",
    "ВРЕМЯ ИХ НЕ ОСТАНОВИТ.",
    "ВСЕ ТАЙНЫ БУДУТ РАСКРЫТЫ.",
]
OVERLAYS = {
    10: (VICTORY, 12, 12, 16, 90),
    11: (PROPHECY, 13, 16, 15, 109),
}
FONT = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'


def encode_overlay(pixels):
    """Encode only non-zero runs, leaving the rest transparent."""
    frame = bytearray(struct.pack('<HH', 320, 200))
    for y in range(200):
        row = pixels[y * 320:(y + 1) * 320]
        runs = []
        x = 0
        while x < 320:
            if row[x] == 0:
                x += 1
                continue
            j = x + 1
            while j < 320 and row[j] != 0:
                j += 1
            runs.append((x, row[x:j]))
            x = j
        if not runs:
            continue
        frame.append(y)
        for n, (start, piece) in enumerate(runs):
            comp = rle(piece)
            flags = 0x80 if n == len(runs) - 1 else 0
            if start >= 256:
                start -= 256
                flags |= 0x01
            frame += bytes((start, flags, len(piece), len(comp))) + comp
    frame.append(0xFF)
    return struct.pack('<IHI', 10 + len(frame), 1, 10) + bytes(frame)


def overlay_frame(bmp):
    lines, size, x, y, fill = OVERLAYS[bmp]
    image = Image.new('P', (320, 200), 0)
    draw = ImageDraw.Draw(image)
    draw.fontmode = '1'
    font = ImageFont.truetype(FONT, size)
    for i, text in enumerate(lines):
        draw.text((x, y + i * 16), text, font=font, fill=fill,
                  stroke_width=1, stroke_fill=253, anchor='ls')
    return encode_overlay(bytes(image.getdata()))


def palette_bytes(data, number):
    # The palette is read through the same gff-cat the replacements use.
    with tempfile.NamedTemporaryFile(suffix='.pal', delete=False) as f:
        path = f.name
    subprocess.run([GFF_CAT, 'extract', str(src), 'PAL', str(number), '-o', path],
                   check=True, capture_output=True)
    raw = Path(path).read_bytes()
    Path(path).unlink()
    return bytes(min(255, c * 255 // 63) for c in raw)


def frame_for(image_path, pal8):
    image = Image.open(image_path).convert('RGB')
    if image.size != (320, 200):
        image = image.resize((320, 200), Image.Resampling.NEAREST)
    pimage = Image.new('P', (1, 1))
    pimage.putpalette(pal8)
    indexed = image.quantize(palette=pimage, dither=Image.Dither.FLOYDSTEINBERG)
    frame = encode_frame(bytes(indexed.getdata()))
    return struct.pack('<IHI', 10 + len(frame), 1, 10) + frame


def main():
    global src, GFF_CAT
    src, drafts, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    GFF_CAT = os.environ.get(
        'GFF_CAT', '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/repos/opends/target/release/gff-cat')
    cur = src
    with tempfile.TemporaryDirectory(prefix='bake-cine-') as tmp:
        tmp = Path(tmp)
        for bmp, name, pal in MAPPING:
            frame = overlay_frame(bmp) if bmp in OVERLAYS else frame_for(drafts / name, palette_bytes(cur, pal))
            chunk = tmp / f'bmp-{bmp}.bin'
            chunk.write_bytes(frame)
            nxt = tmp / f'step-{bmp}.gff'
            subprocess.run([GFF_CAT, 'replace', str(cur), 'BMP', str(bmp), str(chunk), '-o', str(nxt)],
                           check=True, capture_output=True)
            cur = nxt
            print(f'BMP {bmp:>2} <- {name if name else "overlay"} (PAL {pal}, {len(frame)} bytes)')
        out.write_bytes(cur.read_bytes())
    print('wrote', out)

if __name__ == '__main__':
    main()
