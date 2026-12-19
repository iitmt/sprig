from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVEL_DIR = ROOT / "levels"
ICON = ROOT / "icon.png"
WEBSITE = "https://sprig-game.netlify.app"

TITLE = "Sprig: Hills of Dawn"
VERSION = "1.0"

DEVELOPERS = ["Tameem", "Turki", "Saud"]
STUDIO = "Tameem, Turki & Saud"

W, H = 960, 540
TILE = 48
FPS = 60

GRAVITY = 2300
MAX_FALL = 1100
RUN_ACCEL = 2600
RUN_MAX = 290
FRICTION = 2600
AIR_CONTROL = 0.8
JUMP_V = 880
JUMP_CUT_GRAVITY = 1.8
COYOTE = 0.10
JUMP_BUFFER = 0.12
STOMP_BOUNCE = 560
INVULN = 1.3
MAX_HEARTS = 3

INK = (44, 30, 38)
CREAM = (255, 246, 222)
SKY_TOP = (86, 176, 240)
SKY_BOTTOM = (196, 236, 255)
GRASS = (104, 204, 62)
GRASS_DARK = (56, 148, 42)
GRASS_LIGHT = (162, 232, 96)
ROCK = (182, 88, 74)
ROCK_DARK = (120, 54, 50)
ROCK_LIGHT = (212, 122, 100)
GOLD = (255, 208, 48)
GOLD_DARK = (214, 146, 22)
WOOD = (166, 104, 56)
WOOD_DARK = (106, 62, 34)
LEAF = (122, 212, 92)
LEAF_DARK = (62, 150, 58)
SCARF = (232, 64, 70)
HEART = (236, 40, 60)
SLIME = (154, 92, 206)
BEE = (255, 200, 40)

LEVELS = [
    ("1-sunny-meadow.txt", "Sunny Meadow"),
    ("2-rocky-ridge.txt", "Rocky Ridge"),
    ("3-sky-steps.txt", "Sky Steps"),
]
