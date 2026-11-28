#!/usr/bin/env python3
"""Replace the English text of the arena proclamation (CINE BMA 9, chunk 0
frame 0) with Russian, keeping the parchment, its edges and the seal.

The frame is indexed: parchment 125-128, ink 186, black 2. The text pixels are
replaced by nearby parchment indices and the Russian lines are drawn with the
ink index, so the original palette is untouched.

Usage:
  python3 cine_order.py <frame.idx> <bma9.bin> <out-bma9.bin>
"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/Supplemental/Baskerville.ttc"
INK = 186
W, H = 320, 200
# The six body lines and the closing one, as baselines in the original.
LINES = [
    ("Волею Могущественного и", 50),
    ("Всемогущего короля Тектуктитлая,", 66),
    ("все рабы, способные носить меч,", 82),
    ("должны сражаться на арене. Смерть", 98),
    ("станет платой гладиаторам", 114),
    ("за слабость.", 130),
    ("Да начнутся игры!", 155),
]
# Rows the original text occupies, and the seal that must survive.
TEXT_ROWS = [(30, 136), (139, 160)]
SEAL = (134, 190, 192, 278)  # y0, y1, x0, x1


def rle(data):
    """In-run RLE: even code = literal, odd = repeat (code/2 + 1 bytes)."""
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


def encode_frame(pixels):
    frame = bytearray(struct.pack("<HH", W, H))
    for y in range(H):
        row = pixels[y * W:(y + 1) * W]
        pieces = []
        start = 0
        while start < W:
            size = min(255, W - start)
            while size > 1 and len(rle(row[start:start + size])) > 255:
                size -= 1
            pieces.append((start, row[start:start + size]))
            start += size
        frame.append(y)
        for n, (x, piece) in enumerate(pieces):
            comp = rle(piece)
            flags = 0x80 if n == len(pieces) - 1 else 0
            if x >= 256:
                x -= 256
                flags |= 0x01
            frame += bytes((x, flags, len(piece), len(comp))) + comp
    frame.append(0xFF)
    return bytes(frame)


def fill_text(pixels):
    """Parchment indices over the English ink, grown from the pixels around it."""
    mask = np.zeros((H, W), bool)
    for y0, y1 in TEXT_ROWS:
        mask[y0:y1, 40:300] = True
    mask &= pixels == INK
    sy0, sy1, sx0, sx1 = SEAL
    mask[sy0:sy1, sx0:sx1] = False
    work = pixels.copy()
    todo = mask.copy()
    rng = np.random.default_rng(7)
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
    mask = np.array(canvas) >= 128
    pixels[mask] = INK
    return pixels


def main():
    idx_path, bma_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    pixels = np.fromfile(idx_path, dtype=np.uint8)
    pixels = fill_text(pixels.reshape(H, W)).reshape(-1)
    pixels = draw_text(pixels.reshape(H, W)).reshape(-1)

    bma = bytearray(bma_path.read_bytes())
    chunk_len = struct.unpack_from("<I", bma, 4 + 2)[0]  # first offset = first frame
    # The ACF's chunk table says chunk 0 is 55720 bytes; its two frames are
    # [header][frame0][frame1]. Keep frame 1 exactly as it is.
    count, off0, off1 = struct.unpack_from("<HII", bma, 4)
    assert count == 2 and off0 < off1
    original_chunk = bma[:55720]
    frame1 = original_chunk[off1:]
    frame0 = encode_frame(pixels)
    header_len = 4 + 2 + 4 * 2
    container = bytearray(struct.pack("<IHII", 0, 2, header_len, header_len + len(frame0)))
    container += frame0 + frame1
    container[0:4] = struct.pack("<I", len(container))
    if len(container) > 55720:
        raise SystemExit(f"new chunk {len(container)} > original 55720")
    container += b"\0" * (55720 - len(container))
    bma[:55720] = container
    out_path.write_bytes(bma)
    print(f"frame0 {len(frame0)} bytes; chunk {len(container)} / 55720; wrote {out_path}")


if __name__ == "__main__":
    main()
