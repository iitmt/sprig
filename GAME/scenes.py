import math
import random
import webbrowser

import pygame

from EXPLAIN import logic, save
from .config import (STUDIO, CREAM, GOLD, H, INK, LEAF, LEVELS, MAX_HEARTS, TILE, W,
                     WEBSITE, INVULN, STOMP_BOUNCE, WOOD_DARK)
from .entities import (Bee, Checkpoint, Coin, Flag, HeartPickup, MovingPlatform,
                       Particle, Player, PopCoin, Slime)
from .level import Level
from .ui import Button, ButtonList, blit_center, panel, text


class Scene:
    music = "menu"

    def __init__(self, app):
        self.app = app
        self.audio = app.audio
        self.t = 0.0

    def handle(self, e):
        pass

    def update(self, dt):
        self.t += dt

    def draw(self, surf):
        pass


def make_menu(labels, top_y, gap, size):
    buttons = []
    y = top_y
    for label, action in labels:
        buttons.append(Button(label, (W // 2, y), size, action))
        y = y + gap
    return ButtonList(buttons)


def update_all(things, dt):
    alive = []
    for thing in things:
        if thing.update(dt):
            alive.append(thing)
    return alive


def ground_strip(surf, art, camx, top):
    T = TILE
    off = int(camx) % (T * 2)
    for i in range(-2, W // T + 3):
        x = i * T - off
        for row in range(0, (H - top) // T + 1):
            q = (row % 2) * 2 + (i % 2)
            surf.blit(art.rock[(i // 2 + int(camx) // (T * 2)) % 3][q], (x, top + row * T))
        surf.blit(art.grass[i % 4], (x, top - 10))


class IntroScene(Scene):
    STORY = [
        "The sun went down behind the hills and never came back up.",
        "Sprig thinks the golden seeds can fix that.",
        "Somebody has to go and get them.",
    ]

    def __init__(self, app):
        super().__init__(app)
        self.sprig_x = -80
        if not STUDIO:
            self.t = 2.4

    def handle(self, e):
        if e.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            if self.t < 2.4:
                self.t = 2.4
            else:
                self.app.audio.play("select")
                self.app.switch(MenuScene(self.app))

    def update(self, dt):
        super().update(dt)
        if self.t > 3.4:
            self.sprig_x = min(W * 0.5 - 220, self.sprig_x + 260 * dt)

    def draw(self, surf):
        app, f = self.app, self.app.fonts
        if self.t < 2.4:
            surf.fill((20, 16, 26))
            a = min(1, self.t / 0.5) * min(1, (2.4 - self.t) / 0.5)
            img2 = text(f.small, "a game by", (170, 160, 190), None).copy()
            img2.set_alpha(int(255 * max(0, a)))
            blit_center(surf, img2, (W / 2, H / 2 - 40))
            img = text(f.big, STUDIO, GOLD, None).copy()
            img.set_alpha(int(255 * max(0, a)))
            blit_center(surf, img, (W / 2, H / 2 + 6))
            return
        k = self.t - 2.4
        app.backdrop.draw(surf, k * 40, 0, self.t)
        ground_strip(surf, app.art, k * 40, H - 70)
        app.logo.draw(surf, (W / 2, 140), self.t, drop=min(1.0, k / 1.4))
        for i, line in enumerate(self.STORY):
            a = max(0, min(1, (k - 1.3 - i * 0.7) / 0.6))
            if a > 0:
                img = text(f.body, line, CREAM, INK, 2).copy()
                img.set_alpha(int(255 * a))
                blit_center(surf, img, (W / 2, 270 + i * 34 + (1 - a) * 10))
        if self.t > 3.4:
            hop = abs(math.sin(self.t * 6)) * 14
            img = app.art.sprig("run", self.t * 3)
            surf.blit(img, img.get_rect(midbottom=(self.sprig_x + 220, H - 70 + 3 - hop)))
        if k > 3.6 and int(self.t * 2) % 2 == 0:
            blit_center(surf, text(f.mid, "Press any key", GOLD, INK, 3), (W / 2, 420))


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        cx = W // 2
        self.buttons = ButtonList([
            Button("Play", (cx, 262), action="play"),
            Button("Settings", (cx, 328), action="settings"),
            Button("Website", (cx, 394), action="website"),
            Button("Quit", (cx, 460), action="quit"),
        ])
        self.slime = 0.0

    def handle(self, e):
        b = self.buttons.handle(e, self.app.audio)
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            self.app.quit()
        if not b:
            return
        if b.action == "play":
            if self.app.data["nickname"]:
                self.app.switch(LevelSelectScene(self.app))
            else:
                self.app.switch(NameScene(self.app, LevelSelectScene, MenuScene))
        elif b.action == "settings":
            self.app.switch(SettingsScene(self.app, back=MenuScene))
        elif b.action == "website":
            webbrowser.open(WEBSITE)
        elif b.action == "quit":
            self.app.quit()

    def update(self, dt):
        super().update(dt)

    def draw(self, surf):
        app, f = self.app, self.app.fonts
        cam = self.t * 30
        app.backdrop.draw(surf, cam, 0, self.t)
        top = H - 56
        ground_strip(surf, app.art, cam, top)
        hop = 0
        if int(self.t / 3) % 2 == 1:
            hop = abs(math.sin(self.t * 2.2)) * 18
        if hop > 2:
            pose = "jump"
        else:
            pose = "idle"
        blink = int(self.t * 10) % 40 == 0
        img = app.art.sprig(pose, self.t * 2, blink)
        surf.blit(img, img.get_rect(midbottom=(150, top + 3 - hop)))
        sx = 790 + math.sin(self.t * 0.6) * 70
        sl = app.art.slime[int(self.t * 8) % 6]
        if math.cos(self.t * 0.6) > 0:
            sl = pygame.transform.flip(sl, True, False)
        surf.blit(sl, sl.get_rect(midbottom=(sx, top + 2)))
        app.logo.draw(surf, (W / 2, 108), self.t)
        self.buttons.draw(surf, f, self.t, app.dt)
        d = app.data
        stars = 0
        for level in d["levels"].values():
            stars = stars + level["stars"]
        info = text(f.tiny, f"Stars {stars}/{len(LEVELS) * 3}    Coins {d['total_coins']}", CREAM, INK, 2)
        surf.blit(info, (16, 12))
        surf.blit(text(f.tiny, f"by {STUDIO}", CREAM, INK, 2), (16, 36))
        if d["nickname"]:
            surf.blit(text(f.tiny, f"Player: {d['nickname']}", GOLD, INK, 2), (16, 60))
        hint = text(f.tiny, "F11  Fullscreen", CREAM, INK, 2)
        surf.blit(hint, (W - hint.get_width() - 16, 12))


class LevelSelectScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        n = len(LEVELS)
        gap = 280
        x0 = W // 2 - gap * (n - 1) // 2
        self.cards = []
        for i in range(n):
            card = pygame.Rect(0, 0, 240, 270)
            card.center = (x0 + i * gap, 290)
            self.cards.append(card)
        self.index = min(app.data["unlocked"], n) - 1
        self.back = Button("Back", (W // 2, 480), (200, 48), "back")
        self.runs, self.bad_lines = logic.load_scores()

    def unlocked(self, i):
        return i < self.app.data["unlocked"]

    def choose(self, i):
        if self.unlocked(i):
            self.app.audio.play("select")
            self.app.switch(PlayScene(self.app, i))
        else:
            self.app.audio.play("bump")

    def handle(self, e):
        a = self.app.audio
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_LEFT, pygame.K_a):
                self.index = (self.index - 1) % (len(self.cards) + 1)
                a.play("move")
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                self.index = (self.index + 1) % (len(self.cards) + 1)
                a.play("move")
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                self.index = len(self.cards)
                a.play("move")
            elif e.key in (pygame.K_UP, pygame.K_w) and self.index == len(self.cards):
                self.index = 0
                a.play("move")
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.index == len(self.cards):
                    self.app.switch(MenuScene(self.app))
                else:
                    self.choose(self.index)
            elif e.key == pygame.K_ESCAPE:
                self.app.switch(MenuScene(self.app))
        elif e.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.cards + [self.back.rect]):
                if r.collidepoint(e.pos):
                    self.index = i
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in enumerate(self.cards):
                if r.collidepoint(e.pos):
                    self.choose(i)
            if self.back.rect.collidepoint(e.pos):
                self.app.switch(MenuScene(self.app))

    def draw(self, surf):
        app, f, art = self.app, self.app.fonts, self.app.art
        app.backdrop.draw(surf, self.t * 20, 0, self.t)
        ground_strip(surf, art, self.t * 20, H - 40)
        blit_center(surf, text(f.title, "Choose a Level", GOLD, INK, 5), (W / 2, 62))
        for i, r in enumerate(self.cards):
            sel = i == self.index
            if sel:
                rr = r.move(0, -8)
                panel(surf, rr, (255, 236, 190), GOLD)
            else:
                rr = r
                panel(surf, rr, (240, 222, 186), WOOD_DARK)
            name = LEVELS[i][1]
            pygame.draw.circle(surf, INK, (rr.centerx, rr.top + 52), 36)
            if self.unlocked(i):
                badge = LEAF
            else:
                badge = (150, 150, 160)
            pygame.draw.circle(surf, badge, (rr.centerx, rr.top + 52), 31)
            blit_center(surf, text(f.big, str(i + 1), CREAM, INK, 3), (rr.centerx, rr.top + 50))
            blit_center(surf, text(f.mid, name, INK, None), (rr.centerx, rr.top + 112))
            rec = app.data["levels"].get(str(i + 1), {})
            for s in range(3):
                if s < rec.get("stars", 0):
                    img = art.star
                else:
                    img = art.star_empty
                surf.blit(img, img.get_rect(center=(rr.centerx - 50 + s * 50, rr.top + 160)))
            best = logic.best_run(self.runs, i + 1)
            if best:
                info = f"Best: {best['name']}, {best['coins']} coins, {logic.format_time(best['time'])}"
            elif rec:
                info = f"Best: {rec['coins']} coins, {logic.format_time(rec['time'])}"
            elif self.unlocked(i):
                info = "Not finished yet"
            else:
                info = f"Finish level {i} first"
            blit_center(surf, text(f.tiny, info, (90, 60, 50), None), (rr.centerx, rr.top + 205))
            if self.unlocked(i):
                if sel:
                    blit_center(surf, text(f.tiny, "Enter / Click to play", (60, 130, 50), None),
                                (rr.centerx, rr.top + 238))
            else:
                shade = pygame.Surface(rr.size, pygame.SRCALPHA)
                pygame.draw.rect(shade, (30, 20, 40, 120), shade.get_rect(), border_radius=18)
                surf.blit(shade, rr)
                blit_center(surf, art.lock, (rr.centerx, rr.top + 52))
        self.back.draw(surf, f, self.index == len(self.cards), self.t, app.dt)


def on_off(value):
    if value:
        return "On"
    return "Off"


def change_volume(volume, step, enter):
    if enter:
        volume = volume + 1
        if volume > 10:
            volume = 0
    else:
        volume = volume + step
        if volume < 0:
            volume = 0
        if volume > 10:
            volume = 10
    return volume


class SettingsScene(Scene):
    ROWS = ["Nickname", "Fullscreen", "Music", "Sound FX", "Screen Shake", "Show FPS", "Reset Progress", "Back"]

    def __init__(self, app, back, overlay_of=None):
        super().__init__(app)
        self.back_cls = back
        self.overlay_of = overlay_of
        self.index = 0
        self.confirm = False
        self.flash = 0.0
        self.row_rects = []
        if overlay_of:
            self.music = overlay_of.music

    def value(self, name):
        s = self.app.data["settings"]
        if name == "Nickname":
            if self.app.data["nickname"] == "":
                return "(none)"
            return self.app.data["nickname"]
        if name == "Fullscreen":
            return on_off(s["fullscreen"])
        if name == "Music":
            return s["music"]
        if name == "Sound FX":
            return s["sfx"]
        if name == "Screen Shake":
            return on_off(s["shake"])
        if name == "Show FPS":
            return on_off(s["show_fps"])
        if name == "Reset Progress" and self.confirm:
            return "Press again!"
        return ""

    def change(self, name, step, enter):
        app = self.app
        s = app.data["settings"]
        if name == "Nickname":
            if enter and not self.overlay_of:
                app.switch(NameScene(app, SettingsScene, SettingsScene))
            return
        if name == "Fullscreen":
            app.set_fullscreen(not s["fullscreen"])
        elif name == "Music":
            s["music"] = change_volume(s["music"], step, enter)
            app.audio.apply_volume()
        elif name == "Sound FX":
            s["sfx"] = change_volume(s["sfx"], step, enter)
            app.audio.apply_volume()
        elif name == "Screen Shake":
            s["shake"] = not s["shake"]
        elif name == "Show FPS":
            s["show_fps"] = not s["show_fps"]
        elif name == "Reset Progress":
            if not enter:
                return
            if self.confirm:
                save.reset_progress(app.data)
                self.confirm = False
                self.flash = 1.5
                app.audio.play("lose")
                return
            self.confirm = True
        elif name == "Back":
            if enter:
                self.go_back()
            return
        app.audio.play("select")
        save.save(app.data)

    def go_back(self):
        save.save(self.app.data)
        if self.overlay_of:
            self.app.switch(self.overlay_of, fade=False)
        else:
            self.app.switch(self.back_cls(self.app))

    def handle(self, e):
        a = self.app.audio
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w):
                self.index = (self.index - 1) % len(self.ROWS)
                self.confirm = False
                a.play("move")
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                self.index = (self.index + 1) % len(self.ROWS)
                self.confirm = False
                a.play("move")
            elif e.key in (pygame.K_LEFT, pygame.K_a):
                self.change(self.ROWS[self.index], -1, False)
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                self.change(self.ROWS[self.index], 1, False)
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.change(self.ROWS[self.index], 0, True)
            elif e.key == pygame.K_ESCAPE:
                self.go_back()
        elif e.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.row_rects):
                if r.collidepoint(e.pos) and i != self.index:
                    self.index = i
                    self.confirm = False
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button in (1, 3):
            for i, r in enumerate(self.row_rects):
                if r.collidepoint(e.pos):
                    self.index = i
                    name = self.ROWS[i]
                    if name in ("Music", "Sound FX"):
                        if e.pos[0] < r.centerx + 60:
                            self.change(name, -1, False)
                        else:
                            self.change(name, 1, False)
                    else:
                        self.change(name, 0, True)

    def update(self, dt):
        super().update(dt)
        self.flash = max(0, self.flash - dt)

    def draw(self, surf):
        app, f = self.app, self.app.fonts
        if self.overlay_of:
            self.overlay_of.draw(surf, overlay=False)
            dim = pygame.Surface((W, H), pygame.SRCALPHA)
            dim.fill((20, 10, 30, 150))
            surf.blit(dim, (0, 0))
        else:
            app.backdrop.draw(surf, self.t * 20, 0, self.t)
            ground_strip(surf, app.art, self.t * 20, H - 40)
        p = pygame.Rect(0, 0, 560, 470)
        p.center = (W // 2, H // 2 + 6)
        panel(surf, p)
        blit_center(surf, text(f.title, "Settings", GOLD, INK, 5), (W / 2, p.top - 4))
        self.row_rects = []
        for i, name in enumerate(self.ROWS):
            y = p.top + 62 + i * 44
            r = pygame.Rect(p.left + 30, y - 19, p.width - 60, 40)
            self.row_rects.append(r)
            sel = i == self.index
            if sel:
                pygame.draw.rect(surf, INK, r.inflate(6, 6), border_radius=12)
                pygame.draw.rect(surf, (255, 214, 100), r, border_radius=10)
            color = INK
            if name == "Reset Progress":
                color = (200, 50, 50)
            if sel:
                surf.blit(text(f.mid, name, color, None), (r.left + 16, r.centery - 17))
            else:
                surf.blit(text(f.small, name, color, None), (r.left + 16, r.centery - 13))

            v = self.value(name)
            if name in ("Music", "Sound FX"):
                for k in range(10):
                    bar = pygame.Rect(r.right - 230 + k * 21, r.centery - 10, 16, 20)
                    pygame.draw.rect(surf, INK, bar.inflate(4, 4), border_radius=4)
                    if k < v:
                        pygame.draw.rect(surf, LEAF, bar, border_radius=3)
                    else:
                        pygame.draw.rect(surf, (220, 205, 175), bar, border_radius=3)
            elif v != "":
                shown = v
                if name != "Reset Progress" and name != "Nickname":
                    shown = "<  " + v + "  >"
                color = INK
                if v == "On":
                    color = (60, 130, 50)
                img = text(f.small, shown, color, None)
                surf.blit(img, img.get_rect(midright=(r.right - 16, r.centery)))
        if self.flash > 0:
            msg = "Progress reset!"
        else:
            msg = "Move: Arrows / A D    Jump: Space / W    Pause: Esc    Fullscreen: F11"
        blit_center(surf, text(f.tiny, msg, (90, 60, 50), None), (W / 2, p.bottom - 22))


class PlayScene(Scene):
    music = "level"

    def __init__(self, app, index):
        super().__init__(app)
        self.index = index
        self.level = Level(LEVELS[index][0])
        self.coins = 0
        self.hearts = MAX_HEARTS
        self.damaged = False
        self.time = 0.0
        self.state = "play"
        self.state_t = 0.0
        self.shake = 0.0
        self.particles = []
        self.pops = []
        self.enemies, self.items, self.platforms, self.checkpoints = [], [], [], []
        self.flag = None
        spawn = (2, 10)
        for ch, cx, cy in self.level.spawns:
            if ch == "P":
                spawn = (cx, cy)
            elif ch == "o":
                self.items.append(Coin(cx, cy))
            elif ch == "h":
                self.items.append(HeartPickup(cx, cy))
            elif ch == "g":
                self.enemies.append(Slime(cx, cy))
            elif ch == "b":
                self.enemies.append(Bee(cx, cy))
            elif ch == "K":
                self.checkpoints.append(Checkpoint(cx, cy))
            elif ch == "F":
                self.flag = Flag(cx, cy)
            elif ch in "mv":
                self.platforms.append(MovingPlatform(cx, cy, ch == "v"))
        self.respawn = (spawn[0] * TILE + 9, (spawn[1] + 1) * TILE - Player.H)
        self.player = Player(*self.respawn)
        self.cam = [0.0, float(self.level.px_h - H)]
        self.snap_camera()
        self.menu = None
        self.keys = {"left": False, "right": False, "jump": False}

    def dust(self, x, y, n):
        for _ in range(n):
            self.particles.append(Particle(x + random.uniform(-10, 10), y - 4, random.uniform(-80, 80),
                                           random.uniform(-90, -20), (255, 250, 235), random.uniform(4, 7),
                                           random.uniform(0.3, 0.5), 200))

    def sparkle(self, x, y, color=GOLD, n=10):
        for _ in range(n):
            a = random.uniform(0, 2 * math.pi)
            s = random.uniform(80, 220)
            self.particles.append(Particle(x, y, math.cos(a) * s, math.sin(a) * s, color, 6,
                                           random.uniform(0.3, 0.6), 0, "spark"))

    def add_shake(self, amount):
        if self.app.data["settings"]["shake"]:
            self.shake = max(self.shake, amount)

    def hit_block(self, cx, cy):
        t = self.level.tile(cx, cy)
        px, py = (cx + 0.5) * TILE, cy * TILE
        if t == "X":
            self.level.grid[cy][cx] = "x"
            self.coins += 1
            self.pops.append(PopCoin(px, py))
            self.app.audio.play("coin")
            self.sparkle(px, py - 10)
        elif t == "B":
            self.level.grid[cy][cx] = "."
            for _ in range(8):
                self.particles.append(Particle(px + random.uniform(-14, 14), py + random.uniform(10, 40),
                                               random.uniform(-220, 220), random.uniform(-520, -200),
                                               (214, 98, 66), random.uniform(8, 13), 1.2, 2000, "chunk"))
            self.app.audio.play("break")
            self.add_shake(0.15)
            top = pygame.FRect(cx * TILE, cy * TILE - 8, TILE, 8)
            for en in self.enemies:
                if en.alive and en.rect().colliderect(top):
                    en.stomp()
        else:
            self.app.audio.play("bump")

    def snap_camera(self):
        p = self.player
        self.cam[0] = max(0, min(self.level.px_w - W, p.x - W * 0.4))
        self.cam[1] = max(0, min(self.level.px_h - H, p.y - 150))

    def hurt(self, from_x=None):
        p = self.player
        if p.invuln > 0 or self.state != "play":
            return
        self.hearts -= 1
        self.damaged = True
        self.add_shake(0.3)
        if self.hearts <= 0:
            self.die()
            return
        self.app.audio.play("hurt")
        p.invuln = INVULN
        p.hurt_t = 0.35
        p.vy = -420
        if from_x != None:
            if p.x + p.w / 2 > from_x:
                p.vx = 260
            else:
                p.vx = -260

    def die(self):
        self.hearts = 0
        self.state = "dying"
        self.state_t = 0
        p = self.player
        p.dead = True
        p.vy = -700
        p.vx = 0
        self.app.audio.play("lose")

    def fall_in_pit(self):
        self.hearts -= 1
        self.damaged = True
        if self.hearts <= 0:
            self.die()
            return
        self.app.audio.play("hurt")
        p = self.player
        p.x, p.y = self.respawn
        p.vx = p.vy = 0
        p.invuln = INVULN
        self.snap_camera()

    def complete(self):
        self.state = "complete"
        self.state_t = 0
        self.app.audio.play("win")
        stars = logic.count_stars(self.coins, self.level.coin_total, self.damaged)
        self.stars = stars
        save.record_level(self.app.data, self.index, stars, self.coins, self.time)
        nick = self.app.data["nickname"] or "Player"
        try:
            logic.add_score(logic.make_score_line(nick, self.index + 1, self.coins,
                                                  self.level.coin_total, self.time, stars))
        except (ValueError, OSError) as e:
            print("Score not saved:", e)
        labels = []
        if self.index + 1 < len(LEVELS):
            labels.append(("Next Level", "next"))
        labels.append(("Replay", "replay"))
        labels.append(("Main Menu", "menu"))
        self.menu = make_menu(labels, 330, 60, (240, 50))
        for _ in range(60):
            self.particles.append(Particle(self.player.x + random.uniform(-200, 200), self.cam[1] - 10,
                                           random.uniform(-40, 40), random.uniform(50, 200),
                                           random.choice([GOLD, LEAF, (255, 120, 140), (120, 200, 255)]),
                                           random.uniform(6, 10), random.uniform(2, 3.5), 60, "chunk"))

    def open_pause(self):
        self.state = "pause"
        labels = [("Resume", "resume"), ("Restart", "replay"), ("Settings", "settings"), ("Main Menu", "menu")]
        self.menu = make_menu(labels, 210, 62, (250, 50))

    def handle(self, e):
        if e.type in (pygame.KEYDOWN, pygame.KEYUP):
            down = e.type == pygame.KEYDOWN
            if e.key in (pygame.K_LEFT, pygame.K_a):
                self.keys["left"] = down
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                self.keys["right"] = down
            elif e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w, pygame.K_z):
                self.keys["jump"] = down
                if down and self.state == "play":
                    self.player.press_jump()
                    return
        if self.state == "play":
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_p):
                self.app.audio.play("select")
                self.open_pause()
            return
        if self.state == "pause" and e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_p):
            self.state = "play"
            return
        if self.state in ("pause", "complete", "gameover") and self.menu:
            if self.state == "complete" and self.state_t < 1.0:
                return
            b = self.menu.handle(e, self.app.audio)
            if not b:
                return
            if b.action == "resume":
                self.state = "play"
            elif b.action == "replay":
                self.app.switch(PlayScene(self.app, self.index))
            elif b.action == "next":
                self.app.switch(PlayScene(self.app, self.index + 1))
            elif b.action == "menu":
                self.app.switch(MenuScene(self.app))
            elif b.action == "settings":
                self.app.switch(SettingsScene(self.app, MenuScene, overlay_of=self), fade=False)

    def update(self, dt):
        super().update(dt)
        self.state_t += dt
        self.shake = max(0.0, self.shake - dt)
        self.particles = update_all(self.particles, dt)
        self.pops = update_all(self.pops, dt)
        if self.state == "pause":
            return
        for pl in self.platforms:
            pl.update(dt)
        alive = []
        for en in self.enemies:
            if en.update(dt, self.level):
                alive.append(en)
        self.enemies = alive

        if self.state == "dying":
            p = self.player
            p.vy += 2000 * dt
            p.y += p.vy * dt
            if self.state_t > 1.8:
                self.state = "gameover"
                self.state_t = 0
                labels = [("Try Again", "replay"), ("Main Menu", "menu")]
                self.menu = make_menu(labels, 300, 62, (240, 50))
            return
        if self.state != "play":
            if self.state == "complete":
                self.player.vx = 0
                self.player.vy = min(self.player.vy + 2300 * dt, 1000)
                self.level.move(self.player, dt)
            return

        self.time += dt
        p = self.player
        p.update(dt, self.keys, self.level, self.platforms, self)
        pr = p.rect()

        for cx, cy in self.level.cells(pr.inflate(-8, -4)):
            if self.level.tile(cx, cy) == "^":
                spike = pygame.FRect(cx * TILE + 6, cy * TILE + 24, TILE - 12, 24)
                if pr.colliderect(spike):
                    self.hurt(cx * TILE + TILE / 2)
                    if p.invuln > 0:
                        p.vy = -650
        for en in self.enemies:
            if not en.alive:
                continue
            er = en.rect()
            if pr.colliderect(er.inflate(-6, -4)):
                if p.vy > 60 and pr.bottom - er.top < 22:
                    en.stomp()
                    p.vy = -STOMP_BOUNCE
                    if self.keys["jump"]:
                        p.vy = p.vy * 1.25
                    p.sx, p.sy = 1.2, 0.8
                    self.app.audio.play("stomp")
                    self.dust(er.centerx, er.top + 10, 8)
                    self.add_shake(0.1)
                else:
                    self.hurt(er.centerx)
        for it in list(self.items):
            if pr.colliderect(it.rect()):
                self.items.remove(it)
                if isinstance(it, Coin):
                    self.coins += 1
                    self.app.audio.play("coin")
                    self.sparkle(it.x, it.y)
                else:
                    self.hearts = min(MAX_HEARTS, self.hearts + 1)
                    self.app.audio.play("heart")
                    self.sparkle(it.x, it.y, (255, 120, 140), 14)
        for cp in self.checkpoints:
            if not cp.active and pr.colliderect(cp.rect()):
                cp.active = True
                self.respawn = (cp.x - p.w / 2, cp.bottom - p.h)
                self.app.audio.play("checkpoint")
                self.sparkle(cp.x, cp.bottom - 60, GOLD, 16)
        if self.flag and pr.colliderect(self.flag.rect()):
            self.complete()
        if p.y > self.level.px_h + 60:
            self.fall_in_pit()

        tx = p.x + p.w / 2 - W / 2 + p.facing * 80
        ty = p.y - 150
        self.cam[0] += (tx - self.cam[0]) * min(1, dt * 5)
        self.cam[1] += (ty - self.cam[1]) * min(1, dt * 4)
        self.cam[0] = max(0, min(self.level.px_w - W, self.cam[0]))
        self.cam[1] = max(0, min(self.level.px_h - H, self.cam[1]))

    def draw(self, surf, overlay=True):
        app, art, f = self.app, self.app.art, self.app.fonts
        cam = list(self.cam)
        if self.shake > 0:
            cam[0] += random.uniform(-8, 8) * self.shake * 2
            cam[1] += random.uniform(-8, 8) * self.shake * 2
        app.backdrop.draw(surf, cam[0], cam[1], self.t, self.level.px_h)
        self.level.draw_decor(surf, art, cam, self.t)
        for cp in self.checkpoints:
            cp.draw(surf, art, cam, self.t)
        if self.flag:
            self.flag.draw(surf, art, cam, self.t)
        for pop in self.pops:
            pop.draw(surf, art, cam, self.t)
        self.level.draw_tiles(surf, art, cam)
        for pl in self.platforms:
            pl.draw(surf, art, cam, self.t)
        for it in self.items:
            it.draw(surf, art, cam, self.t)
        for en in self.enemies:
            en.draw(surf, art, cam, self.t)
        self.player.draw(surf, art, cam, self.t)
        for p in self.particles:
            p.draw(surf, cam)
        self.draw_hud(surf)
        if not overlay:
            return

        if self.t < 2.5:
            a = min(1, (2.5 - self.t) / 0.5)
            img = text(f.title, self.level.name, CREAM, INK, 5).copy()
            img.set_alpha(int(255 * a))
            blit_center(surf, img, (W / 2, H / 2 - 60 - (1 - min(1, self.t * 3)) * 40))
            sub = text(f.mid, f"Level {self.index + 1}", GOLD, INK, 3).copy()
            sub.set_alpha(int(255 * a))
            blit_center(surf, sub, (W / 2, H / 2 - 4))

        if self.state in ("pause", "gameover", "complete"):
            dim = pygame.Surface((W, H), pygame.SRCALPHA)
            dim.fill((20, 10, 30, 140))
            surf.blit(dim, (0, 0))
        if self.state == "pause":
            p = pygame.Rect(0, 0, 340, 340)
            p.center = (W // 2, H // 2 + 20)
            panel(surf, p)
            blit_center(surf, text(f.title, "Paused", GOLD, INK, 5), (W / 2, p.top - 6))
            self.menu.draw(surf, f, self.t, app.dt)
        elif self.state == "gameover":
            p = pygame.Rect(0, 0, 400, 250)
            p.center = (W // 2, H // 2 + 20)
            panel(surf, p)
            blit_center(surf, text(f.title, "Oh no!", (255, 110, 120), INK, 5), (W / 2, p.top - 6))
            blit_center(surf, text(f.body, "Sprig ran out of hearts.", INK, None), (W / 2, p.top + 60))
            blit_center(surf, text(f.body, f"Coins: {self.coins} / {self.level.coin_total}", INK, None),
                        (W / 2, p.top + 92))
            self.menu.draw(surf, f, self.t, app.dt)
        elif self.state == "complete":
            p = pygame.Rect(0, 0, 440, 400)
            p.center = (W // 2, H // 2 + 20)
            k = min(1, self.state_t / 0.4)
            p.y += int((1 - k) * 300)
            panel(surf, p)
            blit_center(surf, text(f.title, "Level Clear!", GOLD, INK, 5), (W / 2, p.top - 6))
            for s in range(3):
                appear = self.state_t - 0.4 - s * 0.25
                won = s < self.stars and appear > 0
                if won:
                    img = art.star
                else:
                    img = art.star_empty
                sc = 1.3
                if won and appear < 0.15:
                    sc = 1.6
                big = pygame.transform.smoothscale(img, (int(44 * sc), int(44 * sc)))
                blit_center(surf, big, (W / 2 - 70 + s * 70, p.top + 70))
            if self.damaged:
                hits = "Took some hits"
            else:
                hits = "No damage!"
            lines = [f"Coins  {self.coins} / {self.level.coin_total}", f"Time  {self.time:.1f}s", hits]
            for i, l in enumerate(lines):
                blit_center(surf, text(f.body, l, INK, None), (W / 2, p.top + 122 + i * 26))
            if self.state_t > 1.0:
                for b in self.menu.buttons:
                    b.rect.centery = p.top + 230 + self.menu.buttons.index(b) * 56
                self.menu.draw(surf, f, self.t, app.dt)

    def draw_hud(self, surf):
        art, f = self.app.art, self.app.fonts
        surf.blit(art.coin_icon, (18, 14))
        surf.blit(text(f.big, f"{self.coins:02d}", CREAM, INK, 3), (58, 2))
        for i in range(MAX_HEARTS):
            if i < self.hearts:
                img = art.heart
            else:
                img = art.heart_empty
            surf.blit(img, (W - 18 - (MAX_HEARTS - i) * 46, 14))
        blit_center(surf, text(f.small, f"{self.level.name}   {self.time:5.1f}s", CREAM, INK, 2), (W / 2, 26))


class NameScene(Scene):

    def __init__(self, app, next_cls, back_cls):
        super().__init__(app)
        self.next_cls = next_cls
        self.back_cls = back_cls
        self.name = app.data["nickname"]
        self.error = ""
        self.shake_t = 0.0
        pygame.key.start_text_input()

    def submit(self):
        ok, msg = logic.check_nickname(self.name)
        if ok:
            self.app.data["nickname"] = self.name.strip()
            save.save(self.app.data)
            self.app.audio.play("select")
            pygame.key.stop_text_input()
            self.app.switch(self.next_cls(self.app))
        else:
            self.error = msg
            self.shake_t = 0.3
            self.app.audio.play("bump")

    def handle(self, e):
        if e.type == pygame.TEXTINPUT:
            if len(self.name) < 20:
                self.name += e.text
                self.error = ""
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
                self.error = ""
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.submit()
            elif e.key == pygame.K_ESCAPE:
                pygame.key.stop_text_input()
                self.app.switch(self.back_cls(self.app))

    def update(self, dt):
        super().update(dt)
        self.shake_t = max(0.0, self.shake_t - dt)

    def draw(self, surf):
        app, f = self.app, self.app.fonts
        app.backdrop.draw(surf, self.t * 20, 0, self.t)
        ground_strip(surf, app.art, self.t * 20, H - 40)
        p = pygame.Rect(0, 0, 560, 300)
        p.center = (W // 2, H // 2)
        panel(surf, p)
        blit_center(surf, text(f.title, "Your Nickname", GOLD, INK, 5), (W / 2, p.top - 4))
        blit_center(surf, text(f.body, "Pick a made-up name for the score board.", INK, None), (W / 2, p.top + 58))
        box = pygame.Rect(0, 0, 380, 56)
        shake = 0
        if self.shake_t > 0:
            shake = math.sin(self.shake_t * 60) * 8
        box.center = (W // 2 + shake, p.top + 120)
        pygame.draw.rect(surf, INK, box.inflate(8, 8), border_radius=14)
        pygame.draw.rect(surf, (255, 252, 240), box, border_radius=12)
        shown = self.name
        if int(self.t * 2) % 2 == 0:
            shown = shown + "|"
        img = f.mid.render(shown or " ", True, INK)
        surf.blit(img, img.get_rect(midleft=(box.left + 16, box.centery)))
        if self.error:
            blit_center(surf, text(f.body, self.error, (200, 40, 50), None), (W / 2, p.top + 182))
        else:
            blit_center(surf, text(f.tiny, "3 to 12 letters, numbers or _", (90, 60, 50), None), (W / 2, p.top + 182))
        blit_center(surf, text(f.tiny, "Enter: OK      Esc: back", (90, 60, 50), None), (W / 2, p.bottom - 34))
