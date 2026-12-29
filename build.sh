#!/usr/bin/env bash
# Build our Pico Launcher and put it on the virtual card.
set -euo pipefail
cd "$(dirname "$0")"
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD/pico-launcher:/src" -w /src skylyrac/blocksds:slim-v1.16.0 make
mkdir -p sdroot
cp pico-launcher/LAUNCHER.nds sdroot/_picoboot.nds
