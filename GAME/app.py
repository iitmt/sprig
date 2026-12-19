import sys

import pygame

from EXPLAIN import save
from .art import Art
from .audio import Audio
from .config import FPS, H, ICON, TITLE, W
from .scenes import IntroScene
from .ui import Backdrop, Fonts, Logo, text


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.data = save.load()
        self.screen = self._open_window(self.data["settings"]["fullscreen"])
        self.clock = pygame.time.Clock()
        self.fonts = Fonts()
        self.art = Art()
        pygame.display.set_icon(pygame.image.load(ICON))
        self.audio = Audio(self.data["settings"])
        self.backdrop = Backdrop(self.art)
        self.logo = Logo(self.fonts)
        self.dt = 1 / FPS
        self.scene = IntroScene(self)
        self.next_scene = None
        self.fade = 1.0
        self.fading_out = False
        self.audio.music("menu")

    def _open_window(self, fullscreen):
        flags = pygame.SCALED
        if fullscreen:
            flags |= pygame.FULLSCREEN
        try:
            return pygame.display.set_mode((W, H), flags, vsync=1)
        except pygame.error:
            return pygame.display.set_mode((W, H), flags)

    def set_fullscreen(self, on):
        if pygame.display.is_fullscreen() != on:
            pygame.display.toggle_fullscreen()
        self.data["settings"]["fullscreen"] = pygame.display.is_fullscreen()
        save.save(self.data)

    def switch(self, scene, fade=True):
        if fade:
            self.next_scene = scene
            self.fading_out = True
        else:
            self.scene = scene
            self.audio.music(scene.music)

    def quit(self):
        save.save(self.data)
        pygame.quit()
        sys.exit()

    def is_fullscreen_key(self, e):
        if e.type != pygame.KEYDOWN:
            return False
        if e.key == pygame.K_F11:
            return True
        if e.key == pygame.K_RETURN and e.mod & pygame.KMOD_ALT:
            return True
        if e.key == pygame.K_f and e.mod & pygame.KMOD_META:
            return True
        return False

    def run(self):
        while True:
            self.dt = min(self.clock.tick(FPS) / 1000, 1 / 30)

            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.quit()
                if self.is_fullscreen_key(e):
                    self.set_fullscreen(not pygame.display.is_fullscreen())
                    continue
                if not self.fading_out:
                    self.scene.handle(e)

            if self.fading_out:
                self.fade = min(1.0, self.fade + self.dt * 4)
                if self.fade >= 1.0:
                    self.scene = self.next_scene
                    self.next_scene = None
                    self.fading_out = False
                    self.audio.music(self.scene.music)
            else:
                self.fade = max(0.0, self.fade - self.dt * 3)

            self.scene.update(self.dt)
            self.scene.draw(self.screen)
            if self.fade > 0:
                veil = pygame.Surface((W, H))
                veil.fill((20, 16, 26))
                veil.set_alpha(int(255 * self.fade))
                self.screen.blit(veil, (0, 0))
            if self.data["settings"]["show_fps"]:
                fps = text(self.fonts.tiny, f"{self.clock.get_fps():.0f} FPS", (255, 255, 255))
                self.screen.blit(fps, (W - fps.get_width() - 8, H - 26))
            pygame.display.flip()
