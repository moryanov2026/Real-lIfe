# Гората и знахарката (Claude, 29.11.2026): колибата, сушилнята с билки, рафтът с отвари и билките в гората.
# Пускане от папката "Real Life":   python tools/pixelart/make_gora_art.py
#   assets/kolibka_z.png      колибата на знахарката отвън (3x2 клетки, 192x192 с покрива)
#   assets/susilnya.png       сушилня - връзки билки на гредата (1x1, 64x112)
#   assets/rafti_otvari.png   рафт с шишета и гърненца с отвари (1x1, 64x112)
#   assets/bilki/<вид>.png    билката в гората, когато е готова за бране (64x64); mlada.png - още расте
import json
import math
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import пр, повърхност, M, OUT, PLASTER, WOOD, WOOD2, RED, STONE, обща
import pygame

ЗЕЛЕНО = M('#9ad25a', '#5aa83a', '#3a7a2a', '#245218')
ТЪМНО_ЗЕЛЕНО = M('#6ab04a', '#3e8a34', '#2a6226', '#183e18')
СЛАМА = M('#f8e0a0', '#e0b860', '#b08a38', '#7a5a1e')
ГЛИНА = M('#f0b080', '#d0844c', '#a85a30', '#743818')
СТЪКЛО = M('#e8f6ff', '#b8dcf0', '#80b4d4', '#507c9c')


def колиба():
    cv = Canvas(192, 192)
    пр(cv, 12, 90, 180, 190, WOOD2, 1)                               # дървените стени (греди)
    for y in range(96, 190, 12):
        for x in range(12, 180):
            cv.plot(x, y, WOOD2[3], 1.1, 990)
    пр(cv, 82, 128, 110, 190, M('#8a5a34', '#6a4226', '#4c2e1a', '#301c10'), 2)   # вратата
    cv.plot(104, 160, СЛАМА[0], 2.1, 999)
    пр(cv, 26, 112, 56, 140, СТЪКЛО, 2)                              # прозорче
    poly(cv, [(0, 96), (96, 20), (192, 96), (180, 104), (96, 36), (12, 104)], СЛАМА, 3)   # сламен покрив
    poly(cv, [(16, 96), (96, 32), (176, 96)], СЛАМА, 2.9)
    сл = random.Random(5)
    for к in range(60):                                              # сламки
        x = сл.randrange(20, 172)
        y = 96 - abs(x - 96) * 0.8 + сл.randrange(0, 50)
        if 30 < y < 96:
            cv.plot(x, int(y), СЛАМА[2], 3.1, 999)
    for и, x in enumerate((130, 145, 160)):                          # връзки билки под стрехата
        цвят = (ЗЕЛЕНО, M('#d8a0e0', '#b070d0', '#7a4a9a', '#4e2e64'), M('#fff4a0', '#f8d020', '#c8a010', '#8a6a08'))[и]
        capsule(cv, (x, 100), (x, 112), 1, 1, WOOD, 4)
        ellipse(cv, x, 118, 5, 8, цвят, 4.1)
    ellipse(cv, 150, 176, 14, 10, ГЛИНА, 4)                          # гърне до вратата
    return повърхност(finish(cv, OUT, inner=False))


def сушилня():
    cv = Canvas(64, 112)
    for x in (6, 54):
        пр(cv, x, 20, x + 5, 110, WOOD2, 1)
    пр(cv, 2, 18, 62, 24, WOOD, 1.5)
    for и, (x, цв) in enumerate(((14, ЗЕЛЕНО), (26, M('#d8a0e0', '#b070d0', '#7a4a9a', '#4e2e64')),
                                 (38, M('#fff4a0', '#f8d020', '#c8a010', '#8a6a08')), (50, ТЪМНО_ЗЕЛЕНО))):
        capsule(cv, (x, 24), (x, 34), 1, 1, СЛАМА, 2)
        poly(cv, [(x - 6, 34), (x + 6, 34), (x + 3, 62 + и % 2 * 6), (x - 3, 62 + и % 2 * 6)], цв, 2.5)
    пр(cv, 10, 92, 54, 100, WOOD, 2)                                 # кошница отдолу
    ellipse(cv, 32, 90, 20, 6, СЛАМА, 2.2)
    return повърхност(finish(cv, OUT, inner=False))


def рафт_отвари():
    cv = Canvas(64, 112)
    пр(cv, 4, 6, 60, 110, WOOD2, 1)
    сл = random.Random(9)
    цветове = (M('#c8f0a0', '#8ad860', '#5aa83a', '#3a7a2a'), M('#f8d0a0', '#e0a040', '#b07a20', '#7a5010'),
               M('#e0b0f0', '#b070d0', '#7a4a9a', '#4e2e64'), M('#f8a090', '#e05040', '#a83020', '#701810'))
    for рафт in range(3):
        y = 34 + рафт * 30
        пр(cv, 6, y, 58, y + 3, WOOD, 2)
        for и in range(3):
            x = 14 + и * 17
            if сл.random() < 0.5:
                ellipse(cv, x, y - 8, 6, 8, сл.choice(цветове), 3)        # шишенце
                пр(cv, x - 2, y - 20, x + 2, y - 15, СТЪКЛО, 3.1)
            else:
                ellipse(cv, x, y - 7, 7, 7, ГЛИНА, 3)                    # гърненце
                пр(cv, x - 6, y - 15, x + 6, y - 12, СЛАМА, 3.1)
    return повърхност(finish(cv, OUT, inner=False))


def билка(данни, млада=False):
    """Билката на земята: стръкчета с листа и цветове / плодове в нейния цвят."""
    cv = Canvas(64, 64)
    сл = random.Random(данни.get("име", "x"))
    цвят = M(*[данни.get("цвят", "#ffffff")] * 2, данни.get("цвят", "#ffffff"), "#5a4a3a")
    вид = "лист" if млада else данни.get("вид", "цвят")
    стръкове = 3 if млада else 5
    for и in range(стръкове):
        x = 32 + (и - стръкове // 2) * (5 if not млада else 4) + сл.randint(-2, 2)
        височина = (12 if млада else 22) + сл.randint(0, 8)
        if вид in ("храст", "плод"):
            височина += 6
        capsule(cv, (x, 60), (x + сл.randint(-4, 4), 60 - височина), 1, 1, ТЪМНО_ЗЕЛЕНО, 1)
        for л in range(2):
            ellipse(cv, x + (4 if л else -4), 60 - височина * (0.4 + 0.25 * л), 4, 2, ЗЕЛЕНО, 1.5)
        връх = (x, 60 - височина)
        if млада:
            continue
        if вид == "цвят":
            for ъ in range(5):
                a = ъ * 1.256
                ellipse(cv, връх[0] + math.cos(a) * 3, връх[1] + math.sin(a) * 3, 2.2, 2.2, цвят, 3)
            if данни.get("среда"):
                c = данни["среда"]
                ellipse(cv, връх[0], връх[1], 1.6, 1.6, M(c, c, c, c), 3.5)
        elif вид == "лист":
            ellipse(cv, връх[0], връх[1], 5, 3, цвят, 3)
        else:                                                       # храст / плод: гроздове
            for т in range(4):
                ellipse(cv, връх[0] + сл.randint(-5, 5), връх[1] + сл.randint(-4, 4), 2.4, 2.4, цвят, 3)
    if вид in ("храст", "плод") and not млада:
        ellipse(cv, 32, 44, 18, 14, ТЪМНО_ЗЕЛЕНО, 0.5)
    return повърхност(finish(cv, OUT, inner=False))


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    for име, ф in (("kolibka_z", колиба), ("susilnya", сушилня), ("rafti_otvari", рафт_отвари)):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
        print("assets/%s.png" % име)
    д = json.load(open(os.path.join(обща.ИГРА, "data", "bilki.json"), encoding="utf-8"))
    os.makedirs(os.path.join(папка, "bilki"), exist_ok=True)
    for вид, б in д["билки"].items():
        pygame.image.save(билка(б), os.path.join(папка, "bilki", вид + ".png"))
    pygame.image.save(билка({"име": "млада"}, True), os.path.join(папка, "bilki", "mlada.png"))
    print("assets/bilki/*.png (%d)" % len(д["билки"]))
    # колибата: 3 клетки широка, твърда е долната ѝ част (2 реда)
    тп = os.path.join(обща.ИГРА, "data", "tiles.json")
    т = json.load(open(тп, encoding="utf-8"))
    т["kolibka_z"] = {"layer": "object", "w": 3, "h": 2, "solid": True}
    json.dump(т, open(тп, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    главна()
