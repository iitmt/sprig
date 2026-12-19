# Sprig: Hills of Dawn

2D platformer by **Tameem**, **Turki** and **Saud**.

Website: https://sprig-game.netlify.app

## Play

Download it from the [latest release](https://github.com/iitmt/sprig/releases/latest):

- `Sprig-Windows.zip`: unzip it and open `Sprig.exe`. No Python needed.
- `Sprig-Mac.zip`: unzip it and double-click `Play Sprig.command`. Needs Python 3.

## Run the code

Needs Python 3 and pygame-ce.

Windows: double-click `Play Sprig.bat`

Mac: double-click `Play Sprig.command`. The first time macOS may block it, so right-click it and pick Open.

Or by hand:

    pip install pygame-ce
    python main.py        (Windows: py main.py, Mac: python3 main.py)

## Controls

- Move: arrows or A / D
- Jump: Space, W or Up (hold it to jump higher)
- Pause: Esc or P
- Fullscreen: F11 (or Alt+Enter)

## Files

- `EXPLAIN/` the project rules: nickname check, stars, scores file, saving and the tests
- `GAME/` the rest of the game: window, screens, drawing, sound, movement
- `levels/` the maps, plain text. `#` ground, `o` coin, `g` slime, `b` bee, `^` spikes, `-` platform, `m` / `v` moving platform, `X` coin box, `B` brick, `K` checkpoint, `P` start, `F` flag.
- `data/save.json` progress and settings
- `data/scores.csv` one line per finished level: `nickname,level,coins,total,time,stars`
- `EXPLAIN/test_sprig.py` assert tests, run with `py EXPLAIN/test_sprig.py` (report goes to `EXPLAIN/test_report.txt`)
- `website/` open `index.html`
- `tools/make_icon.py` draws the icon
- `tools/export_art.py` updates the pictures on the website after you change the art
- `tools/build_release.py` makes the Windows, Mac and code zips (needs `pip install pyinstaller`)

The developer names on the splash screen come from `STUDIO` in `GAME/config.py`.
