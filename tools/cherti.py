# Чертите на всяка картинка на герой (Claude, 01.12.2026): цвят на косата, на кожата и на дрехите, взети от
# страничния (пред)кадър на assets/hd/persons/<id>_walk.png. Пише ги в data/cherti.json - zhivot.py избира
# на порасналото дете (и на бебето) картинката, която най-много прилича на родителя от същия пол.
#   python tools/cherti.py
import glob
import json
import os
import sys

from PIL import Image

ПАПКА = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ПАПКА)


def _средно(пиксели):
    if not пиксели:
        return None
    return [round(sum(п[и] for п in пиксели) / len(пиксели)) for и in range(3)]


def черти(път):
    w = Image.open(път).convert("RGBA")
    K = w.height // 3
    кадър = w.crop((0, 0, K, K))                     # отпред, първият кадър
    кут = кадър.getbbox()
    if not кут:
        return None
    x0, y0, x1, y1 = кут
    в = y1 - y0
    пикс = кадър.load()

    def зона(горе, долу, ляво=0.25, дясно=0.75):
        out = []
        for y in range(int(y0 + в * горе), int(y0 + в * долу)):
            for x in range(int(x0 + (x1 - x0) * ляво), int(x0 + (x1 - x0) * дясно)):
                r, g, b, a = пикс[x, y]
                if a > 200:
                    out.append((r, g, b))
        return out

    def кожа_ли(c):
        r, g, b = c
        return r > 140 and g > 90 and b > 60 and r > g + 12 and r - b > 25 and r < 252

    глава = зона(0.0, 0.16, 0.2, 0.8)
    коса = [c for c in глава if not кожа_ли(c)]
    кожа = [c for c in глава if кожа_ли(c)]
    дрехи = зона(0.22, 0.55)
    return {"коса": _средно(коса) or [90, 60, 40], "кожа": _средно(кожа) or [220, 170, 130],
            "дрехи": _средно(дрехи) or [150, 120, 100]}


def главна():
    out = {"_бележка": "Чертите на картинките (tools/cherti.py): коса, кожа, дрехи - за приликата дете-родител (zhivot.py)."}
    for път in sorted(glob.glob(os.path.join(ПАПКА, "assets", "hd", "persons", "*_walk.png"))):
        ид = os.path.basename(път)[:-len("_walk.png")]
        ч = черти(път)
        if ч:
            out[ид] = ч
    with open(os.path.join(ПАПКА, "data", "cherti.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("черти за %d картинки" % (len(out) - 1))


if __name__ == "__main__":
    главна()
