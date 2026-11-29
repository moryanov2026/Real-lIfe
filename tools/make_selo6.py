# Таблото с поръчки на площада (Claude, 29.11.2026): слага таблото до пощенската кутия.
# Пускане от папката "Real Life":   python tools/make_selo6.py
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import tiles

път = os.path.join(tiles.ПАПКА, "data", "maps", "selo.json")
м = tiles.зареди_карта(път)
if not any(о["name"] == "tablo_obyavi" for о in м["objects"]):
    м["objects"].append({"name": "tablo_obyavi", "x": 26, "y": 5})
tiles.запиши_карта(м, път)
print("data/maps/selo.json: таблото (26, 5); точката \"табло\" [26, 6] е в data/selo.json")
