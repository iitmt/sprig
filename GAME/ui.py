import math

import pygame

from .config import CREAM, GOLD, GOLD_DARK, INK, LEAF, LEAF_DARK, W, H, WOOD, WOOD_DARK

_saved_text = {}


class Fonts:
    def __init__(self):
        f = pygame.font.SysFont
        self.logo = f("cooperblack,arialroundedmtbold,arialblack", 104)
        self.title = f("cooperblack,arialroundedmtbold,arialblack", 54)
        self.big = f("arialblack,impact", 40)
        self.mid = f("arialblack,impact", 26)
        self.small = f("arialblack,impact", 18)
        self.body = f("segoeui,helveticaneue,arial", 20, bold=True)
        self.tiny = f("segoeui,helveticaneue,arial", 15, bold=True)


def text(font, s, color=CREAM, outline=INK, ow=3, shadow=True):
    key = (id(font), s, color, outline, ow, shadow)
    if key in _saved_text:
        return _saved_text[key]

    front = font.render(s, True, color)
    if outline == None:
        _saved_text[key] = front
        return front

    w, h = front.get_size()
    out = pygame.Surface((w + ow * 2 + 4, h + ow * 2 + 4), pygame.SRCALPHA)
    dark = font.render(s, True, outline)
    moves = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    if shadow:
        for dx, dy in moves:
            out.blit(dark, (ow + dx * ow, ow + 4 + dy * ow))
    for dx, dy in moves:
        out.blit(dark, (ow + dx * ow, ow + dy * ow))
    out.blit(front, (ow, ow))

    if len(_saved_text) > 600:
        _saved_text.clear()
    _saved_text[key] = out
    return out


def blit_center(surf, img, center):
    r = img.get_rect(center=(int(center[0]), int(center[1])))
    surf.blit(img, r)
    return r


def panel(surf, rect, color=(255, 240, 206), border=WOOD_DARK):
    r = pygame.Rect(rect)
    pygame.draw.rect(surf, (30, 30, 50), r.move(0, 8), border_radius=22)
    pygame.draw.rect(surf, INK, r.inflate(10, 10), border_radius=24)
    pygame.draw.rect(surf, border, r.inflate(4, 4), border_radius=21)
    pygame.draw.rect(surf, color, r, border_radius=18)
    pygame.draw.rect(surf, (255, 250, 232), (r.x + 14, r.y + 10, r.w - 28, 8), border_radius=4)


class Button:
    def __init__(self, label, center, size=(260, 56), action=None):
        self.label = label
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center
        self.action = action
        self.hover_k = 0.0

    def draw(self, surf, fonts, selected, t, dt=1 / 60):
        if selected:
            target = 1.0
        else:
            target = 0.0
        self.hover_k += (target - self.hover_k) * min(1, dt * 14)
        k = self.hover_k
        r = self.rect.inflate(k * 16, k * 6).move(0, -k * 3)
        pygame.draw.rect(surf, (40, 26, 30), r.move(0, 7).inflate(10, 10), border_radius=20)
        pygame.draw.rect(surf, INK, r.inflate(10, 10), border_radius=20)
        if selected:
            base, top, edge = (255, 196, 60), (255, 226, 120), GOLD_DARK
            img = text(fonts.mid, self.label, INK, None)
        else:
            base, top, edge = WOOD, (196, 134, 80), WOOD_DARK
            img = text(fonts.mid, self.label, CREAM, INK, 2, False)
        pygame.draw.rect(surf, base, r, border_radius=16)
        pygame.draw.rect(surf, top, (r.x + 8, r.y + 6, r.w - 16, r.h // 2 - 6), border_radius=10)
        pygame.draw.rect(surf, edge, r, 3, border_radius=16)
        blit_center(surf, img, (r.centerx, r.centery - 1))
        if selected:
            bob = math.sin(t * 6) * 4
            leaf = pygame.Rect(0, 0, 24, 12)
            leaf.center = (r.left - 20 + bob, r.centery)
            pygame.draw.ellipse(surf, INK, leaf.inflate(6, 6))
            pygame.draw.ellipse(surf, LEAF, leaf)


class ButtonList:
    def __init__(self, buttons):
        self.buttons = buttons
        self.index = 0

    def handle(self, e, audio):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
                self.index = (self.index - 1) % len(self.buttons)
                audio.play("move")
            elif e.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
                self.index = (self.index + 1) % len(self.buttons)
                audio.play("move")
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                audio.play("select")
                return self.buttons[self.index]
        elif e.type == pygame.MOUSEMOTION:
            for i, b in enumerate(self.buttons):
                if b.rect.collidepoint(e.pos) and i != self.index:
                    self.index = i
                    audio.play("move")
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, b in enumerate(self.buttons):
                if b.rect.collidepoint(e.pos):
                    self.index = i
                    audio.play("select")
                    return b
        return None

    def draw(self, surf, fonts, t, dt):
        for i, b in enumerate(self.buttons):
            b.draw(surf, fonts, i == self.index, t, dt)


class Logo:
    def __init__(self, fonts):
        self.letters = []
        for letter in "SPRIG":
            self.letters.append(text(fonts.logo, letter, GOLD, INK, 6))
        self.sub = text(fonts.small, "HILLS  OF  DAWN", CREAM, INK, 2, shadow=False)

    def draw(self, surf, center, t, drop=1.0):
        total = 0
        for img in self.letters:
            total = total + img.get_width() - 10
        x = center[0] - total / 2
        for i in range(5):
            im = self.letters[i]
            bob = math.sin(t * 3 + i * 0.7) * 5
            d = max(0.0, min(1.0, drop * 5 - i * 0.4))
            ease = 1 - (1 - d) ** 3
            y = center[1] - 60 + bob - (1 - ease) * 300
            surf.blit(im, (x, y))
            if i == 3:
                lx = x + im.get_width() / 2
                leaf = pygame.Rect(0, 0, 34, 16)
                leaf.center = (lx + 12, y + 8)
                pygame.draw.ellipse(surf, INK, leaf.inflate(8, 8))
                pygame.draw.ellipse(surf, LEAF, leaf)
                pygame.draw.line(surf, LEAF_DARK, (leaf.left + 4, leaf.centery), (leaf.right - 4, leaf.centery), 2)
            x += im.get_width() - 10
        rw = self.sub.get_width() + 70
        ry = center[1] + 58
        r = pygame.Rect(0, 0, rw, 36)
        r.center = (center[0], ry)
        for side in (-1, 1):
            tail = [(r.centerx + side * (rw / 2 - 10), r.top + 8), (r.centerx + side * (rw / 2 + 26), r.top + 8),
                    (r.centerx + side * (rw / 2 + 12), r.centery + 8), (r.centerx + side * (rw / 2 + 26), r.bottom + 8),
                    (r.centerx + side * (rw / 2 - 10), r.bottom + 8)]
            pygame.draw.polygon(surf, INK, tail)
            pygame.draw.lines(surf, INK, True, tail, 6)
            pygame.draw.polygon(surf, LEAF_DARK, tail)
        pygame.draw.rect(surf, INK, r.inflate(8, 8), border_radius=8)
        pygame.draw.rect(surf, (86, 180, 70), r, border_radius=6)
        pygame.draw.rect(surf, LEAF, (r.x + 6, r.y + 4, r.w - 12, 8), border_radius=4)
        blit_center(surf, self.sub, r.center)


class Backdrop:
    def __init__(self, art):
        self.art = art
        self.clouds = []
        for i in range(8):
            self.clouds.append((i * 340 + 60, 40 + (i * 53) % 120, i % 4))

    def draw(self, surf, camx, camy, t, level_h=540):
        a = self.art
        surf.blit(a.sky, (0, 0))
        span = 8 * 340
        for x, y, i in self.clouds:
            cx = (x - camx * 0.08 - t * 8) % span - 200
            surf.blit(a.clouds[i], (cx, y - camy * 0.05))
        vy = max(0, level_h - H)
        k = camy / vy if vy else 1
        for img, factor, base in ((a.mountains, 0.15, 210), (a.hills, 0.35, 300)):
            w = img.get_width()
            off = -(camx * factor) % w
            y = base + (1 - k) * 20
            surf.blit(img, (off - w, y))
            surf.blit(img, (off, y))
            bottom = y + img.get_height() - 2
            if bottom < H:
                surf.fill(img.get_at((0, img.get_height() - 1))[:3], (0, bottom, W, H - bottom))
