import math
import random
from array import array

import pygame

RATE = 22050


def midi_to_hz(n):
    if type(n) != int and type(n) != float:
        raise ValueError("note must be a number")
    return 440.0 * 2 ** ((n - 69) / 12)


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


def make_music(melody, step):
    note_length = int(RATE * step)
    total = note_length * len(melody)
    mix = [0.0] * total

    for index in range(len(melody)):
        note = melody[index]
        if note == 0:
            continue
        freq = midi_to_hz(note)
        start = index * note_length
        length = note_length * 2
        for i in range(length):
            if start + i >= total:
                break
            fade_in = min(1, i / 200)
            fade_out = (1 - i / length) ** 2
            mix[start + i] += math.sin(2 * math.pi * freq * i / RATE) * fade_in * fade_out * 0.3

    samples = array("h")
    for value in mix:
        samples.append(int(value * 32767))
    return pygame.mixer.Sound(buffer=samples)


MENU_MELODY = [72, 0, 76, 0, 79, 0, 76, 0,   74, 0, 79, 0, 83, 0, 79, 0,
               76, 0, 72, 0, 69, 0, 72, 0,   77, 0, 76, 0, 74, 0, 0, 0,
               72, 0, 76, 0, 79, 0, 84, 0,   83, 0, 79, 0, 74, 0, 79, 0,
               81, 0, 79, 0, 76, 0, 74, 0,   72, 0, 0, 0, 0, 0, 0, 0]

LEVEL_MELODY = [72, 0, 76, 79, 0, 0, 76, 0,   81, 0, 79, 0, 76, 0, 0, 0,
                77, 0, 81, 0, 79, 77, 76, 0,  74, 0, 79, 0, 0, 0, 0, 0,
                72, 0, 76, 79, 0, 0, 84, 0,   81, 0, 79, 0, 76, 0, 0, 0,
                77, 0, 76, 0, 74, 0, 79, 0,   72, 0, 0, 0, 0, 0, 0, 0]


class Audio:
    def __init__(self, settings):
        self.settings = settings
        self.ok = False
        self.sfx = {}
        self.tunes = {}
        self.current = None
        try:
            pygame.mixer.init(RATE, -16, 1, 512)
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(1)
            self.music_channel = pygame.mixer.Channel(0)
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

        self.tunes["menu"] = make_music(MENU_MELODY, 0.30)
        self.apply_volume()

    def apply_volume(self):
        if not self.ok:
            return
        for sound in self.sfx.values():
            sound.set_volume(self.settings["sfx"] / 10)
        self.music_channel.set_volume(self.settings["music"] / 10 * 0.3)

    def play(self, name):
        if self.ok and name in self.sfx:
            self.sfx[name].play()

    def music(self, name):
        if not self.ok or self.current == name:
            return
        if name not in self.tunes:
            self.tunes[name] = make_music(LEVEL_MELODY, 0.22)
        self.current = name
        self.music_channel.play(self.tunes[name], loops=-1, fade_ms=800)
        self.apply_volume()
