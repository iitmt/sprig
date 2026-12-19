import pygame

from .config import INK, LEVEL_DIR, TILE

SOLID = "#BXxS"
DECOR = "T*u"
THINGS = "ogbhKPFmv"


class Level:
    def __init__(self, filename):
        self.name = filename
        rows = []
        file = open(LEVEL_DIR / filename, "r", encoding="utf-8")
        for line in file:
            line = line.rstrip()
            if line.startswith("name:"):
                self.name = line[5:].strip()
            elif line != "" and not line.startswith(";"):
                rows.append(line)
        file.close()

        self.h = len(rows)
        self.w = 0
        for row in rows:
            if len(row) > self.w:
                self.w = len(row)

        self.grid = []
        self.spawns = []
        self.decor = []
        self.coin_total = 0
        for y in range(self.h):
            row = rows[y]
            grid_row = []
            for x in range(self.w):
                if x < len(row):
                    letter = row[x]
                else:
                    letter = "."
                if letter in THINGS:
                    self.spawns.append((letter, x, y))
                    if letter == "o":
                        self.coin_total += 1
                    letter = "."
                elif letter in DECOR:
                    self.decor.append((letter, x, y))
                    letter = "."
                elif letter == "X":
                    self.coin_total += 1
                grid_row.append(letter)
            self.grid.append(grid_row)

        self.px_w = self.w * TILE
        self.px_h = self.h * TILE

    def tile(self, x, y):
        if 0 <= y < self.h and 0 <= x < self.w:
            return self.grid[y][x]
        return "."

    def solid(self, x, y):
        if x < 0 or x >= self.w:
            return y < self.h
        return self.tile(x, y) in SOLID

    def cells(self, rect):
        left = int(rect.left // TILE)
        right = int((rect.right - 0.01) // TILE)
        top = int(rect.top // TILE)
        bottom = int((rect.bottom - 0.01) // TILE)
        result = []
        for y in range(top, bottom + 1):
            for x in range(left, right + 1):
                result.append((x, y))
        return result

    def move(self, body, dt, oneway=True):
        hit_wall = False
        head_hits = []
        body.on_ground = False

        body.x += body.vx * dt
        for x, y in self.cells(body.rect()):
            if self.solid(x, y):
                if body.vx > 0:
                    body.x = x * TILE - body.w
                elif body.vx < 0:
                    body.x = (x + 1) * TILE
                hit_wall = True
        if hit_wall:
            body.vx = 0

        old_bottom = body.y + body.h
        body.y += body.vy * dt
        if body.vy > 0:
            for x, y in self.cells(body.rect()):
                top = y * TILE
                on_plank = oneway and self.tile(x, y) == "-" and old_bottom <= top + 0.5
                if self.solid(x, y) or on_plank:
                    body.y = top - body.h
                    body.vy = 0
                    body.on_ground = True
        elif body.vy < 0:
            for x, y in self.cells(body.rect()):
                if self.solid(x, y):
                    body.y = (y + 1) * TILE
                    head_hits.append((x, y))
            if len(head_hits) > 0:
                body.vy = 0
        return hit_wall, head_hits

    def draw_decor(self, surf, art, cam, t):
        for letter, x, y in self.decor:
            screen_x = x * TILE - cam[0]
            if screen_x < -200 or screen_x > surf.get_width() + 200:
                continue
            bottom = (y + 1) * TILE - cam[1]
            if letter == "T":
                img = art.tree[(x // 3) % 2]
            elif letter == "*":
                img = art.flowers[(x * 7 + y) % 4]
            else:
                img = art.bush
            surf.blit(img, img.get_rect(midbottom=(screen_x + TILE // 2, bottom + 2)))

    def draw_tiles(self, surf, art, cam):
        cam_x = int(cam[0])
        cam_y = int(cam[1])
        first_x = max(0, cam_x // TILE)
        last_x = min(self.w - 1, (cam_x + surf.get_width()) // TILE)
        first_y = max(0, cam_y // TILE)
        last_y = min(self.h - 1, (cam_y + surf.get_height()) // TILE)

        grass_spots = []
        for y in range(first_y, last_y + 1):
            for x in range(first_x, last_x + 1):
                letter = self.grid[y][x]
                if letter == ".":
                    continue
                px = x * TILE - cam_x
                py = y * TILE - cam_y
                if letter == "#":
                    self.draw_rock(surf, art, x, y, px, py)
                    if self.tile(x, y - 1) not in SOLID:
                        grass_spots.append((x, px, py))
                elif letter == "B":
                    surf.blit(art.brick, (px, py))
                elif letter == "X":
                    surf.blit(art.box, (px, py))
                elif letter == "x":
                    surf.blit(art.box_used, (px, py))
                elif letter == "S":
                    surf.blit(art.steel, (px, py))
                elif letter == "^":
                    surf.blit(art.spikes, (px, py))
                elif letter == "-":
                    surf.blit(art.plank, (px, py))

        for x, px, py in grass_spots:
            surf.blit(art.grass[x % 4], (px, py - 10))

    def draw_rock(self, surf, art, x, y, px, py):
        style = ((x // 2) * 7 + (y // 2) * 13) % 3
        quarter = (y % 2) * 2 + (x % 2)
        surf.blit(art.rock[style][quarter], (px, py))
        if x > 0 and self.tile(x - 1, y) != "#":
            pygame.draw.line(surf, INK, (px + 1, py), (px + 1, py + TILE), 3)
        if x < self.w - 1 and self.tile(x + 1, y) != "#":
            pygame.draw.line(surf, INK, (px + TILE - 2, py), (px + TILE - 2, py + TILE), 3)
        if y + 1 < self.h and self.tile(x, y + 1) != "#":
            pygame.draw.line(surf, INK, (px, py + TILE - 2), (px + TILE, py + TILE - 2), 3)
