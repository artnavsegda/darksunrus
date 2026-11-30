#!/usr/bin/env python3
"""Generate original placeholder art for the two-reality prototype.

No external art is used. The palette and mood are inspired by the reference
artist, but every composition is generated from primitives.
"""
from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / 'godot' / 'art'
OUT.mkdir(parents=True, exist_ok=True)
W, H = 320, 200
random.seed(7)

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


def palette_image(colors):
    p = Image.new('P', (1, 1))
    flat = []
    for c in colors:
        flat.extend(c)
    flat += [0] * (768 - len(flat))
    p.putpalette(flat)
    return p


def quantize(img: Image.Image, colors) -> Image.Image:
    return img.convert('RGB').quantize(palette=palette_image(colors),
                                       dither=Image.Dither.FLOYDSTEINBERG)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grain(img: Image.Image, amount=10) -> Image.Image:
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b = px[x, y]
            n = random.randint(-amount, amount)
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return img


def glow(base: Image.Image, x, y, radius, color, strength=180):
    overlay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for r in range(radius, 0, -2):
        a = int(strength * (1 - r / radius) ** 2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
    overlay = overlay.filter(ImageFilter.GaussianBlur(1.5))
    return Image.alpha_composite(base.convert('RGBA'), overlay).convert('RGB')


def fantasy_background() -> Image.Image:
    img = Image.new('RGB', (W, H), FANTASY[0])
    d = ImageDraw.Draw(img)
    # sky / fog
    for y in range(0, 135):
        t = y / 135
        d.line([(0, y), (W, y)], fill=lerp(FANTASY[1], FANTASY[4], t * 0.9))
    for i in range(38):
        y = 70 + i
        t = i / 38
        d.line([(0, y), (W, y)], fill=lerp(FANTASY[4], FANTASY[5], t * 0.5))
    # distant pine silhouettes
    for x in range(-10, W + 10, 18):
        h = random.randint(35, 65)
        d.polygon([(x, 120), (x + 8, 120 - h), (x + 16, 120)], fill=FANTASY[1])
    # stone wall left and right
    for side in (0, 250):
        d.rectangle([side, 35, side + 70, 165], fill=FANTASY[3])
        for yy in range(40, 165, 14):
            d.line([(side, yy), (side + 70, yy)], fill=FANTASY[2])
        for xx in range(side + 12, side + 70, 22):
            d.line([(xx, 35), (xx, 165)], fill=FANTASY[2])
        d.rectangle([side, 35, side + 70, 42], fill=FANTASY[4])
    # arch
    d.rectangle([70, 28, 250, 45], fill=FANTASY[3])
    d.rectangle([70, 45, 82, 160], fill=FANTASY[3])
    d.rectangle([238, 45, 250, 160], fill=FANTASY[3])
    d.arc([82, 15, 238, 150], 180, 360, fill=FANTASY[2], width=6)
    # ground
    d.rectangle([0, 150, W, H], fill=FANTASY[2])
    for y in range(150, H, 6):
        d.line([(0, y), (W, y)], fill=FANTASY[1])
    for _ in range(140):
        x, y = random.randint(0, W - 1), random.randint(150, H - 1)
        d.point((x, y), fill=random.choice([FANTASY[3], FANTASY[4], FANTASY[5]]))
    # torch
    d.rectangle([62, 92, 66, 150], fill=FANTASY[1])
    d.polygon([(64, 82), (58, 96), (70, 96)], fill=FANTASY[8])
    d.polygon([(64, 86), (61, 94), (67, 94)], fill=FANTASY[7])
    # warrior silhouette
    cx, top = 160, 92
    d.polygon([(cx - 10, top + 14), (cx + 10, top + 14), (cx + 14, top + 58),
               (cx - 14, top + 58)], fill=FANTASY[0])
    d.ellipse([cx - 9, top, cx + 9, top + 18], fill=FANTASY[0])
    d.polygon([(cx - 9, top + 18), (cx + 9, top + 18), (cx + 12, top + 30),
               (cx - 12, top + 30)], fill=FANTASY[1])
    # spear
    d.line([(cx + 26, top + 2), (cx - 30, top + 70)], fill=FANTASY[6], width=2)
    d.polygon([(cx + 26, top - 2), (cx + 32, top + 4), (cx + 24, top + 8)], fill=FANTASY[7])
    # rim light
    d.line([(cx - 10, top + 20), (cx - 13, top + 54)], fill=FANTASY[8])
    # particles
    for _ in range(80):
        x, y = random.randint(0, W - 1), random.randint(0, H - 1)
        d.point((x, y), fill=random.choice([FANTASY[7], FANTASY[11]]))
    img = glow(img, 64, 92, 34, FANTASY[8], 220)
    img = glow(img, 160, 120, 18, FANTASY[7], 40)
    img = grain(img, 7)
    return quantize(img, FANTASY)


def modern_background() -> Image.Image:
    img = Image.new('RGB', (W, H), MODERN[0])
    d = ImageDraw.Draw(img)
    for y in range(0, 150):
        t = y / 150
        d.line([(0, y), (W, y)], fill=lerp(MODERN[0], MODERN[3], t))
    # buildings
    for x0, w, h in [(-10, 90, 95), (60, 70, 125), (115, 50, 70), (170, 60, 110), (235, 95, 130)]:
        d.rectangle([x0, 150 - h, x0 + w, 150], fill=MODERN[1])
        d.rectangle([x0, 150 - h, x0 + w, 150 - h + 4], fill=MODERN[2])
        for wx in range(x0 + 8, x0 + w - 6, 12):
            for wy in range(150 - h + 12, 145, 14):
                if random.random() < 0.35:
                    d.rectangle([wx, wy, wx + 4, wy + 5],
                                fill=random.choice([MODERN[4], MODERN[8], MODERN[7]]))
    # neon sign
    d.rectangle([238, 38, 306, 72], fill=MODERN[10])
    d.rectangle([240, 40, 304, 70], outline=MODERN[6], width=1)
    for i in range(4):
        d.rectangle([246 + i * 14, 48, 254 + i * 14, 62], fill=MODERN[6])
    # street
    d.rectangle([0, 150, W, H], fill=MODERN[1])
    d.line([(0, 150), (W, 150)], fill=MODERN[5])
    for i in range(20):
        y = 156 + i * 2
        d.line([(0, y), (W, y)], fill=lerp(MODERN[1], MODERN[2], i / 20))
    # puddles
    for x, y, w in [(30, 174, 60), (190, 168, 80), (110, 188, 50)]:
        d.ellipse([x, y, x + w, y + 12], fill=MODERN[3])
        d.ellipse([x + 4, y + 3, x + w - 4, y + 9], fill=MODERN[4])
        d.line([(x + 12, y + 4), (x + w - 12, y + 4)], fill=MODERN[8])
    # rain
    for _ in range(180):
        x, y = random.randint(0, W), random.randint(0, H)
        d.line([(x, y), (x - 3, y + 8)], fill=MODERN[5])
    # cables
    for y in (20, 36):
        d.line([(0, y), (W, y + 8)], fill=MODERN[0])
    # hooded figure
    cx, top = 156, 96
    d.polygon([(cx - 12, top + 16), (cx + 12, top + 16), (cx + 16, top + 58),
               (cx - 16, top + 58)], fill=MODERN[0])
    d.ellipse([cx - 9, top, cx + 9, top + 18], fill=MODERN[0])
    d.polygon([(cx - 13, top + 6), (cx, top - 4), (cx + 13, top + 6),
               (cx + 9, top + 16), (cx - 9, top + 16)], fill=MODERN[1])
    d.line([(cx - 6, top + 12), (cx + 6, top + 12)], fill=MODERN[8])
    # laptop glow
    d.rectangle([cx - 22, top + 34, cx - 2, top + 48], fill=MODERN[3])
    d.rectangle([cx - 20, top + 36, cx - 4, top + 46], fill=MODERN[8])
    img = glow(img, 272, 55, 40, MODERN[6], 180)
    img = glow(img, cx - 12, top + 41, 24, MODERN[8], 120)
    img = grain(img, 8)
    return quantize(img, MODERN)


def fantasy_portrait() -> Image.Image:
    img = Image.new('RGB', (64, 64), FANTASY[1])
    d = ImageDraw.Draw(img)
    # shoulders
    d.polygon([(4, 64), (10, 46), (24, 40), (40, 40), (54, 46), (60, 64)], fill=FANTASY[2])
    d.polygon([(18, 44), (24, 40), (40, 40), (46, 44), (40, 52), (24, 52)], fill=FANTASY[3])
    # neck/head
    d.rectangle([27, 32, 37, 46], fill=(120, 90, 70))
    d.ellipse([20, 8, 44, 40], fill=(150, 110, 82))
    # helmet / hair
    d.pieslice([18, 4, 46, 34], 180, 360, fill=FANTASY[4])
    d.rectangle([18, 18, 23, 36], fill=FANTASY[3])
    d.rectangle([41, 18, 46, 36], fill=FANTASY[3])
    d.line([(20, 18), (44, 18)], fill=FANTASY[6])
    # eyes and scar
    d.rectangle([25, 24, 29, 26], fill=FANTASY[0])
    d.rectangle([35, 24, 39, 26], fill=FANTASY[0])
    d.line([(31, 28), (33, 36)], fill=(120, 60, 50))
    d.line([(24, 34), (40, 34)], fill=FANTASY[9])
    # beard
    d.polygon([(22, 34), (42, 34), (40, 44), (32, 48), (24, 44)], fill=FANTASY[10])
    # rim
    d.line([(20, 12), (20, 34)], fill=FANTASY[7])
    return img.convert("RGB").quantize(palette=palette_image(FANTASY), dither=Image.Dither.NONE)


def modern_portrait() -> Image.Image:
    img = Image.new('RGB', (64, 64), MODERN[2])
    d = ImageDraw.Draw(img)
    # hood
    d.polygon([(6, 64), (10, 40), (22, 22), (42, 22), (54, 40), (58, 64)], fill=MODERN[1])
    d.ellipse([18, 10, 46, 46], fill=MODERN[0])
    # face
    d.ellipse([20, 16, 44, 46], fill=(130, 100, 86))
    d.polygon([(18, 14), (32, 8), (46, 14), (44, 26), (32, 30), (20, 26)], fill=MODERN[1])
    # glasses
    d.rectangle([22, 26, 30, 32], fill=MODERN[0])
    d.rectangle([34, 26, 42, 32], fill=MODERN[0])
    d.line([(30, 29), (34, 29)], fill=MODERN[8])
    d.line([(22, 27), (26, 27)], fill=MODERN[8])
    d.line([(38, 27), (42, 27)], fill=MODERN[8])
    # screen glow on face
    d.line([(22, 36), (42, 36)], fill=MODERN[8])
    d.rectangle([28, 40, 36, 43], fill=MODERN[10])
    # shoulders / cables
    d.polygon([(4, 64), (10, 48), (22, 44), (42, 44), (54, 48), (60, 64)], fill=MODERN[2])
    d.line([(16, 50), (10, 64)], fill=MODERN[8])
    d.line([(48, 50), (54, 64)], fill=MODERN[6])
    return img.convert("RGB").quantize(palette=palette_image(MODERN), dither=Image.Dither.NONE)


def dialogue_frame() -> Image.Image:
    img = Image.new('RGB', (320, 76), (12, 12, 14))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 319, 75], fill=(18, 16, 16))
    d.rectangle([0, 0, 319, 75], outline=(120, 100, 70), width=1)
    d.rectangle([3, 3, 316, 72], outline=(50, 42, 36), width=1)
    d.rectangle([5, 5, 74, 17], fill=(40, 30, 24))
    d.rectangle([5, 5, 74, 17], outline=(120, 100, 70), width=1)
    return img


def preview(images, path):
    w = max(i.width for i in images)
    h = sum(i.height for i in images) + 6 * (len(images) - 1)
    out = Image.new('RGB', (w, h), (20, 20, 24))
    y = 0
    for i in images:
        out.paste(i, (0, y))
        y += i.height + 6
    out.save(path)


if __name__ == '__main__':
    f = fantasy_background()
    m = modern_background()
    fp = fantasy_portrait()
    mp = modern_portrait()
    frame = dialogue_frame()
    f.save(OUT / 'fantasy_bg.png')
    m.save(OUT / 'modern_bg.png')
    fp.save(OUT / 'fantasy_portrait.png')
    mp.save(OUT / 'modern_portrait.png')
    frame.save(OUT / 'dialogue_frame.png')
    preview([f, m], OUT.parent / 'preview-bg.png')
    preview([fp.resize((128, 128), Image.NEAREST), mp.resize((128, 128), Image.NEAREST)],
            OUT.parent / 'preview-portraits.png')
    print('wrote', OUT)
