# Bottom screen backdrops built from the sprite's own motifs. Run directly for a comparison sheet.
import numpy as np
from PIL import Image, ImageDraw
from backgrounds import ds, grow, stars

W, H = 256, 192
SLATE, SLATE_HI, SLATE_LO = (74, 76, 82), (122, 126, 132), (40, 38, 42)
YELLOW, ORANGE, RED, INK = (255, 232, 40), (240, 132, 40), (168, 48, 40), (20, 12, 10)
YY, XX = np.mgrid[0:H, 0:W].astype(float)

def mask(draw):
    m = Image.new("L", (W, H), 0); draw(ImageDraw.Draw(m)); return np.array(m) > 0

def glow(a, m, color, strength=.45):
    for n, k in ((1, 1), (3, .5), (5, .25)):
        a[grow(m, n) & ~m] += np.array(color) * strength * k / 2

def scales():  # near black, faint overlapping scales
    a = np.zeros((H, W, 3)) + (12, 11, 14)
    for row in range(-1, 26):
        for col in range(-1, 24):
            cx, cy = col * 12 + (row % 2) * 6, row * 8
            arc = mask(lambda d: d.arc([cx - 7, cy - 7, cx + 7, cy + 7], 20, 160, fill=255))
            a[arc] += np.array((15, 14, 18)) * (.4 + .6 * cy / H)
    return a

def marques():  # the glowing ring markings of the body, coming in from both sides
    a = scales()
    def lines(d):
        for s in (lambda x: x, lambda x: 255 - x):
            for y0, y1 in ((176, 166), (40, 50)):
                d.line([(s(0), y0), (s(22), y0), (s(32), y1), (s(44), y1)], fill=255, width=2)
                for x, y in ((52, y1), (70, y1)):
                    d.polygon([(s(x - 8), y), (s(x), y - 5), (s(x + 8), y), (s(x), y + 5)], outline=255, width=2)
    m = mask(lines)
    glow(a, m, (150, 110, 0)); a[m] = YELLOW
    return a

def anneaux(variant="shiny"):  # a coil of the body under the poster, its rings and fins, the markings up top
    a = scales()
    body_col, body_hi, body_lo, fin_col, fin_dark = SLATE, SLATE_HI, SLATE_LO, ORANGE, RED
    if variant == "normal":
        body_col, body_hi, body_lo = (40, 124, 84), (96, 184, 128), (20, 76, 56)
        fin_col, fin_dark = (232, 62, 66), (132, 28, 44)
    top = np.zeros((H, W), bool)
    top |= mask(lambda d: [d.line([(f(0), 46), (f(20), 46), (f(30), 36), (f(44), 36)], fill=255, width=2) or
                           d.polygon([(f(44), 36), (f(52), 31), (f(60), 36), (f(52), 41)], outline=255, width=2)
                           for f in (lambda v: v, lambda v: 255 - v)])
    glow(a, top, (110, 80, 0)); a[top] = (220, 180, 30)
    x = np.arange(-4, W + 5)
    mid = 178 - 5 * np.cos((x - 128) / 40)
    def band(d, half, lift=0):
        d.polygon([(i, y - half + lift) for i, y in zip(x, mid)] + [(i, y + half + lift) for i, y in zip(x, mid)][::-1], fill=255)
    a[mask(lambda d: band(d, 13))] = INK
    body = mask(lambda d: band(d, 11))
    a[body] = body_col
    a[mask(lambda d: band(d, 2, -8))] = body_hi
    a[mask(lambda d: band(d, 3, 8))] = body_lo
    a[body & ((XX + 2 * (YY // 3 % 2)).astype(int) % 4 == 0) & (YY.astype(int) % 3 == 0)] *= .78  # scale grain
    for fx, s in ((24, -1), (58, -1), (198, 1), (232, 1)):  # fins swept back, only beside the poster
        y = np.interp(fx, x, mid) - 9
        for col, grown in ((INK, 2), (fin_dark, 1), (fin_col, 0)):
            fin = mask(lambda d: d.polygon([(fx - 10 * s, y), (fx + 12 * s, y - 17), (fx + 7 * s, y - 6), (fx + 10 * s, y + 2)], fill=255))
            if col == fin_col:
                fin = fin & np.roll(fin, 2, 0) & np.roll(fin, -2 * s, 1)
            a[grow(fin, grown) if col == INK else fin] = col
    def rings(d):
        for cx in range(8, W, 48):
            y = lambda i: float(np.interp(i, x, mid))
            d.polygon([(cx - 11, y(cx)), (cx, y(cx) - 6), (cx + 11, y(cx)), (cx, y(cx) + 6)], outline=255, width=2)
            d.line([(i, y(i)) for i in range(cx + 11, cx + 38, 3)], fill=255, width=2)
    m = mask(rings)
    glow(a, m, (110, 80, 0)); a[m] = YELLOW
    return a

def stratosphere():  # where it lives: above the planet, in the ozone layer
    a = np.zeros((H, W, 3)) + np.clip(YY / H, 0, 1)[..., None] * np.array((4, 22, 40)) + (4, 4, 12)
    stars(a, 90, 5, (220, 240, 255))
    for off, amp, col in ((46, 10, (20, 120, 90)), (66, 16, (16, 70, 110))):
        a += np.exp(-((YY - off - amp * np.sin(XX / 40 + off)) / 7) ** 2)[..., None] * np.array(col) * .5
    r = np.hypot(XX - 128, YY - 520)
    a += np.exp(-((r - 352) / 9) ** 2)[..., None] * np.array((60, 220, 200))
    planet = r < 350
    a[planet] = np.array((8, 40, 74)) + (np.sin(XX / 17 + YY / 6) + np.sin(XX / 9 - YY / 11))[planet][:, None] * np.array((2, 14, 8))
    return a

BOTTOMS = {"marques": marques, "anneaux": anneaux, "stratosphere": stratosphere}

def bottom(name, variant="shiny"):
    a = anneaux(variant) if name == "anneaux" else BOTTOMS[name]()
    return Image.fromarray(ds(np.clip(a, 0, 255)))

if __name__ == "__main__":
    cover = Image.open("../sdroot/_pico/covers/user/Exemple 1.nds.bmp").convert("RGB").crop((0, 0, 106, 96))
    sheet = Image.new("RGB", (1560, 420), (68, 70, 77))
    d = ImageDraw.Draw(sheet)
    for n, name in enumerate(BOTTOMS):
        im = bottom(name); im.paste(cover, (75, 54)); p = ImageDraw.Draw(im)
        for x, s in ((26, -1), (230, 1)):
            p.line([(x - 5 * s, 90), (x + 5 * s, 103), (x - 5 * s, 116)], fill=(248, 192, 40), width=4)
        sheet.paste(im.resize((512, 384), Image.NEAREST), (8 + n * 520, 30))
        d.text((8 + n * 520, 4), f"{n + 1}. {name}", fill=(255, 255, 255), font_size=20)
    sheet.save("fonds-bas.png")
