# Стъкларницата (Claude, 30.11.2026): до реката (пясъкът е на брега). Сградата в селото, стъкларската пещ,
# масата за духане, пещта за охлаждане, рафтът със стъклото и купчината пясък. Пускане:  python tools/make_steklarnitsa.py
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
from PIL import Image, ImageDraw, ImageFont

import tiles

ПАПКА = tiles.ПАПКА
X, Y = 42, 20                                   # сградата 3 x 3; вратата под нея, после пътят до реката
ВРАТА, ВХОД = [43, 23], [43, 24]
ПЯСЪК = [[33, 24], [38, 24], [48, 24], [53, 24]]  # на брега на реката, по пътя
ТЪМНО = (40, 30, 26, 255)
КИРП = [(196, 150, 110, 255), (170, 124, 88, 255), (138, 98, 68, 255)]
КЕРЕМ = [(160, 76, 52, 255), (130, 60, 40, 255), (100, 46, 32, 255)]
СТЪКЛО = [(170, 220, 230, 255), (110, 180, 200, 255), (70, 130, 160, 255)]
ОГЪН = [(255, 236, 160, 255), (255, 180, 70, 255), (220, 100, 40, 255)]


def нов(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def фасада():
    im, d = нов(192, 192)
    d.rectangle([150, 4, 172, 70], fill=ТЪМНО); d.rectangle([152, 6, 170, 70], fill=КИРП[2])      # комина
    d.rectangle([152, 6, 158, 70], fill=КИРП[1])
    for y in (0, -6):                                                                              # димът
        d.ellipse([150, y - 2, 174, y + 10], fill=(200, 200, 205, 160))
    d.rectangle([8, 66, 184, 190], fill=ТЪМНО); d.rectangle([9, 67, 183, 189], fill=КИРП[1])
    d.rectangle([9, 67, 80, 189], fill=КИРП[0]); d.rectangle([168, 67, 183, 189], fill=КИРП[2])
    for y in range(78, 186, 12):                                                                  # редовете тухли
        d.line([9, y, 183, y], fill=КИРП[2])
    d.polygon([(0, 70), (96, 18), (192, 70)], fill=ТЪМНО); d.polygon([(4, 68), (96, 22), (188, 68)], fill=КЕРЕМ[1])
    d.polygon([(4, 68), (96, 22), (96, 68)], fill=КЕРЕМ[0])
    for y in range(30, 68, 7):
        ш = (y - 22) * 92 // 46
        d.line([96 - ш, y, 96 + ш, y], fill=КЕРЕМ[2])
    d.rectangle([28, 74, 164, 90], fill=ТЪМНО); d.rectangle([29, 75, 163, 89], fill=(60, 110, 140, 255))
    try:
        ш = ImageFont.truetype(os.path.join(ПАПКА, "assets", "fonts", "DejaVuSansCondensed-Bold.ttf"), 11)
    except OSError:
        ш = ImageFont.load_default()
    т = "СТЪКЛАРНИЦА"
    d.text((96 - d.textlength(т, font=ш) / 2, 76), т, font=ш, fill=(230, 245, 250, 255))
    for x in (26, 136):                                                                            # прозорците: светят от пещта
        d.rectangle([x, 100, x + 30, 136], fill=ТЪМНО); d.rectangle([x + 2, 102, x + 28, 134], fill=ОГЪН[1])
        d.rectangle([x + 2, 102, x + 14, 116], fill=ОГЪН[0])
        d.line([x + 15, 102, x + 15, 134], fill=ТЪМНО); d.line([x + 2, 118, x + 28, 118], fill=ТЪМНО)
    d.rounded_rectangle([78, 118, 114, 190], radius=10, fill=ТЪМНО)
    d.rounded_rectangle([80, 120, 112, 190], radius=9, fill=(110, 70, 42, 255)); d.line([96, 122, 96, 189], fill=(76, 48, 28, 255))
    for (x, ц) in ((40, СТЪКЛО[0]), (52, (120, 200, 120, 255)), (148, (230, 170, 90, 255))):       # бутилки пред вратата
        d.rectangle([x, 172, x + 7, 188], fill=ТЪМНО); d.rectangle([x + 1, 173, x + 6, 187], fill=ц)
        d.rectangle([x + 2, 166, x + 5, 172], fill=ТЪМНО); d.rectangle([x + 3, 167, x + 4, 172], fill=ц)
    return im


def пещ():
    im, d = нов(128, 64)
    d.rounded_rectangle([4, 6, 124, 62], radius=20, fill=ТЪМНО)
    d.rounded_rectangle([6, 8, 122, 60], radius=18, fill=КИРП[1]); d.rounded_rectangle([6, 8, 60, 60], radius=18, fill=КИРП[0])
    for x in (22, 56, 90):
        d.ellipse([x, 26, x + 20, 50], fill=ТЪМНО); d.ellipse([x + 2, 28, x + 18, 48], fill=ОГЪН[2])
        d.ellipse([x + 5, 32, x + 15, 46], fill=ОГЪН[1]); d.ellipse([x + 8, 36, x + 12, 42], fill=ОГЪН[0])
    return im


def маса_духане():
    im, d = нов(128, 64)
    d.rectangle([6, 28, 122, 40], fill=ТЪМНО); d.rectangle([7, 29, 121, 39], fill=(136, 96, 58, 255))
    for x in (12, 112):
        d.rectangle([x, 40, x + 6, 62], fill=ТЪМНО); d.rectangle([x + 1, 40, x + 5, 61], fill=(110, 74, 44, 255))
    d.line([20, 26, 92, 14], fill=ТЪМНО, width=4); d.line([20, 26, 92, 14], fill=(160, 166, 176, 255), width=2)   # тръбата
    d.ellipse([90, 4, 112, 26], fill=ТЪМНО); d.ellipse([92, 6, 110, 24], fill=ОГЪН[1]); d.ellipse([96, 9, 104, 17], fill=ОГЪН[0])
    for (x, ц) in ((40, СТЪКЛО[1]), (54, (120, 200, 120, 255))):
        d.ellipse([x, 18, x + 10, 30], fill=ТЪМНО); d.ellipse([x + 1, 19, x + 9, 29], fill=ц)
    return im


def охлаждане():
    im, d = нов(64, 64)
    d.rectangle([6, 14, 58, 62], fill=ТЪМНО); d.rectangle([7, 15, 57, 61], fill=КИРП[1]); d.rectangle([7, 15, 26, 61], fill=КИРП[0])
    d.rectangle([14, 26, 50, 50], fill=ТЪМНО); d.rectangle([16, 28, 48, 48], fill=(150, 80, 50, 255))
    for x in (20, 30, 40):
        d.rectangle([x, 34, x + 5, 46], fill=СТЪКЛО[0])
    d.rectangle([4, 8, 60, 16], fill=ТЪМНО); d.rectangle([5, 9, 59, 15], fill=КИРП[2])
    return im


def рафт():
    im, d = нов(64, 64)
    d.rectangle([4, 4, 60, 62], fill=ТЪМНО); d.rectangle([6, 6, 58, 60], fill=(120, 82, 50, 255))
    for y in (22, 40, 58):
        d.rectangle([6, y, 58, y + 2], fill=(84, 56, 34, 255))
    цветове = [СТЪКЛО[0], (120, 200, 120, 255), (230, 170, 90, 255), (140, 160, 230, 255), (230, 120, 150, 255)]
    for р, y in enumerate((8, 26, 44)):
        for и in range(5):
            x = 9 + и * 10
            ц = цветове[(и + р) % len(цветове)]
            d.rectangle([x, y + 4, x + 7, y + 13], fill=ТЪМНО); d.rectangle([x + 1, y + 5, x + 6, y + 12], fill=ц)
            d.rectangle([x + 2, y + 1, x + 5, y + 4], fill=ц)
            d.point((x + 2, y + 6), fill=(255, 255, 255, 255))
    return im


def пясък():
    im, d = нов(64, 64)
    d.ellipse([6, 30, 58, 60], fill=(150, 126, 80, 255)); d.ellipse([8, 30, 54, 54], fill=(214, 190, 130, 255))
    d.ellipse([14, 32, 44, 46], fill=(234, 214, 160, 255))
    for (x, y) in ((20, 44), (36, 50), (44, 40), (28, 38)):
        d.point((x, y), fill=(170, 146, 96, 255))
    d.line([46, 10, 40, 46], fill=ТЪМНО, width=3); d.polygon([(34, 44), (46, 44), (44, 54), (36, 54)], fill=(150, 156, 166, 255))   # лопата
    return im


for име, ф in (("steklarnitsa_out", фасада), ("pech_staklo", пещ), ("masa_duhane", маса_духане), ("otgrevna_pech", охлаждане),
               ("rafti_staklo", рафт), ("kup_pyasak", пясък)):
    ф().save(os.path.join(ПАПКА, "assets", име + ".png"))
пт = os.path.join(ПАПКА, "data", "tiles.json")
т = json.load(open(пт, encoding="utf-8"))
т.update({"steklarnitsa_out": {"layer": "object", "w": 3, "h": 3, "solid": True}, "pech_staklo": {"layer": "object", "w": 2, "h": 1, "solid": True},
          "masa_duhane": {"layer": "object", "w": 2, "h": 1, "solid": True}, "otgrevna_pech": {"layer": "object", "w": 1, "h": 1, "solid": True},
          "rafti_staklo": {"layer": "object", "w": 1, "h": 1, "solid": True}, "kup_pyasak": {"layer": "object", "w": 1, "h": 1, "solid": True}})
json.dump(т, open(пт, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
сп = os.path.join(ПАПКА, "data", "maps", "selo.json")
с = tiles.зареди_карта(сп)
с["objects"] = [о for о in с["objects"] if о["name"] != "steklarnitsa_out"] + [{"name": "steklarnitsa_out", "x": X, "y": Y}]
tiles.запиши_карта(с, сп)
ип = os.path.join(ПАПКА, "data", "selo.json")
инфо = json.load(open(ип, encoding="utf-8"))
инфо["врати"] = [в for в in инфо["врати"] if not (isinstance(в, dict) and в.get("към") == "v_steklarnitsa")]
инфо["врати"].append({"x": ВРАТА[0], "y": ВРАТА[1], "към": "v_steklarnitsa"})
инфо["входове"]["v_steklarnitsa"] = ВХОД
инфо["пясък"] = ПЯСЪК
инфо["стъкларница"] = ВХОД
json.dump(инфо, open(ип, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
Ш, В = 12, 8
к = tiles.празна_карта(Ш, В)
к["name"] = "v_steklarnitsa"
к["floor"] = [["kamak_pod"] * Ш for _ in range(В)]
о = []
for x in range(Ш):
    о.append({"name": "window" if x in (2, Ш - 3) else "wall", "x": x, "y": 0})
    о.append({"name": "door" if x in (Ш // 2 - 1, Ш // 2) else "wall", "x": x, "y": В - 1})
for y in range(1, В - 1):
    о += [{"name": "wall", "x": 0, "y": y}, {"name": "wall", "x": Ш - 1, "y": y}]
о += [{"name": "pech_staklo", "x": 1, "y": 1}, {"name": "masa_duhane", "x": 4, "y": 3}, {"name": "otgrevna_pech", "x": 8, "y": 1},
      {"name": "rafti_staklo", "x": 9, "y": 1}, {"name": "rafti_staklo", "x": 10, "y": 1}, {"name": "kup_pyasak", "x": 1, "y": 5},
      {"name": "chest", "x": 10, "y": 5}]
к["objects"] = о
к["start"] = [Ш // 2 - 1, В - 2]
к["заглавие"] = "Стъкларницата"
к["точки"] = {"пещ": [2, 2], "тръба": [5, 4], "охлаждане": [8, 2], "рафт": [9, 2], "пясък": [2, 5]}
tiles.запиши_карта(к, os.path.join(ПАПКА, "data", "maps", "v_steklarnitsa.json"))
вп = os.path.join(ПАПКА, "data", "vatreshnosti.json")
в = json.load(open(вп, encoding="utf-8"))
в["сгради"] = [с2 for с2 in в["сгради"] if с2["карта"] != "v_steklarnitsa"] + \
    [{"карта": "v_steklarnitsa", "заглавие": "Стъкларницата", "врата": ВРАТА, "дом": None}]
json.dump(в, open(вп, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("стъкларницата: (%d, %d), вратата %s; пясък: %s" % (X, Y, ВРАТА, ПЯСЪК))
