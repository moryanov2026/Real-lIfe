# Гробището (Claude, 30.11.2026): извън селото, по пътя към гората. Пускане: python tools/make_grobishte.py
#   data/maps/grobishte.json   оградата, портата (вляво, към гората), пътеките, местата за гробове, параклисът, свещникът
#   data/maps/gora.json        пътечката от входа на гората надясно до портата на гробището
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import tiles

ПАПКА = tiles.ПАПКА
Ш, В = 26, 16
сл = random.Random(41)
к = tiles.празна_карта(Ш, В)
к["name"] = "grobishte"
к["floor"] = [["grass2" if сл.random() < 0.35 else "grass" for _ in range(Ш)] for _ in range(В)]
ПЪТ = (7, 8)
for y in ПЪТ:
    for x in range(0, Ш - 1):
        к["floor"][y][x] = "path"
for y in range(2, В - 2):                                   # пътеките между редовете
    for x in (12,):
        к["floor"][y][x] = "path"
обекти, заето = [], set()


def сложи(име, x, y, w=1, h=1):
    if any((xx, yy) in заето for xx in range(x, x + w) for yy in range(y, y + h)):
        return False
    обекти.append({"name": име, "x": x, "y": y})
    заето.update((xx, yy) for xx in range(x, x + w) for yy in range(y, y + h))
    return True


for y in ПЪТ:
    for x in range(Ш):
        заето.add((x, y))
for x in range(Ш):                                          # оградата
    сложи("ograda", x, 0)
    сложи("ograda", x, В - 1)
for y in range(1, В - 1):
    if y not in ПЪТ:
        сложи("ograda", 0, y)
    сложи("ograda", Ш - 1, y)
сложи("paraklis", 21, 1, 2, 2)
сложи("svetilnik", 20, 6)
места = []
for y in (2, 4, 10, 12):                                    # местата за гробове: 4 редици, между тях - пътечка
    for x in list(range(2, 12, 2)) + list(range(14, 21, 2)):
        if y < 6 and x >= 20:
            continue
        if сложи("grob_mesto", x, y):
            места.append([x, y])
for (x, y) in ((1, 1), (1, 14), (24, 14), (24, 9), (1, 9), (19, 1)):
    сложи("bor", x, y)
for (x, y) in ((6, 14), (16, 14)):
    сложи("darvo", x, y, 2, 1)
for x in (1,):
    for y in ПЪТ:
        заето.discard((x, y))
for y in ПЪТ:
    обекти.append({"name": "door", "x": 0, "y": y})
к["objects"] = обекти
к["start"] = [1, 7]
к["заглавие"] = "Гробището"
к["изход"] = "gora"
к["врати"] = [{"x": 0, "y": 7, "към": "gora", "посока": "left"}, {"x": 0, "y": 8, "към": "gora", "посока": "left"}]
к["входове"] = {"gora": [1, 7]}
к["гробове"] = места
к["точки"] = {"гробар": [19, 8], "свещник": [20, 7], "параклис": [22, 3], "шествие": [12, 8]}
tiles.запиши_карта(к, os.path.join(ПАПКА, "data", "maps", "grobishte.json"))
# гората: пътечка от входа надясно до портата на гробището
гп = os.path.join(ПАПКА, "data", "maps", "gora.json")
г = tiles.зареди_карта(гп)
for x in range(23, г["width"]):
    for y in (4, 5):
        г["floor"][y][x] = "path"
г["objects"] = [о for о in г["objects"] if not (о["y"] in (4, 5) and о["x"] >= 22 and о["name"] in ("bor", "darvo", "kolibka_z"))
               and not (о["name"] == "darvo" and о["y"] in (4, 5) and о["x"] >= 21)]
г["билки"] = [б for б in г.get("билки", []) if not (б[1] in (4, 5) and б[0] >= 23)]
г["врати"] = [в for в in г.get("врати", []) if в["към"] != "grobishte"] + \
    [{"x": г["width"] - 1, "y": 4, "към": "grobishte", "посока": "right"}, {"x": г["width"] - 1, "y": 5, "към": "grobishte", "посока": "right"}]
г.setdefault("входове", {})["grobishte"] = [г["width"] - 2, 4]
г["objects"].append({"name": "tabela_grob", "x": г["width"] - 3, "y": 3})
tiles.запиши_карта(г, гп)
print("data/maps/grobishte.json: %d места за гробове; портата от гората (%d, 4)" % (len(места), г["width"] - 1))
