import math
import random

import pygame

from .config import (BEE, CREAM, GOLD, GOLD_DARK, GRASS, GRASS_DARK, GRASS_LIGHT,
                     HEART, INK, LEAF, LEAF_DARK, ROCK, ROCK_DARK, ROCK_LIGHT, SCARF,
                     SKY_BOTTOM, SKY_TOP, SLIME, TILE, W, H, WOOD, WOOD_DARK)

S = 2


def canvas(w, h):
    return pygame.Surface((w * S, h * S), pygame.SRCALPHA)


def down(surf):
    w, h = surf.get_size()
    return pygame.transform.smoothscale(surf, (w // S, h // S))


def shade(color, amount):
    new_color = []
    for value in color:
        if amount >= 0:
            value = value + (255 - value) * amount
        else:
            value = value * (1 + amount)
        new_color.append(int(value))
    return tuple(new_color)


def oval(surf, color, rect, outline=INK, ow=6):
    r = pygame.Rect(rect)
    if outline:
        pygame.draw.ellipse(surf, outline, r.inflate(ow * 2, ow * 2))
    pygame.draw.ellipse(surf, color, r)


def circ(surf, color, c, r, outline=INK, ow=6):
    if outline:
        pygame.draw.circle(surf, outline, c, r + ow)
    pygame.draw.circle(surf, color, c, r)


def rrect(surf, color, rect, rad, outline=INK, ow=6):
    r = pygame.Rect(rect)
    if outline:
        pygame.draw.rect(surf, outline, r.inflate(ow * 2, ow * 2), border_radius=rad + ow)
    pygame.draw.rect(surf, color, r, border_radius=rad)


class Art:
    def __init__(self):
        self.rng = random.Random(7)
        T = TILE
        self.sky = self._sky()
        self.mountains = self._hills(1920, 300, (164, 222, 206), (196, 238, 224), 170, 70, 3)
        self.hills = self._hills(1920, 260, (118, 206, 128), (150, 226, 150), 120, 60, 11, outline=True)
        self.clouds = [self._cloud(150), self._cloud(210), self._cloud(120), self._cloud(180)]
        self.rock = [self._rock(0), self._rock(1), self._rock(2)]
        self.grass = [self._grass(0), self._grass(1), self._grass(2), self._grass(3)]
        self.brick = self._brick()
        self.box = self._box(True)
        self.box_used = self._box(False)
        self.steel = self._steel()
        self.spikes = self._spikes()
        self.plank = self._plank(T, 16)
        self.mover = self._plank(T * 2, 18, mover=True)
        self.coin = []
        for i in range(10):
            self.coin.append(self._coin(i))
        self.coin_icon = self._coin(0, 34)
        self.heart = self._heart(True)
        self.heart_empty = self._heart(False)
        self.heart_small = pygame.transform.smoothscale(self.heart, (30, 27))
        self.tree = [self._tree(0), self._tree(1)]
        self.flowers = [self._flower((236, 52, 60)), self._flower((255, 190, 40)),
                        self._flower((240, 110, 200)), self._flower((255, 255, 255))]
        self.bush = self._bush()
        self.flag = []
        for i in range(8):
            self.flag.append(self._flag(i))
        self.post_off = self._post(False)
        self.post_on = self._post(True)
        self.star = self._star(True)
        self.star_empty = self._star(False)
        self.lock = self._lock()
        self.slime = []
        for i in range(6):
            self.slime.append(self._slime(i))
        self.slime_flat = self._slime(0, flat=True)
        self.bee = []
        for i in range(4):
            self.bee.append(self._bee(i))
        self._sprig_cache = {}

    def _sky(self):
        s = pygame.Surface((W, H))
        for y in range(H):
            k = y / H
            red = SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * k
            green = SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * k
            blue = SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * k
            pygame.draw.line(s, (int(red), int(green), int(blue)), (0, y), (W, y))
        return s

    def _hills(self, w, h, color, top, base, amp, seed, outline=False):
        rng = random.Random(seed)
        waves = []
        for i in range(3):
            waves.append((rng.uniform(0.5, 1.0), rng.randint(1, 4), rng.uniform(0, 6.28)))
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pts = [(0, h)]
        for x in range(0, w + 1, 4):
            y = base
            for size, count, shift in waves:
                y -= amp * size / 2 * (1 + math.sin(x / w * 2 * math.pi * count + shift))
            pts.append((x, max(4, int(h - y))))
        pts.append((w, h))
        pygame.draw.polygon(s, color, pts)
        rim = []
        for x, y in pts[1:-1]:
            rim.append((x, y + 10))
        pygame.draw.lines(s, top, False, rim, 10)
        if outline:
            pygame.draw.lines(s, shade(color, -0.25), False, pts[1:-1], 3)
        return s

    def _cloud(self, w):
        h = int(w * 0.62)
        c = canvas(w, h)
        rng = random.Random(w)
        blobs = []
        n = 4
        for i in range(n):
            x = int((0.18 + 0.64 * i / (n - 1)) * w * S)
            if i == 1 or i == 2:
                grow = 1.25
            else:
                grow = 0.85
            r = int(rng.uniform(0.17, 0.21) * w * S * grow)
            y = int(h * S - r - 6)
            blobs.append((x, y, r))
        for x, y, r in blobs:
            pygame.draw.circle(c, (190, 222, 244), (x, y), r + 6)
        for x, y, r in blobs:
            pygame.draw.circle(c, (255, 255, 255), (x, y - 6), r)
        return down(c)

    def _rock(self, seed):
        size = TILE * 2 * S
        rng = random.Random(seed)
        c = pygame.Surface((size, size), pygame.SRCALPHA)
        c.fill(ROCK_DARK)
        row_h = size // 3
        for row in range(3):
            y = row * row_h
            x = -rng.randint(0, 40)
            while x < size:
                stone_w = rng.randint(size // 4, size // 2)
                color = shade(ROCK, rng.uniform(-0.1, 0.08))
                stone = pygame.Rect(x + 4, y + 4, stone_w - 8, row_h - 8)
                pygame.draw.rect(c, shade(ROCK_DARK, -0.15), stone.inflate(4, 4), border_radius=22)
                pygame.draw.rect(c, color, stone, border_radius=20)
                pygame.draw.line(c, ROCK_LIGHT, (stone.left + 12, stone.top + 8),
                                 (stone.right - 12, stone.top + 8), 6)
                x += stone_w
        big = down(c)
        quarters = []
        for qy in (0, 1):
            for qx in (0, 1):
                quarters.append(big.subsurface((qx * TILE, qy * TILE, TILE, TILE)).copy())
        return quarters

    def _grass(self, seed):
        rng = random.Random(seed + 99)
        w, h = TILE, 26
        c = canvas(w, h)
        top = 10 * S
        body = [(0, top)]
        x = 0
        while x < w * S:
            step = rng.randint(7, 12)
            body.append((x + step / 2, top + rng.randint(26, 34)))
            body.append((x + step, top + rng.randint(14, 22)))
            x += step
        body.append((w * S, top))
        shadow = []
        for x, y in body:
            shadow.append((x, y + 4))
        pygame.draw.polygon(c, GRASS_DARK, shadow)
        pygame.draw.polygon(c, GRASS, body)
        x = 2
        while x < w * S:
            hgt = rng.randint(6, 16)
            pygame.draw.polygon(c, GRASS, [(x, top + 2), (x + 5, top - hgt), (x + 10, top + 2)])
            pygame.draw.line(c, GRASS_LIGHT, (x + 3, top + 2), (x + 5, top - hgt + 3), 2)
            x += rng.randint(8, 14)
        pygame.draw.rect(c, GRASS_LIGHT, (0, top + 2, w * S, 6))
        return down(c)

    def _brick(self):
        T = TILE * S
        c = pygame.Surface((T, T), pygame.SRCALPHA)
        c.fill((130, 52, 40))
        bh = T // 3
        for r in range(3):
            off = 0 if r % 2 == 0 else T // 4
            for b in range(-1, 3):
                x = off + b * T // 2
                rect = pygame.Rect(x + 3, r * bh + 3, T // 2 - 6, bh - 6)
                pygame.draw.rect(c, (214, 98, 66), rect, border_radius=4)
                pygame.draw.line(c, (240, 140, 100), (rect.left + 3, rect.top + 3), (rect.right - 4, rect.top + 3), 3)
        pygame.draw.rect(c, INK, c.get_rect(), 5, border_radius=6)
        return down(c)

    def _box(self, full):
        T = TILE * S
        c = pygame.Surface((T, T), pygame.SRCALPHA)
        base = (250, 178, 44) if full else (168, 124, 86)
        rrect(c, base, (5, 5, T - 10, T - 10), 10, INK, 5)
        pygame.draw.rect(c, shade(base, 0.35), (12, 10, T - 24, 6), border_radius=3)
        pygame.draw.rect(c, shade(base, -0.25), (10, T - 18, T - 20, 6), border_radius=3)
        for x, y in ((16, 16), (T - 16, 16), (16, T - 16), (T - 16, T - 16)):
            pygame.draw.circle(c, shade(base, -0.35), (x, y), 4)
        if full:
            self._leaf_shape(c, (T // 2, T // 2 + 2), 30, -30, CREAM, INK)
        return down(c)

    def _leaf_shape(self, surf, center, size, angle, color, outline):
        leaf = pygame.Surface((size * 2, size), pygame.SRCALPHA)
        pygame.draw.ellipse(leaf, outline, (0, 0, size * 2, size))
        pygame.draw.ellipse(leaf, color, (4, 4, size * 2 - 8, size - 8))
        pygame.draw.line(leaf, outline, (6, size // 2), (size * 2 - 8, size // 2), 3)
        leaf = pygame.transform.rotate(leaf, angle)
        surf.blit(leaf, leaf.get_rect(center=center))

    def _steel(self):
        T = TILE * S
        c = pygame.Surface((T, T), pygame.SRCALPHA)
        rrect(c, (196, 204, 216), (5, 5, T - 10, T - 10), 10, INK, 5)
        pygame.draw.rect(c, (238, 242, 248), (12, 10, T - 24, 8), border_radius=4)
        pygame.draw.rect(c, (150, 158, 172), (12, T - 20, T - 24, 8), border_radius=4)
        for x, y in ((18, 18), (T - 18, 18), (18, T - 18), (T - 18, T - 18)):
            pygame.draw.circle(c, (120, 128, 140), (x, y), 5)
            pygame.draw.circle(c, (230, 234, 240), (x - 1, y - 1), 2)
        return down(c)

    def _spikes(self):
        T = TILE * S
        c = pygame.Surface((T, T), pygame.SRCALPHA)
        n = 3
        wdt = T / n
        for i in range(n):
            pts = [(i * wdt + 3, T - 2), (i * wdt + wdt / 2, T * 0.42), ((i + 1) * wdt - 3, T - 2)]
            pygame.draw.polygon(c, (214, 222, 232), pts)
            pygame.draw.polygon(c, (150, 160, 175), [pts[1], pts[2], (pts[1][0], T - 2)])
            pygame.draw.polygon(c, INK, pts, 5)
        return down(c)

    def _plank(self, w, h, mover=False):
        c = canvas(w, h)
        rrect(c, WOOD, (4, 4, w * S - 8, h * S - 8), 8, INK, 4)
        pygame.draw.rect(c, shade(WOOD, 0.3), (10, 8, w * S - 20, 6), border_radius=3)
        step = TILE * S // 2
        for x in range(step, w * S - 4, step):
            pygame.draw.line(c, WOOD_DARK, (x, 8), (x, h * S - 8), 3)
        for x in (14, w * S - 14):
            pygame.draw.circle(c, WOOD_DARK, (x, h * S // 2 + 3), 4)
        if mover:
            pygame.draw.rect(c, GOLD, (w * S // 2 - 18, h * S - 14, 36, 6), border_radius=3)
        return down(c)

    def _coin(self, frame, size=26):
        c = canvas(size, size)
        k = abs(math.cos(frame / 10 * math.pi))
        k = max(0.18, k)
        cw = size * S * k
        r = pygame.Rect(0, 0, cw - 6, size * S - 6)
        r.center = (size * S // 2, size * S // 2)
        oval(c, GOLD, r, INK, 3)
        inner = r.inflate(-size * S * 0.3 * k, -size * S * 0.3)
        pygame.draw.ellipse(c, GOLD_DARK, inner, max(2, int(5 * k)))
        if k > 0.5:
            pygame.draw.line(c, (255, 248, 200), (r.centerx - cw * 0.18, r.top + 10),
                             (r.centerx - cw * 0.18, r.bottom - 14), 4)
        return down(c)

    def _heart(self, full):
        w, h = 40, 36
        c = canvas(w, h)
        col = HEART if full else (120, 120, 136)
        r = 21
        pts = [(4, 26), (40, 74), (76, 26)]
        pygame.draw.circle(c, INK, (22, 22), r + 5)
        pygame.draw.circle(c, INK, (58, 22), r + 5)
        pygame.draw.polygon(c, INK, [(-3, 26), (40, 82), (83, 26)])
        pygame.draw.circle(c, col, (22, 22), r)
        pygame.draw.circle(c, col, (58, 22), r)
        pygame.draw.polygon(c, col, pts)
        if full:
            pygame.draw.circle(c, (255, 170, 180), (16, 16), 6)
        return down(c)

    def _star(self, full):
        w = 44
        c = canvas(w, w)
        cx = cy = w
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 40 if i % 2 == 0 else 18
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r + 2))
        col = GOLD if full else (150, 140, 150)
        pygame.draw.polygon(c, INK, pts)
        pygame.draw.lines(c, INK, True, pts, 10)
        pygame.draw.polygon(c, col, pts)
        if full:
            pygame.draw.circle(c, (255, 246, 190), (cx - 8, cy - 8), 6)
        return down(c)

    def _lock(self):
        c = canvas(40, 48)
        pygame.draw.arc(c, INK, (16, 6, 48, 52), 0, math.pi, 14)
        pygame.draw.arc(c, (200, 205, 215), (20, 10, 40, 44), 0, math.pi, 6)
        rrect(c, GOLD, (10, 40, 60, 46), 8, INK, 5)
        pygame.draw.circle(c, INK, (40, 60), 7)
        pygame.draw.rect(c, INK, (37, 60, 6, 14))
        return down(c)

    def _tree(self, variant):
        w, h = 160, 240
        c = canvas(w, h)
        rng = random.Random(variant + 3)
        trunk = (126, 84, 54)
        cx = w * S // 2
        base = h * S
        pts = [(cx - 14, base), (cx - 8, base * 0.42), (cx + 8, base * 0.42), (cx + 14, base)]
        outline = [(cx - 20, base), (cx - 14, base * 0.42), (cx + 14, base * 0.42), (cx + 20, base)]
        pygame.draw.polygon(c, INK, outline)
        pygame.draw.polygon(c, trunk, pts)
        for dx, y in ((-60, base * 0.5), (54, base * 0.46)):
            pygame.draw.line(c, INK, (cx, y + 40), (cx + dx, y - 10), 16)
            pygame.draw.line(c, trunk, (cx, y + 40), (cx + dx, y - 10), 8)
        blobs = []
        for i in range(6):
            a = i / 6 * 2 * math.pi
            blobs.append((cx + math.cos(a) * 70 + rng.randint(-10, 10),
                          base * 0.3 + math.sin(a) * 60 + rng.randint(-10, 10),
                          rng.randint(62, 80)))
        blobs.append((cx, base * 0.28, 90))
        dark, mid = (62, 120, 62), (84, 148, 74)
        for x, y, r in blobs:
            pygame.draw.circle(c, INK, (x, y), r + 6)
        for x, y, r in blobs:
            pygame.draw.circle(c, dark, (x, y), r)
        for x, y, r in blobs:
            pygame.draw.circle(c, mid, (x - r * 0.15, y - r * 0.2), int(r * 0.7))
        return down(c)

    def _flower(self, color):
        c = canvas(24, 40)
        pygame.draw.line(c, LEAF_DARK, (24, 80), (24, 30), 5)
        pygame.draw.ellipse(c, LEAF, (24, 52, 18, 10))
        for i in range(5):
            a = i / 5 * 2 * math.pi
            circ(c, color, (24 + math.cos(a) * 10, 22 + math.sin(a) * 10), 8, INK, 3)
        circ(c, (255, 214, 60), (24, 22), 7, INK, 3)
        return down(c)

    def _bush(self):
        c = canvas(96, 48)
        blobs = [(40, 70, 30), (80, 54, 38), (124, 62, 34), (152, 76, 24)]
        for x, y, r in blobs:
            pygame.draw.circle(c, INK, (x, y), r + 6)
        for x, y, r in blobs:
            pygame.draw.circle(c, (86, 176, 70), (x, y), r)
        for x, y, r in blobs:
            pygame.draw.circle(c, (124, 204, 96), (x - 6, y - 8), r // 2)
        pygame.draw.rect(c, (0, 0, 0, 0), (0, 92, 192, 10))
        return down(c)

    def _flag(self, frame):
        w, h = 80, TILE * 4
        c = canvas(w, h)
        px = 16
        pygame.draw.rect(c, INK, (px - 6, 20, 12, h * S - 20))
        pygame.draw.rect(c, (240, 220, 120), (px - 3, 22, 6, h * S - 22))
        circ(c, GOLD, (px, 18), 12, INK, 5)
        pts_top, pts_bot = [], []
        for i in range(9):
            x = px + 6 + i * 14
            wave = math.sin(frame / 8 * 2 * math.pi + i * 0.7) * 6 * (i / 8)
            pts_top.append((x, 40 + wave))
            pts_bot.append((x, 120 + wave))
        pts_bot.reverse()
        flag = pts_top + pts_bot
        pygame.draw.polygon(c, INK, flag)
        pygame.draw.lines(c, INK, True, flag, 10)
        pygame.draw.polygon(c, CREAM, flag)
        self._leaf_shape(c, (px + 62, 80 + math.sin(frame / 8 * 2 * math.pi + 3) * 3), 26, 25, LEAF, INK)
        return down(c)

    def _post(self, lit):
        c = canvas(28, 72)
        pygame.draw.rect(c, INK, (22, 40, 12, 104))
        pygame.draw.rect(c, WOOD, (25, 42, 6, 100))
        if lit:
            pygame.draw.circle(c, (255, 240, 150, 90), (28, 30), 28)
        rrect(c, (255, 220, 90) if lit else (150, 150, 160), (14, 14, 28, 32), 8, INK, 4)
        pygame.draw.rect(c, INK, (12, 8, 32, 8), border_radius=3)
        return down(c)

    def _slime(self, frame, flat=False):
        w, h = 48, 38
        c = canvas(w, h)
        sq = math.sin(frame / 6 * 2 * math.pi) * 0.08
        if flat:
            bw, bh = 88, 26
        else:
            bw, bh = 76 * (1 + sq), 62 * (1 - sq)
        r = pygame.Rect(0, 0, bw, bh * 2)
        r.midtop = (w * S // 2, h * S - bh - 2)
        body = pygame.Surface(c.get_size(), pygame.SRCALPHA)
        pygame.draw.ellipse(body, INK, r.inflate(12, 12))
        pygame.draw.ellipse(body, SLIME, r)
        pygame.draw.ellipse(body, shade(SLIME, 0.35), (r.left + 14, r.top + 10, bw * 0.3, bh * 0.25))
        body.fill((0, 0, 0, 0), (0, h * S - 2, w * S, 10))
        pygame.draw.line(body, INK, (r.left, h * S - 4), (r.right, h * S - 4), 6)
        c.blit(body, (0, 0))
        if not flat:
            ey = r.top + bh * 0.45
            for dx in (-14, 14):
                oval(c, (255, 255, 255), (r.centerx + dx - 9, ey - 12, 18, 24), INK, 3)
                pygame.draw.circle(c, INK, (r.centerx + dx - 3, ey + 2), 5)
            pygame.draw.line(c, INK, (r.centerx - 26, ey - 18), (r.centerx - 6, ey - 10), 5)
            pygame.draw.line(c, INK, (r.centerx + 26, ey - 18), (r.centerx + 6, ey - 10), 5)
        else:
            pygame.draw.line(c, INK, (r.centerx - 18, h * S - 16), (r.centerx - 6, h * S - 12), 4)
            pygame.draw.line(c, INK, (r.centerx + 18, h * S - 16), (r.centerx + 6, h * S - 12), 4)
        return down(c)

    def _bee(self, frame):
        w, h = 48, 40
        c = canvas(w, h)
        flap = math.sin(frame / 4 * 2 * math.pi)
        wing_h = 20 + 12 * flap
        for dx in (-4, 14):
            r = pygame.Rect(36 + dx, 30 - wing_h, 24, wing_h + 8)
            pygame.draw.ellipse(c, INK, r.inflate(6, 6))
            pygame.draw.ellipse(c, (225, 245, 255), r)
        body = pygame.Rect(14, 30, 68, 44)
        pygame.draw.polygon(c, INK, [(14, 50), (0, 54), (14, 58)])
        oval(c, BEE, body, INK, 5)
        for x in (34, 52):
            pygame.draw.ellipse(c, INK, (x, 32, 9, 40))
        oval(c, (255, 255, 255), (64, 38, 14, 18), INK, 3)
        pygame.draw.circle(c, INK, (73, 48), 4)
        pygame.draw.line(c, INK, (70, 32), (80, 16), 4)
        pygame.draw.circle(c, INK, (80, 16), 4)
        return down(c)

    def sprig(self, pose="idle", phase=0.0, blink=False, sx=1.0, sy=1.0, facing=1, dead=False):
        key = (pose, round(phase * 8) % 8, blink, round(sx, 2), round(sy, 2), facing, dead)
        if key in self._sprig_cache:
            return self._sprig_cache[key]
        c = canvas(64, 64)
        cx, base = 64, 120
        k = math.sin(round(phase * 8) / 8 * 2 * math.pi)
        if pose == "run":
            wave = k * 4
        else:
            wave = math.sin(phase * 2) * 2
        tail = [(46, 74), (22, 70 + wave), (12, 78 + wave * 1.4), (26, 84 + wave), (46, 86)]
        pygame.draw.polygon(c, INK, tail)
        pygame.draw.lines(c, INK, True, tail, 8)
        pygame.draw.polygon(c, SCARF, tail)
        if pose == "run":
            fa, fb = k * 10, -k * 10
        elif pose in ("jump", "fall"):
            fa, fb = -6, 8
        else:
            fa = fb = 0
        foot_y = base - 12
        for dx, off in ((-16, fa), (14, fb)):
            lift = 0
            if pose == "run":
                lift = max(0, -off) * 0.5
            elif pose == "jump":
                lift = 6
            oval(c, LEAF_DARK, (cx + dx + off - 11, foot_y - 8 - lift, 24, 16), INK, 4)
        body = pygame.Rect(0, 0, 76, 66)
        body.midbottom = (cx, base - 10)
        oval(c, LEAF, body, INK, 6)
        pygame.draw.ellipse(c, (186, 240, 150), (body.centerx - 8, body.centery - 2, 40, 28))
        pygame.draw.ellipse(c, (170, 236, 130), (body.left + 12, body.top + 8, 22, 12))
        band = pygame.Rect(body.left + 8, body.bottom - 22, body.width - 16, 12)
        pygame.draw.rect(c, INK, band.inflate(4, 6), border_radius=7)
        pygame.draw.rect(c, SCARF, band, border_radius=6)
        circ(c, SCARF, (body.left + 16, band.centery), 8, INK, 3)
        ey = body.top + 24
        for dx in (6, 26):
            ex = body.centerx + dx - 6
            if dead:
                pygame.draw.line(c, INK, (ex - 6, ey - 6), (ex + 6, ey + 6), 4)
                pygame.draw.line(c, INK, (ex + 6, ey - 6), (ex - 6, ey + 6), 4)
            elif blink:
                pygame.draw.line(c, INK, (ex - 7, ey), (ex + 7, ey), 4)
            else:
                oval(c, (255, 255, 255), (ex - 7, ey - 11, 14, 22), INK, 3)
                pygame.draw.circle(c, INK, (ex + 3, ey + 1), 5)
                pygame.draw.circle(c, (255, 255, 255), (ex + 4, ey - 2), 2)
        pygame.draw.circle(c, (255, 150, 150), (body.centerx + 34, ey + 12), 5)
        if pose == "hurt" or dead:
            pygame.draw.circle(c, INK, (body.centerx + 18, ey + 16), 5)
        else:
            pygame.draw.arc(c, INK, (body.centerx + 8, ey + 4, 22, 16), math.pi * 1.1, math.pi * 1.9, 4)
        sway = math.sin(phase * 1.5) * 10
        if pose == "jump":
            sway = sway + 12
        if pose == "fall":
            sway = sway - 10
        top = (body.centerx - 4, body.top + 2)
        pygame.draw.line(c, INK, top, (top[0] - 2, top[1] - 16), 8)
        pygame.draw.line(c, LEAF_DARK, top, (top[0] - 2, top[1] - 16), 4)
        self._leaf_shape(c, (top[0] + 12, top[1] - 22), 24, 30 + sway, LEAF, INK)
        self._leaf_shape(c, (top[0] - 14, top[1] - 18), 18, 150 - sway, (150, 226, 110), INK)

        if facing < 0:
            c = pygame.transform.flip(c, True, False)
        img = down(c)
        if sx != 1.0 or sy != 1.0:
            img = pygame.transform.smoothscale(img, (int(64 * sx), int(64 * sy)))
        if len(self._sprig_cache) > 400:
            self._sprig_cache.clear()
        self._sprig_cache[key] = img
        return img
