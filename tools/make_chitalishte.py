# Читалището (Claude, 30.11.2026): сградата в селото (между пътечките до кметството) и залата отвътре:
# сцена, библиотека, редици пейки за публиката. Пускане от папката "Real Life":  python tools/make_chitalishte.py
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
from PIL import Image, ImageDraw, ImageFont

import tiles

ПАПКА = tiles.ПАПКА
X, Y = 42, 6                                      # сградата е 3 x 3 клетки; вратата е под нея
ВРАТА = [43, 9]
ВХОД = [43, 10]


def фасада():
    """Белата сграда с колони и триъгълен фронтон, надпис "ЧИТАЛИЩЕ"; светлината отгоре вляво."""
    im = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    тъмно = (44, 34, 30, 255)
    стена = [(244, 232, 204, 255), (226, 212, 180, 255), (196, 180, 146, 255)]
    керем = [(196, 92, 60, 255), (164, 70, 46, 255), (122, 50, 34, 255)]
    d.rectangle([8, 70, 184, 190], fill=тъмно)
    d.rectangle([9, 71, 183, 189], fill=стена[1])
    d.rectangle([9, 71, 90, 189], fill=стена[0])
    d.rectangle([168, 71, 183, 189], fill=стена[2])
    d.polygon([(0, 74), (96, 6), (192, 74)], fill=тъмно)                       # покривът
    d.polygon([(4, 72), (96, 10), (188, 72)], fill=керем[1])
    d.polygon([(4, 72), (96, 10), (96, 72)], fill=керем[0])
    for y in range(20, 72, 7):
        ш = (y - 10) * 92 // 62
        d.line([96 - ш, y, 96 + ш, y], fill=керем[2])
    d.polygon([(40, 74), (96, 40), (152, 74)], fill=тъмно)                    # фронтонът
    d.polygon([(44, 72), (96, 43), (148, 72)], fill=стена[0])
    d.ellipse([86, 52, 106, 70], fill=тъмно); d.ellipse([88, 54, 104, 68], fill=(120, 160, 200, 255))  # кръгло прозорче
    d.rectangle([24, 76, 168, 92], fill=тъмно); d.rectangle([25, 77, 167, 91], fill=(122, 50, 34, 255))   # табелата
    try:
        ш = ImageFont.truetype(os.path.join(ПАПКА, "assets", "fonts", "DejaVuSansCondensed-Bold.ttf"), 12)
    except OSError:
        ш = ImageFont.load_default()
    т = "ЧИТАЛИЩЕ"
    w = d.textlength(т, font=ш)
    d.text((96 - w / 2, 77), т, font=ш, fill=(250, 230, 160, 255))
    for x in (26, 60, 120, 154):                                               # колоните
        d.rectangle([x, 96, x + 12, 176], fill=тъмно)
        d.rectangle([x + 1, 97, x + 11, 175], fill=стена[0])
        d.rectangle([x + 8, 97, x + 11, 175], fill=стена[2])
        d.rectangle([x - 2, 94, x + 14, 99], fill=тъмно); d.rectangle([x - 1, 95, x + 13, 98], fill=стена[1])
    for x in (40, 134):                                                        # прозорци
        d.rectangle([x, 104, x + 18, 136], fill=тъмно); d.rectangle([x + 2, 106, x + 16, 134], fill=(110, 150, 190, 255))
        d.line([x + 9, 106, x + 9, 134], fill=тъмно); d.line([x + 2, 120, x + 16, 120], fill=тъмно)
    d.rounded_rectangle([80, 120, 112, 190], radius=12, fill=тъмно)            # вратата
    d.rounded_rectangle([82, 122, 110, 190], radius=11, fill=(120, 74, 44, 255))
    d.line([96, 124, 96, 189], fill=(80, 50, 30, 255))
    d.rectangle([4, 182, 188, 191], fill=тъмно); d.rectangle([5, 183, 187, 190], fill=(170, 160, 150, 255))   # стъпалата
    return im


фасада().save(os.path.join(ПАПКА, "assets", "chitalishte_out.png"))
пт = os.path.join(ПАПКА, "data", "tiles.json")
т = json.load(open(пт, encoding="utf-8"))
т["chitalishte_out"] = {"layer": "object", "w": 3, "h": 3, "solid": True}
json.dump(т, open(пт, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
# селото: сградата
сп = os.path.join(ПАПКА, "data", "maps", "selo.json")
с = tiles.зареди_карта(сп)
с["objects"] = [о for о in с["objects"] if о["name"] != "chitalishte_out"] + [{"name": "chitalishte_out", "x": X, "y": Y}]
tiles.запиши_карта(с, сп)
инфо_п = os.path.join(ПАПКА, "data", "selo.json")
инфо = json.load(open(инфо_п, encoding="utf-8"))
инфо["врати"] = [в for в in инфо["врати"] if not (isinstance(в, dict) and в.get("към") == "v_chitalishte")]
инфо["врати"].append({"x": ВРАТА[0], "y": ВРАТА[1], "към": "v_chitalishte"})
инфо["входове"]["v_chitalishte"] = ВХОД
инфо["читалище"] = ВХОД
json.dump(инфо, open(инфо_п, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# отвътре: 14 x 10 - сцената горе, библиотеката вляво, пейките в средата
Ш, В = 14, 10
к = tiles.празна_карта(Ш, В)
к["name"] = "v_chitalishte"
к["floor"] = [["floor"] * Ш for _ in range(В)]
о = []
врати = (Ш // 2 - 1, Ш // 2)
for x in range(Ш):
    о.append({"name": "window" if x in (3, Ш - 4) else "wall", "x": x, "y": 0})
    о.append({"name": "door" if x in врати else "wall", "x": x, "y": В - 1})
for y in range(1, В - 1):
    о.append({"name": "wall", "x": 0, "y": y})
    о.append({"name": "wall", "x": Ш - 1, "y": y})
for x in range(5, 9, 2):
    о.append({"name": "stage", "x": x, "y": 1})
for y in (1, 2, 3, 4):
    о.append({"name": "rafti_knigi", "x": 1, "y": y})
о.append({"name": "table_big", "x": 2, "y": 6})
о.append({"name": "chair_up", "x": 2, "y": 7})
for y in (4, 6):
    for x in (5, 8):
        о.append({"name": "bench_up", "x": x, "y": y})
for x in range(5, 9):
    к["floor"][2][x] = "carpet_cherga"
о.append({"name": "rafti_ikona", "x": 12, "y": 1})
о.append({"name": "shelf", "x": 12, "y": 2})
к["objects"] = о
к["start"] = [Ш // 2 - 1, В - 2]
к["заглавие"] = "Читалището"
к["точки"] = {"библиотека": [2, 3], "сцена": [6, 2], "зала": [7, 5], "курсове": [3, 6]}
tiles.запиши_карта(к, os.path.join(ПАПКА, "data", "maps", "v_chitalishte.json"))
вп = os.path.join(ПАПКА, "data", "vatreshnosti.json")
в = json.load(open(вп, encoding="utf-8"))
в["сгради"] = [с2 for с2 in в["сгради"] if с2["карта"] != "v_chitalishte"] + \
    [{"карта": "v_chitalishte", "заглавие": "Читалището", "врата": ВРАТА, "дом": None}]
json.dump(в, open(вп, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("читалището: сградата (%d, %d), вратата %s, залата v_chitalishte" % (X, Y, ВРАТА))
