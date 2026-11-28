# Мината (Claude, 29.11.2026): тунели в скалата с жили руда - колкото по-навътре, толкова по-скъпа руда.
# Пускане от папката "Real Life" (след make_gora.py):   python tools/make_mina.py
#   data/maps/mina.json   тунелите (изходът е долу в средата и води в гората)
#   data/maps/gora.json   входът на мината (вляво в гората) и пътечката до него
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import tiles

ПАПКА = tiles.ПАПКА
Ш, В = 30, 20
сл = random.Random(30)
к = tiles.празна_карта(Ш, В)
к["name"] = "mina"
к["floor"] = [["floor_mina"] * Ш for _ in range(В)]
тунел = set()


def копай(x0, y0, x1, y1):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            тунел.add((x, y))


копай(14, 2, 15, 18)                   # главната шахта (от входа долу нагоре)
копай(2, 14, 27, 15)                   # първата галерия (близо до входа)
копай(2, 9, 27, 10)                    # втората
копай(4, 4, 25, 5)                     # най-дълбоката
копай(3, 9, 4, 15)                     # връзки
копай(25, 4, 26, 15)
обекти = []
for y in range(В):
    for x in range(Ш):
        if (x, y) not in тунел and not (y == В - 1 and x in (14, 15)):
            обекти.append({"name": "skala", "x": x, "y": y})
for x in (14, 15):
    обекти.append({"name": "door", "x": x, "y": В - 1})
# жилите: в стената над/под галериите (скалата става руда)
галерии = {15: ["vaglishta", "med", "kalay", "zhelyazo"], 10: ["zhelyazo", "med", "kalay", "srebro", "vaglishta"],
           5: ["srebro", "zlato", "zhelyazo", "srebro"]}
жили = []
по_скала = {(о["x"], о["y"]): о for о in обекти if о["name"] == "skala"}
for ред, метали in галерии.items():
    сложени = 0
    for и, x in enumerate(range(3, 27, 3)):
        if x in (14, 15, 3, 4, 25, 26):
            continue
        y = ред + 1 if и % 2 else ред - 2                          # под галерията или над нея
        о = по_скала.get((x, y))
        if о is None:
            continue
        метал = метали[сложени % len(метали)]
        сложени += 1
        о["name"] = "ruda_" + метал
        жили.append([x, y, метал, ред])
# подпори и количка
for (x, y) in ((13, 16), (16, 11), (6, 9), (22, 4)):
    if (x, y) in тунел:
        обекти.append({"name": "podpora", "x": x, "y": y})
обекти.append({"name": "kolichka", "x": 15, "y": 13})
к["objects"] = обекти
к["start"] = [14, 17]
к["заглавие"] = "Мината"
к["изход"] = "gora"
к["жили"] = жили
tiles.запиши_карта(к, os.path.join(ПАПКА, "data", "maps", "mina.json"))
# гората: входът на мината вляво и пътечка до него
гп = os.path.join(ПАПКА, "data", "maps", "gora.json")
г = tiles.зареди_карта(гп)
г["objects"] = [о for о in г["objects"] if not (2 <= о["x"] <= 4 and 6 <= о["y"] <= 9) and о["name"] != "vhod_mina"]
г["objects"].append({"name": "vhod_mina", "x": 2, "y": 8})
for x in range(3, 21):
    for y in (9, 10):
        if г["floor"][y][x] != "path":
            г["floor"][y][x] = "path"
г["objects"] = [о for о in г["objects"] if not (о["y"] in (9, 10) and 3 <= о["x"] <= 20 and о["name"] in ("bor", "darvo"))]
г["билки"] = [б for б in г.get("билки", []) if not (б[1] in (9, 10) and 3 <= б[0] <= 20)]
г["врати"] = [в for в in г.get("врати", []) if в["към"] != "mina"] + [{"x": 3, "y": 9, "към": "mina"}]
г.setdefault("входове", {})["mina"] = [3, 10]
tiles.запиши_карта(г, гп)
print("data/maps/mina.json: %d жили; входът в гората (3, 9)" % len(жили))
