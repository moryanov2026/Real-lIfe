# Играта (клиентът) за шивачницата, кметството, училището и дърводелницата (28.11.2026).
# main.Игра го наследява: подсказките "E = ...", Tab (кандидат / изделие), пъновете, строежите.
import json
import math
import os
import random

import pygame

import tiles

ДНИ = ("понеделник", "вторник", "сряда", "четвъртък", "петък", "събота", "неделя")


def _данни(име):
    try:
        with open(os.path.join(tiles.ПАПКА, "data", име), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


class Ново3КлиентМиксин:
    def _ново3_начало(self):
        self.шивачница, self.кметство, self.училище, self.дърводелница = {}, {}, {}, {}
        self.шив_данни3 = _данни("shivachnitsa.json")
        self.кмет_данни3 = _данни("kmetstvo.json")
        self.уч_данни3 = _данни("uchilishte.json")
        self.дърв_данни3 = _данни("darvodelnitsa.json")
        self.глас_и = 0
        self.шив_и = 0                            # Tab: коя дреха / кой цвят на шубата в шивачницата
        self.изделие_и = 0
        self._пънове = self._строежи = None

    def _ново3_състояние(self, с):
        self.шивачница = с.get("tailor", self.шивачница)
        self.кметство = с.get("townhall", self.кметство)
        self.училище = с.get("school", self.училище)
        self.дърводелница = с.get("carpenter", self.дърводелница)
        село = self.карти.get("selo")
        if not село:
            return
        пънове = tuple(tuple(к) for к in self.дърводелница.get("stumps", []))
        if пънове != self._пънове:                                   # отсечените борове са пънове
            self._пънове = пънове
            for о in село["objects"]:
                if о["name"].startswith("bor"):
                    о["name"] = "bor_pan" if (о["x"], о["y"] + 1) in пънове else "bor"
        построени = tuple(self.кметство.get("built", []))
        if построени != self._строежи and self.кметство:             # непостроените проекти: табела "строеж"
            self._строежи = построени
            проекти = self._инфо().get("проекти", {})
            for о in село["objects"]:
                for пр_id, места in проекти.items():
                    if [о["x"], о["y"]] in места:
                        if пр_id in построени:
                            о["name"] = пр_id
                        else:
                            о["name"] = "stroezh2" if пр_id == "peyka" else "stroezh"

    def _шив_избор(self, ш):
        """Какво мога да поръчам в шивачницата: [(вид, цвят)]; шубата - по веднъж за всеки цвят."""
        имам = ш.get("have", {}).get(self.мое_id, [])
        поръчани = [п["вид"] for п in ш.get("orders", []) if п["кой"] == self.мое_id]
        избор = []
        for в, д in self.шив_данни3.get("носии", {}).items():
            if в in имам or в in поръчани:
                continue
            if д.get("цветна"):
                избор += [(в, ц) for ц in self.шив_данни3.get("цветове", {"сива": None})]
            else:
                избор.append((в, ""))
        return избор

    def изделия3(self):
        return list(self.дърв_данни3.get("изделия", {}))

    def tab_ново(self):
        """Tab: друг кандидат (изборите) или друго изделие (дърводелецът). True = обработено."""
        роля = self.моя_роля()
        аз = self.персони.get(self.мое_id)
        if not аз:
            return False
        if hasattr(self, "tab_гора") and self.tab_гора():
            return True
        if hasattr(self, "tab_стъкло") and self.tab_стъкло():
            return True
        if self.кметство.get("election") and self._до_точка(аз, "кметство", 100):
            к = self.кметство.get("candidates", [])
            if к:
                self.глас_и = (self.глас_и + 1) % len(к)
                return True
        if self._до_точка(аз, "шивачница", 100) and роля not in self.шив_данни3.get("шият", []):
            if len(self._шив_избор(self.шивачница)) > 1:
                self.шив_и += 1
                return True
        if роля in self.дърв_данни3.get("правят", []):
            self.изделие_и = (self.изделие_и + 1) % max(1, len(self.изделия3()))
            return True
        return False

    def _нови3_e(self, аз, роля):
        if self.моя_карта != "selo" and not self.моя_карта.startswith("v_"):   # и в работилниците отвътре
            return None
        ш = self.шивачница
        if self._до_точка(аз, "шивачница", 100):
            if роля in self.шив_данни3.get("шият", []):
                if not ш.get("orders"):
                    return "Няма поръчки за шиене (вълна: %d)" % ш.get("wool", 0)
                пор = ш["orders"][0]
                име = "чеиз за булката" if пор["вид"] == "чеиз" else self.шив_данни3["носии"][пор["вид"]]["име"]
                return ("E = уший %s (вълна: %d)" % (име, ш.get("wool", 0)), "mini", {"op": "shiene", "вид": "шиене", "име": "Шиене: " + име})
            избор = self._шив_избор(ш)
            if избор:
                вид, цвят = избор[self.шив_и % len(избор)]
                д = self.шив_данни3["носии"][вид]
                име = д["име"] + (" (%s)" % цвят if цвят else "")
                оп = "shiv:poruchai:%s" % вид + (":%s" % цвят if цвят else "")
                return ("E = поръчай %s (%d лв)%s" % (име, д["цена"], "   Tab = друго" if len(избор) > 1 else ""),
                        "send", {"t": "mini", "op": оп, "quality": 1})
            поръчани = [п["вид"] for п in ш.get("orders", []) if п["кой"] == self.мое_id]
            return "Шивачката шие твоята носия" if поръчани else "Имаш всички носии"
        к = self.кметство
        if self._до_точка(аз, "кметство", 100):
            if к.get("election"):
                кандидати = к.get("candidates", [])
                if self.мое_id in к.get("voted", []):
                    return "Ти гласува. Резултатите - в 18:00"
                if кандидати:
                    за = кандидати[self.глас_и % len(кандидати)]
                    име = self.описания.get(за, {}).get("name", за)
                    return ("E = гласувай за %s   (Tab = друг кандидат)" % име, "send",
                            {"t": "mini", "op": "glasuvai", "quality": 1, "extra": {"за": за}})
            if к.get("campaign") and self.мое_id != к.get("mayor") and self.мое_id not in к.get("candidates", []):
                return "E = кандидатирай се за кмет"
            if self.мое_id == к.get("mayor"):
                брой = len(getattr(self, "папка_кл", {}).get("docs", []))
                return ("E = папката на кмета (%s)   T = турнирите" % ("%d документа чакат подпис" % брой if брой else "няма нови документи"),
                        "papka", None)
            пр = к.get("project")
            if пр:
                return "E = дари %d лв за „%s“ (%d/%d)" % (self.кмет_данни3.get("дарение", 10), пр["name"], к.get("fund", 0), пр["goal"])
            return "Всички проекти на селото са построени!"
        у = self.училище
        if роля in ("учител", "ученик", "директор") and self._до_точка(аз, "училище", 140):
            return self._училище_e(аз, роля, у)
        д = self.дърводелница
        if роля in self.дърв_данни3.get("секат", []) and self.моя_карта == "selo":
            for т in self._инфо().get("гора", []):
                if self._близо(аз, т, 70):
                    if [т[0], т[1]] in д.get("stumps", []):
                        return "Пън - борът ще порасне пак"
                    return ("E = отсечи бора", "mini", {"op": "sechene", "вид": "сечене", "име": "Сечене"})
        if роля in self.дърв_данни3.get("правят", []) and self._до_точка(аз, "дърводелница", 100):
            изделия = self.изделия3()
            if not изделия:
                return None
            к = изделия[self.изделие_и % len(изделия)]
            и = self.дърв_данни3["изделия"][к]
            return ("E = направи %s (%d дърва, има %d)   Tab = друго" % (и["име"], и["дърва"], д.get("wood", 0)), "mini",
                    {"op": "dyrvo:" + к, "вид": "рендосване", "име": "Дърводелство", "настр": {"изделие": и["име"]}})
        return None

    def _въпроси_за(self, предмет, брой):
        клас = self.училище.get("classes", {}).get(self.мое_id)
        всички = self.уч_данни3.get("въпроси", {}).get(предмет, [])
        за_класа = [в for в in всички if not клас or not в.get("класове") or в["класове"][0] <= клас <= в["класове"][1]]
        избор = за_класа or всички
        return random.sample(избор, min(брой, len(избор))), клас

    def _училище_e(self, аз, роля, у):
        """Подсказките в училището: учителят води часа и проверява тетрадки, ученикът отговаря / пише
        контролно / краснопис, директорът - дневник, дипломи, тебешир, разписание."""
        час = у.get("period")
        предмет = у.get("subject", "смятане")
        if роля == "директор":
            if not у.get("school_day"):
                return "Днес няма училище"
            if not у.get("diary"):
                деца = [self.описания.get(пид, {}).get("name", пид) for пид in у.get("classes", {})]
                return ("E = попълни дневника", "mini", {"op": "dnevnik", "вид": "дневник", "име": "Дневникът", "настр": {"деца": деца}})
            if у.get("unsigned"):
                return ("E = подпечатай дипломите (%d)" % у["unsigned"], "mini",
                        {"op": "diplomi", "вид": "печат", "име": "Дипломите", "настр": {"брой": у["unsigned"]}})
            if у.get("chalk", 0) < 6:
                return ("E = поръчай тебешир (има %d)" % у.get("chalk", 0), "send", {"t": "mini", "op": "tebeshir", "quality": 1})
            if not у.get("timetable_done"):
                return ("E = направи разписанието за седмицата", "mini",
                        {"op": "razpisanie", "вид": "разписание", "име": "Разписанието", "настр": {"седмично": у.get("weekly", {})}})
            return "В училището всичко е наред (тебешир: %d%s)" % (у.get("chalk", 0), ", студено!" if у.get("cold") else "")
        if роля == "учител":
            мои = у.get("teachers", {}).get(self.мое_id, [])
            if у.get("lesson") and час is not None:
                if у.get("teacher") and у["teacher"] != self.мое_id:
                    водещ = self.описания.get(у["teacher"], {}).get("name", "друг учител")
                    return "Сега е %s - води го %s. Твоите предмети: %s" % (предмет, водещ, ", ".join(мои) or "-")
                if у.get("done"):
                    return "Този час е изнесен - чакай звънеца"
                return ("E = води часа по %s" % предмет, "mini", {"op": "urok", "вид": "клас", "име": "Час по %s" % предмет,
                                                                  "настр": {"предмет": предмет}})
            if у.get("school_day") and 13 * 60 <= self.минути < 17 * 60:
                if self.мое_id in у.get("checked", []):
                    return "Днес провери тетрадките. Утре - пак часове!"
                пр = (мои or [предмет])[0]
                return ("E = провери тетрадките по %s" % пр, "mini", {"op": "tetradki", "вид": "тетрадки", "име": "Тетрадките",
                                                                      "настр": {"предмет": пр}})
            if у.get("lesson"):
                return "Междучасие - следващият час е %s" % предмет
            return "Часовете са в делник от 8 до 13 ч., тетрадките - до 17 ч."
        if not у.get("lesson"):
            return "Уроците са в делник от 8 до 13 ч."
        if час is None:
            return "Междучасие - следващият час е %s" % предмет
        if self.мое_id in у.get("answered", []):
            return "Отговаря този час. Оценките са в Книгата (H, Училище)"
        if у.get("test_day"):
            въпроси, клас = self._въпроси_за(предмет, 8)
            return ("E = пиши контролно по %s" % предмет, "mini", {"op": "kontrolno", "вид": "контролно", "име": "Контролно",
                                                                    "настр": {"въпроси": въпроси, "предмет": предмет}})
        клас = у.get("classes", {}).get(self.мое_id)
        if предмет == "правопис" and клас and клас <= 4:
            return ("E = пиши краснопис", "mini", {"op": "krasnopis", "вид": "краснопис", "име": "Краснопис"})
        въпроси, клас = self._въпроси_за(предмет, 6)
        return ("E = отговаряй на урок по %s%s" % (предмет, (" (%d клас)" % клас) if клас else ""), "mini",
                {"op": "urok", "вид": "урок", "име": "Урок по %s" % предмет, "настр": {"въпроси": въпроси, "предмет": предмет}})

    def _нарисувай_ново3(self, екран, кам_x, кам_y):
        if self.моя_карта != "selo":
            return
        инфо = self._инфо()

        def табела(клетка, текст, нагоре=40, цвят=(255, 250, 220)):
            self.табела_свят(клетка, текст, нагоре, цвят)   # закачена за света (main.py)

        к = self.кметство
        if инфо.get("кметство") and к.get("project"):
            табела(инфо["кметство"], "%s: %d/%d лв" % (к["project"]["name"], к.get("fund", 0), к["project"]["goal"]), 200)
        if инфо.get("кметство") and к.get("election"):
            табела(инфо["кметство"], "ИЗБОРИ ДНЕС!", 222, (255, 200, 120))
        у = self.училище
        if инфо.get("училище") and у:                      # табелата: какъв час е сега
            if у.get("lesson") and у.get("period") is not None:
                текст = "%d. час: %s (%d ученици)" % (у["period"] + 1, у.get("subject", ""), len(у.get("classes", {})))
            elif у.get("lesson"):
                текст = "междучасие - следва %s" % у.get("subject", "")
            else:
                текст = "Училище - часовете са в делник 8-13 ч."
            табела(инфо["училище"], текст, 200)
        if инфо.get("дърводелница") and self.дърводелница:
            табела(инфо["дърводелница"], "дърва: %d" % self.дърводелница.get("wood", 0), 150)
        if инфо.get("шивачница") and self.шивачница.get("orders"):
            табела(инфо["шивачница"], "поръчки: %d" % len(self.шивачница["orders"]), 200)
