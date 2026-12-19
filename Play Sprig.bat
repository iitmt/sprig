@echo off
title Sprig: Hills of Dawn
cd /d "%~dp0"
py -c "import pygame" 2>nul || (
  echo Installing pygame-ce, one moment...
  py -m pip install pygame-ce
)
start "" pyw main.py 2>nul || py main.py
