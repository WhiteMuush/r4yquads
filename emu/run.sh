#!/usr/bin/env bash
# Boot the menu in melonDS on a virtual screen and serve it through noVNC.
set -euo pipefail
export HOME=/tmp/home DISPLAY=:1 SDL_AUDIODRIVER=dummy QT_QPA_PLATFORM=xcb
rm -rf /tmp/.X1-lock /tmp/.X11-unix/X1 "$HOME"  # survive a container restart
mkdir -p "$HOME/.config/melonDS"
cat > "$HOME/.config/melonDS/melonDS.toml" <<'T'
[DLDI]
Enable = true
ImagePath = "/tmp/home/dldi.img"
ImageSize = 0
ReadOnly = false
FolderSync = true
FolderPath = "/sd"

[Instance0]

[Instance0.Keyboard]
A = 88
B = 90
X = 83
Y = 65
L = 81
R = 87
Start = 16777220
Select = 16777219
Left = 16777234
Up = 16777235
Right = 16777236
Down = 16777237

[Instance0.Window0]
Enabled = true
Width = 512
Height = 896
ScreenGap = 64
T
Xvfb $DISPLAY -screen 0 512x896x24 -nolisten tcp &
sleep 1
x11vnc -display $DISPLAY -forever -shared -nopw -quiet &
websockify --web /usr/share/novnc 6080 localhost:5900 &
cp /sd/_picoboot.nds /tmp/home/_picoboot.nds
# No window manager runs here, so size the emulator window by hand once it shows up.
(for _ in $(seq 30); do
  sleep 1
  xdotool search --onlyvisible --name melonDS windowmove %@ 0 -20 windowsize %@ 512 916 2>/dev/null && break
done) &
exec /opt/melonds/melonDS /tmp/home/_picoboot.nds >/dev/null
