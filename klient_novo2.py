# Играта (клиентът) за пекарната, риболова, природата и животните (28.11.2026). main.Игра го наследява.
# Подсказките "E = ...", снегът по земята, огънят при пожар, капките от покрива, замръзналата река.
import json
import math
import os
import random
import time

import pygame

import tiles

ИМЕНА_Ж = {"кокошки": "кокошките", "крава": "кравата", "овце": "овцете", "куче": "Шаро"}
ТОЧКИ_Ж = {"кокошки": "кокошарник", "крава": "крава", "овце": "кошара", "куче": "колибка"}


def _данни(име):
    try:
        with open(os.path.join(tiles.ПАПКА, "data", име), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


class Ново2КлиентМиксин:
    def _ново2_начало(self):
        self.пекарна, self.риболов, self.природа, self.животни = {}, {}, {}, {}
        self.пек_данни2 = _данни("pekarna.json")
        self.риба_данни2 = _данни("riba.json")
        self.пр_данни2 = _данни("priroda.json")
        self.жив_данни2 = _данни("zhivotni.json")
        self._сняг_плочки = {}
        self._река_лед = None
        self._остригани = None

    def _ново2_състояние(self, с):
        self.пекарна = с.get("bakery", self.пекарна)
        self.риболов = с.get("fish", self.риболов)
        self.природа = с.get("nature", self.природа)
        self.животни = с.get("animals", self.животни)
        село = self.карти.get("selo")
        if not село:
            return
        лед = bool(self.риболов.get("frozen"))
        if лед != self._река_лед:                                 # реката замръзва зимата
            self._река_лед = лед
            for о in село["objects"] + self.карти.get("gora", {}).get("objects", []):
                if о["name"] in ("reka", "reka_led"):
                    о["name"] = "reka_led" if лед else "reka"
        остр = bool(self.животни.get("shorn"))
        if остр != self._остригани:
            self._остригани = остр
            for о in село["objects"]:
                if о["name"].startswith("koshara"):
                    о["name"] = "koshara_ostrigani" if остр else "koshara"

    # ---------- подсказките ----------
    def _нови2_e(self, аз, роля):
        пр = self.природа
        if self.моя_карта == "selo" and пр.get("fire"):
            if self._до_точка(аз, "кладенец", 90) and not аз.get("bucket"):
                return "E = напълни кофата - ПОЖАР!"
            ж = пр["fire"]
            cx, cy = (ж["x"] + ж["w"] / 2) * 64, (ж["y"] + ж["h"]) * 64
            if аз.get("bucket") and math.hypot(cx - аз["x"], cy - аз["y"]) <= 60 + ж["w"] * 40:
                return "E = хвърли водата!"
        if self.моя_карта == "krachma" and пр.get("leaks") and роля in self.пр_данни2.get("буря", {}).get("поправят", []):
            if any(math.hypot(т[0] - аз["x"], т[1] - аз["y"]) <= 90 for т in пр["leaks"]):
                return ("E = поправи покрива (капе!)", "mini", {"op": "pokriv", "вид": "покрив", "име": "Покривът"})
        if self.моя_карта not in ("selo", "gora"):                # гората: рекичката (риболов)
            return None
        if пр.get("snow", 0) >= 0.05 and роля in self.пр_данни2.get("сняг", {}).get("чистят", []) \
                and self._до_точка(аз, "площад", 140):
            return ("E = изчисти снега (%d%%)" % (пр["snow"] * 100), "mini", {"op": "lopata", "вид": "лопата", "име": "Лопатата"})
        ж = self.животни
        if роля in self.жив_данни2.get("хранят", []) and ж.get("hunger") and self.моя_карта == "selo":
            инфо = self._инфо()
            близки = sorted((math.hypot(инфо[т][0] * 64 + 32 - аз["x"], инфо[т][1] * 64 + 56 - аз["y"]), к, т)
                            for к, т in ТОЧКИ_Ж.items() if инфо.get(т))
            for разст, кои, точка in близки[:1]:
                if разст <= 100:
                    if кои == "овце" and ж.get("shear"):
                        return ("E = остриги овцете", "mini", {"op": "strigane", "вид": "стригане", "име": "Стригане"})
                    if ж["hunger"].get(кои, 0) >= self.жив_данни2.get("храни_над", 0.3):
                        return "E = нахрани %s (%d лв фураж)" % (ИМЕНА_Ж[кои], self.жив_данни2.get("фураж_цена", 2))
                    if кои in ("овце", "куче"):
                        return "%s - сити" % ИМЕНА_Ж[кои].capitalize()
        пек = self.пек_данни2
        if роля in пек.get("мелят", []) and self._до_точка(аз, "воденица", 90):
            жито = (аз.get("harvest") or {}).get("pshenitsa", 0)
            if жито:
                return ("E = смели житото (%d снопа)" % жито, "mini", {"op": "melene", "вид": "мелене", "име": "Воденицата"})
            if роля in ("пекар", "собственик"):
                return ("E = купи жито от пазара и го смели", "mini", {"op": "melene", "вид": "мелене", "име": "Воденицата"})
            return "Воденицата: донеси жито (сее се лете и наесен)"
        if роля in пек.get("пекари", []) and self._до_точка(аз, "пекарна", 100):
            б = self.пекарна
            if б.get("festive") and not б.get("festive_done"):
                return ("E = опечи %s за празника! (брашно %d)" % (б["festive"], б.get("flour", 0)), "mini",
                        {"op": "furna_praznichna", "вид": "фурна", "име": "Фурната - %s" % б["festive"],
                         "настр": {"празничен": б["festive"]}})
            return ("E = печи хляб (брашно %d, хляб %d)" % (б.get("flour", 0), б.get("bread", 0)), "mini",
                    {"op": "furna", "вид": "фурна", "име": "Фурната"})
        if self.моя_карта == "gora":
            места = self.карти.get("gora", {}).get("точки", {}).get("рекичка", [])
        elif self.моя_карта == "selo":
            места = self._инфо().get("кейове", [])
        else:
            места = []
        for к in места:
            if self._близо(аз, к, 70):
                р = self.риболов
                if self.мое_id not in р.get("rods", []):
                    return "E = купи въдица (%d лв) - риболов може да учи всеки" % self.риба_данни2.get("въдица_цена", 10)
                ключ = "%s:%d,%d" % (self.моя_карта, к[0], к[1])
                if р.get("caught", {}).get(ключ, 0) >= self.риба_данни2.get("улов_на_кей", 4):
                    return "Тук рибата днес свърши - пробвай другото място"
                ниво = (self.мои_умения().get("риболов") or [1])[0] if hasattr(self, "мои_умения") else 1
                всички = р.get("now_stream" if self.моя_карта == "gora" else "now", {})
                сега = {и: д for и, д in всички.items() if д.get("ниво", 1) <= ниво}
                if not сега:
                    по_трудни = [и for и in всички if и not in сега]
                    return "Сега нищо не кълве" + (" за теб (%s - от по-високо ниво)" % ", ".join(по_трудни) if по_трудни else "")
                имена = list(сега)
                риба = random.choices(имена, weights=[сега[и].get("шанс", 1) for и in имена])[0]
                return ("E = хвърли въдицата (%s)" % ", ".join(имена), "mini",
                        {"op": "ribolov", "вид": "риболов", "име": "Риболов",
                         "настр": {"риба": риба, "сила": сега[риба].get("сила", 0.5), "лед": р.get("frozen")}})
        return None

    # ---------- снегът по земята ----------
    def _сняг_плочка(self, ниво):
        ниво = round(ниво * 4) / 4.0
        if ниво not in self._сняг_плочки:
            s = pygame.Surface((64, 64), pygame.SRCALPHA)
            сл = random.Random(7)
            for _ in range(int(220 * ниво)):
                x, y = сл.randrange(64), сл.randrange(64)
                r = сл.randint(2, 5)
                pygame.draw.circle(s, (246, 250, 255, 230), (x, y), r)
            if ниво >= 0.75:
                над = pygame.Surface((64, 64), pygame.SRCALPHA)
                над.fill((240, 246, 255, 120))
                s.blit(над, (0, 0))
            self._сняг_плочки[ниво] = s
        return self._сняг_плочки[ниво]

    def _под_ново(self, кам_x, кам_y, ш, в):
        сняг = self.природа.get("snow", 0)
        if self.моя_карта != "selo" or сняг < 0.1:
            return []
        к = self._сняг_плочка(сняг)
        под = []
        for y in range(max(0, кам_y // 64), min(self.карта["height"], (кам_y + в) // 64 + 1)):
            if y >= 25:                                            # реката
                continue
            for x in range(max(0, кам_x // 64), min(self.карта["width"], (кам_x + ш) // 64 + 1)):
                под.append((к, x * 64, y * 64, False))
        return под

    # ---------- пожар, течове, табелки ----------
    def _нарисувай_ново2(self, екран, кам_x, кам_y):
        ш, в = екран.get_size()
        t = time.time()
        пр = self.природа
        ред = []
        if пр.get("snow", 0) >= 0.1:
            ред.append("Сняг: %d%% (по-малко гости - чистете площада)" % (пр["snow"] * 100))
        if пр.get("leaks"):
            ред.append("Покривът на кръчмата капе на %d места!" % len(пр["leaks"]))
        if ред:
            т = self.малък.render("   ".join(ред), True, (200, 230, 255))
            екран.blit(т, (10, 118))
        if пр.get("fire"):
            т = self.шрифт.render("ПОЖАР! Кофа вода от кладенеца! (огънят: %d%%)" % (пр["fire"]["сила"] * 100), True, (255, 90, 60))
            екран.blit(т, (ш // 2 - т.get_width() // 2, 140))
        if self.моя_карта == "selo" and пр.get("fire"):
            ж = пр["fire"]
            сила = max(0.1, ж["сила"])
            x0, y1 = ж["x"] * 64 - кам_x, (ж["y"] + ж["h"]) * 64 - кам_y
            ширина = ж["w"] * 64
            for и in range(int(6 + ж["w"] * 4)):
                x = x0 + 10 + (и * 53) % max(1, ширина - 20)
                h = int((40 + 90 * сила) * (0.7 + 0.3 * math.sin(t * 9 + и * 1.7)))
                y = y1 - 40 - (и * 37) % int(60 + 60 * ж["h"])
                pygame.draw.polygon(екран, (240, 90, 30), [(x - 14, y), (x, y - h), (x + 14, y)])
                pygame.draw.polygon(екран, (255, 200, 60), [(x - 7, y), (x, y - h * 0.6), (x + 7, y)])
            for и in range(5):
                r = int(18 + 10 * и + 6 * math.sin(t * 2 + и))
                дим = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(дим, (60, 60, 64, 90), (r, r), r)
                екран.blit(дим, (x0 + ширина // 2 - r + int(20 * math.sin(t + и)), y1 - 200 - и * 40 - r))
        if self.моя_карта == "krachma":
            for (x, y) in пр.get("leaks", []):
                фаза = (t * 1.5 + x * 0.01) % 1.0
                pygame.draw.ellipse(екран, (120, 160, 210), (x - 18 - кам_x, y + 30 - кам_y, 36, 10))   # локвата
                pygame.draw.ellipse(екран, (160, 200, 240), (x - 4 - кам_x, int(y - 60 + фаза * 90) - кам_y, 6, 9))
        if self.моя_карта != "selo":
            return
        инфо = self._инфо()

        def табела(клетка, текст, нагоре=40, цвят=(255, 250, 220)):
            т = self.малък.render(текст, True, цвят)
            x, y = клетка[0] * 64 + 32 - кам_x - т.get_width() // 2, клетка[1] * 64 - нагоре - кам_y
            фон = pygame.Surface((т.get_width() + 8, т.get_height() + 2), pygame.SRCALPHA)
            фон.fill((0, 0, 0, 120))
            екран.blit(фон, (x - 4, y - 1))
            екран.blit(т, (x, y))

        глад = self.животни.get("hunger", {})
        for кои, точка in ТОЧКИ_Ж.items():
            if глад.get(кои, 0) >= 0.6 and инфо.get(точка):
                табела(инфо[точка], "%s гладни!" % ИМЕНА_Ж[кои] if кои != "куче" else "Шаро е гладен!", 130, (255, 190, 140))
        if self.животни.get("shear") and инфо.get("кошара"):
            табела(инфо["кошара"], "стригане!", 150)
        if инфо.get("пекарна") and self.пекарна:
            табела(инфо["пекарна"], "хляб: %d  брашно: %d" % (self.пекарна.get("bread", 0), self.пекарна.get("flour", 0)), 220)
