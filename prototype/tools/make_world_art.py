#!/usr/bin/env python3
"""Original diorama-style top-down art and UI for the navigation prototype.

Everything is generated from primitives; no external art is used. The palette
follows the design document: stone/moss/tallow for Holmgarðr, wet asphalt and
sodium/neon for the modern city.
"""
from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / 'godot' / 'art'
OUT.mkdir(parents=True, exist_ok=True)
random.seed(11)

FANTASY = [
    (8, 10, 12), (14, 22, 24), (22, 38, 38), (32, 56, 52), (48, 80, 70),
    (78, 104, 86), (130, 130, 100), (190, 160, 110), (200, 110, 60),
    (150, 60, 45), (90, 40, 35), (220, 210, 180),
]
MODERN = [
    (6, 8, 12), (10, 15, 22), (16, 24, 34), (24, 38, 50), (36, 60, 70),
    (60, 90, 100), (150, 55, 45), (210, 100, 60), (80, 190, 180),
    (210, 200, 180), (60, 20, 30), (120, 30, 40),
]
UI = [
    (10, 10, 12), (16, 15, 13), (28, 25, 21), (44, 38, 30), (70, 60, 46),
    (110, 92, 64), (160, 136, 92), (230, 200, 120), (60, 20, 30),
]


def pal_image(colors):
    p = Image.new('P', (1, 1))
    flat = [c for rgb in colors for c in rgb]
    flat += [0] * (768 - len(flat))
    p.putpalette(flat)
    return p


def quant(img, colors):
    return img.convert('RGB').quantize(palette=pal_image(colors),
                                       dither=Image.Dither.FLOYDSTEINBERG)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def glow(base, x, y, r, color, strength=170):
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for rr in range(r, 0, -2):
        a = int(strength * (1 - rr / r) ** 2)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(*color, a))
    ov = ov.filter(ImageFilter.GaussianBlur(1.2))
    return Image.alpha_composite(base.convert('RGBA'), ov).convert('RGB')


def grain(img, amount=5):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b = px[x, y]
            n = random.randint(-amount, amount)
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)),
                        max(0, min(255, b + n)))
    return img


def outline(im: Image.Image, color=(6, 7, 8)) -> Image.Image:
    alpha = im.split()[3]
    grown = alpha.filter(ImageFilter.MaxFilter(3))
    layer = Image.new('RGBA', im.size, (*color, 255))
    layer.putalpha(grown)
    out = Image.alpha_composite(layer, im)
    # keep the original silhouette from growing outside the 16x24 cell
    out.putalpha(Image.composite(alpha, grown, grown))
    return out


# ---------------------------------------------------------------------------
# backgrounds
# ---------------------------------------------------------------------------


def fantasy_room():
    img = Image.new('RGB', (320, 200), FANTASY[1])
    d = ImageDraw.Draw(img)
    # night sky above the wall
    d.rectangle([0, 0, 320, 26], fill=FANTASY[0])
    for i in range(60):
        x, y = random.randint(0, 319), random.randint(0, 24)
        d.point((x, y), fill=random.choice([FANTASY[6], FANTASY[7]]))
    # back wall
    d.rectangle([0, 26, 320, 66], fill=FANTASY[2])
    for y in range(26, 66, 8):
        d.line([(0, y), (320, y)], fill=FANTASY[1])
    for x in range(-12, 320, 24):
        d.line([(x, 26), (x + 6, 66)], fill=FANTASY[1])
    # gate
    d.rectangle([126, 26, 194, 66], fill=FANTASY[0])
    d.arc([126, 2, 194, 66], 180, 360, fill=FANTASY[3], width=5)
    d.rectangle([120, 20, 127, 66], fill=FANTASY[3])
    d.rectangle([193, 20, 200, 66], fill=FANTASY[3])
    d.line([(124, 20), (124, 66)], fill=FANTASY[4])
    d.line([(196, 20), (196, 66)], fill=FANTASY[4])
    # tattered banners
    for x, c in ((96, FANTASY[9]), (214, FANTASY[10])):
        d.polygon([(x, 24), (x + 12, 24), (x + 12, 46), (x + 9, 42),
                   (x + 6, 48), (x + 3, 43), (x, 47)], fill=c)
        d.line([(x, 24), (x + 12, 24)], fill=FANTASY[6])
    # side walls
    d.rectangle([0, 66, 14, 200], fill=FANTASY[3])
    d.rectangle([306, 66, 320, 200], fill=FANTASY[3])
    d.line([(14, 66), (14, 200)], fill=FANTASY[1])
    d.line([(306, 66), (306, 200)], fill=FANTASY[1])
    # flagstones, rows widen toward the viewer
    d.rectangle([14, 66, 306, 200], fill=FANTASY[2])
    y = 66
    step = 10
    row = 0
    while y < 200:
        d.line([(14, y), (306, y)], fill=FANTASY[1])
        shift = 0 if row % 2 == 0 else 12
        for x in range(14 + shift, 306, 24):
            d.line([(x, y), (x, min(200, y + step))], fill=FANTASY[1])
        y += step
        step = min(step + 1, 15)
        row += 1
    for _ in range(240):
        x, y = random.randint(14, 305), random.randint(66, 199)
        d.point((x, y), fill=random.choice([FANTASY[3], FANTASY[4], FANTASY[6]]))
    # crates
    for x, y in ((34, 128), (50, 128), (34, 144)):
        d.rectangle([x, y, x + 15, y + 15], fill=FANTASY[10])
        d.rectangle([x + 1, y + 1, x + 14, y + 4], fill=FANTASY[9])
        d.line([(x + 1, y + 1), (x + 14, y + 15)], fill=FANTASY[8])
        d.rectangle([x, y, x + 15, y + 15], outline=FANTASY[0])
    # well
    d.ellipse([240, 118, 288, 150], fill=FANTASY[3])
    d.ellipse([244, 121, 284, 146], fill=FANTASY[0])
    d.arc([240, 110, 288, 150], 180, 360, fill=FANTASY[6], width=3)
    d.line([(262, 110), (262, 92)], fill=FANTASY[9], width=2)
    d.line([(250, 92), (274, 92)], fill=FANTASY[9], width=2)
    # torch
    d.rectangle([50, 88, 54, 126], fill=FANTASY[9])
    d.rectangle([46, 84, 58, 89], fill=FANTASY[10])
    d.polygon([(52, 72), (46, 86), (58, 86)], fill=FANTASY[8])
    d.polygon([(52, 76), (49, 84), (55, 84)], fill=FANTASY[7])
    # snow
    for _ in range(120):
        x, y = random.randint(0, 319), random.randint(0, 199)
        d.point((x, y), fill=random.choice([FANTASY[6], FANTASY[11]]))
    img = glow(img, 52, 82, 40, FANTASY[8], 210)
    img = glow(img, 264, 100, 22, FANTASY[5], 26)
    img = grain(img, 4)
    return quant(img, FANTASY)


def modern_room():
    img = Image.new('RGB', (320, 200), MODERN[1])
    d = ImageDraw.Draw(img)
    # facade
    d.rectangle([0, 0, 320, 66], fill=MODERN[2])
    for y in range(6, 60, 16):
        for x in range(6, 314, 22):
            lit = random.random() < 0.22
            c = random.choice([MODERN[8], MODERN[7], MODERN[4]]) if lit else MODERN[3]
            d.rectangle([x, y, x + 12, y + 9], fill=c)
            d.rectangle([x, y, x + 12, y + 9], outline=MODERN[1])
    # doorway / shop shutter
    d.rectangle([20, 34, 84, 66], fill=MODERN[1])
    for y in range(36, 66, 4):
        d.line([(20, y), (84, y)], fill=MODERN[3])
    # vertical neon sign on the right
    d.rectangle([286, 22, 314, 62], fill=MODERN[10])
    d.rectangle([288, 24, 312, 60], outline=MODERN[6])
    for i in range(4):
        d.rectangle([293, 26 + i * 9, 307, 32 + i * 9], fill=MODERN[6])
    # side walls
    d.rectangle([0, 66, 12, 200], fill=MODERN[2])
    d.rectangle([308, 66, 320, 200], fill=MODERN[2])
    d.line([(12, 66), (12, 200)], fill=MODERN[0])
    d.line([(308, 66), (308, 200)], fill=MODERN[0])
    # wet asphalt
    d.rectangle([12, 66, 308, 200], fill=MODERN[1])
    for i in range(0, 140, 6):
        d.line([(12, 66 + i), (308, 66 + i)],
               fill=lerp(MODERN[1], MODERN[2], i / 140))
    # puddles with neon reflections
    for x, y, w in ((26, 150, 62), (176, 168, 86), (96, 186, 54)):
        d.ellipse([x, y, x + w, y + 11], fill=MODERN[3])
        d.ellipse([x + 4, y + 2, x + w - 4, y + 9], fill=MODERN[2])
        d.line([(x + 12, y + 4), (x + w - 14, y + 4)], fill=MODERN[6])
        d.line([(x + 20, y + 6), (x + w - 22, y + 6)], fill=MODERN[8])
    # AC unit and crates
    d.rectangle([244, 96, 294, 122], fill=MODERN[2])
    d.rectangle([248, 100, 290, 118], fill=MODERN[1])
    for i in range(3):
        d.line([(254 + i * 12, 100), (254 + i * 12, 118)], fill=MODERN[4])
    for x, y in ((36, 118), (52, 118), (36, 134)):
        d.rectangle([x, y, x + 15, y + 15], fill=MODERN[2])
        d.rectangle([x, y, x + 15, y + 3], fill=MODERN[4])
    # cables
    for y, sag in ((16, 10), (30, 14)):
        d.line([(0, y), (160, y + sag), (320, y - 2)], fill=MODERN[0])
    # rain
    for _ in range(200):
        x, y = random.randint(0, 319), random.randint(0, 199)
        d.line([(x, y), (x - 2, y + 7)], fill=MODERN[5])
    img = glow(img, 300, 30, 44, MODERN[6], 150)
    img = glow(img, 60, 50, 26, MODERN[8], 30)
    img = grain(img, 4)
    return quant(img, MODERN)


# ---------------------------------------------------------------------------
# sprites (16 x 24, 1px dark outline)
# ---------------------------------------------------------------------------


def _figure(name, colors, kind):
    im = Image.new('RGBA', (16, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark, mid, light = colors[0], colors[2], colors[5]
    skin = (168, 126, 96, 255)

    # legs
    d.rectangle([4, 19, 6, 23], fill=dark)
    d.rectangle([9, 19, 11, 23], fill=dark)
    # body
    d.polygon([(3, 9), (13, 9), (15, 21), (1, 21)], fill=mid)
    d.rectangle([6, 10, 10, 20], fill=dark)
    # head
    d.ellipse([4, 2, 12, 12], fill=skin)

    if kind == 'warrior':
        d.pieslice([2, 0, 14, 10], 180, 360, fill=light)
        d.rectangle([3, 5, 13, 7], fill=dark)
        d.rectangle([5, 7, 6, 8], fill=dark)
        d.rectangle([10, 7, 11, 8], fill=dark)
        d.polygon([(6, 13), (10, 13), (9, 17), (7, 17)], fill=colors[10])
        d.line([(14, 3), (14, 23)], fill=colors[6], width=1)
        d.polygon([(13, 0), (15, 2), (12, 4)], fill=colors[7])
    elif kind == 'hacker':
        d.polygon([(1, 3), (8, 0), (15, 3), (13, 9), (3, 9)], fill=dark)
        d.rectangle([4, 6, 7, 7], fill=colors[8])
        d.rectangle([9, 6, 12, 7], fill=colors[8])
        d.line([(7, 6), (9, 6)], fill=colors[8])
        d.rectangle([4, 12, 12, 16], fill=colors[10])
        d.rectangle([12, 13, 14, 17], fill=colors[8])
        d.line([(14, 15), (15, 22)], fill=colors[8])
    elif kind == 'woman_fantasy':
        d.pieslice([3, 0, 13, 10], 180, 360, fill=colors[9])
        d.rectangle([3, 5, 5, 15], fill=colors[9])
        d.rectangle([11, 5, 13, 15], fill=colors[9])
        d.polygon([(2, 10), (14, 10), (15, 21), (1, 21)], fill=colors[3])
        d.rectangle([7, 11, 9, 20], fill=colors[2])
        d.rectangle([11, 12, 14, 16], fill=colors[7])
        d.rectangle([12, 13, 13, 15], fill=colors[8])
        d.line([(14, 14), (15, 8)], fill=colors[6])
    elif kind == 'woman_modern':
        d.pieslice([3, 1, 13, 11], 180, 360, fill=colors[0])
        d.rectangle([3, 5, 5, 16], fill=colors[0])
        d.rectangle([11, 5, 13, 16], fill=colors[0])
        d.polygon([(2, 10), (14, 10), (15, 22), (1, 22)], fill=colors[3])
        d.line([(8, 11), (8, 21)], fill=colors[1])
        d.line([(1, 4), (15, 4)], fill=colors[8])
        d.arc([1, 0, 15, 9], 180, 360, fill=colors[5], width=1)
        d.rectangle([12, 14, 15, 19], fill=colors[8])
    im = outline(im)
    im.save(OUT / name)


def art():
    fantasy_room().save(OUT / 'world_fantasy_bg.png')
    modern_room().save(OUT / 'world_modern_bg.png')

    _figure('player_fantasy.png', FANTASY, 'warrior')
    _figure('player_modern.png', MODERN, 'hacker')
    _figure('npc_fantasy.png', FANTASY, 'woman_fantasy')
    _figure('npc_modern.png', MODERN, 'woman_modern')

    portrait('fantasy').save(OUT / 'portrait_fantasy.png')
    portrait('modern').save(OUT / 'portrait_modern.png')


def portrait(kind):
    """40x40 dialogue portrait of the woman at the gate / in the stairwell."""
    if kind == 'fantasy':
        colors = FANTASY
        bg, skin, shadow = FANTASY[2], (176, 132, 100), (120, 88, 66)
        hair, cloth = FANTASY[10], FANTASY[9]
    else:
        colors = MODERN
        bg, skin, shadow = MODERN[2], (150, 116, 98), (100, 74, 64)
        hair, cloth = MODERN[0], MODERN[3]

    im = Image.new('RGB', (40, 40), bg)
    d = ImageDraw.Draw(im)
    # background texture
    for _ in range(90):
        x, y = random.randint(0, 39), random.randint(0, 39)
        d.point((x, y), fill=colors[1] if random.random() < .6 else colors[3])
    # shoulders / shawl
    d.polygon([(0, 40), (3, 33), (10, 28), (30, 28), (37, 33), (40, 40)],
              fill=cloth)
    d.line([(0, 40), (4, 33)], fill=colors[6])
    # face
    d.ellipse([11, 7, 29, 31], fill=skin)
    d.ellipse([11, 8, 16, 29], fill=shadow)
    d.line([(19, 18), (18, 23)], fill=shadow)
    d.rectangle([19, 23, 22, 26], fill=shadow)
    # hair
    d.polygon([(9, 10), (12, 4), (28, 4), (31, 10), (28, 8), (12, 8)],
              fill=hair)
    d.rectangle([8, 10, 11, 27], fill=hair)
    d.rectangle([29, 10, 32, 27], fill=hair)
    # eyes, brow, mouth
    d.rectangle([15, 16, 17, 17], fill=colors[0])
    d.rectangle([23, 16, 25, 17], fill=colors[0])
    d.line([(14, 14), (18, 13)], fill=shadow)
    d.line([(22, 13), (26, 14)], fill=shadow)
    d.line([(19, 24), (23, 24)], fill=shadow)
    # scar / cold light
    d.line([(30, 12), (31, 24)], fill=colors[6])
    if kind == 'fantasy':
        # snow in the hair and a lantern glow from below
        for _ in range(8):
            d.point((random.randint(10, 31), random.randint(4, 12)),
                    fill=colors[11])
        im = glow(im, 20, 42, 22, colors[8], 70)
    else:
        # phone glow from below, umbrella rim above
        d.line([(2, 3), (38, 3)], fill=colors[5])
        d.arc([2, 0, 38, 8], 180, 360, fill=colors[5], width=1)
        im = glow(im, 20, 44, 20, colors[8], 110)
    return im.convert('RGB').quantize(palette=pal_image(colors),
                                      dither=Image.Dither.NONE)


def ui_windows():
    for name, size in (('ui_choices.png', (320, 58)), ('ui_text.png', (320, 70))):
        img = Image.new('RGB', size, UI[1])
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, size[0] - 1, size[1] - 1], fill=UI[1])
        # dithered stone
        for y in range(2, size[1] - 2, 2):
            for x in range(2, size[0] - 2, 2):
                if random.random() < 0.18:
                    d.point((x, y), fill=UI[2])
        d.rectangle([0, 0, size[0] - 1, size[1] - 1], outline=UI[5])
        d.rectangle([2, 2, size[0] - 3, size[1] - 3], outline=UI[3])
        # corner notches
        for cx, cy, sx, sy in ((0, 0, 1, 1), (size[0] - 1, 0, -1, 1),
                               (0, size[1] - 1, 1, -1),
                               (size[0] - 1, size[1] - 1, -1, -1)):
            d.line([(cx, cy), (cx + 6 * sx, cy + 2 * sy)], fill=UI[6])
        img.save(OUT / name)

    # portrait well in the text window
    img = Image.open(OUT / 'ui_text.png')
    d = ImageDraw.Draw(img)
    d.rectangle([5, 7, 57, 63], fill=UI[0])
    d.rectangle([5, 7, 57, 63], outline=UI[4])
    d.rectangle([6, 8, 56, 62], outline=UI[2])
    img.save(OUT / 'ui_text.png')


if __name__ == '__main__':
    art()
    ui_windows()
    print('wrote world art')
