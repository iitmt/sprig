import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame

from GAME import config as C

OUT = ROOT / "website" / "img"


def scaled(img, k):
    w, h = img.get_size()
    return pygame.transform.smoothscale(img, (int(w * k), int(h * k)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    from GAME.app import App
    from GAME import scenes

    app = App()
    a = app.art
    save = lambda img, name: pygame.image.save(img, str(OUT / name))

    save(scaled(a.sprig("idle", 0.3), 4), "sprig.png")
    save(scaled(a.sprig("jump", 0.3), 4), "sprig-jump.png")
    save(scaled(a.slime[0], 4), "gloop.png")
    save(scaled(a.bee[1], 4), "buzz.png")
    save(scaled(a.coin[0], 3), "coin.png")
    save(scaled(a.heart, 2.5), "heart.png")
    save(scaled(a.star, 2.5), "star.png")
    save(scaled(a.box, 2), "box.png")
    save(scaled(a.flag[2], 1.5), "flag.png")
    save(a.tree[0], "tree.png")
    save(scaled(a.clouds[1], 1.4), "cloud.png")
    save(a.hills, "hills.png")
    save(a.mountains, "mountains.png")
    save(scaled(a.post_on, 2.5), "checkpoint.png")
    g = pygame.Surface((96, 96), pygame.SRCALPHA)
    for qx in (0, 1):
        for qy in (0, 1):
            g.blit(a.rock[0][qy * 2 + qx], (qx * 48, qy * 48))
    save(g, "ground-rock.png")
    gr = pygame.Surface((96, 26), pygame.SRCALPHA)
    gr.blit(a.grass[0], (0, 0))
    gr.blit(a.grass[1], (48, 0))
    save(gr, "ground-grass.png")
    logo = pygame.Surface((760, 260), pygame.SRCALPHA)
    app.logo.draw(logo, (380, 110), 0.0)
    save(logo, "logo.png")
    pygame.display.set_icon(a.sprig("idle"))
    icon = pygame.image.load(str(ROOT / "icon.png"))
    save(pygame.transform.smoothscale(icon, (128, 128)), "favicon.png")

    def run(scene, frames, dt=1 / 60):
        app.scene = scene
        for _ in range(frames):
            scene.update(dt)
        scene.draw(app.screen)
        return app.screen.copy()

    save(run(scenes.MenuScene(app), 90), "shot-menu.png")
    play = scenes.PlayScene(app, 0)
    play.t = 5
    p = play.player
    p.x = 21 * C.TILE
    play.snap_camera()
    save(run(play, 30), "shot-level1.png")
    play2 = scenes.PlayScene(app, 1)
    play2.t = 5
    play2.player.x = 52 * C.TILE
    play2.snap_camera()
    save(run(play2, 30), "shot-level2.png")
    play3 = scenes.PlayScene(app, 2)
    play3.t = 5
    play3.player.x = 18 * C.TILE
    play3.snap_camera()
    save(run(play3, 60), "shot-level3.png")
    print("Exported art to", OUT)


if __name__ == "__main__":
    main()
