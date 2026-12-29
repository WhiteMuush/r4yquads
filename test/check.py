"""Build the SD card zip, check the theme files, boot that exact zip in melonDS and compare the screen."""
import glob, io, json, os, subprocess, sys, tempfile, time, zipfile
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
ZIP = "dist/r4yquads-sdcard.zip"
os.makedirs("release", exist_ok=True)
os.makedirs("dist", exist_ok=True)
failures = []

def check(ok, label):
    print(("OK    " if ok else "FAIL  ") + label)
    if not ok:
        failures.append(label)

subprocess.run([sys.executable, "theme.py"], cwd="design", check=True)

# 1. card = official release + our launcher build + our theme + our settings
subprocess.run(["./build.sh"], check=True, stdout=subprocess.DEVNULL)
theme = "sdroot/_pico/themes/rayquaza"
with zipfile.ZipFile("base/dspico-base.zip") as src, zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as out:
    for item in src.infolist():
        if item.filename != "_picoboot.nds":
            out.writestr(item, src.read(item))
    out.write("pico-launcher/LAUNCHER.nds", "_picoboot.nds")
    for folder in (theme, theme + "-shiny"):
        for name in sorted(os.listdir(folder)):
            out.write(f"{folder}/{name}", f"_pico/themes/{os.path.basename(folder)}/{name}")
    out.writestr("_pico/settings.json", json.dumps({"romBrowserLayout": "CoverFlow", "theme": "rayquaza"}, indent=2))

# 2. sizes required by the launcher (docs/Themes.md)
sizes = {"topbg": 98304, "bottombg": 98304, "bannerListCell": 12544, "bannerListCellSelected": 12544,
         "toprays": 49152, "toptiles": 43008, "topspritepltt": 512, "toppltt": 512, "topanim": 46, "bannerListCellPltt": 64, "bannerListCellSelectedPltt": 64, "scrim": 336}
for name, size in sizes.items():
    check(os.path.getsize(f"{theme}/{name}.bin") == size, f"{name}.bin is {size} bytes")

# 3. boot a throwaway emulator on the unzipped card
image = subprocess.check_output(["docker", "inspect", "-f", "{{.Config.Image}}", "ds-emu-emu-1"], text=True).strip()
card = tempfile.mkdtemp(prefix="card-")
with zipfile.ZipFile(ZIP) as z:
    z.extractall(card)
cid = subprocess.check_output(["docker", "run", "-d", "-p", "127.0.0.1::6080", "-v", f"{card}:/sd", image], text=True).strip()
try:
    port = subprocess.check_output(["docker", "port", cid, "6080"], text=True).split(":")[-1].strip()
    time.sleep(15)
    chrome = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome"))[0]
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome)
        page = browser.new_page(viewport={"width": 512, "height": 896})
        page.goto(f"http://127.0.0.1:{port}/vnc.html?autoconnect=1&resize=off&quality=9&compression=0")
        page.wait_for_timeout(5000)
        page.mouse.move(300, 890)
        page.screenshot(path="release/capture.png")
        page.wait_for_timeout(700)
        later = page.screenshot()
        browser.close()
finally:
    subprocess.run(["docker", "rm", "-f", cid], stdout=subprocess.DEVNULL)

def screen(source):
    return np.array(Image.open(source).convert("RGB")).astype(int)

shot = screen("release/capture.png")
top = shot[0:384:2, 0:512:2]
next_top = screen(io.BytesIO(later))[0:384:2, 0:512:2]
expected = screen("design/top.png") & 0xF8
# the title letters do not move; around them the rays turn and the sprite floats
letters = expected[162:].max(axis=2) > 120
letters[:, :16] = False  # the noVNC side handle sits on the left edge of the page
match = (np.abs(top - expected).max(axis=2)[162:][letters] <= 12).mean()
check(match > 0.99, f"title matches at {match:.2%}")
moved = (np.abs(top - next_top).max(axis=2)[:160, 16:] > 8).mean()
check(moved > 0.05, f"top screen is animated ({moved:.0%} of pixels change)")
check(shot[512:, :].max() > 100, "game list shows on the bottom screen")
sys.exit(1 if failures else 0)
