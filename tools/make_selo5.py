# Грънчарницата в селото (Claude, 29.11.2026): слага къщата-работилница на грънчаря (горе вляво, до площада).
# Пускане от папката "Real Life":   python tools/make_selo5.py   (после python tools/make_vatreshnosti.py)
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import tiles

път = os.path.join(tiles.ПАПКА, "data", "maps", "selo.json")
м = tiles.зареди_карта(път)
if not any(о["name"] == "grancharnitsa" for о in м["objects"]):
    м["objects"].append({"name": "grancharnitsa", "x": 12, "y": 7})
м["floor"][10][14] = "path"
tiles.запиши_карта(м, път)
print("data/maps/selo.json: грънчарницата (12, 7), вратата (14, 10)")
