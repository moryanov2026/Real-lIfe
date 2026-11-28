# Риболовът на реката (част от света - world.Свят го наследява). Данните са в data/riba.json.
# Кейовете са долу в селото. Въдицата се купува веднъж. Мини игра Риболов (gotvene3.py).
import json
import math
import os

import tiles

ПЪТ = os.path.join(tiles.ПАПКА, "data", "riba.json")


class РиболовМиксин:
    def _риболов_начало(self):
        try:
            with open(ПЪТ, encoding="utf-8") as f:
                self.риба_данни = json.load(f)
        except (OSError, ValueError):
            self.риба_данни = {"риби": {}}
        self.въдици = [п.id for п in self.персони.values() if п.роля == "рибар"]   # кой има въдица (id)
        self.рибар_работа = 0
        self.улов_днес = {}                       # "x,y" на кея -> колко риби днес

    def риби_сега(self, място=None, п=None):
        """Кои риби кълват сега (сезон, час, място: река / рекичка; и нивото на рибаря)."""
        сезон, час = self.сезон(), self.минути // 60
        ниво = self.ниво(п, "риболов") if п is not None and hasattr(self, "ниво") else 100
        return [и for и, р in self.риба_данни.get("риби", {}).items()
                if сезон in р.get("сезони", []) and any(от <= час < до for от, до in р.get("часове", []))
                and (място is None or място in р.get("места", ["река"])) and р.get("ниво", 1) <= ниво]

    def място_риболов(self, п):
        """"река" (кейовете в селото), "рекичка" (в гората) или None."""
        if п.карта == "gora":
            return "рекичка" if self.кей_до(п) else None
        return "река" if self.кей_до(п) else None

    def кей_до(self, п):
        if п.карта == "gora":
            точки = getattr(self, "вътре", {}).get("gora", ({},))[0].get("точки", {}).get("рекичка", [])
        elif п.карта == "selo":
            точки = self.село_инфо.get("кейове", [])
        else:
            return None
        for к in точки:
            ц = self.център(tuple(к))
            if math.hypot(ц[0] - п.x, ц[1] - п.y) <= 70:
                return к
        return None

    def купи_въдица(self, п):
        цена = self.риба_данни.get("въдица_цена", 10)
        if п.пари < цена:
            return False, "Въдицата струва %d лв" % цена
        п.пари -= цена
        self.въдици.append(п.id)
        return True, "Купи въдица (%d лв). E = хвърли въдицата!" % цена

    def улови(self, п, риба, качество):
        к = self.кей_до(п)
        if к is None:
            return False, "Иди на кея"
        if п.id not in self.въдици:
            return False, "Нямаш въдица"
        ключ = "%s:%d,%d" % (п.карта, к[0], к[1])
        if self.улов_днес.get(ключ, 0) >= self.риба_данни.get("улов_на_кей", 4):
            return False, "Тук рибата днес свърши - пробвай другото място"
        сега = self.риби_сега(self.място_риболов(п), п)
        if риба not in сега:
            if not сега:
                return False, "Сега тук нищо не кълве"
            риба = self.случаен.choices(сега, weights=[self.риба_данни["риби"][и].get("шанс", 1) for и in сега])[0]
        р = self.риба_данни["риби"][риба]
        if качество < 0.4:
            return False, "%s се откъсна и избяга!" % риба.capitalize()
        self.улов_днес[ключ] = self.улов_днес.get(ключ, 0) + 1
        if self.риба_данни["риби"][риба].get("ниво", 1) >= 12 and п.контролер is not None:
            self.обявления.append("%s улови %s! (%s)" % (п.име, риба, self.риба_данни["риби"][риба].get("текст", "")))
        порции = max(1, int(round(р.get("порции", 1) * (0.7 + 0.5 * качество))))
        self.склад["riba"] = self.склад.get("riba", 0) + порции
        if hasattr(self, "брой"):
            self.брой("риби")
            self.брой("риба_" + риба)
        if п.роля in self.риба_данни.get("персонал", []):
            return True, "Улови %s! +%d риба в склада на кръчмата" % (риба, порции)
        сума = max(1, int(round(порции * self.цена_единица("riba") * self.риба_данни.get("изкупува", 0.8))))
        с = self.собственик()
        if с and с is not п:
            с.пари -= сума
        п.пари += сума
        return True, "Улови %s! Кръчмата я купи за %d лв" % (риба, сума)

    def _риболов_действие(self, п):
        к = self.кей_до(п)
        if к is None:
            return None
        if п.id not in self.въдици:
            return self.купи_въдица(п)
        if п.контролер is None:
            сега = self.риби_сега(self.място_риболов(п), п)
            return self.улови(п, сега[0], 0.6) if сега else (False, "Сега нищо не кълве")
        return None                                       # мини играта (играта я пуска)

    def риболов_клиент(self, п, качество, доп):
        return self.улови(п, str(доп.get("риба", "")), качество)

    def _риболов_нощ(self):
        self.улов_днес = {}

    def _риболов_минута(self):
        """Дядо Методи лови сам на кея, когато кълве."""
        р = next((п for п in self.персони.values() if п.роля == "рибар" and п.контролер is None), None)
        if р is None or not self.риби_сега("река", р):
            return
        self.рибар_работа += 1
        if self.рибар_работа >= self.риба_данни.get("рибар_на_минути", 45) and self.кей_до(р):
            self.рибар_работа = 0
            сега = self.риби_сега("река", р)
            риба = self.случаен.choices(сега, weights=[self.риба_данни["риби"][и].get("шанс", 1) for и in сега])[0]
            ok, текст = self.улови(р, риба, 0.7)
            if ok and self.риба_данни["риби"][риба].get("ниво", 1) >= 15:
                self.обявления.append("%s улови %s! Разказва го на всички в кръчмата." % (р.име, риба))

    def _npc_рибар(self, п, време):
        к = (self.село_инфо.get("кейове") or [None])[len(self.село_инфо.get("кейове", [])) // 2]
        if к is None:
            return False
        if self._иди(п, "selo", self.център(tuple(к)), време):
            п.върви, п.посока = False, "down"
        return True

    def риболов_за_клиента(self):
        return {"now": {и: self.риба_данни["риби"][и] for и in self.риби_сега("река")},
                "now_stream": {и: self.риба_данни["риби"][и] for и in self.риби_сега("рекичка")}, "rods": self.въдици,
                "caught": self.улов_днес, "frozen": self.сезон() == "зима"}

    def риболов_запис(self):
        return {"въдици": self.въдици, "улов": self.улов_днес}

    def риболов_зареди(self, д):
        self.въдици = [и for и in д.get("въдици", []) if и in self.персони]
        self.въдици += [п.id for п in self.персони.values() if п.роля == "рибар" and п.id not in self.въдици]
        self.улов_днес = д.get("улов", {})
