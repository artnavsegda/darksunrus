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
        ("c", "Брет Берри", 76, 160, 10),
        ("h", "АССОЦИИРОВАННЫЕ ПРОДЮСЕРЫ", 106, 160, 8),
        ("c", "Рик Уайт", 120, 160, 10),
        ("c", "Дэйв Шелли", 132, 160, 10),
    ]),
    ("en-cine100-070.png", (15, 40, 305, 175), [
        ("h", "ПРОГРАММИРОВАНИЕ ИГРЫ", 60, 160, 9),
        ("c", "Ведущий программист, Расс Браун", 74, 160, 8),
        ("c", "Кит Брорс", 86, 160, 9),
        ("c", "Роберт У. Кафи", 98, 160, 9),
        ("h", "ПРОГРАММИРОВАНИЕ ИНСТРУМЕНТОВ", 120, 160, 8),
        ("c", "Музыкальный движок и графика", 133, 160, 8),
        ("c", "Джон Майлз", 145, 160, 9),
    ]),
    ("en-cine100-080.png", (15, 40, 305, 175), [
        ("h", "ПРОГРАММИРОВАНИЕ ИНСТРУМЕНТОВ", 60, 160, 9),
        ("c", "Майкл Кустье", 74, 160, 9),
        ("c", "Кэти Бэйлесс", 86, 160, 9),
        ("h", "ДОПОЛНИТЕЛЬНОЕ ПРОГРАММИРОВАНИЕ", 110, 160, 8),
        ("n", "Дэн Хьюитт", 124, 100, 9),
        ("n", "Керри Л. Бонин", 124, 225, 9),
        ("n", "Роб Лэмб", 136, 100, 9),
        ("n", "Дуглас Граундс", 136, 225, 9),
        ("n", "Николас Ньюхард", 148, 100, 9),
        ("n", "Кен Янг", 148, 225, 9),
        ("c", "Томислав «Томми» Петрович", 161, 160, 9),
    ]),
    ("en-cine100-090.png", (15, 30, 305, 175), [
        ("h", "ГРАФИКА", 52, 160, 10),
        ("c", "Ведущий художник, Мори Мэннинг", 66, 160, 9),
        ("n", "Пол Бартон", 81, 100, 9),
        ("n", "Лора Р. Боуэн", 81, 225, 9),
        ("n", "Фред Баттс", 93, 100, 9),
        ("n", "Арманд Кабрера", 93, 225, 9),
        ("n", "Тамра Дэйтон", 105, 100, 9),
        ("n", "Диана Даффи", 105, 225, 9),
        ("n", "Дэйв Дженсен", 117, 100, 9),
        ("n", "Стив Конгсл", 117, 225, 9),
        ("n", "Грег Ли", 129, 100, 9),
        ("n", "Сайрус Лам", 129, 225, 9),
        ("n", "Том Уол", 141, 100, 9),
        ("n", "Морин И. Старки", 141, 225, 9),
        ("n", "Джон Сюй", 153, 100, 9),
        ("n", "Дональд Ван", 153, 225, 9),
    ]),
    ("en-cine100-110.png", (15, 40, 305, 175), [
        ("h", "МУЗЫКА И ЗВУКОВЫЕ ЭФФЕКТЫ", 62, 160, 9),
        ("c", "Кукси", 76, 160, 10),
        ("h", "ДИЗАЙН FM-ТЕМБРОВ", 108, 160, 9),
        ("c", "Фэтмэн", 122, 160, 10),
    ]),
    ("en-cine100-120.png", (8, 25, 312, 175), [
        ("h", "ДИЗАЙН СЮЖЕТА И ПРОГРАММИРОВАНИЕ", 49, 160, 8),
        ("n", "Крис Карр", 63, 100, 9),
        ("n", "Карон Л. Колвер", 63, 225, 9),
        ("n", "Адам Айсгрин", 75, 100, 9),
        ("n", "Дон Макклюр", 75, 225, 9),
        ("h", "ДОПОЛНИТЕЛЬНАЯ ПОДДЕРЖКА СЮЖЕТА", 97, 160, 8),
        ("n", "Рон Болингер", 111, 100, 9),
        ("n", "Ронда Ван", 111, 225, 9),
        ("n", "Глен Кьюртон", 123, 100, 9),
        ("n", "Том Оно", 123, 225, 9),
        ("h", "ДОКУМЕНТАЦИЯ И РЕДАКТУРА ТЕКСТОВ", 145, 160, 8),
        ("n", "Айлин Мацуми", 159, 100, 9),
        ("n", "Андре Вриньо", 159, 225, 9),
        ("c", "Эл Браун", 171, 160, 9),
    ]),
    ("en-cine100-140.png", (15, 30, 305, 175), [
        ("h", "ТЕСТИРОВАНИЕ ПРОДУКТА", 52, 160, 9),
        ("c", "Ведущий тестировщик, Джефф Шотвелл", 66, 160, 9),
        ("n", "Джон Букхолдт", 81, 100, 9),
        ("n", "Эл Маренго", 81, 225, 9),
        ("n", "Джошуа Клауд", 93, 100, 9),
        ("n", "Брайан Лоу", 93, 225, 9),
        ("n", "Ли Кроуфорд", 105, 100, 9),
        ("n", "Стивен Окано", 105, 225, 9),
        ("n", "Форрест Илам", 117, 100, 9),
        ("n", "Джейсон Рэй", 117, 225, 9),
        ("n", "Сайрус Харрис", 129, 100, 9),
        ("n", "Мэттью Велла", 129, 225, 9),
        ("n", "Шон Хаус", 141, 100, 9),
        ("n", "Кристина Уотсон", 141, 225, 9),
        ("n", "Крис Ланка", 153, 100, 9),
        ("n", "Ларри Уэббер", 153, 225, 9),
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
