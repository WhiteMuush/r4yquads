# Rebuilds the 80x80 sprite from source.jpg and writes the "rayquaza" custom theme.
import json, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from bottoms import bottom
from backgrounds import BACKDROPS, compose, ds, eclipse, grow, stars, title_mask

SD = "../sdroot/_pico/themes"
# "normal" (green, the default) is recoloured from the shiny source picture.
VARIANT = os.environ.get("VARIANT", "normal")
OUT = f"{SD}/rayquaza" + ("-shiny" if VARIANT == "shiny" else "")
os.makedirs(OUT, exist_ok=True)

def normal_colors(cells):
    c = cells.astype(float)
    hi, lo = c.max(2), c.min(2)
    sat = (hi - lo) / np.maximum(hi, 1)
    hue = np.array(Image.fromarray(cells).convert("HSV"))[..., 0].astype(float) * 360 / 256
    out = c.copy()
    body = (sat < .25) & (hi >= 35) & (hi <= 200)  # greys; white claws and dark outlines stay
    lum = c.mean(2)
    for k, stops in enumerate(((16, 40, 72, 150), (52, 100, 156, 214), (36, 68, 100, 160))):
        out[..., k][body] = np.interp(lum[body], (35, 70, 125, 200), stops)
    orange = (sat >= .5) & (hue >= 12) & (hue < 40) & (hi > 90)
    out[orange] = np.array((232, 62, 66)) * (hi[orange] / 240)[:, None]
    return np.clip(out, 0, 255).astype(np.uint8)

src = np.array(Image.open("source.jpg").convert("RGB"))
cells = np.zeros((80, 80, 3), np.uint8)
for j in range(80):
    for i in range(80):
        y, x = int(j * 9.2 + 4.6), int(i * 9.2 + 4.6)
        cells[j, i] = np.median(src[y-2:y+3, x-2:x+3].reshape(-1, 3), axis=0)

# background = near-white cells reachable from the border (eyes and claws are enclosed, so kept)
white = cells.min(axis=2) > 243
bg = np.zeros((80, 80), bool)
stack = [(j, i) for j in range(80) for i in range(80) if (i in (0, 79) or j in (0, 79)) and white[j, i]]
stack.append((int(603 / 9.2), int(432 / 9.2)))  # the hole inside the coil
while stack:
    j, i = stack.pop()
    if 0 <= j < 80 and 0 <= i < 80 and white[j, i] and not bg[j, i]:
        bg[j, i] = True
        stack += [(j+1, i), (j-1, i), (j, i+1), (j, i-1)]
if VARIANT == "normal":
    cells = normal_colors(cells)
cells[bg] = 0
sprite = Image.fromarray(cells)
top = compose(sys.argv[1] if len(sys.argv) > 1 else "eclipse", sprite)
top.save("haut.png" if VARIANT == "normal" else "haut-shiny.png")

def rgb15(c):
    return ((int(c[0]) >> 3) | (int(c[1]) >> 3) << 5 | (int(c[2]) >> 3) << 10 | 0x8000).to_bytes(2, "little")

def bitmap(img, name):
    open(f"{OUT}/{name}", "wb").write(b"".join(rgb15(p) for p in np.array(img).reshape(-1, 3)))

NOTCH = (4, 2, 1, 1)  # stepped pixel-art corners, like the title letters

def plate(w, h):
    m = np.zeros((h, w), bool)
    for y in range(h):
        k = min(y, h - 1 - y)
        cut = NOTCH[k] if k < len(NOTCH) else 0
        m[y, cut:w - cut] = True
    return m

def pixel_cell(name, tex, box, selected):  # A3I5: gold plate when selected, dim glass otherwise
    (tw, th), (x0, w, h) = tex, box
    m = plate(w, h)
    inner = m.copy()
    for _ in range(2):
        inner = inner & np.roll(inner, 1, 0) & np.roll(inner, -1, 0) & np.roll(inner, 1, 1) & np.roll(inner, -1, 1)
    inner[:2] = inner[-2:] = False
    inner[:, :2] = inner[:, -2:] = False
    y = np.arange(h)[:, None] * np.ones((1, w))
    if selected:
        index = np.where(inner, 1 + np.rint(y / (h - 1) * 29).astype(int), 31)
        alpha = np.where(m, 7, 0)
        ramp = [np.array((255, 244, 176)) * (1 - k / 29) + np.array((232, 148, 24)) * (k / 29) for k in range(30)]
        colors = [(0, 0, 0)] + ramp + [(92, 48, 0)]
    else:
        index = np.where(inner, 1, 2)
        alpha = np.where(inner, 3, np.where(m, 5, 0))
        colors = [(0, 0, 0), (96, 72, 24), (168, 124, 32)] + [(0, 0, 0)] * 29
    out = np.zeros((th, tw), np.uint8)
    out[:h, x0:x0 + w] = np.where(m, alpha << 5 | index, 0)
    open(f"{OUT}/{name}.bin", "wb").write(out.tobytes())
    open(f"{OUT}/{name}Pltt.bin", "wb").write(b"".join(rgb15(c) for c in colors))

bitmap(top, "topbg.bin")

def animated_top():  # turning rays (palette cycling) + floating sprite (its own tiled layer)
    GLOW, RAY, K = np.array((150, 100, 8)), np.array((60, 44, 0)), 12
    yy, xx = np.mgrid[0:192, 0:256].astype(float)
    r, ang = np.hypot(xx - 128, yy - 86), np.arctan2(yy - 86, xx - 128)
    fade = np.clip((170 - yy) / 24, 0, 1)
    glow = np.exp(-((r - 74) / 13) ** 2) * fade
    ray = np.clip((r - 72) / 20, 0, 1) * np.clip((150 - r) / 70, 0, 1) * fade
    static = np.array(eclipse(lit=False)).astype(np.uint8)
    moving = (r >= 75) & (static.max(2) == 0) & ~grow(title_mask(5, 4, 161, "R4YQUADS"), 1) & ((glow > .02) | (ray > .03))

    # group pixels of similar (glow, ray) strength into K levels, with a little dithering
    rng = np.random.default_rng(1)
    pts = np.stack([glow[moving], ray[moving]], 1) + rng.uniform(-.04, .04, (moving.sum(), 2))
    centers = pts[rng.choice(len(pts), K, replace=False)]
    for _ in range(25):
        level = ((pts[:, None] - centers[None]) ** 2).sum(2).argmin(1)
        centers = np.array([pts[level == k].mean(0) if (level == k).any() else centers[k] for k in range(K)])
    phase = np.floor((ang * 18 / (2 * np.pi) * 16 + rng.uniform(-.5, .5, ang.shape))).astype(int) % 16

    def indexed(pixels, limit):  # palette of the 15 bit colors really used, reduced only if too many
        colors, inverse = np.unique(pixels >> 3, axis=0, return_inverse=True)
        inverse = inverse.reshape(-1)
        print(f"{len(colors)} couleurs, {limit} places")
        if len(colors) > limit:  # reduce the distinct colors, so that rare ones (silver letters) survive
            q = Image.fromarray((colors * 8).astype(np.uint8)[None]).quantize(limit, dither=Image.Dither.NONE)
            inverse = np.array(q)[0][inverse]
            colors = np.array(q.getpalette()).reshape(-1, 3)[:limit] // 8
        return inverse, colors * 8

    first = 1 + K * 16  # palette: 0 black, the ray colors (written by the console), then the still picture
    used = (static.max(2) > 0) & ~moving
    inverse, colors = indexed(static[used], 256 - first)
    index = np.zeros((192, 256), np.uint8)
    index[used] = first + inverse
    index[moving] = 1 + level * 16 + phase[moving]
    palette = np.zeros((256, 3), int)
    palette[first:first + len(colors)] = colors

    big = np.array(sprite.resize((160, 160), Image.NEAREST))
    mask, layer = np.zeros((192, 256), bool), np.zeros((192, 256, 3), np.uint8)
    mask[0:160, 48:208] = big.any(2)
    layer[0:160, 48:208] = big
    outline = grow(mask) & ~mask
    inverse, colors = indexed(layer[mask], 254)
    cells = np.zeros((168, 256), np.uint8)  # 0 transparent, 1 outline, 2.. colors
    cells[mask[:168]] = 2 + inverse
    cells[outline[:168]] = 1
    sprite_palette = np.zeros((256, 3), int)
    sprite_palette[2:2 + len(colors)] = colors

    tiles = cells.reshape(21, 8, 32, 8).swapaxes(1, 2)
    open(f"{OUT}/toptiles.bin", "wb").write(tiles.tobytes())
    open(f"{OUT}/topspritepltt.bin", "wb").write(b"".join(rgb15(c) for c in sprite_palette))
    open(f"{OUT}/toprays.bin", "wb").write(index.tobytes())
    open(f"{OUT}/toppltt.bin", "wb").write(b"".join(rgb15(c) for c in palette))
    wave = np.clip((np.sin(2 * np.pi * (np.arange(16) + .5) / 16) - .55) * 2.5 + .5, 0, 1)
    levels = np.clip(np.rint(centers * 255), 0, 255).astype(np.uint8)
    # topanim.bin: glow rgb, ray rgb, 16 wave samples, then (glow, ray) strength of each level
    open(f"{OUT}/topanim.bin", "wb").write(bytes(GLOW.tolist() + RAY.tolist())
        + np.rint(wave * 255).astype(np.uint8).tobytes() + levels.tobytes())

animated_top()
bitmap(bottom("anneaux", VARIANT), "bottombg.bin")
pixel_cell("bannerListCell", (256, 49), (3, 200, 40), False)
pixel_cell("bannerListCellSelected", (256, 49), (3, 200, 40), True)
pixel_cell("gridcell", (64, 64), (0, 48, 48), False)
pixel_cell("gridcellSelected", (64, 64), (0, 48, 48), True)
open(f"{OUT}/scrim.bin", "wb").write(bytes(336))  # no edge shading: flat black
open(f"{OUT}/scrimPltt.bin", "wb").write(bytes(16))

black = {"r": 0, "g": 0, "b": 0}
white_ = {"r": 240, "g": 240, "b": 240}
def text(x, y, w):
    return {"position": {"x": x, "y": y}, "width": w, "textColor": white_, "blendColor": black}
card = {"blendColor": black}
json.dump({"type": "custom", "name": "Rayquaza" + (" Shiny" if VARIANT == "shiny" else ""), "description": "Rayquaza on an eclipse.", "author": "Factory",
    "primaryColor": {"r": 248, "g": 192, "b": 40}, "darkTheme": True,
    # the list already names the selected game: every top screen text is moved below the visible area
    "topIcon": {"position": {"x": 0, "y": 200}, "blendColor": black},
    "topBannerTextLine0": text(8, 200, 240), "topBannerTextLine1": text(8, 200, 240),
    "topBannerTextLine2": text(8, 200, 240), "topFileNameText": text(8, 200, 240),
    "topCover": {"position": {"x": 0, "y": 192}}, "gridIcon": card, "bannerListIcon": card,
    "bannerListTextLine0": {"textColor": white_}, "bannerListTextLine1": {"textColor": white_},
    "bannerListTextLine2": {"textColor": white_}}, open(f"{OUT}/theme.json", "w"), indent=2)

if VARIANT == "normal":  # then build the shiny theme too
    import subprocess
    subprocess.run([sys.executable, __file__, *sys.argv[1:]], env={**os.environ, "VARIANT": "shiny"}, check=True)
