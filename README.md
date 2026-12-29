<p align="center">
  <img src="docs/title.png" alt="R4YQUADS" width="100%">
</p>

<p align="center">
  A custom game menu for the Nintendo DS Lite, running on the <b>DSpico</b> flashcart.<br>
  C++ on bare metal: two 256×192 screens, a 67 MHz ARM9, no operating system.
</p>

<p align="center">
  <img src="docs/demo.gif" alt="The menu on a DS Lite (screens captured in melonDS)" width="640">
</p>

## Under the hood

| What you see | How the hardware does it |
| --- | --- |
| Rays turning behind Rayquaza | Palette cycling: the picture never changes, its ray colours are rewritten at every VBlank |
| Rayquaza floating | A separate tiled layer, moved by its scroll register: ±2 px over 3 s |
| Arrows | Untextured quads drawn by the DS 3D engine |
| Touch input | Reacts on contact, with a guard against a stylus that bounces |
| "Return to DS menu" | The ARM9 asks the ARM7, which owns the power chip, to switch the console off |
| Theme switch | A theme owns most of VRAM, so the menu restarts cleanly to load the other one |

## Features

- One large cover at a time, driven by buttons or touch.
- Two themes, **Green** and **Shiny**, switchable on the console.
- Falls back to the file name when a game has no cover.
- Quit prompt defaulting to **No**: pressing A twice will not turn the console off.

| Library | Settings |
| :---: | :---: |
| <img src="docs/home.png" width="400"> | <img src="docs/settings.png" width="400"> |
| **Shiny theme** | **Quit prompt** |
| <img src="docs/shiny.png" width="400"> | <img src="docs/quit.png" width="400"> |

## Controls

| Input | Action |
| --- | --- |
| D-pad left / right, on-screen arrows | Browse |
| A | Launch |
| L | Back, then quit prompt |
| R | Settings |

## Install

1. Get this repository (**Code → Download ZIP**, or `git clone`).
2. Drop your games into the [`games/`](games) folder: `.nds` files, or `.zip` files containing them.
3. Plug in a FAT32 microSD card and run:

```bash
./install.sh
```

That is all. The installer finds the card, installs the menu, copies your games and downloads their covers. Run it again whenever you add a game.

It never formats or deletes anything, leaves your saves and settings alone, and keeps a copy of any previous menu as `_picoboot.nds.bak`. To fetch a cover it sends only the game's four-character code to [GameTDB](https://www.gametdb.com).

Linux, with [uv](https://docs.astral.sh/uv/) (recommended) or Python 3 with Pillow. No card reader on your computer? Unzip `dist/r4yquads-sdcard.zip` to the root of the card from any device and put your games in `Games/`.

## Build from source

Only needed to change the menu. Requires Docker, uv and the submodule (`git clone --recurse-submodules`).

```bash
docker compose -f emu/compose.yml up -d --build   # melonDS in your browser, on 127.0.0.1:6080
./test/run.sh                                     # themes, build, SD archive, on-screen checks
```

## Layout

```
pico-launcher/   the menu (C++), modified Pico Launcher
install.sh       one-command install on a microSD card
games/           drop your games here (never committed)
dist/            prebuilt SD card archive
design/          Python generators for both themes
emu/             melonDS in Docker, streamed through noVNC
test/            boots the SD archive and compares the screen pixel by pixel
base/            DSpico release files the archive is built from
```

## Status

| | |
| --- | --- |
| melonDS 1.1 | Working |
| Real DS Lite + DSpico | **Not tested yet** |
| Launching a game | Not verified |
| Installer | Tested on a simulated card, not a physical one |

The screens on this page were captured in the emulator, with placeholder entries in place of games, then set into a photo of a DS Lite. No game is included.

## Credits

Built on [Pico Launcher](https://github.com/LNH-team/pico-launcher) (commit `b087565`, zlib licence) by the LNH team, modified here.

Console photo by [Evan-Amos](https://commons.wikimedia.org/wiki/File:Nintendo-DS-Lite-Black-Open.png), public domain.

Pokémon, Rayquaza and the cover art are property of Nintendo, Game Freak and The Pokémon Company; covers from [GameTDB](https://www.gametdb.com). Unaffiliated personal project. The rights of `design/source.jpg` are unchecked: remove the Pokémon artwork before any public release.
