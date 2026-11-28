#!/usr/bin/env python3
"""Draft Russian SSI logo card (CINE ACF 1, ~0-4 s).

Keeps the SSI logo and the company name, replaces only "presents" with
"представляет". Rough mock-up for wording; the final card can be redrawn.

Usage:
  python3 cine_ssi_draft.py in.png out.png
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 320, 200
ITALIC = "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf"
TEXT = "представляет"


def erase(pixels):
    source = pixels.clip(0, 255).astype(np.uint8)
    mask = np.zeros((H, W), np.uint8)
    area = np.zeros((H, W), bool)
    area[138:174, 96:224] = True
    grey = source.mean(axis=2)
    mask[area & (grey > 45)] = 255
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
    return cv2.inpaint(source, mask, 3, cv2.INPAINT_TELEA)


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    image = Image.open(src).convert("RGB")
    if image.size != (W, H):
        image = image.resize((W, H), Image.Resampling.NEAREST)
    image = Image.fromarray(erase(np.array(image, dtype=np.float32)))
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(ITALIC, 15)
    width = draw.textlength(TEXT, font=font)
    draw.text(((W - width) / 2, 164), TEXT, font=font, fill=(235, 230, 220),
              stroke_width=1, stroke_fill=(45, 45, 45), anchor="ls")
    image.save(dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
