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
LEGAL_FONT = "/System/Library/Fonts/Supplemental/PTMono.ttc"
SANS = "/System/Library/Fonts/Supplemental/PTSans.ttc"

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
    draw.fontmode = "1"  # crisp pixels, like the original card

    # Black out the English text areas; the background is a flat black.
    draw.rectangle((18, 32, 118, 58), fill=(0, 0, 0))
    draw.rectangle((80, 84, 250, 122), fill=(0, 0, 0))
    draw.rectangle((48, 138, 316, 190), fill=(0, 0, 0))

    draw.text((24, 47), TOP, font=ImageFont.truetype(SANS, 10),
              fill=(190, 186, 176), anchor="ls")
    product_font = ImageFont.truetype(BOLD, 11)
    widths = [draw.textlength(ch, font=product_font) for ch in PRODUCT]
    total = sum(widths) + len(PRODUCT) - 1
    x = (W - total) / 2
    for ch, w in zip(PRODUCT, widths):
        draw.text((x, 112), ch, font=product_font, fill=(200, 198, 188), anchor="ls")
        x += w + 1

    font = ImageFont.truetype(LEGAL_FONT, 10)
    for i, line in enumerate(LEGAL):
        draw.text((50, 143 + i * 9), line, font=font,
                  fill=(198, 112, 48), anchor="ls")

    image.save(dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
