# Новият край (Claude, 30.11.2026): празна земя на изток от селото, с път и парцели за строене (като в The Sims).
# Пускане от папката "Real Life":   python tools/make_novo.py
#   data/maps/novo.json    картата: пътят от селото (отляво), 6 парцела с колчета и табели, дървета по края
#   data/parceli.json      парцелите (къде са, колко струват) - останалите числа за строенето са там
#   data/selo.json         вратата от селото: в края на главната улица надясно
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import tiles

ПАПКА = tiles.ПАПКА
Ш, В = 40, 26
ПЪТ_Y = (12, 13)
сл = random.Random(30)
к = tiles.празна_карта(Ш, В)
к["name"] = "novo"
к["floor"] = [["grass2" if сл.random() < 0.3 else "grass" for _ in range(Ш)] for _ in range(В)]
for y in ПЪТ_Y:
    for x in range(Ш):
        к["floor"][y][x] = "path"
обекти = []
заето = set()


def сложи(име, x, y, w=1, h=1):
    if any((xx, yy) in заето for xx in range(x, x + w) for yy in range(y, y + h)):
        return False
    обекти.append({"name": име, "x": x, "y": y})
    for xx in range(x, x + w):
        for yy in range(y, y + h):
            заето.add((xx, yy))
    return True


for y in ПЪТ_Y:
    for x in range(Ш):
        заето.add((x, y))
парцели = []
for ред, (y0, табела_y) in enumerate(((2, 11), (15, 14))):        # северната и южната редица; табелите са до пътя
    for кол, x0 in enumerate((3, 14, 25)):
        п = {"id": "p%d" % (ред * 3 + кол + 1), "x": x0, "y": y0, "w": 9, "h": 8,
             "табела": [x0 + 4, табела_y], "цена": 80 + 20 * кол}
        парцели.append(п)
        for xx in range(x0 - 1, x0 + 10):                          # парцелът е празен: нищо отгоре
            for yy in range(y0 - 1, y0 + 9):
                заето.add((xx, yy))
        for (cx, cy) in ((x0, y0), (x0 + 8, y0), (x0, y0 + 7), (x0 + 8, y0 + 7)):
            обекти.append({"name": "kolche", "x": cx, "y": cy})    # колчетата в ъглите
        обекти.append({"name": "tabela_parcel", "x": x0 + 4, "y": табела_y})
        заето.add((x0 + 4, табела_y))
for x in range(0, Ш, 3):                                           # дървета по горния и долния край
    сложи("bor", x, 0)
    сложи("bor", x + 1, В - 1)
for _ in range(40):
    сложи(сл.choice(("tsvetya", "trastika", "tsvetya")), сл.randrange(1, Ш - 1), сл.randrange(1, В - 1))
сложи("fener", 12, 11)
сложи("fener", 24, 14)
к["objects"] = обекти
к["start"] = [1, 12]
к["заглавие"] = "Новият край"
к["изход"] = "selo"
к["врати"] = [{"x": 0, "y": 12, "към": "selo", "посока": "left"}, {"x": 0, "y": 13, "към": "selo", "посока": "left"}]
к["входове"] = {"selo": [1, 12]}
tiles.запиши_карта(к, os.path.join(ПАПКА, "data", "maps", "novo.json"))

пп = os.path.join(ПАПКА, "data", "parceli.json")
try:
    д = json.load(open(пп, encoding="utf-8"))
except (OSError, ValueError):
    д = {}
д["парцели"] = парцели
json.dump(д, open(пп, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ип = os.path.join(ПАПКА, "data", "selo.json")
инфо = json.load(open(ип, encoding="utf-8"))
инфо["врати"] = [в for в in инфо["врати"] if not (isinstance(в, dict) and в.get("към") == "novo")]
инфо["врати"] += [{"x": 63, "y": 11, "към": "novo", "посока": "right"}, {"x": 63, "y": 12, "към": "novo", "посока": "right"}]
инфо["входове"]["novo"] = [62, 11]
json.dump(инфо, open(ип, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("data/maps/novo.json, data/parceli.json, data/selo.json: Новият край с %d парцела" % len(парцели))
