# How it works

The menu is a modified [Pico Launcher](https://github.com/LNH-team/pico-launcher), written in C++ for the DS's two processors.

- **Turning rays:** palette cycling. The picture never changes; its colours are rewritten at every VBlank.
- **Floating Rayquaza:** a separate tiled layer moved by its scroll register, 2 px up and down over 3 seconds.
- **Arrows:** untextured quads drawn by the 3D engine.
- **Touch:** reacts on contact, with a guard against a bouncing stylus.
- **Power off:** the ARM9 asks the ARM7, which owns the power chip.
- **Theme switch:** a theme owns most of the video memory, so the menu restarts cleanly to load the other one.

## Build from source

Requires Docker, uv and the submodule (`git clone --recurse-submodules`).

```bash
# emulator in your browser, 127.0.0.1:6080
docker compose -f emu/compose.yml up -d --build

# build, package and check on screen
./test/run.sh
```

- `pico-launcher/`: the menu
- `design/`: theme generators
- `emu/`: melonDS in Docker
- `test/`: boots the SD archive and checks the screen
- `base/`: DSpico files the archive is built from

## Status

Working in melonDS 1.1. Not tested on a real console: game launching and the installer have not been tried on physical hardware.

## Credits

- [Pico Launcher](https://github.com/LNH-team/pico-launcher) (commit `b087565`, zlib licence) by the LNH team, modified here.
- Console picture: a repainted [photo by Evan-Amos](https://commons.wikimedia.org/wiki/File:Nintendo-DS-Lite-Black-Open.png) (public domain). This edition does not exist. Screens were captured in the emulator with placeholder entries.
- Animated Rayquaza sprite on the front page: Pokémon Black and White, via [PokeAPI/sprites](https://github.com/PokeAPI/sprites).
- Sad Ash banner: a scene from the Pokémon anime, found on [Tenor](https://tenor.com).
- Pokémon, Rayquaza and the cover art belong to Nintendo, Game Freak and The Pokémon Company. The author of the artwork in `design/source.jpg` is unknown. If any of this is yours and you want it credited or removed, open an issue.
