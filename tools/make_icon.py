import os
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame
from PIL import Image

from GAME.config import GOLD, GRASS, GRASS_DARK, INK, LEAF, LEAF_DARK, SKY_BOTTOM, SKY_TOP

SIZE = 1024


def main():
    pygame.init()
    pygame.display.set_mode((10, 10))
    icon = pygame.Surface((SIZE, SIZE), pygame.SRCALPHA)
    for y in range(SIZE):
        k = y / SIZE
        color = []
        for i in range(3):
            color.append(int(SKY_TOP[i] + (SKY_BOTTOM[i] - SKY_TOP[i]) * k))
        pygame.draw.line(icon, color, (0, y), (SIZE, y))
    pygame.draw.ellipse(icon, GRASS_DARK, (-250, 770, 1524, 600))
    pygame.draw.ellipse(icon, GRASS, (-250, 800, 1524, 600))

    font = pygame.font.SysFont("cooperblack,arialroundedmtbold,arialblack", 900)
    dark = font.render("S", True, INK)
    front = font.render("S", True, GOLD)
    crop = front.get_bounding_rect()
    dark = dark.subsurface(crop)
    front = front.subsurface(crop)
    k = 700 / crop.h
    size = (int(crop.w * k), 700)
    dark = pygame.transform.smoothscale(dark, size)
    front = pygame.transform.smoothscale(front, size)
    x = (SIZE - size[0]) // 2
    y = 210
    for step in range(48):
        move = pygame.Vector2(40, 0).rotate(step * 7.5)
        icon.blit(dark, (x + move.x, y + move.y))
        icon.blit(dark, (x + move.x, y + move.y + 22))
    icon.blit(front, (x, y))

    leaf = pygame.Surface((420, 240), pygame.SRCALPHA)
    pygame.draw.ellipse(leaf, INK, (0, 0, 420, 240))
    pygame.draw.ellipse(leaf, LEAF, (32, 32, 356, 176))
    pygame.draw.line(leaf, LEAF_DARK, (70, 120), (350, 120), 20)
    leaf = pygame.transform.rotate(leaf, 25)
    icon.blit(leaf, leaf.get_rect(center=(650, 170)))

    mask = pygame.Surface((SIZE, SIZE), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=220)
    icon.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

    image = Image.frombytes("RGBA", (SIZE, SIZE), pygame.image.tobytes(icon, "RGBA"))
    image = image.resize((512, 512), Image.LANCZOS)
    image.save(ROOT / "icon.png")
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    image.save(ROOT / "icon.ico", sizes=sizes)


main()
