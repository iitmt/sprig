#!/bin/bash
# Sprig: Hills of Dawn - Mac launcher
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  osascript -e 'display alert "Python 3 is needed" message "Install Python 3 from python.org, then open Sprig again."'
  open "https://www.python.org/downloads/macos/"
  exit 1
fi

if ! python3 -c "import pygame" >/dev/null 2>&1; then
  echo "Installing pygame-ce (first time only)..."
  python3 -m pip install --user pygame-ce || python3 -m pip install --user --break-system-packages pygame-ce
fi

python3 main.py
