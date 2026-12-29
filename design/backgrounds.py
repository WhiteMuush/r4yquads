# Three 256x192 pixel-art backdrops with the title behind the sprite. Run directly for a comparison sheet.
import random, sys
import numpy as np
from PIL import Image, ImageDraw

W, H = 256, 192
FONT = {"R": "11110 10001 10001 11110 10100 10010 10001", "A": "01110 10001 10001 11111 10001 10001 10001",
        "Y": "10001 10001 01010 00100 00100 00100 00100", "Q": "01110 10001 10001 10001 10101 10010 01101",
        "U": "10001 10001 10001 10001 10001 10001 01110", "Z": "11111 00001 00010 00100 01000 10000 11111",
        "4": "00010 00110 01010 10010 11111 00010 00010",
        "D": "11110 10001 10001 10001 10001 10001 11110", "S": "01111 10000 10000 01110 00001 00001 11110"}
BAYER = (np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]) + .5) / 16
BAYER = np.tile(BAYER, (48, 64))
YY, XX = np.mgrid[0:H, 0:W].astype(float)

def ds(a):
    """Dither to the 32 levels per channel of the DS so gradients do not band."""
    return (np.clip(np.floor(a / 8 + BAYER[..., None]), 0, 31) * 8).astype(np.uint8)

def title_mask(sx, sy, y, word="RAYQUAZA"):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    x = (W - (8 * 5 + 7) * sx) // 2
    for ch in word:
        for r, row in enumerate(FONT[ch].split()):
            for c, v in enumerate(row):
                if v == "1":
                    d.rectangle([x+c*sx, y+r*sy, x+c*sx+sx-1, y+r*sy+sy-1], fill=255)
        x += 6 * sx
    return np.array(m) > 0

def grow(m, n=1):
    for _ in range(n):
        m = m | np.roll(m,1,0) | np.roll(m,-1,0) | np.roll(m,1,1) | np.roll(m,-1,1)
    return m

def vgrad(mask, top, bottom):
    ys = np.where(mask.any(1))[0]
    t = np.clip((YY - ys[0]) / (ys[-1] - ys[0]), 0, 1)[..., None]
    return np.array(top) * (1 - t) + np.array(bottom) * t

def paint_title(a, m, top, bottom, edge, shadow):
    a[np.roll(grow(m), (4, 4), (0, 1))] = shadow
    a[grow(m)] = edge
    a[m] = vgrad(m, top, bottom)[m]

def stars(a, n, seed, col):
    r = random.Random(seed)
    for i in range(n):
        x, y = r.randrange(2, W-2), r.randrange(2, 165)
        k = r.uniform(.35, 1)
        a[y, x] = np.array(col) * k
        if i % 11 == 0:  # a few four-point sparkles
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                a[y+dy, x+dx] = np.array(col) * .5

def fade_bottom(a):
    k = np.clip((170 - YY) / 24, 0, 1)[..., None]
    return a * k

def emerald():
    a = np.zeros((H, W, 3))
    glow = np.exp(-(((XX-128)/110)**2 + ((YY-82)/78)**2))[..., None]
    a += glow * np.array((8, 96, 76))
    for off, amp, col in ((38, 16, (20, 170, 110)), (92, 24, (16, 120, 150)), (140, 12, (30, 150, 90))):
        band = np.exp(-((YY - off - amp*np.sin(XX/38 + off)) / 9)**2)
        a += band[..., None] * np.array(col) * .45
    stars(a, 80, 3, (200, 255, 230))
    paint_title(a, title_mask(5, 10, 10), (255, 240, 120), (40, 190, 110), (4, 44, 36), (0, 18, 16))
    return ds(fade_bottom(a))

def eclipse(lit=True):  # lit=False: rays and glow left out, the console animates them
    a = np.zeros((H, W, 3))
    r = np.hypot(XX-128, YY-86)
    ang = np.arctan2(YY-86, XX-128)
    rays = (np.sin(ang*18) > .55) * np.clip((r-72)/20, 0, 1) * np.clip((150-r)/70, 0, 1)
    a += lit * rays[..., None] * np.array((60, 44, 0))
    a += lit * np.exp(-((r-74)/13)**2)[..., None] * np.array((150, 100, 8))
    a[r < 72] = (vgrad(r < 72, (56, 40, 10), (12, 8, 4)))[r < 72]
    a[(r >= 72) & (r < 75)] = (255, 214, 64)
    stars(a, 45, 8, (255, 230, 150))
    a = fade_bottom(a)
    name = title_mask(5, 4, 161, "R4YQUADS")
    paint_title(a, name, (255, 250, 200), (230, 150, 20), (50, 26, 0), (16, 8, 0))
    a[name & (XX >= 10 + 6 * 6 * 5)] = vgrad(name, (255, 255, 255), (150, 165, 190))[name & (XX >= 10 + 6 * 6 * 5)]  # "DS" in silver
    return ds(a)

def storm():
    a = np.zeros((H, W, 3))
    a += vgrad(np.ones((H, W), bool), (26, 10, 54), (112, 30, 40))
    cloud = np.sin(XX/23 + YY/11) + np.sin(XX/13 - YY/17) + np.sin(XX/41 + YY/7)
    a *= (1 + np.round(cloud) * .12)[..., None]
    bolt = Image.new("L", (W, H), 0); d = ImageDraw.Draw(bolt)
    for pts in ([(34,0),(20,34),(36,40),(14,88),(24,92),(8,132)], [(226,0),(240,28),(222,36),(246,74),(232,80),(248,120)]):
        d.line(pts, fill=255, width=2)
    b = np.array(bolt) > 0
    a[grow(b, 3)] += (50, 40, 90); a[b] = (235, 225, 255)
    paint_title(a, title_mask(5, 10, 10), (255, 150, 60), (190, 20, 40), (20, 0, 16), (10, 0, 14))
    return ds(fade_bottom(a))

BACKDROPS = {"emeraude": emerald, "eclipse": eclipse, "orage": storm}

def compose(name, sprite):
    a = BACKDROPS[name]()
    big = np.array(sprite.resize((160, 160), Image.NEAREST))
    mask = np.zeros((H, W), bool); layer = np.zeros((H, W, 3), np.uint8)
    y = 0 if name == "eclipse" else 8  # the eclipse name sits below the sprite
    mask[y:y+160, 48:208] = big.any(2); layer[y:y+160, 48:208] = big
    a[grow(mask) & ~mask] = (0, 0, 0)  # 1 px outline keeps the sprite readable
    a[mask] = layer[mask]
    return Image.fromarray(a)
