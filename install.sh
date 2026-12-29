#!/usr/bin/env bash
# One command install. uv brings Pillow (for the covers) by itself.
cd "$(dirname "$0")"
command -v uv >/dev/null && exec uv run -q --script install.py "$@"
exec python3 install.py "$@"
