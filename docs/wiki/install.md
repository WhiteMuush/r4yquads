# Install

1. Download this repository.
2. Drop your games (`.nds`, or `.zip` containing them) into [`games/`](../../games).
3. Plug in a FAT32 microSD card and run `./install.sh`.

Run it again whenever you add a game.

The installer never formats or deletes anything, leaves saves and settings alone, and keeps a previous menu as `_picoboot.nds.bak`. Only each game's four-character code is sent to [GameTDB](https://www.gametdb.com), to fetch its cover.

It needs Linux, with [uv](https://docs.astral.sh/uv/) or Python 3 and Pillow.

**No card reader on your computer?** Unzip `dist/r4yquads-sdcard.zip` onto the card from any device and put your games in `Games/`.

**Your own cover:** save it as `_pico/covers/user/<file name>.nds.bmp`, 128×96, 256 colours, artwork in the top left 106×96.

## Controls

- **D-pad** or on-screen arrows: browse
- **A**: launch
- **L**: back, then quit
- **R**: settings
