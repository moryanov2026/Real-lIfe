# Кирпичарството (Claude, 30.11.2026): дворът на кирпичаря на брега на реката, южно от моста.
# Пускане от папката "Real Life":   python tools/make_selo7.py
#   къщата на бай Пеню (27, 27), купата слама, двете ями с пръст, сушилнята (3 рафта), кирпичарницата (39, 27)
#   data/selo.json: "кирпич_ями", "кирпич_слама", "кирпич_сушилня" (клетките, където се застава), домът на кирпичаря
# После:   python tools/make_vatreshnosti.py   (вратите и вътрешностите)
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import tiles

път = os.path.join(tiles.ПАПКА, "data", "maps", "selo.json")
м = tiles.зареди_карта(път)
махни = {("bor", 27, 29), ("trastika", 27, 27), ("bor", 31, 29), ("bor", 35, 29), ("bor", 39, 29), ("trastika", 41, 27)}
м["objects"] = [о for о in м["objects"] if (о["name"], о["x"], о["y"]) not in махни]
нови = [("house_a", 27, 27), ("kupa_slama", 31, 27), ("kirpich_yama", 32, 27), ("kirpich_yama", 33, 27),
        ("kirpich_sushilnya", 35, 29), ("kirpich_sushilnya", 36, 29), ("kirpich_sushilnya", 37, 29), ("kirpicharnitsa", 39, 27)]
for име, x, y in нови:
    if not any(о["name"] == име and о["x"] == x and о["y"] == y for о in м["objects"]):
        м["objects"].append({"name": име, "x": x, "y": y})
tiles.запиши_карта(м, път)
ип = os.path.join(tiles.ПАПКА, "data", "selo.json")
инфо = json.load(open(ип, encoding="utf-8"))
инфо["кирпич_ями"] = [[32, 28], [33, 28]]
инфо["кирпич_слама"] = [31, 28]
инфо["кирпич_сушилня"] = [[35, 28], [36, 28], [37, 28]]
инфо["домове"]["kirpichar"] = [29, 30]
json.dump(инфо, open(ип, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("data/maps/selo.json, data/selo.json: дворът на кирпичаря")
