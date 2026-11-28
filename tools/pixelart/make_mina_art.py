# Мината (Claude, 29.11.2026): входът в гората, скалите, пода, жилите руда, подпорите и количката.
# Пускане от папката "Real Life":   python tools/pixelart/make_mina_art.py
#   assets/vhod_mina.png         входът на мината в гората (2x2 клетки, 128x160)
#   assets/skala.png             скала - стените на тунелите (1x1, 64x64)
#   assets/floor_mina.png        пръстеният под на мината (64x64)
#   assets/ruda_<метал>.png      жила руда в скалата (1x1); ruda_prazna.png - изкопана
#   assets/podpora.png, assets/kolichka.png
import json
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import пр, повърхност, M, OUT, WOOD, WOOD2, STONE, обща
import pygame

СКАЛА = M('#8a7e74', '#6a5e56', '#4e443e', '#342c28')
ЖЕЛЯЗО = M('#c8ccd4', '#8a909c', '#5a606c', '#343842')


def скала(сл):
    cv = Canvas(64, 64)
    пр(cv, 0, 0, 64, 64, СКАЛА, 1)
    for _ in range(7):
        x, y = сл.randrange(4, 60), сл.randrange(4, 60)
        ellipse(cv, x, y, сл.randint(6, 12), сл.randint(5, 9), СКАЛА, 2 + сл.random())
    return cv


def руда(цвят, сл):
    cv = скала(сл)
    if цвят:
        c = pygame.Color(цвят)
        мат = M('#%02x%02x%02x' % tuple(min(255, к + 60) for к in (c.r, c.g, c.b)), цвят,
                '#%02x%02x%02x' % tuple(int(к * 0.7) for к in (c.r, c.g, c.b)), '#%02x%02x%02x' % tuple(int(к * 0.45) for к in (c.r, c.g, c.b)))
        for _ in range(6):
            ellipse(cv, сл.randrange(12, 52), сл.randrange(12, 52), сл.randint(4, 7), сл.randint(3, 6), мат, 4)
    return повърхност(finish(cv, OUT, inner=False))


def вход():
    cv = Canvas(128, 160)
    ellipse(cv, 64, 100, 62, 62, СКАЛА, 1)                         # хълмът
    ellipse(cv, 64, 120, 30, 34, M('#2a2220', '#1c1614', '#120e0c', '#080606'), 2, mask=lambda x, y: y < 158)   # отворът
    for x in (34, 90):                                              # подпорите
        пр(cv, x, 86, x + 6, 158, WOOD2, 3)
    пр(cv, 30, 82, 98, 90, WOOD, 3.2)
    пр(cv, 54, 64, 76, 78, WOOD, 3.3)                               # табела
    return повърхност(finish(cv, OUT, inner=False))


def подпора():
    cv = Canvas(64, 112)
    for x in (6, 52):
        пр(cv, x, 20, x + 6, 110, WOOD2, 1)
    пр(cv, 2, 14, 62, 24, WOOD, 1.5)
    ellipse(cv, 32, 34, 5, 6, M('#fff4a0', '#ffc040', '#f0702a', '#b83018'), 3)   # фенерче
    return повърхност(finish(cv, OUT, inner=False))


def количка():
    cv = Canvas(64, 64)
    poly(cv, [(6, 22), (58, 22), (52, 48), (12, 48)], ЖЕЛЯЗО, 2)
    for _ in range(6):
        ellipse(cv, random.Random(3).randrange(14, 50), 22, 6, 4, СКАЛА, 2.5)
    for x in (18, 46):
        ellipse(cv, x, 52, 6, 6, M('#5a4a40', '#3e322a', '#2a221c', '#18120e'), 3)
    return повърхност(finish(cv, OUT, inner=False))


def под():
    s = pygame.Surface((64, 64))
    сл = random.Random(11)
    s.fill(към_палитра(hx('#5a4c40')))
    for _ in range(90):
        s.set_at((сл.randrange(64), сл.randrange(64)), към_палитра(hx(сл.choice(('#4e4236', '#66584a', '#46392e')))))
    return s


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    сл = random.Random(4)
    pygame.image.save(повърхност(finish(скала(сл), OUT, inner=False)), os.path.join(папка, "skala.png"))
    pygame.image.save(под(), os.path.join(папка, "floor_mina.png"))
    д = json.load(open(os.path.join(обща.ИГРА, "data", "mina.json"), encoding="utf-8"))
    for к, м in д["метали"].items():
        pygame.image.save(руда(м["цвят"], random.Random(к)), os.path.join(папка, "ruda_%s.png" % к))
    pygame.image.save(руда(None, random.Random("празна")), os.path.join(папка, "ruda_prazna.png"))
    for име, ф in (("vhod_mina", вход), ("podpora", подпора), ("kolichka", количка)):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
    тп = os.path.join(обща.ИГРА, "data", "tiles.json")
    т = json.load(open(тп, encoding="utf-8"))
    т["vhod_mina"] = {"layer": "object", "w": 2, "h": 1, "solid": True}
    т["podpora"] = {"layer": "object", "w": 1, "h": 1, "solid": True}
    json.dump(т, open(тп, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("assets/skala, floor_mina, ruda_*, vhod_mina, podpora, kolichka")


if __name__ == "__main__":
    главна()
