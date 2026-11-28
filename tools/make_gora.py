# Гората под селото (Claude, 29.11.2026): пътека от селото, рекичка с мостче и места за риболов,
# поляна с билки, храсти с шипки и глог, борове и дървета, колибата на знахарката.
# Пускане от папката "Real Life":   python tools/make_gora.py   (после python tools/make_vatreshnosti.py)
#   data/maps/gora.json   картата (врати: нагоре към селото; колибата я слага make_vatreshnosti.py)
#   data/selo.json        вратата от селото към гората (долу на главната улица) и откъде се излиза
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import tiles

ПАПКА = tiles.ПАПКА
Ш, В = 44, 28
сл = random.Random(29)
к = tiles.празна_карта(Ш, В)
к["name"] = "gora"
к["floor"] = [["grass2" if сл.random() < 0.3 else "grass" for _ in range(Ш)] for _ in range(В)]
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


def пътека(x0, y0, x1, y1):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            к["floor"][y][x] = "path"
            заето.add((x, y))


# пътеката от селото (горе) до моста и колибата
пътека(21, 0, 22, 13)
пътека(22, 9, 33, 10)
пътека(21, 16, 22, 26)
# рекичката: криволичи през гората (редове 14-15), мостче на пътеката
река = set()
for x in range(Ш):
    y = 14 + (1 if (x // 7) % 2 else 0)
    for yy in (y, y + 1) if x not in (21, 22) else ():
        река.add((x, yy))
for (x, y) in sorted(река):
    сложи("reka", x, y)
for y in (14, 15, 16):
    for x in (21, 22):
        к["floor"][y][x] = "path"
обекти.append({"name": "most", "x": 21, "y": 14})
обекти.append({"name": "most", "x": 21, "y": 15})
# местата за риболов на брега (над водата)
риболов = []
for x in (5, 12, 30, 38):
    y = min(yy for (xx, yy) in река if xx == x) - 1
    к["floor"][y][x] = "kamak_pod" if "kamak_pod" in tiles.зареди_плочки() else "path"
    заето.add((x, y))
    риболов.append([x, y])
# колибата на знахарката (вратата е отдолу в средата: 33, 8)
сложи("kolibka_z", 32, 6, 3, 2)
заето.add((33, 8))
# борове и дървета по краищата и на петна
дървета, борове = [], []
for _ in range(140):
    x, y = сл.randrange(Ш), сл.randrange(В)
    if (x, y) in заето or (x, y) in река or y in (13, 16) or 18 <= x <= 25 and y < 3:
        continue
    край = x < 3 or x > Ш - 4 or y < 4 or y > В - 3
    if not край and сл.random() < 0.65:
        continue
    if сл.random() < 0.6:
        if сложи("bor", x, y):
            борове.append((x, y))
    elif x < Ш - 1 and сложи("darvo", x, y, 2, 1):
        дървета.append((x, y))
# билките: всяка на свои места
места = []


def до_нещо(край, близо, вид, брой):
    сложени = 0
    for (x0, y0) in сл.sample(близо, len(близо)):
        for dx, dy in ((0, 1), (1, 1), (-1, 1), (2, 0), (-1, 0)):
            x, y = x0 + dx, y0 + dy
            if 1 <= x < Ш - 1 and 1 <= y < В - 1 and (x, y) not in заето and (x, y) not in река and к["floor"][y][x] != "path":
                места.append([x, y, вид])
                заето.add((x, y))
                сложени += 1
                break
        if сложени >= брой:
            return


поляна = [(x, y) for x in range(2, 19) for y in range(17, 26) if (x, y) not in заето]
for вид in ("lajka", "mashterka", "kantarion", "rigan", "iglika", "ravnets"):
    for _ in range(3):
        x, y = поляна.pop(сл.randrange(len(поляна)))
        места.append([x, y, вид])
        заето.add((x, y))
бряг = [(x, y - 1) for (x, y) in река if (x, y - 1) not in река] + [(x, y + 1) for (x, y) in река if (x, y + 1) not in река]
до_нещо(None, бряг, "mente", 3)
до_нещо(None, бряг, "matochina", 3)
до_нещо(None, [(33, 9), (31, 7), (35, 7), (30, 10)], "kopriva", 3)
храсти = [(x, y) for x in range(26, 41) for y in range(18, 26) if (x, y) not in заето]
for вид in ("shipka", "glog", "baz", "hvoyna"):
    for _ in range(3):
        x, y = храсти.pop(сл.randrange(len(храсти)))
        места.append([x, y, вид])
        заето.add((x, y))
до_нещо(None, дървета or [(10, 6)], "lipa", 3)
до_нещо(None, дървета or [(14, 8)], "imel", 2)
до_нещо(None, борове or [(6, 5)], "borovi", 3)
к["objects"] = обекти
к["start"] = [21, 1]
к["заглавие"] = "Гората"
к["изход"] = "selo"
к["врати"] = [{"x": 21, "y": 0, "към": "selo", "посока": "up"}, {"x": 22, "y": 0, "към": "selo", "посока": "up"}]
к["входове"] = {"selo": [21, 1]}
к["билки"] = места
к["точки"] = {"рекичка": риболов}
# глината на брега (грънчарят я копае)
глина = []
for x in (9, 17, 27, 35, 41):
    for y in range(10, 20):
        if (x, y) not in река and ((x, y + 1) in река or (x, y - 1) in река) and (x, y) not in заето \
                and [x, y] not in риболов and к["floor"][y][x] != "path":
            глина.append([x, y])
            к["floor"][y][x] = "floor_glina"
            break
к["точки"]["глина"] = глина
tiles.запиши_карта(к, os.path.join(ПАПКА, "data", "maps", "gora.json"))
# селото: долу на главната улица - към гората
път = os.path.join(ПАПКА, "data", "selo.json")
инфо = json.load(open(път, encoding="utf-8"))
инфо["врати"] = [в for в in инфо["врати"] if not (isinstance(в, dict) and в.get("към") == "gora")]
инфо["врати"] += [{"x": 19, "y": 30, "към": "gora", "посока": "down"}, {"x": 20, "y": 30, "към": "gora", "посока": "down"}]
инфо["входове"]["gora"] = [19, 29]
json.dump(инфо, open(път, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("data/maps/gora.json: %d билки, %d места за риболов" % (len(места), len(риболов)))
