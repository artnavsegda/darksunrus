#!/usr/bin/env python3
"""Draft Russian AD&D legal card (CINE ACF 1, ~8-23 s).

Keeps the AD&D logo, the 2nd Edition mark and the TSR logo; replaces the
English taglines and the small trademark notice. The notice is a draft
translation for review; legal wording may need to stay in English.

Usage:
  python3 cine_adnd_draft.py in.png out.png
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 320, 200
BOLD = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
ITALIC = "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf"

TOP = "Официальный"
PRODUCT = "КОМПЬЮТЕРНЫЙ ПРОДУКТ"
LEGAL = [
    "ADVANCED DUNGEONS & DRAGONS, ЛОГОТИП TSR",
    "И DARK SUN ЯВЛЯЮТСЯ ТОВАРНЫМИ ЗНАКАМИ,",
    "ПРИНАДЛЕЖАЩИМИ TSR, INC.,",
    "И ИСПОЛЬЗУЮТСЯ ПО ЛИЦЕНЗИИ.",
    "ЛЕЙК-ЖЕНЕВА, ВИСКОНСИН, США.",
]


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    image = Image.open(src).convert("RGB")
    if image.size != (W, H):
        image = image.resize((W, H), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(image)

    # Black out the English text areas; the background is a flat black.
    draw.rectangle((18, 34, 112, 54), fill=(0, 0, 0))
    draw.rectangle((80, 84, 250, 122), fill=(0, 0, 0))
    draw.rectangle((48, 138, 316, 190), fill=(0, 0, 0))

    draw.text((24, 46), TOP, font=ImageFont.truetype(ITALIC, 8),
              fill=(190, 186, 176), anchor="ls")
    draw.text((160, 112), PRODUCT, font=ImageFont.truetype(BOLD, 11),
              fill=(200, 198, 188), anchor="ms")

    font = ImageFont.truetype(BOLD, 7)
    for i, line in enumerate(LEGAL):
        draw.text((50, 146 + i * 8), line, font=font,
                  fill=(198, 112, 48), anchor="ls")

    image.save(dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
