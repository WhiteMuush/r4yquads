<p align="center">
  <img src="docs/title.png" alt="R4YQUADS" width="100%">
</p>

<p align="center">
  A custom game menu for the Nintendo DS Lite, running on the <b>DSpico</b> flashcart.<br>
  C++ on bare metal: two 256×192 screens, a 67 MHz ARM9, no operating system.
</p>

<p align="center">
  <img src="docs/demo.webp" alt="The menu on a DS Lite" width="640">
</p>

<p align="center">
  <img src="docs/settings.png" alt="Settings" width="400">
  <img src="docs/shiny.png" alt="Shiny theme" width="400">
</p>

## Install

1. Download this repository.
2. Drop your games (`.nds` or `.zip`) into [`games/`](games).
3. Plug in a FAT32 microSD card and run `./install.sh`.

The installer finds the card, installs the menu, copies your games and downloads their covers. It never formats or deletes anything, and leaves your saves alone. Only each game's four-character code is sent to [GameTDB](https://www.gametdb.com).

Linux, with [uv](https://docs.astral.sh/uv/) or Python 3 and Pillow. Without a card reader, unzip `dist/r4yquads-sdcard.zip` onto the card from any device and put your games in `Games/`.

## Controls

**D-pad** or on-screen arrows to browse · **A** to launch · **L** to go back or quit · **R** for settings

## Under the hood

- **Turning rays:** palette cycling. The picture never changes; its colours are rewritten at every VBlank.
- **Floating Rayquaza:** a separate tiled layer moved by its scroll register.
- **Arrows:** untextured quads drawn by the DS 3D engine.
- **Power off:** the ARM9 asks the ARM7, which owns the power chip.

## Build from source

Requires Docker, uv and the submodule (`git clone --recurse-submodules`).

```bash
docker compose -f emu/compose.yml up -d --build   # melonDS in your browser, on 127.0.0.1:6080
./test/run.sh                                     # themes, build, SD archive, on-screen checks
```

The menu is in `pico-launcher/`, the themes in `design/`.

## Status

Working in melonDS 1.1. **Not yet tested on a real console**, and neither game launching nor the installer has been tried on physical hardware.

## Credits

Built on [Pico Launcher](https://github.com/LNH-team/pico-launcher) (commit `b087565`, zlib licence) by the LNH team, modified here.

The console picture is a repainted [photo by Evan-Amos](https://commons.wikimedia.org/wiki/File:Nintendo-DS-Lite-Black-Open.png) (public domain); this edition does not exist. Screens were captured in the emulator with placeholder entries. No game is included.

Pokémon, Rayquaza and the cover art are property of Nintendo, Game Freak and The Pokémon Company. Unaffiliated personal project. The rights of `design/source.jpg` are unchecked: remove the Pokémon artwork before any public release.
