#!/usr/bin/env bash
cd "$(dirname "$0")/.." && exec uv run -q --with pillow --with numpy --with playwright python test/check.py
