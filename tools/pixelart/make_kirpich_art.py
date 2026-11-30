# Кирпичарството (Claude, 30.11.2026): кирпичарницата отвън, сушилнята, ямата с пръст, купата слама,
# коритото за газене, масата с калъпите, купчината сухи кирпичи.
# Пускане от папката "Real Life":   python tools/pixelart/make_kirpich_art.py
#   assets/kirpicharnitsa.png     кирпичарницата отвън (4x3 клетки, 256x256): кирпичени стени и навес
#   assets/kirpich_sushilnya.png  сушилнята: пясъчна леха с дървена рамка (1x1, 64x64; кирпичите ги рисува играта)
#   assets/kirpich_yama.png       яма с пръст и вода (1x1, 64x64)
#   assets/kupa_slama.png         купа слама (1x1, 64x80)
#   assets/korito_kal.png         дървено корито с кал (2x1, 128x64)
#   assets/masa_kalapi.png        маса с дървени калъпи (2x1, 128x80)
#   assets/kup_kirpichi.png       купчина сухи кирпичи (1x1, 64x80)
import json
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import пр, плоско, повърхност, M, OUT, WOOD, WOOD2, STONE, ROOF, обща, прозорец, врата, покрив
import pygame

КИРПИЧ = M('#e6c08a', '#c89a62', '#9a7044', '#6a4a2a')        # сух кирпич
МОКЪР = M('#a8805a', '#86603e', '#644428', '#422c18')         # мокра кал
СТЕНА = M('#ead0a0', '#d4b27c', '#b08a58', '#7e603a')         # измазана с кал стена
СЛАМА = M('#fff0a0', '#e8c860', '#bc9a38', '#86681e')
ВОДА = M('#bfe0e8', '#8ab8c8', '#5a8aa0', '#3a6278')
ПЯСЪК = M('#f0dcb0', '#dcc290', '#b89a6a', '#8a7048')


def кирпич(cv, x, y, мат, z, ш=10, в=5):
    пр(cv, x, y, x + ш, y + в, мат, z)
    for xx in range(x, x + ш + 1):
        cv.plot(xx, y + в, мат[3], z + 0.05, 960)
    cv.plot(x + 1, y + 1, мат[0], z + 0.06, 961)
    cv.plot(x + 2, y + 1, мат[0], z + 0.06, 961)


def слама_точки(cv, x0, y0, x1, y1, z, семе, гъсто=0.35):
    сл = random.Random(семе)
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            if сл.random() < гъсто:
                cv.plot(x, y, сл.choice(СЛАМА[:3]), z, 962)


def кирпичарница():
    cv = Canvas(256, 256)
    пр(cv, 10, 100, 246, 254, СТЕНА, 1)                              # кирпичените стени, измазани с кал
    сл = random.Random(7)
    for ред, y in enumerate(range(104, 250, 9)):                      # тук-там се виждат кирпичите
        for x in range(12 + (ред % 2) * 10, 244, 20):
            if сл.random() < 0.14:
                кирпич(cv, x, y, КИРПИЧ, 1.2, 18, 7)
    покрив(cv, 10, 246, 108, 32, 3)                                   # керемиден покрив
    пр(cv, 104, 168, 152, 254, M('#3a2a1a', '#2a1c10', '#1c1208', '#100a04'), 2)   # отворът към работилницата
    врата(cv, 108, 172, 40, 80, 2.2)
    прозорец(cv, 34, 140, 36, 30, 2)
    for x in (172, 236):                                              # навесът отдясно: дървени стълбове
        пр(cv, x, 118, x + 8, 254, WOOD2, 3)
    пр(cv, 166, 112, 246, 120, WOOD, 3.2)                             # гредата
    for ред in range(5):                                              # кирпичите под навеса
        for к in range(4 - ред % 2):
            кирпич(cv, 184 + к * 13 + (ред % 2) * 6, 236 - ред * 7, КИРПИЧ, 4 + ред * 0.1, 12, 6)
    пр(cv, 22, 222, 78, 254, WOOD2, 3)                                # пейката с калъпите отляво
    for к in range(3):
        пр(cv, 26 + к * 17, 214, 40 + к * 17, 222, WOOD, 3.3)
        пр(cv, 28 + к * 17, 216, 38 + к * 17, 220, МОКЪР, 3.4)
    for к in range(6):                                                # кирпичи, наредени да съхнат пред стената
        кирпич(cv, 18 + к * 13, 246, МОКЪР if к % 2 else КИРПИЧ, 4.5, 11, 5)
    пр(cv, 98, 120, 158, 150, WOOD, 2.5)                              # табелата с кирпич
    кирпич(cv, 116, 130, КИРПИЧ, 2.6, 24, 10)
    return повърхност(finish(cv, OUT, inner=False))


def сушилня():
    cv = Canvas(64, 64)
    пр(cv, 2, 10, 62, 60, ПЯСЪК, 1)                                   # пясъчна леха - кирпичите не залепват
    сл = random.Random(3)
    for _ in range(60):
        cv.plot(сл.randrange(4, 60), сл.randrange(12, 58), сл.choice(ПЯСЪК[1:3]), 1.1, 963)
    for x0, y0, x1, y1 in ((0, 8, 64, 11), (0, 58, 64, 62), (0, 8, 3, 62), (61, 8, 64, 62)):   # дървената рамка
        пр(cv, x0, y0, x1, y1, WOOD, 2)
    return повърхност(finish(cv, OUT, inner=False))


def яма():
    cv = Canvas(64, 64)
    ellipse(cv, 32, 40, 30, 16, M('#c89a6a', '#a87a4a', '#86603a', '#5e4228'), 1)   # изхвърлената пръст около ямата
    ellipse(cv, 32, 41, 23, 10, M('#6a4a2c', '#4e341e', '#3a2614', '#24180c'), 1.5)   # дупката: тъмна отвътре
    ellipse(cv, 32, 44, 14, 4, ВОДА, 2)                               # водата на дъното
    cv.plot(26, 43, (255, 255, 255, 255), 2.1, 964)
    cv.plot(25, 38, (255, 255, 255, 255), 2.1, 964)
    capsule(cv, (46, 14), (54, 46), 2, 2, WOOD, 3)                    # лопатата
    пр(cv, 49, 44, 59, 56, M('#c8ccd4', '#8a909c', '#5a606c', '#343842'), 3.1)
    return повърхност(finish(cv, OUT, inner=False))


def купа_слама():
    cv = Canvas(64, 80)
    poly(cv, [(4, 76), (6, 52), (16, 28), (32, 12), (48, 28), (58, 52), (60, 76)], СЛАМА, 1)   # купата: заоблен конус
    пр(cv, 30, 2, 34, 16, WOOD2, 2)                                   # прътът в средата
    слама_точки(cv, 6, 14, 60, 76, 2.2, 11, 0.12)
    for к in range(5):
        capsule(cv, (10 + к * 11, 76), (13 + к * 11, 70), 1, 1, СЛАМА, 2.3)
    return повърхност(finish(cv, OUT, inner=False))


def корито():
    cv = Canvas(128, 64)
    пр(cv, 6, 18, 122, 58, WOOD2, 1)                                  # дъските
    пр(cv, 12, 22, 116, 50, МОКЪР, 1.5)                               # калта със слама
    слама_точки(cv, 14, 24, 114, 48, 1.7, 5, 0.16)
    for к in range(3):                                                # стъпки в калта
        ellipse(cv, 34 + к * 30, 34 + (к % 2) * 6, 5, 8, МОКЪР[2:] + МОКЪР[2:], 1.8)
    for x in (6, 118):
        пр(cv, x, 14, x + 4, 60, WOOD, 2)
    return повърхност(finish(cv, OUT, inner=False))


def маса_калъпи():
    cv = Canvas(128, 80)
    пр(cv, 4, 30, 124, 42, WOOD, 1)                                   # плотът
    for x in (8, 112):
        пр(cv, x, 42, x + 8, 78, WOOD2, 1)
    for к in range(4):                                                # калъпите: рамки с по 2 кирпича
        x = 10 + к * 28
        пр(cv, x, 20, x + 24, 32, WOOD2, 2)
        пр(cv, x + 2, 22, x + 11, 30, МОКЪР if к < 2 else ПЯСЪК, 2.1)
        пр(cv, x + 13, 22, x + 22, 30, МОКЪР if к < 2 else ПЯСЪК, 2.1)
    пр(cv, 94, 8, 120, 14, WOOD, 2.5)                                 # лопатката за заглаждане
    капка = M('#a8805a', '#86603e', '#644428', '#422c18')
    for к in range(5):
        cv.plot(20 + к * 19, 44 + к % 2, капка[1], 2.6, 965)
    return повърхност(finish(cv, OUT, inner=False))


def купчина():
    cv = Canvas(64, 80)
    for ред in range(7):
        for к in range(4 - ред % 2):
            кирпич(cv, 6 + к * 13 + (ред % 2) * 6, 70 - ред * 8, КИРПИЧ, 1 + ред * 0.1, 12, 7)
    return повърхност(finish(cv, OUT, inner=False))


ВСИЧКИ = (("kirpicharnitsa", кирпичарница, 4, 3, "Кирпичарницата (отвън)", "building"),
          ("kirpich_sushilnya", сушилня, 1, 1, "Сушилня за кирпичи", "furniture"),
          ("kirpich_yama", яма, 1, 1, "Яма с пръст", "furniture"),
          ("kupa_slama", купа_слама, 1, 1, "Купа слама", "furniture"),
          ("korito_kal", корито, 2, 1, "Корито за газене на кал", "furniture"),
          ("masa_kalapi", маса_калъпи, 2, 1, "Маса с калъпи за кирпич", "furniture"),
          ("kup_kirpichi", купчина, 1, 1, "Купчина сухи кирпичи", "furniture"))


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    тп = os.path.join(обща.ИГРА, "data", "tiles.json")
    т = json.load(open(тп, encoding="utf-8"))
    ап = os.path.join(обща.ИГРА, "data", "art_list.json")
    а = json.load(open(ап, encoding="utf-8"))
    for име, ф, ш, в, име_bg, вид in ВСИЧКИ:
        повърх = ф()
        pygame.image.save(повърх, os.path.join(папка, име + ".png"))
        т[име] = {"layer": "object", "w": ш, "h": в, "solid": True}
        а = [х for х in а if х.get("file") != име + ".png"]
        а.append({"file": име + ".png", "size": list(повърх.get_size()), "kind": вид, "name_bg": име_bg,
                  "where": "кирпичарницата (30.11.2026)"})
        print("assets/%s.png" % име)
    json.dump(т, open(тп, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(а, open(ап, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    главна()
