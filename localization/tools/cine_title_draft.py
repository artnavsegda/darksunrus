#!/usr/bin/env python3
"""Draft Russian title card for the opening cinematic (CINE ACF 1, ~24 s).

This is deliberately a rough mock-up: it keeps the stone/flame background and
the DARK SUN logo, erases the English subtitle/credits with a nearest-pixel
fill, and draws Russian text with a system serif. The final title art is meant
to be redrawn by hand; this script is only for checking wording and layout.

Usage:
  python3 cine_title_draft.py in.png out.png
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 320, 200
SERIF_BOLD = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
SERIF_ITALIC = "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf"

LOGO = "ТЁМНОЕ СОЛНЦЕ"
WORLD = "МИР"
TITLE = "РАЗРУШЕННЫЕ ЗЕМЛИ"
SUBTITLE = "Ролевая эпопея в жанре фэнтези, том I"
RIGHTS = "ВСЕ ПРАВА ЗАЩИЩЕНЫ"

# (x0, y0, x1, y1) areas whose English text is erased before drawing.
REGIONS = [
    (45, 48, 275, 90),     # DARK SUN logo
    (24, 108, 298, 139),    # SHATTERED LANDS
    (38, 139, 284, 162),    # A Fantasy Role-Playing Epic, Vol. I
    (60, 183, 262, 198),    # ALL RIGHTS RESERVED
]


def erase_text(pixels, regions):
    source = pixels.clip(0, 255).astype(np.uint8)
    mask = np.zeros((H, W), np.uint8)
    grey = source.mean(axis=2)
    for x0, y0, x1, y1 in regions:
        area = np.zeros((H, W), bool)
        area[y0:y1, x0:x1] = True
        mask[area & (grey > 80)] = 255
    # The logo is gold on a grey stone bar: take only saturated/dark pixels so
    # the bar and its bevel survive, then inpaint the glyphs.
    logo = np.zeros((H, W), bool)
    logo[48:90, 45:275] = True
    rgb = source.astype(np.int16)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    gold = logo & (mx - mn > 28) & (rgb[:, :, 0] > 75) & (rgb[:, :, 0] >= rgb[:, :, 1])
    dark = logo & (grey < 45)
    mask[gold | dark] = 255
    # Include the dark outline and antialiasing around the bright glyphs.
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
    return cv2.inpaint(source, mask, 3, cv2.INPAINT_TELEA).astype(np.float32)


def draw_centred(draw, text, font, baseline, fill, stroke, stroke_width=1):
    width = draw.textlength(text, font=font)
    draw.text(((W - width) / 2, baseline), text, font=font, fill=fill,
              stroke_width=stroke_width, stroke_fill=stroke, anchor="ls")


def draw_spaced(draw, text, font, baseline, fill, stroke, spacing=2):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = (W - total) / 2
    for ch, w in zip(text, widths):
        draw.text((x, baseline), ch, font=font, fill=fill,
                  stroke_width=1, stroke_fill=stroke, anchor="ls")
        x += w + spacing


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    image = Image.open(src).convert("RGB")
    if image.size != (W, H):
        image = image.resize((W, H), Image.Resampling.NEAREST)
    pixels = erase_text(np.array(image, dtype=np.float32), REGIONS)
    image = Image.fromarray(pixels.clip(0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(image)

    gold = (238, 222, 178)
    warm = (224, 210, 176)
    shadow = (48, 34, 20)

    draw_centred(draw, LOGO, ImageFont.truetype(SERIF_BOLD, 26), 84, gold, shadow, 1)
    draw_spaced(draw, WORLD, ImageFont.truetype(SERIF_BOLD, 8), 99, warm, shadow, spacing=3)
    draw_centred(draw, TITLE, ImageFont.truetype(SERIF_BOLD, 23), 134, gold, shadow, 1)
    draw_centred(draw, SUBTITLE, ImageFont.truetype(SERIF_ITALIC, 13), 157, warm, shadow, 1)
    draw_centred(draw, RIGHTS, ImageFont.truetype(SERIF_BOLD, 9), 195, (210, 198, 170), shadow, 1)

    image.save(dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
