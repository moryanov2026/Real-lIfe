# Покривките (05.12.2026): тъкат се на стан (в шивачницата - шивачката, у дома - всеки), цветът се избира
# при тъкането. Покривката е в торбата ("pokrivka:<цвят>"); E до маса за хранене я слага или маха.
# Гостите на маса с чиста покривка са по-доволни; след няколко ястия се цапа и се пере (у дома или на
# кладенеца; в кръчмата чистачът ги пере вечер). Данните са в data/pokrivki.json. Част от света (world.Свят).
import json
import math
import os

import tiles

ПЪТ = os.path.join(tiles.ПАПКА, "data", "pokrivki.json")
ЧИСТА, МРЪСНА = "pokrivka", "pokrivka_mrasna"


class ПокривкиМиксин:
    def _покривки_начало(self):
        try:
            with open(ПЪТ, encoding="utf-8") as f:
                self.покр_д = json.load(f)
        except (OSError, ValueError):
            self.покр_д = {}
        self.покривки = {}        # "карта:x,y" -> {"ц": цвят, "м": колко ястия е сервирано на нея}

    # ---------- помощни ----------
    def цветове_покривка(self):
        return list(self.покр_д.get("цветове", {"сива": None}))

    def _обекти_на(self, карта):
        return (self._на_карта(карта)[0] or {}).get("objects", [])

    def _маси_за_хранене(self, карта):
        маси = []
        for о in self._обекти_на(карта):
            if о["name"] in self.покр_д.get("маси", ()):
                д = self.плочки.get(о["name"], {"w": 1, "h": 1})
                маси.append(("%s:%d,%d" % (карта, о["x"], о["y"]),
                             (о["x"] + д["w"] / 2.0) * 64, (о["y"] + д["h"] / 2.0) * 64))
        return маси

    def маса_до(self, п, разстояние=110):
        маси = [(math.hypot(x - п.x, y - п.y), к) for к, x, y in self._маси_за_хранене(п.карта)]
        маси = [м for м in маси if м[0] <= разстояние]
        return min(маси)[1] if маси else None

    def _стан_до(self, п, разстояние=100):
        for о in self._обекти_на(п.карта):
            if о["name"] in self.покр_д.get("станове", ("stan",)):
                д = self.плочки.get(о["name"], {"w": 1, "h": 1})
                if math.hypot((о["x"] + д["w"] / 2.0) * 64 - п.x, (о["y"] + д["h"] / 2.0) * 64 - п.y) <= разстояние:
                    return True
        return False

    def _у_дома(self, п):
        к = self.вътре.get(п.карта) if hasattr(self, "вътре") else None
        дом = к[0].get("дом") if к else None
        return bool(дом and (дом == п.id or дом == self.живот.get(п.id, {}).get("съпруг")))

    def _в_шивачницата(self, п):
        return п.карта == "v_shivachnitsa" or (hasattr(self, "до_точка") and п.карта == "selo"
                                                and self.до_точка(п, "шивачница", 100))

    def мръсна(self, ключ):
        п = self.покривки.get(ключ)
        return bool(п) and п["м"] >= self.покр_д.get("мръсна_след", 8)

    # ---------- тъкане ----------
    def може_да_тъче(self, п):
        """Къде тъче: на стан у дома (всеки) или в шивачницата (шивачката)."""
        if not self._стан_до(п):
            return None
        if self._в_шивачницата(п):
            return "шивачница" if п.роля in getattr(self, "шив_данни", {}).get("шият", ["шивачка"]) else None
        return "дом" if self._у_дома(п) else None

    def изтъчи(self, п, цвят, качество):
        къде = self.може_да_тъче(п)
        if къде is None:
            return False, "Тъче се на стан - у дома или (шивачката) в шивачницата"
        if цвят not in self.цветове_покривка():
            цвят = self.цветове_покривка()[0]
        нужна = self.покр_д.get("вълна", 2)
        if къде == "шивачница":
            if getattr(self, "шив_вълна", 0) < нужна:
                return False, "Няма вълна (трябват %d) - купува се сутрин от пазара" % нужна
        elif self.брой_в_торбата(п, "valna") < нужна:
            return False, "Трябват %d вълна в торбата (от пазара)" % нужна
        if качество < 0.3:
            return False, "Нишките се оплетоха - опитай пак"
        if not self.място_в_торбата(п, ЧИСТА + ":" + цвят):
            return False, "Торбата е пълна"
        if къде == "шивачница":
            self.шив_вълна -= нужна
        else:
            self.вземи_от_торбата(п, "valna", нужна)
        self.дай_в_торбата(п, ЧИСТА + ":" + цвят, 1, качество)
        if hasattr(self, "брой"):
            self.брой("покривки")
        return True, "Изтъка %s покривка (в торбата) - сложи я на маса" % цвят

    # ---------- слагане и махане ----------
    def покривка_e(self, п):
        """E до маса за хранене: слага покривка от торбата или маха тази на масата. None = не е до маса."""
        маса = self.маса_до(п)
        if маса is None:
            return None
        if п.карта == "krachma" and п.роля not in self.покр_д.get("кръчма_слагат", ()):
            return None
        if маса in self.покривки:
            стара = self.покривки[маса]
            ключ = (МРЪСНА if self.мръсна(маса) else ЧИСТА) + ":" + стара["ц"]
            if not self.място_в_торбата(п, ключ):
                return False, "Торбата е пълна"
            del self.покривки[маса]
            self.дай_в_торбата(п, ключ, 1)
            return True, "Махна покривката (%s) - в торбата е" % ("мръсна - изпери я" if ключ.startswith(МРЪСНА) else "чиста")
        н = next((н for н in п.инвентар if str(н[0]).startswith(ЧИСТА + ":")), None)
        if н is None:
            return None
        цвят = н[0].split(":", 1)[1]
        self.вземи_от_торбата(п, н[0], 1)
        self.покривки[маса] = {"ц": цвят, "м": 0}
        return True, "Постла %s покривка на масата" % цвят

    def изпери(self, п):
        мръсни = [н[0] for н in п.инвентар if str(н[0]).startswith(МРЪСНА + ":")]
        if not мръсни:
            return False, "Нямаш мръсна покривка"
        if not (self._у_дома(п) or (hasattr(self, "до_точка") and п.карта == "selo" and self.до_точка(п, "кладенец", 110))):
            return False, "Покривките се перат у дома или на кладенеца"
        for к in мръсни:
            брой = self.брой_в_торбата(п, к)
            self.вземи_от_торбата(п, к, брой)
            self.дай_в_торбата(п, ЧИСТА + ":" + к.split(":", 1)[1], брой)
        return True, "Изпра покривките"

    # ---------- гостите ----------
    def покривка_бонус(self, г):
        """Сервира се на гост: на маса с чиста покривка е по-доволен; покривката се цапа малко по малко."""
        маса = self.маса_до(г)
        if маса is None or маса not in self.покривки:
            return 0.0
        чиста = not self.мръсна(маса)
        self.покривки[маса]["м"] += 1
        return self.покр_д.get("бонус", 0.07) if чиста else -self.покр_д.get("мръсна_минус", 0.03)

    # ---------- нощта: чистачът пере, шивачката тъче за кръчмата ----------
    def _покривки_нощ(self):
        чистач = next((п for п in self.персони.values() if п.роля == "чистач"), None)
        if чистач is None or чистач.контролер is None:            # NPC чистачът изпира мръсните в кръчмата
            for к, в in self.покривки.items():
                if к.startswith("krachma:") and self.мръсна(к):
                    в["м"] = 0
        ш = self.шивачка() if hasattr(self, "шивачка") else None
        соб = self.собственик() if hasattr(self, "собственик") else None
        if ш is None or ш.контролер is not None or соб is None:
            return
        голи = [к for к, _, _ in self._маси_за_хранене("krachma") if к not in self.покривки]
        цена = self.покр_д.get("цена", 18)
        нужна = self.покр_д.get("вълна", 2)
        if голи and соб.пари >= цена and getattr(self, "шив_вълна", 0) >= нужна \
                and self.случаен.random() < self.покр_д.get("npc_шанс", 0.5):
            self.шив_вълна -= нужна
            соб.пари -= цена
            ш.пари += цена
            цвят = self.случаен.choice(self.цветове_покривка())
            self.покривки[голи[0]] = {"ц": цвят, "м": 0}
            self.обявления.append("Шивачката изтъка %s покривка за кръчмата." % цвят)

    # ---------- мрежата и записа ----------
    def _покривки_обвий(self):
        мини = self.мини_клиент

        def мини_п(клиент, оп, качество=0.6, доп=None, _о=мини):
            if isinstance(оп, str) and оп.startswith("pokr:"):
                п = next((п for п in self.персони.values() if п.контролер == клиент), None)
                if п is None:
                    return False, ""
                if оп.startswith("pokr:tkane:"):
                    try:
                        к = max(0.0, min(1.0, float(качество)))
                    except (TypeError, ValueError):
                        к = 0.5
                    return self.изтъчи(п, оп[11:], к)
                if оп == "pokr:e":
                    return self.покривка_e(п) or (False, "Застани до маса за хранене")
                if оп == "pokr:peri":
                    return self.изпери(п)
                return False, ""
            return _о(клиент, оп, качество, доп)
        self.мини_клиент = мини_п

    def покривки_за_клиента(self):
        return {к: [в["ц"], 1 if self.мръсна(к) else 0] for к, в in self.покривки.items()}

    def покривки_запис(self):
        return self.покривки

    def покривки_зареди(self, д):
        self.покривки = {к: {"ц": в.get("ц", "сива"), "м": int(в.get("м", 0))} for к, в in (д or {}).items()
                         if isinstance(в, dict)}

    def покривка_име(self, предмет):
        if not isinstance(предмет, str) or ":" not in предмет:
            return None
        осн, цвят = предмет.split(":", 1)
        if осн == ЧИСТА:
            return "Покривка (%s)" % цвят
        if осн == МРЪСНА:
            return "Мръсна покривка (%s)" % цвят
        return None
