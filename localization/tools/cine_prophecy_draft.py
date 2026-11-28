#!/usr/bin/env python3
"""Draft Russian prophecy card from the ending cinematic (CINE 100, ~44-48 s).

The original is four lines of dark red text over the sword/sun image. This
erases the red glyphs (the sword is not red) and draws the Russian lines in
the same place. Rough draft; the final lettering can be redrawn by hand.

Usage:
  python3 cine_prophecy_draft.py in.png out.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 320, 200
FONT = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
LINES = [
    "ОНИ ПРИДУТ ИЗ ПУСТЫНИ,",
    "НЕСЯ ДРЕВНИЕ АРТЕФАКТЫ.",
    "ВРЕМЯ ИХ НЕ ОСТАНОВИТ.",
    "ВСЕ ТАЙНЫ БУДУТ РАСКРЫТЫ.",
]


def erase_red(pixels):
    work = pixels.copy()
    r, g, b = work[:, :, 0], work[:, :, 1], work[:, :, 2]
    red = (r > 30) & (r > g * 1.25 + 4) & (r > b * 1.25 + 4)
    red[85:] = False
    work[red] = (0, 0, 0)
    return work.clip(0, 255).astype(np.uint8)


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    image = Image.open(src).convert("RGB")
    if image.size != (W, H):
        image = image.resize((W, H), Image.Resampling.NEAREST)
    image = Image.fromarray(erase_red(np.array(image, dtype=np.float32)))
    draw = ImageDraw.Draw(image)
    draw.fontmode = "1"
    font = ImageFont.truetype(FONT, 13)
    for i, text in enumerate(LINES):
        draw.text((16, 15 + i * 16), text, font=font, fill=(150, 18, 10),
                  stroke_width=1, stroke_fill=(10, 0, 0), anchor="ls")
    image.save(dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
