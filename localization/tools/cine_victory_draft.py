#!/usr/bin/env python3
"""Draft Russian victory card from the ending cinematic (CINE 100, ~42 s).

Four lines of pale-gold text over the sword/sun image. Erases the bright
glyphs, then draws the Russian lines in their place.

Usage:
  python3 cine_victory_draft.py in.png out.png
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 320, 200
FONT = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
LINES = [
    "ТЫ ПОДНИМАЕШЬ ПОГИБЕЛЬ ДРАКОНОВ",
    "НАД РАЗБИТЫМ ТЕЛОМ КРАКСИСА.",
    "ОСТАТКИ ЕГО АРМИИ БЕГУТ,",
    "И ТАК НАЧИНАЕТСЯ ЛЕГЕНДА....",
]


def erase(image):
    source = np.array(image, dtype=np.uint8)
    pad = 12
    patch = cv2.medianBlur(source[0:84 + pad, :], 31)
    source[0:84, :] = patch[0:84, :]
    return Image.fromarray(source)


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    image = Image.open(src).convert("RGB")
    if image.size != (W, H):
        image = image.resize((W, H), Image.Resampling.NEAREST)
    image = erase(image)
    draw = ImageDraw.Draw(image)
    draw.fontmode = "1"
    font = ImageFont.truetype(FONT, 11)
    for i, text in enumerate(LINES):
        draw.text((12, 16 + i * 16), text, font=font, fill=(238, 216, 150),
                  stroke_width=1, stroke_fill=(20, 8, 0), anchor="ls")
    image.save(dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
