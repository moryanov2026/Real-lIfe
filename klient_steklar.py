# Клиентът на стъкларя (Claude, 30.11.2026): подсказките с E в стъкларницата, на брега и до огнището в кръчмата,
# Tab = друго изделие на тръбата, купчинките пясък на брега. Сървърът е steklarstvo.py.
import json
import os

import pygame

import tiles

ПЪТ = os.path.join(tiles.ПАПКА, "data", "steklarstvo.json")


class СтъкларКлиентМиксин:
    def _стък_д(self):
        if not hasattr(self, "_стък_данни"):
            try:
                with open(ПЪТ, encoding="utf-8") as f:
                    self._стък_данни = json.load(f)
            except (OSError, ValueError):
                self._стък_данни = {"изделия": {}}
        return self._стък_данни

    def _стък(self):
        return getattr(self, "стък_кл", {}) or {}

    def tab_стъкло(self):
        if self.моя_роля() == "стъклар" and self.моя_карта == "v_steklarnitsa":
            self.изделие_с = getattr(self, "изделие_с", 0) + 1
            return True
        return False

    def _стъкло_e(self, аз):
        с = self._стък()
        if not с:
            return None
        д = self._стък_д()
        роля = self.моя_роля()
        if self.моя_карта == "selo":
            for x, y, готов in с.get("sand_spots", []):
                if self._близо(аз, (x, y), 70):
                    if not готов:
                        return "Тук пясъкът е изгребан - утре реката ще донесе нов"
                    кой = "" if роля == "стъклар" else " (за стъкларя)"
                    return ("E = греби пясък" + кой, "mini", {"op": "st_pyasak", "вид": "копане", "име": "Пясък",
                                                            "настр": {"име": "Пясък", "цвят": "#d8c08a", "твърдост": 0.1}})
            return None
        if self.моя_карта == "krachma":
            if роля != "стъклар":
                return None
            if any(self._близо(аз, т, 90) for т in д.get("огнище", [])):
                if с.get("hearth", 0) <= 0:
                    return "Огнището е почистено - пепел ще има утре"
                return ("E = събери пепелта от огнището (%d)" % с["hearth"], "send",
                        {"t": "mini", "op": "st_pepel", "quality": 1})
            return None
        if self.моя_карта != "v_steklarnitsa":
            return None
        к = self.карта_вътре().get("точки", {})
        изд = д.get("изделия", {})
        if роля != "стъклар":
            if any(self._близо(аз, к[т], 90) for т in ("пещ", "тръба", "охлаждане", "рафт") if т in к):
                return "Стъкларницата: пясък %d, пепел %d, маса %d, готово %d" % (
                    с.get("sand", 0), с.get("ash", 0), с.get("mass", 0), sum(с.get("ready", {}).values()))
            return None
        if к.get("пещ") and self._близо(аз, к["пещ"], 90):
            р = д.get("маса_от", {"пясък": 2, "пепел": 1, "маса": 3})
            if с.get("sand", 0) < р["пясък"]:
                return "Пещта: няма пясък (трябват %d кофи) - гребе се на брега на реката" % р["пясък"]
            if с.get("ash", 0) < р["пепел"]:
                return "Пещта: няма пепел - събира се от огнището в кръчмата"
            return ("E = разтопи стъкло (%d пясък + %d пепел, дърва %d лв)" % (р["пясък"], р["пепел"], д.get("дърва_цена", 2)),
                    "mini", {"op": "st_topi", "вид": "пещ", "име": "Пещта за стъкло", "настр": {"брой": р["маса"]}})
        if к.get("тръба") and self._близо(аз, к["тръба"], 90):
            ключове = list(изд)
            if not ключове:
                return None
            ключ = ключове[getattr(self, "изделие_с", 0) % len(ключове)]
            и = изд[ключ]
            if с.get("mass", 0) < и.get("маса", 1):
                return "Няма стъклена маса за %s (трябват %d) - първо пещта   Tab = друго" % (и["име"].lower(), и.get("маса", 1))
            return ("E = издухай %s (%d маса, %d лв)   Tab = друго" % (и["име"].lower(), и.get("маса", 1), и["цена"]), "mini",
                    {"op": "st_duhai:" + ключ, "вид": "духане", "име": "Тръбата: %s" % и["име"],
                     "настр": {"име": и["име"], "размер": и.get("размер", 0.5)}})
        до_рафта = bool(к.get("рафт")) and self._близо(аз, к["рафт"], 70)
        if к.get("охлаждане") and self._близо(аз, к["охлаждане"], 90) and (с.get("hot") or not до_рафта):
            брой = sum(с.get("hot", {}).values())
            if not брой:
                return "Пещта за охлаждане: няма горещи изделия - първо духай"
            return ("E = охлади изделията (%d)" % брой, "mini", {"op": "st_ohladi", "вид": "охлаждане", "име": "Охлаждане",
                                                              "настр": {"брой": брой}})
        if (к.get("рафт") and self._близо(аз, к["рафт"], 90)) or (к.get("пясък") and self._близо(аз, к["пясък"], 90)):
            if not с.get("ready"):
                return "Рафтът: още няма готово стъкло (пясък %d, пепел %d)" % (с.get("sand", 0), с.get("ash", 0))
            return ("E = продай стъклото (%d)" % sum(с["ready"].values()), "send", {"t": "mini", "op": "st_prodai", "quality": 1})
        return None

    def под_пясък(self):
        """Купчинките пясък на брега (рисуват се под хората). Изгребаните са по-малки."""
        под = []
        if self.моя_карта != "selo":
            return под
        for x, y, готов in self._стък().get("sand_spots", []):
            р = 18 if готов else 9
            п = pygame.Surface((р * 2 + 4, р + 4), pygame.SRCALPHA)
            pygame.draw.ellipse(п, (196, 170, 112), (0, 0, р * 2 + 4, р + 4))
            pygame.draw.ellipse(п, (226, 206, 150), (4, 2, р * 2 - 6, р - 2))
            под.append((п, x * tiles.ПЛОЧКА + 32 - р - 2, (y + 1) * tiles.ПЛОЧКА - 20 - р // 2, False))
        return под
