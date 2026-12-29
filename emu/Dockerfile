FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    ca-certificates curl unzip xvfb x11vnc novnc websockify xdotool \
    libqt6widgets6 libqt6gui6 libqt6network6 libqt6multimedia6 libqt6opengl6 libqt6openglwidgets6 libqt6svg6 \
    libsdl2-2.0-0 libarchive13t64 libenet7 libzstd1 libfaad2 libslirp0 libgl1 libwayland-client0 \
  && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL -o /tmp/m.zip https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-ubuntu-x86_64.zip \
  && unzip -q /tmp/m.zip -d /opt/melonds && rm /tmp/m.zip
COPY run.sh /run.sh
COPY index.html /usr/share/novnc/index.html
USER 1000
ENTRYPOINT ["bash", "/run.sh"]
