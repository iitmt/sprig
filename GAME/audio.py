import math
import random
from array import array

import pygame

RATE = 22050


def make_sound(notes, volume):
    samples = array("h")
    for freq, seconds in notes:
        count = int(RATE * seconds)
        for i in range(count):
            fade_in = min(1, i / 200)
            fade_out = (1 - i / count) ** 2
            if freq == 0:
                wave = random.uniform(-1, 1) * 0.5
            else:
                wave = math.sin(2 * math.pi * freq * i / RATE)
            samples.append(int(wave * fade_in * fade_out * volume * 32767))
    return pygame.mixer.Sound(buffer=samples)


def make_wind(seconds):
    if seconds <= 0:
        raise ValueError("seconds must be more than 0")
    total = int(RATE * seconds)
    blend = total // 4
    noise = []
    low = 0
    soft = 0
    for i in range(total + blend):
        low = low + (random.uniform(-1, 1) - low) * 0.1
        soft = soft + (low - soft) * 0.1
        noise.append(soft)

    samples = array("h")
    for i in range(total):
        value = noise[i]
        if i < blend:
            k = i / blend
            value = value * math.sqrt(k) + noise[total + i] * math.sqrt(1 - k)
        turn = 2 * math.pi * i / total
        strength = 0.6 + 0.25 * math.sin(turn * 2) + 0.15 * math.sin(turn * 5)
        value = max(-1, min(1, value * strength * 2.5))
        samples.append(int(value * 32767))
    return samples


class Audio:
    def __init__(self, settings):
        self.settings = settings
        self.ok = False
        self.sfx = {}
        try:
            pygame.mixer.init(RATE, -16, 1, 512)
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(1)
            self.wind_channel = pygame.mixer.Channel(0)
            self.ok = True
        except pygame.error:
            return

        self.sfx["jump"] = make_sound([(523, 0.05), (659, 0.08)], 0.15)
        self.sfx["coin"] = make_sound([(1046, 0.07), (1568, 0.18)], 0.13)
        self.sfx["stomp"] = make_sound([(330, 0.06), (220, 0.08)], 0.22)
        self.sfx["hurt"] = make_sound([(440, 0.1), (330, 0.15)], 0.2)
        self.sfx["break"] = make_sound([(0, 0.12)], 0.12)
        self.sfx["bump"] = make_sound([(165, 0.08)], 0.22)
        self.sfx["heart"] = make_sound([(523, 0.08), (659, 0.08), (784, 0.18)], 0.13)
        self.sfx["checkpoint"] = make_sound([(659, 0.08), (988, 0.2)], 0.13)
        self.sfx["win"] = make_sound([(523, 0.12), (659, 0.12), (784, 0.12), (1046, 0.4)], 0.15)
        self.sfx["lose"] = make_sound([(392, 0.18), (330, 0.18), (262, 0.4)], 0.15)
        self.sfx["select"] = make_sound([(784, 0.06)], 0.1)
        self.sfx["move"] = make_sound([(600, 0.03)], 0.05)

        wind = pygame.mixer.Sound(buffer=make_wind(20))
        self.wind_channel.play(wind, loops=-1, fade_ms=2000)
        self.apply_volume()

    def apply_volume(self):
        if not self.ok:
            return
        for sound in self.sfx.values():
            sound.set_volume(self.settings["sfx"] / 10)
        self.wind_channel.set_volume(self.settings["music"] / 10 * 0.6)

    def play(self, name):
        if self.ok and name in self.sfx:
            self.sfx[name].play()
