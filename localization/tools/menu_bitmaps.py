#!/usr/bin/env python3
"""Render the title menu's word buttons in Russian, in the original's style.

The buttons are ICON 2048-2051, four frames each (normal, lit, disabled,
pressed), baked pixel-art words with a red-to-cream vertical gradient and a
black outline. There is no large font in the game to compose them from, so the
words are set in a bold serif and coloured row by row with the gradient taken
from the matching original frame.

Usage:
  python3 menu_bitmaps.py <reference-mod-dir> <out-mod-dir>
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"

# ICON number -> (Russian words, English words it replaces)
WORDS = {
    2048: ("НАЧАТЬ·ИГРУ", "START·GAME"),
    2049: ("СОЗДАТЬ·ПЕРСОНАЖЕЙ", "CREATE·CHARACTERS"),
    2050: ("ЗАГРУЗИТЬ·ИГРУ", "LOAD·SAVED·GAME"),
    2051: ("ВЫХОД·В·DOS", "EXIT·TO·DOS"),
}

FRAMES = 4


def gradient(image):
    """The bright colour of each row of an original frame, black and clear skipped."""
    rows = []
    for y in range(image.height):
        colours = Counter(
            image.getpixel((x, y))
            for x in range(image.width)
            if image.getpixel((x, y))[3] > 0 and sum(image.getpixel((x, y))[:3]) > 150
        )
        rows.append(colours.most_common(1)[0][0] if colours else None)
    known = [(y, c) for y, c in enumerate(rows) if c is not None]
    for y in range(len(rows)):
        if rows[y] is None and known:
            before = max((k for k in known if k[0] <= y), default=known[0])
            after = min((k for k in known if k[0] >= y), default=known[-1])
            rows[y] = before[1] if before[0] == after[0] else (
                tuple((before[1][i] + after[1][i]) // 2 for i in range(4))
            )
    return rows


def mask_for(text, size, width, height):
    """A crisp 1-bit mask of the words, tracked out to fill the button."""
    scale = 4
    while True:
        font = ImageFont.truetype(FONT, size * scale)
        widths = [font.getlength(c) / scale for c in text]
        base = sum(widths)
        tracking = max(0.0, (width - base - 6) / max(1, len(text) - 1))
        if base + tracking * (len(text) - 1) <= width - 6 or size <= 8:
            break
        size -= 1
    total = base + tracking * (len(text) - 1)
    canvas = Image.new("L", (width * scale, height * scale), 0)
    draw = ImageDraw.Draw(canvas)
    x = (width * scale - total * scale) / 2
    for c, w in zip(text, widths):
        draw.text((x, height * scale * 0.83), c, font=font, fill=255, anchor="ls")
        x += (w + tracking) * scale
    mask = canvas.resize((width, height), Image.LANCZOS).point(lambda v: 255 if v >= 96 else 0)
    return mask


def build(mask, rows):
    """Black outline and shadow under the coloured words, as the original has."""
    width, height = mask.size
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    # The original's last row is the shadow's bottom edge.
    for y in range(height):
        for x in range(width):
            if mask.getpixel((x, y)) == 0:
                continue
            out.putpixel((x, y), rows[min(y, len(rows) - 1)])
    # 1-pixel black outline all round, and a black row under the words.
    outlined = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    pixels = out.load()
    for y in range(height):
        for x in range(width):
            if pixels[x, y][3] == 0:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height and outlined.getpixel((nx, ny))[3] == 0:
                    outlined.putpixel((nx, ny), (0, 0, 0, 255))
    # Shadow: the lowest row of the outline, as in the original.
    for y in range(height):
        for x in range(width):
            if outlined.getpixel((x, y))[3] and (y + 1 >= height or outlined.getpixel((x, y + 1))[3] == 0):
                if y + 1 < height:
                    outlined.putpixel((x, y + 1), (0, 0, 0, 255))
    outlined.alpha_composite(out)
    return outlined


def main():
    reference, target = Path(sys.argv[1]), Path(sys.argv[2])
    for icon, (russian, _) in WORDS.items():
        for frame in range(FRAMES):
            original = Image.open(reference / "ICON" / str(icon) / f"{frame}.png").convert("RGBA")
            if original.width < 8:
                continue  # the 1x1 "disabled" frame stays the original's
            rows = gradient(original)
            mask = mask_for(russian, 14, original.width, original.height)
            made = build(mask, rows)
            folder = target / "ICON" / str(icon)
            folder.mkdir(parents=True, exist_ok=True)
            made.save(folder / f"{frame}.png")
            print(icon, frame, original.size, "->", folder / f"{frame}.png")


if __name__ == "__main__":
    main()
