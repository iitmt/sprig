import math
import random

import pygame

from . import config as C
from .config import TILE


class Body:

    def __init__(self, x, y, w, h):
        self.x = float(x)
        self.y = float(y)
        self.w = w
        self.h = h
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False

    def rect(self):
        return pygame.FRect(self.x, self.y, self.w, self.h)


class Player(Body):
    W = 30
    H = 40

    def __init__(self, x, y):
        super().__init__(x, y, self.W, self.H)
        self.facing = 1
        self.coyote = 0.0
        self.buffer = 0.0
        self.invuln = 0.0
        self.hurt_t = 0.0
        self.sx = 1.0
        self.sy = 1.0
        self.anim = 0.0
        self.blink_t = 2.0
        self.platform = None
        self.was_ground = False
        self.dead = False

    def press_jump(self):
        self.buffer = C.JUMP_BUFFER

    def update(self, dt, keys, level, platforms, game):
        move = 0
        if keys["left"]:
            move = move - 1
        if keys["right"]:
            move = move + 1
        if self.hurt_t > 0:
            self.hurt_t -= dt
            move = 0

        if move != 0:
            power = C.RUN_ACCEL
            if not self.on_ground:
                power = power * C.AIR_CONTROL
            if move * self.vx < 0:
                self.vx += move * C.FRICTION * dt
            self.vx += move * power * dt
            if self.vx > C.RUN_MAX:
                self.vx = C.RUN_MAX
            if self.vx < -C.RUN_MAX:
                self.vx = -C.RUN_MAX
            self.facing = move
        else:
            slow = C.FRICTION * dt
            if not self.on_ground:
                slow = slow * 0.35
            if self.vx > slow:
                self.vx -= slow
            elif self.vx < -slow:
                self.vx += slow
            else:
                self.vx = 0

        if self.on_ground:
            self.coyote = C.COYOTE
        else:
            self.coyote -= dt
        self.buffer -= dt
        if self.invuln > 0:
            self.invuln -= dt

        if self.buffer > 0 and self.coyote > 0:
            self.vy = -C.JUMP_V
            self.buffer = 0
            self.coyote = 0
            self.platform = None
            self.sx = 0.75
            self.sy = 1.3
            game.audio.play("jump")
            game.dust(self.x + self.w / 2, self.y + self.h, 6)

        gravity = C.GRAVITY
        if self.vy < 0 and not keys["jump"]:
            gravity = gravity * C.JUMP_CUT_GRAVITY
        self.vy += gravity * dt
        if self.vy > C.MAX_FALL:
            self.vy = C.MAX_FALL

        if self.platform != None:
            self.x += self.platform.dx
            self.y = self.platform.y - self.h

        old_bottom = self.y + self.h
        hit_wall, head_hits = level.move(self, dt)
        if len(head_hits) > 0:
            block_x, block_y = self.closest_block(head_hits)
            game.hit_block(block_x, block_y)

        self.platform = None
        if self.vy >= 0:
            for p in platforms:
                if self.lands_on(p, old_bottom):
                    self.y = p.y - self.h
                    self.vy = 0
                    self.on_ground = True
                    self.platform = p
                    break

        if self.on_ground and not self.was_ground:
            self.sx = 1.3
            self.sy = 0.72
            game.dust(self.x + self.w / 2, self.y + self.h, 5)
        self.was_ground = self.on_ground

        self.sx += (1 - self.sx) * min(1, dt * 12)
        self.sy += (1 - self.sy) * min(1, dt * 12)

        if self.on_ground:
            self.anim += dt * abs(self.vx) / 40
        else:
            self.anim += dt * 4
        self.blink_t -= dt
        if self.blink_t < -0.12:
            self.blink_t = random.uniform(2, 4)

    def closest_block(self, cells):
        middle = self.x + self.w / 2
        best = cells[0]
        for cell in cells:
            if abs((cell[0] + 0.5) * TILE - middle) < abs((best[0] + 0.5) * TILE - middle):
                best = cell
        return best

    def lands_on(self, p, old_bottom):
        me = self.rect()
        plat = p.rect()
        over_it = me.right > plat.left + 2 and me.left < plat.right - 2
        was_above = old_bottom <= plat.top + 2 + abs(p.dy) * 2
        touching = me.bottom >= plat.top
        return over_it and was_above and touching

    def pose(self):
        if self.dead or self.hurt_t > 0:
            return "hurt"
        if not self.on_ground:
            if self.vy < 0:
                return "jump"
            return "fall"
        if abs(self.vx) > 20:
            return "run"
        return "idle"

    def draw(self, surf, art, cam, t):
        if self.invuln > 0 and not self.dead and int(t * 18) % 2 == 0:
            return
        pose = self.pose()
        if pose == "run":
            phase = self.anim
        else:
            phase = t * 2
        blink = self.blink_t < 0
        img = art.sprig(pose, phase, blink, self.sx, self.sy, self.facing, self.dead)
        x = self.x + self.w / 2 - cam[0]
        y = self.y + self.h - cam[1] + 3
        surf.blit(img, img.get_rect(midbottom=(int(x), int(y))))


class Slime(Body):

    def __init__(self, x, y):
        super().__init__(x * TILE + 6, y * TILE + TILE - 30, 36, 30)
        self.vx = -60
        self.alive = True
        self.squash_t = 0.0
        self.t = random.random() * 3

    def update(self, dt, level):
        if not self.alive:
            self.squash_t -= dt
            return self.squash_t > 0

        self.t += dt
        self.vy = min(self.vy + C.GRAVITY * dt, C.MAX_FALL)
        speed = self.vx
        hit_wall, head_hits = level.move(self, dt)
        if hit_wall:
            self.vx = -speed
        elif self.on_ground:
            if self.vx > 0:
                front_x = self.x + self.w + 2
            else:
                front_x = self.x - 2
            tx = int(front_x // TILE)
            ty = int((self.y + self.h + 4) // TILE)
            if not level.solid(tx, ty) and level.tile(tx, ty) != "-":
                self.vx = -self.vx
        return self.y < level.px_h + 200

    def stomp(self):
        self.alive = False
        self.squash_t = 0.6

    def draw(self, surf, art, cam, t):
        if self.alive:
            img = art.slime[int(self.t * 8) % 6]
        else:
            img = art.slime_flat
        if self.vx > 0:
            img = pygame.transform.flip(img, True, False)
        x = int(self.x + self.w / 2 - cam[0])
        y = int(self.y + self.h - cam[1] + 2)
        surf.blit(img, img.get_rect(midbottom=(x, y)))


class Bee(Body):

    def __init__(self, x, y):
        super().__init__(x * TILE + 6, y * TILE + 8, 36, 30)
        self.home_x = self.x
        self.home_y = self.y
        self.t = random.random() * 6
        self.alive = True
        self.fall_vy = 0.0
        self.dir = -1

    def update(self, dt, level):
        if not self.alive:
            self.fall_vy += C.GRAVITY * dt
            self.y += self.fall_vy * dt
            return self.y < level.px_h + 100
        self.t += dt
        self.x = self.home_x + math.sin(self.t * 0.9) * TILE * 2.5
        self.y = self.home_y + math.sin(self.t * 3.0) * 14
        if math.cos(self.t * 0.9) > 0:
            self.dir = 1
        else:
            self.dir = -1
        return True

    def stomp(self):
        self.alive = False
        self.fall_vy = -200

    def draw(self, surf, art, cam, t):
        img = art.bee[int(t * 20) % 4]
        if self.dir > 0:
            img = pygame.transform.flip(img, True, False)
        if not self.alive:
            img = pygame.transform.flip(img, False, True)
        x = int(self.x + self.w / 2 - cam[0])
        y = int(self.y + self.h / 2 - cam[1])
        surf.blit(img, img.get_rect(center=(x, y)))


class Coin:
    def __init__(self, x, y):
        self.x = x * TILE + TILE / 2
        self.y = y * TILE + TILE / 2
        self.t = random.random()

    def rect(self):
        return pygame.FRect(self.x - 11, self.y - 12, 22, 24)

    def draw(self, surf, art, cam, t):
        frame = int((t * 1.2 + self.t) * 10) % 10
        img = art.coin[frame]
        bob = math.sin(t * 3 + self.t * 6) * 2
        surf.blit(img, img.get_rect(center=(int(self.x - cam[0]), int(self.y - cam[1] + bob))))


class PopCoin:

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vy = -560
        self.life = 0.55

    def update(self, dt):
        self.life -= dt
        self.vy += C.GRAVITY * 0.9 * dt
        self.y += self.vy * dt
        return self.life > 0

    def draw(self, surf, art, cam, t):
        img = art.coin[int(t * 30) % 10]
        surf.blit(img, img.get_rect(center=(int(self.x - cam[0]), int(self.y - cam[1]))))


class HeartPickup:
    def __init__(self, x, y):
        self.x = x * TILE + TILE / 2
        self.y = y * TILE + TILE / 2

    def rect(self):
        return pygame.FRect(self.x - 14, self.y - 14, 28, 28)

    def draw(self, surf, art, cam, t):
        size = 1 + math.sin(t * 5) * 0.08
        img = pygame.transform.smoothscale(art.heart_small, (int(30 * size), int(27 * size)))
        y = self.y - cam[1] + math.sin(t * 3) * 3
        surf.blit(img, img.get_rect(center=(int(self.x - cam[0]), int(y))))


class Checkpoint:
    def __init__(self, x, y):
        self.x = x * TILE + TILE / 2
        self.bottom = (y + 1) * TILE
        self.active = False

    def rect(self):
        return pygame.FRect(self.x - 16, self.bottom - 80, 32, 80)

    def draw(self, surf, art, cam, t):
        if self.active:
            img = art.post_on
        else:
            img = art.post_off
        surf.blit(img, img.get_rect(midbottom=(int(self.x - cam[0]), int(self.bottom - cam[1] + 2))))


class Flag:
    def __init__(self, x, y):
        self.x = x * TILE + 8
        self.bottom = (y + 1) * TILE

    def rect(self):
        return pygame.FRect(self.x - 6, self.bottom - TILE * 4, 24, TILE * 4)

    def draw(self, surf, art, cam, t):
        img = art.flag[int(t * 10) % 8]
        surf.blit(img, (int(self.x - 8 - cam[0]), int(self.bottom - img.get_height() - cam[1] + 2)))


class MovingPlatform:
    def __init__(self, x, y, vertical):
        self.start_x = x * TILE
        self.start_y = y * TILE
        self.vertical = vertical
        if vertical:
            self.distance = TILE * 6
            self.period = 4.5
        else:
            self.distance = TILE * 8
            self.period = 5.0
        self.t = 0.0
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.dx = 0.0
        self.dy = 0.0
        self.w = TILE * 2
        self.h = 18

    def rect(self):
        return pygame.FRect(self.x, self.y, self.w, self.h)

    def update(self, dt):
        self.t += dt
        k = 0.5 - 0.5 * math.cos(self.t / self.period * 2 * math.pi)
        new_x = self.start_x
        new_y = self.start_y
        if self.vertical:
            new_y = self.start_y - self.distance * k
        else:
            new_x = self.start_x + self.distance * k
        self.dx = new_x - self.x
        self.dy = new_y - self.y
        self.x = new_x
        self.y = new_y

    def draw(self, surf, art, cam, t):
        surf.blit(art.mover, (int(self.x - cam[0]), int(self.y - cam[1])))


class Particle:

    def __init__(self, x, y, vx, vy, color, size, life, gravity=0.0, kind="dot"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.gravity = gravity
        self.kind = kind

    def update(self, dt):
        self.life -= dt
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return self.life > 0

    def draw(self, surf, cam):
        left = self.life / self.max_life
        x = int(self.x - cam[0])
        y = int(self.y - cam[1])
        if self.kind == "chunk":
            s = int(self.size)
            pygame.draw.rect(surf, C.INK, (x - s // 2 - 2, y - s // 2 - 2, s + 4, s + 4))
            pygame.draw.rect(surf, self.color, (x - s // 2, y - s // 2, s, s))
        elif self.kind == "spark":
            r = max(1, int(self.size * left))
            pygame.draw.line(surf, self.color, (x - r, y), (x + r, y), 2)
            pygame.draw.line(surf, self.color, (x, y - r), (x, y + r), 2)
        else:
            r = max(1, int(self.size * (0.4 + 0.6 * left)))
            dot = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            red, green, blue = self.color
            see_through = int(220 * left)
            pygame.draw.circle(dot, (red, green, blue, see_through), (r, r), r)
            surf.blit(dot, (x - r, y - r))
