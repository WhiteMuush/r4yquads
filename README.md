<div align="center">

# R4YQUADS

**Turn your Nintendo DS flashcart menu into an animated Rayquaza shelf of box art.**

<img src="docs/demo.webp" alt="The menu on a DS Lite" width="640">

[Install](#install) · [Features](#features) · [How it works](docs/wiki/how-it-works.md)

</div>

The DS came out in 2004, and flashcart menus still tend to look like a file explorer. R4YQUADS replaces that with something you actually want to see when you flip the power switch.

Put your games on a microSD card, slot it into a DSpico cartridge and turn the console on. Rayquaza hovers over slow golden rays on the top screen. Below, your games show up as box art, one at a time. Pick one, press A, play.

<p align="center">
  <img src="docs/rayquaza.gif" alt="Rayquaza" width="220">
</p>

## Features

- **Your library as box art.** Browse with the D-pad or the stylus. No cover? The file name steps in.
- **A top screen that moves.** Turning rays and a floating Rayquaza, on a 67 MHz processor.
- **Go shiny.** Switch to the Shiny Rayquaza theme from the settings.
- **No accidental goodbyes.** Quitting asks first, and the cursor waits on "No".
- **One-command setup.** Covers download themselves.

## What you need

- A Nintendo DS, DS Lite, DSi or 3DS. On DSi and 3DS, the DSpico firmware needs its [WRFUxxed exploit](https://github.com/LNH-team/dspico/blob/develop/GUIDE.md)
- A DSpico flashcart
- A FAT32 microSD card
- Your own game dumps
- A Linux computer to run the installer

## Install

1. Download this repository.
2. Drop your games (`.nds` or `.zip`) into [`games/`](games).
3. Plug in the microSD card and run `./install.sh`.

That finds the card, installs the menu, copies your games and fetches their covers. Nothing gets formatted or deleted. No card reader, or want your own covers? See the [install guide](docs/wiki/install.md).

## Status

It runs in an emulator and has **not been tested on a real console yet**. The reason is very technical: no money, no cartridge. (I have no money)

<img src="docs/sad-ash.gif" alt="Ash, devastated, while Pikachu tries to help" width="100%">

<p align="center"><i>Live footage of the ideas guy checking the price of a DSpico.</i></p>

**Got a DSpico? You can be the first to run it on real hardware.** [Tell me how it went](https://github.com/WhiteMuush/r4yquads/issues/new), good or bad. And if you like it, a star helps other people find it.

## Credits

Built on [Pico Launcher](https://github.com/LNH-team/pico-launcher) by the LNH team. A fan project, not affiliated with Nintendo; no game is included. The console in the picture is a mock-up. [Full credits](docs/wiki/how-it-works.md#credits).

## A friendly note

I'm not a developer. I'm the one who had the idea, and I used AI to build it.

I know AI is a tense subject right now, and I understand why. I'm not claiming anyone's craft or calling myself something I'm not. I just love bringing ideas like this one to life, and without that help it would have stayed in my head.

If you are a developer and feel like doing it better, please do. I'd be happy to see it. Peace.
