# Грънчарницата (Claude, 29.11.2026): къщата-работилница отвън, грънчарското колело, пещта,
# рафтът с грънци, купчината глина и мократа глина на брега.
# Пускане от папката "Real Life":   python tools/pixelart/make_granchar_art.py
#   assets/grancharnitsa.png    къщата с работилницата отвън (4x3 клетки, 256x256)
#   assets/kolelo_granchar.png  грънчарското колело (1x1, 64x80)
#   assets/pech_granchar.png    пещта за печене (2x1, 128x128)
#   assets/rafti_grantsi.png    рафт с гърнета, кани и паници (1x1, 64x112)
#   assets/kup_glina.png        купчина глина (1x1, 64x64)
#   assets/floor_glina.png      мокра глина на брега (под, 64x64)
import json
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import пр, повърхност, M, OUT, PLASTER, WOOD, WOOD2, RED, STONE, BLUE, GLASS, ROOF, обща, прозорец
import pygame

ГЛИНА = M('#f0b080', '#d0844c', '#a85a30', '#743818')
СУРОВА = M('#d8b090', '#b88a64', '#8e6444', '#5e4028')
ТУХЛА = M('#e0906a', '#b8603e', '#8a3e26', '#5a2416')
ЗЕЛЕНО = M('#9ad25a', '#5aa83a', '#3a7a2a', '#245218')
ЖЪЛТО = M('#fff09a', '#f2cc2e', '#c89a18', '#8a660c')


def гърне(cv, x, y, р, в, мат, z, шарки=False):
    ellipse(cv, x, y, р, в, мат, z)
    пр(cv, x - р * 0.5, y - в - 3, x + р * 0.5, y - в + 2, мат, z + 0.1)
    if шарки:
        for к in range(int(-р) + 2, int(р) - 1, 3):
            cv.plot(int(x + к), int(y), ЖЪЛТО[1], z + 0.2, 999)
            cv.plot(int(x + к), int(y + 3), ЗЕЛЕНО[1], z + 0.2, 999)


def къща():
    cv = Canvas(256, 256)
    пр(cv, 10, 104, 246, 254, PLASTER, 1)                            # варосани стени
    poly(cv, [(0, 110), (128, 30), (256, 110), (244, 118), (128, 46), (12, 118)], ROOF, 3)   # керемиден покрив
    poly(cv, [(18, 108), (128, 42), (238, 108)], ROOF, 2.9)
    пр(cv, 104, 170, 152, 254, WOOD2, 2)                             # вратата
    cv.plot(144, 212, ЖЪЛТО[0], 2.1, 999)
    прозорец(cv, 30, 140, 44, 40, 2)
    прозорец(cv, 182, 140, 44, 40, 2)
    пр(cv, 60, 22, 76, 64, ТУХЛА, 2.5)                              # комин (пещта)
    пр(cv, 98, 120, 158, 150, WOOD, 2.5)                             # табела с гърне
    гърне(cv, 128, 140, 9, 7, ГЛИНА, 3, True)
    for и, x in enumerate((24, 50, 206, 230)):                       # грънци пред къщата
        гърне(cv, x, 238, 9 + и % 2 * 3, 9 + и % 2 * 2, ГЛИНА if и % 2 else СУРОВА, 4, и == 2)
    return повърхност(finish(cv, OUT, inner=False))


def колело():
    cv = Canvas(64, 80)
    пр(cv, 10, 50, 54, 78, WOOD2, 1)                                 # пейката
    ellipse(cv, 32, 56, 22, 6, WOOD, 2)                              # долното колело
    пр(cv, 30, 30, 34, 56, WOOD2, 2.5)                               # оста
    ellipse(cv, 32, 30, 14, 4, WOOD, 3)                              # горното колело
    гърне(cv, 32, 22, 8, 7, СУРОВА, 4)
    return повърхност(finish(cv, OUT, inner=False))


def пещ():
    cv = Canvas(128, 128)
    ellipse(cv, 64, 78, 56, 48, ТУХЛА, 1, mask=lambda x, y: y < 110)  # куполът
    пр(cv, 8, 100, 120, 126, ТУХЛА, 1.2)
    for y in range(40, 124, 9):
        for x in range(10, 118):
            cv.plot(x, y, ТУХЛА[3], 1.3, 990)
    ellipse(cv, 64, 98, 20, 18, M('#3a2010', '#2a1608', '#1a0e04', '#0e0602'), 2, mask=lambda x, y: y < 110)
    for к in range(7):
        ellipse(cv, 50 + к * 4, 100 - к % 3, 3, 5, M('#fff4a0', '#ffc040', '#f0702a', '#b83018'), 3)
    пр(cv, 56, 14, 72, 36, ТУХЛА, 0.8)                               # комин
    return повърхност(finish(cv, OUT, inner=False))


def рафт():
    cv = Canvas(64, 112)
    пр(cv, 4, 6, 60, 110, WOOD2, 1)
    сл = random.Random(12)
    for рафт in range(3):
        y = 36 + рафт * 30
        пр(cv, 6, y, 58, y + 3, WOOD, 2)
        x = 14
        while x < 52:
            р = сл.randint(5, 8)
            гърне(cv, x, y - р - 1, р, р, сл.choice((ГЛИНА, СУРОВА, ГЛИНА)), 3, сл.random() < 0.3)
            x += р * 2 + 3
    return повърхност(finish(cv, OUT, inner=False))


def купчина():
    cv = Canvas(64, 64)
    ellipse(cv, 32, 48, 26, 14, СУРОВА, 1)
    ellipse(cv, 30, 40, 16, 12, СУРОВА, 2)
    capsule(cv, (44, 30), (52, 54), 2, 2, WOOD, 3)                  # лопатата
    пр(cv, 48, 50, 58, 60, M('#c8ccd4', '#8a909c', '#5a606c', '#343842'), 3.1)
    return повърхност(finish(cv, OUT, inner=False))


def мокра_глина():
    s = pygame.Surface((64, 64))
    сл = random.Random(21)
    s.fill(към_палитра(hx('#9a6a48')))
    for _ in range(120):
        s.set_at((сл.randrange(64), сл.randrange(64)), към_палитра(hx(сл.choice(('#8a5a3a', '#b07a54', '#7a4e30')))))
    return s


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    for име, ф in (("grancharnitsa", къща), ("kolelo_granchar", колело), ("pech_granchar", пещ), ("rafti_grantsi", рафт),
                   ("kup_glina", купчина), ("floor_glina", мокра_глина)):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
        print("assets/%s.png" % име)
    тп = os.path.join(обща.ИГРА, "data", "tiles.json")
    т = json.load(open(тп, encoding="utf-8"))
    т["grancharnitsa"] = {"layer": "object", "w": 4, "h": 3, "solid": True}
    т["pech_granchar"] = {"layer": "object", "w": 2, "h": 1, "solid": True}
    json.dump(т, open(тп, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    главна()
