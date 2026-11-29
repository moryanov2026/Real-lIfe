# Таблото с поръчки на площада (Claude, 29.11.2026). Дървено табло на два крака с покривче и закачени бележки.
# Пускане от папката "Real Life":   python tools/pixelart/make_tablo_art.py
#   assets/tablo_obyavi.png    таблото (1x1 клетка, 64x96 - стърчи нагоре)
import json
import os
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import пр, повърхност, M, OUT, WOOD, WOOD2, ROOF
import pygame

ХАРТИЯ = M('#fffbe8', '#f2e6c2', '#d8c89a', '#a89870')
ЧЕРВЕНО = M('#ff9a8a', '#e04a3a', '#a82a22', '#6a1612')
КОРК = M('#d8a870', '#b88450', '#8e6034', '#5e3e20')


def табло():
    cv = Canvas(64, 96)
    пр(cv, 8, 40, 13, 94, WOOD2, 1)                          # краката
    пр(cv, 51, 40, 56, 94, WOOD2, 1)
    пр(cv, 4, 26, 60, 72, WOOD, 2)                           # рамката
    пр(cv, 8, 30, 56, 68, КОРК, 2.2)                         # коркът
    poly(cv, [(0, 28), (32, 12), (64, 28), (60, 31), (32, 18), (4, 31)], ROOF, 3)   # покривчето
    бележки = [(11, 33, 24, 47), (27, 32, 39, 44), (42, 34, 53, 49), (13, 51, 26, 64), (30, 48, 43, 63), (45, 53, 53, 65)]
    for и, (x0, y0, x1, y1) in enumerate(бележки):
        пр(cv, x0, y0, x1, y1, ХАРТИЯ, 3 + и * 0.01)
        for y in range(y0 + 4, y1 - 2, 3):                   # редове текст
            for x in range(x0 + 2, x1 - 2):
                if (x + y + и) % 5:
                    cv.plot(x, y, ХАРТИЯ[3], 3.05 + и * 0.01, 990)
        cv.plot((x0 + x1) // 2, y0 + 1, ЧЕРВЕНО[1], 3.5, 991)  # кабърчето
        cv.plot((x0 + x1) // 2, y0 + 2, ЧЕРВЕНО[2], 3.5, 991)
    return повърхност(finish(cv, OUT, inner=False))


if __name__ == "__main__":
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    корен = os.path.dirname(os.path.dirname(ТУК))
    pygame.image.save(табло(), os.path.join(корен, "assets", "tablo_obyavi.png"))
    път = os.path.join(корен, "data", "tiles.json")
    with open(път, encoding="utf-8") as f:
        т = json.load(f)
    т.setdefault("tablo_obyavi", {}).update({"layer": "object", "w": 1, "h": 1, "solid": True})
    with open(път, "w", encoding="utf-8") as f:
        json.dump(т, f, ensure_ascii=False, indent=2)
    print("assets/tablo_obyavi.png")
