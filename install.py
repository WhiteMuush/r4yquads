# /// script
# dependencies = ["pillow"]
# ///
"""Install the R4YQUADS menu on a microSD card: find it, copy menu and games, fetch the covers.

Nothing is ever formatted or deleted. Run ./install.sh, or ./install.sh /path/to/card.
"""
import io, json, os, shutil, subprocess, sys, urllib.request, zipfile
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # the menu and games install fine without it
    Image = None

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "dist" / "r4yquads-sdcard.zip"
INBOX = ROOT / "games"
# last letter of a DS game code -> GameTDB cover folder
REGIONS = {"E": "US", "P": "EN", "F": "FR", "D": "DE", "I": "IT", "S": "ES", "J": "JA", "K": "KO"}


def removable_partitions(tree, removable=False):
    """FAT partitions sitting on a removable device, from `lsblk -J` output."""
    for device in tree:
        here = removable or device.get("rm") or device.get("hotplug")
        if here and device.get("fstype") in ("vfat", "exfat"):
            yield device
        yield from removable_partitions(device.get("children", []), here)


def find_card():
    out = subprocess.check_output(["lsblk", "-J", "-o", "PATH,RM,HOTPLUG,FSTYPE,MOUNTPOINT,SIZE,LABEL"])
    cards = list(removable_partitions(json.loads(out)["blockdevices"]))
    if not cards:
        sys.exit("No microSD card found. Insert it and run this again.")
    card = cards[0]
    if len(cards) > 1:
        for number, c in enumerate(cards, 1):
            print(f"  {number}. {c['path']}  {c['size']}  {c['label'] or ''}")
        answer = input("Which one is the DS card? ")
        if not answer.isdigit() or not 1 <= int(answer) <= len(cards):
            sys.exit("Nothing installed.")
        card = cards[int(answer) - 1]
    if card["fstype"] != "vfat":
        sys.exit(f"{card['path']} is {card['fstype']}. The DSpico needs FAT32: format it first (this erases it).")
    if not card["mountpoint"]:
        subprocess.run(["udisksctl", "mount", "-b", card["path"]], check=True, stdout=subprocess.DEVNULL)
        card["mountpoint"] = subprocess.check_output(["lsblk", "-no", "MOUNTPOINT", card["path"]], text=True).strip()
    return Path(card["mountpoint"])


def install_menu(card):
    boot = card / "_picoboot.nds"
    with zipfile.ZipFile(ARCHIVE) as archive:
        if boot.exists() and boot.read_bytes() != archive.read("_picoboot.nds"):
            backup = card / "_picoboot.nds.bak"
            if not backup.exists():  # keep the very first menu that was there
                shutil.copyfile(boot, backup)
        keep = {"_pico/settings.json"} if (card / "_pico" / "settings.json").exists() else set()
        archive.extractall(card, [name for name in archive.namelist() if name not in keep])


def copy_games(card):
    """Copy .nds files (or .nds inside .zip) from ./games to the card. Saves are never touched."""
    games = card / "Games"
    games.mkdir(exist_ok=True)
    copied = 0
    for source in sorted(INBOX.iterdir()):
        if source.suffix.lower() == ".nds":
            target = games / source.name
            if not target.exists() or target.stat().st_size != source.stat().st_size:
                print(f"  copying {source.name}")
                shutil.copyfile(source, target)
                copied += 1
        elif source.suffix.lower() == ".zip":
            with zipfile.ZipFile(source) as archive:
                for item in archive.infolist():
                    name = Path(item.filename).name  # never follow paths stored in the zip
                    target = games / name
                    if name.lower().endswith(".nds") and (not target.exists() or target.stat().st_size != item.file_size):
                        print(f"  extracting {name}")
                        with archive.open(item) as src, open(target, "wb") as dst:
                            shutil.copyfileobj(src, dst)
                        copied += 1
    return copied


def game_code(rom):
    with open(rom, "rb") as f:
        f.seek(12)
        code = f.read(4)
    return code.decode() if len(code) == 4 and code.isalnum() and code.isascii() else None


def download_cover(code):
    for region in dict.fromkeys((REGIONS.get(code[3], "EN"), "US", "EN")):
        request = urllib.request.Request(f"https://art.gametdb.com/ds/coverS/{region}/{code}.png",
                                         headers={"User-Agent": "r4yquads-installer"})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return response.read()
        except OSError:
            continue
    return None


def fetch_covers(card):
    """Covers go by game code, the way Pico Launcher looks them up."""
    folder = card / "_pico" / "covers" / "nds"
    folder.mkdir(parents=True, exist_ok=True)
    added, missing = 0, []
    for rom in sorted((card / "Games").glob("*.nds")):
        code = game_code(rom)
        if code and (folder / f"{code}.bmp").exists() or (card / "_pico/covers/user" / f"{rom.name}.bmp").exists():
            continue
        data = download_cover(code) if code else None
        if not data:
            missing.append(rom.name)
            continue
        cover = Image.new("RGB", (128, 96))
        cover.paste(Image.open(io.BytesIO(data)).convert("RGB").resize((106, 96), Image.LANCZOS))
        cover.quantize(256).save(folder / f"{code}.bmp")
        added += 1
    return added, missing


def main():
    if not ARCHIVE.exists():
        sys.exit(f"{ARCHIVE} is missing: run ./test/run.sh to build it.")
    card = Path(sys.argv[1]) if len(sys.argv) > 1 else find_card()
    if not card.is_dir():
        sys.exit(f"{card} is not a folder.")
    INBOX.mkdir(exist_ok=True)
    print(f"Card: {card}")
    install_menu(card)
    print("Menu installed.")
    print(f"{copy_games(card)} new game(s) copied.")
    if Image:
        added, missing = fetch_covers(card)
        print(f"{added} cover(s) added.")
        if missing:
            print("No cover for: " + ", ".join(missing) + " (the menu shows the file name instead)")
    else:
        print("Covers skipped: install uv or Pillow, then run this again.")
    print("Writing to the card...")
    os.sync()
    print("Done. Eject the card, put it in the DSpico and power on.")


if __name__ == "__main__":
    main()
