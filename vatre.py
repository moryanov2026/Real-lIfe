# Вътрешностите на къщите и работилниците (част от света - world.Свят ги наследява). 28.11.2026.
# Картите са data/maps/v_*.json (прави ги tools/make_vatreshnosti.py), списъкът - data/vatreshnosti.json.
# В работилницата E работи до "точката" отвътре (ковачница, пекарна...) точно както отпред.
# В къщата: E до леглото у дома = почивка (енергия); E при стопанина, когато е вкъщи = гостуване (приятелство).
import json
import math
import os

import tiles

ПЪТ = os.path.join(tiles.ПАПКА, "data", "vatreshnosti.json")
ПЛОЧКА = tiles.ПЛОЧКА


class ВътреМиксин:
    def _вътре_карти_начало(self):
        self.вътре = {}                               # име -> (карта, заети, препятствия)
        self.вътре_данни = {}
        self.гостувания = {}                          # кой: [ден, при кого...]
        if not self.село:
            return
        try:
            with open(ПЪТ, encoding="utf-8") as f:
                self.вътре_данни = json.load(f)
        except (OSError, ValueError):
            return
        for име in ("gora", "mina", "novo", "grobishte"):             # картите на открито извън селото (мината, Новият край)
            път = os.path.join(tiles.ПАПКА, "data", "maps", име + ".json")
            if os.path.exists(път):
                карта = tiles.зареди_карта(път)
                заети, преп = self._геометрия(карта)
                self.вътре[име] = (карта, заети, преп)
        for с in self.вътре_данни.get("сгради", []):
            път = os.path.join(tiles.ПАПКА, "data", "maps", с["карта"] + ".json")
            if os.path.exists(път):
                карта = tiles.зареди_карта(път)
                заети, преп = self._геометрия(карта)
                self.вътре[с["карта"]] = (карта, заети, преп)

    def точка_вътре(self, карта, ключ):
        """Клетката отвътре, където се работи (или None)."""
        к = self.вътре.get(карта)
        return к[0].get("точки", {}).get(ключ) if к else None

    def дом_на(self, карта):
        к = self.вътре.get(карта)
        return к[0].get("дом") if к else None

    def вътре_клиент(self, п, оп):
        """E в къщата: почивка в леглото у дома или гостуване при стопанина."""
        карта = self.вътре.get(п.карта)
        if not карта:
            return False, ""
        дом = карта[0].get("дом")
        if оп == "pochivka":
            if п.лежи:
                return self.стани_от_леглото(п)
            if дом != п.id:
                return False, "Това не е твоето легло"
            return self.легни(п)
        if оп == "gosti":
            стопанин = self.персони.get(дом) if дом else None
            if not стопанин or not стопанин.вкъщи:
                return False, "Стопанинът не е вкъщи"
            запис = self.гостувания.setdefault(п.id, [self.ден, []])
            if запис[0] != self.ден:
                запис[:] = [self.ден, []]
            if дом in запис[1]:
                return False, "Днес вече гостува на %s" % стопанин.име
            запис[1].append(дом)
            if hasattr(self, "приятел"):
                self.приятел(дом, self.вътре_данни.get("гости", 0.5))
            if hasattr(self, "брой"):
                self.брой("гостувания")
            return True, "%s те почерпи и си поговорихте (+приятелство)" % стопанин.име
        return False, ""

    # ---------- леглото: лягаш и енергията се връща, докато лежиш ----------
    def легни(self, п):
        """Ляга в най-близкото легло на картата си. Става с E, F или като тръгне."""
        if п.седи is not None or getattr(п, "кон", None):
            return False, "Първо стани / слез от коня"
        карта = self._на_карта(п.карта)[0]
        П = tiles.ПЛОЧКА
        легла = [о for о in карта.get("objects", []) if о["name"] == "leglo"]
        if not легла:
            return False, "Тук няма легло"
        о = min(легла, key=lambda о: math.hypot((о["x"] + 0.5) * П - п.x, (о["y"] + 1) * П - п.y))
        if math.hypot((о["x"] + 0.5) * П - п.x, (о["y"] + 1) * П - п.y) > 130:
            return False, "Иди до леглото"
        x, y = (о["x"] + 0.5) * П, (о["y"] + 2) * П - 14
        if any(д is not п and д.лежи and д.карта == п.карта and abs(д.x - x) < 5 and abs(д.y - y) < 5
               for д in self.персони.values()):
            return False, "В леглото вече лежи някой"
        п.лежи = (п.x, п.y)                      # откъде е легнал - там става
        п.x, п.y = x, y
        п.посока, п.върви, п.dx, п.dy = "down", False, 0.0, 0.0
        return True, "Легна си. Енергията се връща (E, F или ходене = ставаш)"

    def стани_от_леглото(self, п):
        if not п.лежи:
            return False, ""
        п.x, п.y = п.лежи
        п.лежи = None
        return True, "Стана от леглото (енергия %d)" % п.енергия

    def _вътре_обвий(self):
        мини = self.мини_клиент

        def мини_у(клиент, оп, качество=0.6, доп=None, _о=мини):
            if оп in ("pochivka", "gosti"):
                п = next((п for п in self.персони.values() if п.контролер == клиент), None)
                return self.вътре_клиент(п, оп) if п else (False, "")
            return _о(клиент, оп, качество, доп)
        self.мини_клиент = мини_у
