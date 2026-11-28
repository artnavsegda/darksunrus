#!/usr/bin/env python3
"""Replace the opening parchment's English text (CINE BMA 8, chunk 0, frame 0)
with Russian, keeping the parchment and its edges.

The frame is indexed: parchment 220-224, ink 205. Text pixels are filled from
the surrounding parchment and the Russian lines are drawn with the ink index.

Usage:
  python3 cine_intro.py <frame.idx> <bma8.bin> <out-bma8.bin>
"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from cine_order import encode_frame, rle  # same row RLE, 320x200

FONT = "/System/Library/Fonts/Supplemental/Baskerville.ttc"
INK = 205
W, H = 320, 200
LINES = [
    ("Когда-то пышный и прекрасный", 48),
    ("мир Тёмного Солнца теперь мрачен", 64),
    ("и смертоносен. Короли-колдуны", 80),
    ("правят городами-государствами,", 96),
    ("сокрушая жизнь и свободу в жажде", 112),
    ("власти. В Драе рабы питают силу", 128),
    ("короля-колдуна в бесконечном", 144),
    ("танце смерти.", 160),
]


def fill_text(pixels):
    mask = np.zeros((H, W), bool)
    mask[28:168, 32:309] = True
    mask &= pixels <= 212
    work = pixels.copy()
    todo = mask.copy()
    rng = np.random.default_rng(11)
    for _ in range(200):
        if not todo.any():
            break
        ys, xs = np.where(todo)
        for y, x in zip(ys, xs):
            options = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < H and 0 <= nx < W and not todo[ny, nx]:
                        options.append(work[ny, nx])
            if options:
                work[y, x] = options[rng.integers(len(options))]
                todo[y, x] = False
    return work


def draw_text(pixels):
    canvas = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, 12, index=1)
    for text, baseline in LINES:
        draw.text((50, baseline), text, font=font, fill=255, anchor="ls")
    pixels[np.array(canvas) >= 128] = INK
    return pixels


def main():
    idx_path, bma_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    pixels = np.fromfile(idx_path, dtype=np.uint8).reshape(H, W)
    pixels = draw_text(fill_text(pixels)).reshape(-1)

    bma = bytearray(bma_path.read_bytes())
    count = struct.unpack_from("<H", bma, 4)[0]
    offsets = list(struct.unpack_from("<" + "I" * count, bma, 6))
    chunk_len = 65368  # ACF chunk table: BMA 8 chunk 0
    frames = [bma[offsets[i]:(offsets[i + 1] if i + 1 < count else chunk_len)] for i in range(count)]
    frames[0] = encode_frame(pixels)
    header_len = 4 + 2 + 4 * count
    new_offsets = []
    at = header_len
    for f in frames:
        new_offsets.append(at)
        at += len(f)
    container = bytearray(struct.pack("<IH", at, count))
    for o in new_offsets:
        container += struct.pack("<I", o)
    for f in frames:
        container += f
    if len(container) > chunk_len:
        raise SystemExit(f"new chunk {len(container)} > original {chunk_len}")
    container += b"\0" * (chunk_len - len(container))
    bma[:chunk_len] = container
    out_path.write_bytes(bma)
    print(f"frame0 {len(frames[0])} bytes; chunk {len(container)}/{chunk_len}; wrote {out_path}")


if __name__ == "__main__":
    main()
