#!/usr/bin/env python3
"""Draft Russian endings credits on the original parchment cards (CINE 100).

Erases the whole dark-red text block with a mask+inpaint, then redraws the
roles in Russian and the names in Latin. This is a layout/wording draft; the
final parchment lettering is meant to be redrawn by hand.

Usage:
  python3 cine_credits_draft.py <dir-with-en-cine100-*.png> <out-dir>
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 320, 200
HEAD = "/System/Library/Fonts/Supplemental/PTMono.ttc"
NAME = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
INK = (126, 30, 22)

# Each page: (source, text-area, [(kind, text, y, x, size), ...])
# kind: "h" heading (PT Mono), "n" name (Times), "c" centred name.
PAGES = [
    ("en-cine100-050.png", (15, 40, 305, 175), [
        ("h", "ПРОДЮСЕР", 62, 160, 9),
        ("c", "Bret Berry", 76, 160, 10),
        ("h", "АССОЦИИРОВАННЫЕ ПРОДЮСЕРЫ", 106, 160, 8),
        ("c", "Rick White", 120, 160, 10),
        ("c", "Dave Shelley", 132, 160, 10),
    ]),
    ("en-cine100-070.png", (15, 40, 305, 175), [
        ("h", "ПРОГРАММИРОВАНИЕ ИГРЫ", 60, 160, 9),
        ("c", "Ведущий программист, Russ Brown", 74, 160, 8),
        ("c", "Keith Brors", 86, 160, 9),
        ("c", "Robert W. Cafee", 98, 160, 9),
        ("h", "ПРОГРАММИРОВАНИЕ ИНСТРУМЕНТОВ", 120, 160, 8),
        ("c", "Музыкальный движок и графика", 133, 160, 8),
        ("c", "John Miles", 145, 160, 9),
    ]),
    ("en-cine100-080.png", (15, 40, 305, 175), [
        ("h", "ПРОГРАММИРОВАНИЕ ИНСТРУМЕНТОВ", 60, 160, 9),
        ("c", "Michael Coustier", 74, 160, 9),
        ("c", "Kathy Bayless", 86, 160, 9),
        ("h", "ДОПОЛНИТЕЛЬНОЕ ПРОГРАММИРОВАНИЕ", 110, 160, 8),
        ("n", "Dan Hewitt", 124, 100, 9),
        ("n", "Kerry L. Bonin", 124, 225, 9),
        ("n", "Rob Lamb", 136, 100, 9),
        ("n", "Douglas Grounds", 136, 225, 9),
        ("n", "Nicholas Newhard", 148, 100, 9),
        ("n", "Ken Young", 148, 225, 9),
        ("c", "Tomislav \"Tommy\" Petrovic", 161, 160, 9),
    ]),
    ("en-cine100-090.png", (15, 30, 305, 175), [
        ("h", "ГРАФИКА", 52, 160, 10),
        ("c", "Ведущий художник, Maurie Manning", 66, 160, 9),
        ("n", "Paul Barton", 81, 100, 9),
        ("n", "Laura R. Bowen", 81, 225, 9),
        ("n", "Fred Butts", 93, 100, 9),
        ("n", "Armand Cabrera", 93, 225, 9),
        ("n", "Tamra Dayton", 105, 100, 9),
        ("n", "Diane Duffey", 105, 225, 9),
        ("n", "Dave Jensen", 117, 100, 9),
        ("n", "Steve Kongsle", 117, 225, 9),
        ("n", "Greg Lee", 129, 100, 9),
        ("n", "Cyrus Lum", 129, 225, 9),
        ("n", "Tom Wahl", 141, 100, 9),
        ("n", "Maurine Y. Starkey", 141, 225, 9),
        ("n", "John Xu", 153, 100, 9),
        ("n", "Donald Wang", 153, 225, 9),
    ]),
    ("en-cine100-110.png", (15, 40, 305, 175), [
        ("h", "МУЗЫКА И ЗВУКОВЫЕ ЭФФЕКТЫ", 62, 160, 9),
        ("c", "Cooksey", 76, 160, 10),
        ("h", "ДИЗАЙН FM-ТЕМБРОВ", 108, 160, 9),
        ("c", "The Fatman", 122, 160, 10),
    ]),
    ("en-cine100-120.png", (8, 25, 312, 175), [
        ("h", "ДИЗАЙН СЮЖЕТА И ПРОГРАММИРОВАНИЕ", 49, 160, 8),
        ("n", "Chris Carr", 63, 100, 9),
        ("n", "Caron L. Colver", 63, 225, 9),
        ("n", "Adam Isgreen", 75, 100, 9),
        ("n", "Don McClure", 75, 225, 9),
        ("h", "ДОПОЛНИТЕЛЬНАЯ ПОДДЕРЖКА СЮЖЕТА", 97, 160, 8),
        ("n", "Ron Bolinger", 111, 100, 9),
        ("n", "Rhonda Van", 111, 225, 9),
        ("n", "Glen Cureton", 123, 100, 9),
        ("n", "Tom Ono", 123, 225, 9),
        ("h", "ДОКУМЕНТАЦИЯ И РЕДАКТУРА ТЕКСТОВ", 145, 160, 8),
        ("n", "Eileen Matsumi", 159, 100, 9),
        ("n", "André Vrignaud", 159, 225, 9),
        ("c", "Al Brown", 171, 160, 9),
    ]),
    ("en-cine100-140.png", (15, 30, 305, 175), [
        ("h", "ТЕСТИРОВАНИЕ ПРОДУКТА", 52, 160, 9),
        ("c", "Ведущий тестировщик, Jeff Shotwell", 66, 160, 9),
        ("n", "John Bookholdt", 81, 100, 9),
        ("n", "Al Marengo", 81, 225, 9),
        ("n", "Joshua Cloud", 93, 100, 9),
        ("n", "Brian Lowe", 93, 225, 9),
        ("n", "Lee Crawford", 105, 100, 9),
        ("n", "Steven Okano", 105, 225, 9),
        ("n", "Forrest Elam", 117, 100, 9),
        ("n", "Jason Ray", 117, 225, 9),
        ("n", "Cyrus Harris", 129, 100, 9),
        ("n", "Matthew Vella", 129, 225, 9),
        ("n", "Sean House", 141, 100, 9),
        ("n", "Christina Watson", 141, 225, 9),
        ("n", "Chris Lanka", 153, 100, 9),
        ("n", "Larry Webber", 153, 225, 9),
    ]),
]


def erase(image, box):
    x0, y0, x1, y1 = box
    source = np.array(image, dtype=np.uint8)
    grey = source.mean(axis=2)
    mask = np.zeros((H, W), np.uint8)
    area = np.zeros((H, W), bool)
    area[y0:y1, x0:x1] = True
    mask[area & (grey < 145)] = 255
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=2)
    return Image.fromarray(cv2.inpaint(source, mask, 5, cv2.INPAINT_TELEA))


def main():
    src_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, area, rows in PAGES:
        image = Image.open(src_dir / filename).convert("RGB")
        if image.size != (W, H):
            image = image.resize((W, H), Image.Resampling.NEAREST)
        image = erase(image, area)
        draw = ImageDraw.Draw(image)
        draw.fontmode = "1"
        for kind, text, y, x, size in rows:
            font = ImageFont.truetype(HEAD if kind == "h" else NAME, size)
            anchor = "ms" if kind in ("h", "c") else "ms"
            draw.text((x, y), text, font=font, fill=INK, anchor=anchor)
        image.save(out_dir / ("ru-" + filename))
        print("wrote", out_dir / ("ru-" + filename))


if __name__ == "__main__":
    main()
