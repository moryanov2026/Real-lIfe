# Мината и кюлчетата (част от света - world.Свят ги наследява). 29.11.2026.
# Данните са в data/mina.json, тунелите - data/maps/mina.json ("жили": x, y, метал, галерия).
# Ковачът ходи сутрин в мината да копае руда, после я топи на кюлчета в ковачницата.
import json
import math
import os

import tiles

ПЪТ = os.path.join(tiles.ПАПКА, "data", "mina.json")


class МинаМиксин:
    def _мина_начало(self):
        try:
            with open(ПЪТ, encoding="utf-8") as f:
                self.мина_данни = json.load(f)
        except (OSError, ValueError):
            self.мина_данни = {"метали": {}, "кюлчета": {}}
        мина = getattr(self, "вътре", {}).get("mina")
        self.жили = [{"x": ж[0], "y": ж[1], "метал": ж[2], "изкопана": None} for ж in (мина[0].get("жили", []) if мина else [])]
        self.руди = {}                             # метал -> парчета (при ковача)
        self.кюлчета = {}                          # кюлче -> брой (за продан)
        self._мн_копае = 0.0

    def име_метал(self, м):
        return self.мина_данни.get("метали", {}).get(м, {}).get("име", м)

    def жила_готова(self, ж):
        return ж["изкопана"] is None or self.ден - ж["изкопана"] >= self.мина_данни.get("възстановява_дни", 4)

    def жила_до(self, п, разстояние=80):
        if п.карта != "mina":
            return None
        близки = []
        for ж in self.жили:
            ц = (ж["x"] * 64 + 32, ж["y"] * 64 + 32)
            р = math.hypot(ц[0] - п.x, ц[1] - (п.y - 24))
            if р <= разстояние:
                близки.append((р, id(ж), ж))
        return min(близки)[2] if близки else None

    def копай(self, п, качество):
        ж = self.жила_до(п)
        if ж is None:
            return False, "Няма жила наблизо"
        м = self.мина_данни["метали"][ж["метал"]]
        if not self.жила_готова(ж):
            return False, "Жилата е изкопана - ще се покаже пак след няколко дни"
        нужно = м.get("ниво", 1)
        if hasattr(self, "ниво") and self.ниво(п, "ковачество") < нужно:
            return False, "%s е твърде твърдо - трябва ковачество ниво %d (L)" % (м["име"], нужно)
        if качество < 0.25:
            return False, "Кирката се плъзна - нищо не изкопа"
        брой = 1 + int(round(max(0.0, min(1.0, качество)) * 2))
        ж["изкопана"] = self.ден
        self.руди[ж["метал"]] = self.руди.get(ж["метал"], 0) + брой
        if hasattr(self, "брой"):
            self.брой("руда", брой)
            if ж["метал"] == "zlato":
                self.брой("злато")
        if ж["метал"] in ("srebro", "zlato"):
            self.обявления.append("%s изкопа %s в мината!" % (п.име, м["име"].lower()))
        if п.роля == "ковач":
            return True, "Изкопа %d парчета %s" % (брой, м["име"].lower())
        к = next((х for х in self.персони.values() if х.роля == "ковач"), None)
        сума = брой * self.мина_данни.get("плаща", 2)
        if к and к.пари >= сума:
            к.пари -= сума
            п.пари += сума
            return True, "Изкопа %d парчета %s и ги даде на ковача (+%d лв)" % (брой, м["име"].lower(), сума)
        return True, "Изкопа %d парчета %s за ковача" % (брой, м["име"].lower())

    # ---------- топенето ----------
    def може_кюлче(self, ключ):
        к = self.мина_данни.get("кюлчета", {}).get(ключ)
        if not к:
            return False
        нужно = dict(к.get("руда", {}))
        нужно["vaglishta"] = нужно.get("vaglishta", 0) + к.get("въглища", 0)
        return all(self.руди.get(м, 0) >= н for м, н in нужно.items())

    def кюлче_сега(self):
        """Кое кюлче може да се направи (най-скъпото)."""
        може = [к for к in self.мина_данни.get("кюлчета", {}) if self.може_кюлче(к)]
        нужни = self.табло_нужни("кюлчета") if hasattr(self, "табло_нужни") else {}
        return max(може, key=lambda к: (нужни.get(к, 0) > self.кюлчета.get(к, 0), self.мина_данни["кюлчета"][к].get("цена", 7), к)) if може else None

    def претопи(self, п, ключ, качество):
        к = self.мина_данни.get("кюлчета", {}).get(ключ)
        if not к:
            return False, "Няма такова кюлче"
        if п.роля != "ковач":
            return False, "Топи ковачът"
        if not self.до_точка(п, "ковачница", 120):
            return False, "Иди в ковачницата"
        if not self.може_кюлче(ключ):
            return False, "Няма руда и въглища за %s" % к["име"].lower()
        for м, н in к.get("руда", {}).items():
            self.руди[м] -= н
        self.руди["vaglishta"] = self.руди.get("vaglishta", 0) - к.get("въглища", 0)
        if качество < 0.3:
            return False, "Рудата изстина преди да се разтопи - отиде на шлака"
        брой = 2 if качество >= 0.85 else 1
        if к.get("желязо"):
            self.ков_желязо = getattr(self, "ков_желязо", 0) + к["желязо"] * брой
            текст = "+%d желязо за ремонт" % (к["желязо"] * брой)
        else:
            self.кюлчета[ключ] = self.кюлчета.get(ключ, 0) + брой
            текст = "%d бр. за продан" % брой
        if hasattr(self, "брой"):
            self.брой("кюлчета", брой)
        return True, "Изля %s (%s)" % (к["име"].lower(), текст)

    def продай_кюлчета(self, п):
        if п.роля != "ковач" or not self.до_точка(п, "ковачница", 120):
            return False, "Кюлчетата ги продава ковачът в ковачницата"
        пази = self.табло_нужни("кюлчета") if hasattr(self, "табло_нужни") else {}   # поръчаните на таблото остават
        остават = {к: min(н, пази.get(к, 0)) for к, н in self.кюлчета.items() if пази.get(к, 0)}
        сума = sum(self.мина_данни["кюлчета"][к].get("цена", 0) * (н - остават.get(к, 0)) for к, н in self.кюлчета.items())
        if not сума:
            return False, "Няма кюлчета за продан" + (" (поръчаните са за таблото)" if остават else "")
        п.пари += сума
        бр = sum(self.кюлчета.values()) - sum(остават.values())
        self.кюлчета = остават
        return True, "Продаде %d кюлчета в града за %d лв" % (бр, сума)

    def _мина_обвий(self):
        мини = self.мини_клиент

        def мини_у(клиент, оп, качество=0.6, доп=None, _о=мини):
            if isinstance(оп, str) and (оп in ("kopane", "prodai_kyulcheta") or оп.startswith("topene:")):
                п = next((п for п in self.персони.values() if п.контролер == клиент), None)
                if п is None:
                    return False, ""
                try:
                    качество = max(0.0, min(1.0, float(качество)))
                except (TypeError, ValueError):
                    качество = 0.5
                if оп == "kopane":
                    return self.копай(п, качество)
                if оп == "prodai_kyulcheta":
                    return self.продай_кюлчета(п)
                return self.претопи(п, оп[7:], качество)
            return _о(клиент, оп, качество, доп)
        self.мини_клиент = мини_у

    # ---------- NPC ковачът ----------
    def _npc_ковач_мина(self, п, време):
        """Сутрин ковачът копае в мината (ако има готови жили), после топи. True = зает с това."""
        н = self.мина_данни.get("npc", {})
        if not getattr(self, "вътре", {}).get("mina"):
            return False
        ниво = self.ниво(п, "ковачество") if hasattr(self, "ниво") else 1
        if н.get("мина_от", 420) <= self.минути < н.get("мина_до", 600) and not self.празник():
            готови = [ж for ж in self.жили if self.жила_готова(ж)
                      and self.мина_данни["метали"][ж["метал"]].get("ниво", 1) <= ниво]
            if not готови:
                return False
            трябват_въглища = self.руди.get("vaglishta", 0) < 2           # без въглища не се топи
            ж = min(готови, key=lambda ж: (трябват_въглища and ж["метал"] != "vaglishta",
                                         math.hypot(ж["x"] * 64 - п.x, ж["y"] * 64 - п.y)))
            тунел = self.вътре["mina"][1]
            съседи = [(ж["x"] + dx, ж["y"] + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if (ж["x"] + dx, ж["y"] + dy) not in тунел]
            цел = self.център(съседи[0]) if съседи else self.център((ж["x"], ж["y"]))
            if self._иди(п, "mina", цел, време):
                п.върви = False
                self._мн_копае += време
                if self._мн_копае >= н.get("копае_след", 10):
                    self._мн_копае = 0.0
                    self.копай(п, 0.5 + ниво / 200.0)
            return True
        if self.минути in н.get("топи", []) and getattr(self, "_мн_топи", None) != (self.ден, self.минути):
            self._мн_топи = (self.ден, self.минути)
            ключ = self.кюлче_сега()
            if ключ and self.до_точка(п, "ковачница", 160):
                self.претопи(п, ключ, 0.55 + ниво / 200.0)
        if self.минути == н.get("продава_в", 1050) and self.кюлчета and getattr(self, "_мн_продал", None) != self.ден:
            self._мн_продал = self.ден
            if self.до_точка(п, "ковачница", 160):
                ok, текст = self.продай_кюлчета(п)
                if ok:
                    self.обявления.append("Майстор %s: %s." % (п.име.split()[-1], текст[0].lower() + текст[1:]))
        return False

    # ---------- за мрежата и записа ----------
    def мина_за_клиента(self):
        return {"veins": [[ж["x"], ж["y"], ж["метал"], 1 if self.жила_готова(ж) else 0] for ж in self.жили],
                "ore": self.руди, "ingots": self.кюлчета, "iron": getattr(self, "ков_желязо", 0)}

    def мина_запис(self):
        return {"изкопани": [ж["изкопана"] for ж in self.жили], "руди": self.руди, "кюлчета": self.кюлчета}

    def мина_зареди(self, д):
        for ж, и in zip(self.жили, д.get("изкопани", [])):
            ж["изкопана"] = и
        self.руди = д.get("руди", {})
        self.кюлчета = д.get("кюлчета", {})
