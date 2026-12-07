# Клиентът: конят, когато никой не го язди, е отделно животно - пасе там, където са слезли от него (Claude, 07.12.2026).
# Картинките са от Mage: assets/zhivotni/kon_hodi.png и kon_pase.png (8 кадъра по 288x200, HD = 144x100 в играта).
# Сървърът (selo3.py) казва къде пасе всеки кон ("място"); разходката около мястото е само на екрана, като кравата.
import math
import os
import random
import time

import pygame

import tiles
import zoom

КАДЪР_Ш, КАДЪР_В = 288, 200
РАЗХОДКА = 34                          # докъде отива от мястото си (пиксели в играта)
СКОРОСТ = 18.0                         # пиксела в секунда
_КАДРИ = {}


def _зареди():
    if not _КАДРИ:
        for вид in ("hodi", "pase"):
            път = tiles.намери_картинка(os.path.join("zhivotni", "kon_%s.png" % вид))
            if not път:
                _КАДРИ.clear()
                return None
            лист = pygame.image.load(път)
            if pygame.display.get_surface():
                лист = лист.convert_alpha()
            надясно = [zoom.остър(лист.subsurface((к * КАДЪР_Ш, 0, КАДЪР_Ш, КАДЪР_В)).copy())
                       for к in range(лист.get_width() // КАДЪР_Ш)]
            _КАДРИ[вид] = {"right": надясно, "left": [zoom.обърни(к) for к in надясно]}
    return _КАДРИ


class КонеКлиентМиксин:
    def _кон_състояние(self, ид, дом):
        всички = self.__dict__.setdefault("_коне_екран", {})
        с = всички.get(ид)
        if not с or abs(с["дом"][0] - дом[0]) > 1 or abs(с["дом"][1] - дом[1]) > 1:
            сл = random.Random(hash((ид, int(дом[0]), int(дом[1]))))
            с = {"дом": дом, "x": дом[0], "y": дом[1], "вид": "pase", "до": time.perf_counter() + сл.uniform(2, 8),
                 "цел": None, "посока": "right" if сл.random() < 0.5 else "left", "кадър_т": сл.uniform(0, 3),
                 "преди": time.perf_counter(), "сл": сл}
            всички[ид] = с
        return с

    def коне_рисувани(self):
        """Конете, които пасат на моята карта - като "персони" за Y-сортирането (render.нарисувай_персона с _спрайт)."""
        if not self.карта:
            return []
        коне = (self._с3() if hasattr(self, "_с3") else {}).get("horses", {})
        кадри = None
        рисувани = []
        сега = time.perf_counter()
        for ид, к in коне.items():
            м = к.get("място")
            if к.get("язди") or not м or м.get("карта") != getattr(self, "моя_карта", None):
                continue
            кадри = кадри or _зареди()
            if not кадри:
                return []
            с = self._кон_състояние(ид, (м["x"], м["y"]))
            dt = min(0.2, сега - с["преди"])
            с["преди"] = сега
            сл = с["сл"]
            if сега >= с["до"] and с["вид"] != "hodi":
                if с["вид"] == "pase" and сл.random() < 0.5:      # след пашата: няколко крачки
                    с["вид"] = "hodi"
                    дх, ду = с["дом"]
                    с["цел"] = (дх + сл.uniform(-РАЗХОДКА, РАЗХОДКА), ду + сл.uniform(-РАЗХОДКА * 0.5, РАЗХОДКА * 0.5))
                else:
                    с["вид"] = "pase"
                    с["до"] = сега + сл.uniform(6.0, 15.0)
            if с["вид"] == "hodi":
                dx, dy = с["цел"][0] - с["x"], с["цел"][1] - с["y"]
                р = math.hypot(dx, dy)
                if р < 1.5:
                    с["вид"], с["до"] = "pase", сега + сл.uniform(6.0, 15.0)
                else:
                    стъпка = min(р, СКОРОСТ * dt)
                    с["x"] += dx / р * стъпка
                    с["y"] += dy / р * стъпка
                    if abs(dx) > 2:
                        с["посока"] = "right" if dx > 0 else "left"
            с["кадър_т"] += dt
            кв = кадри[с["вид"]][с["посока"]]
            бързина = 7.0 if с["вид"] == "hodi" else 3.0
            рисувани.append({"id": "_kon_" + ид, "x": с["x"], "y": с["y"], "_сянка_ш": 90,
                             "_спрайт": кв[int(с["кадър_т"] * бързина) % len(кв)]})
        return рисувани
