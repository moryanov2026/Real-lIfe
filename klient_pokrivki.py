# Клиентът: покривките по масите (рисуване, E, Tab = цвят при тъкането). Сървърът: pokrivki.py.
import json
import math
import os

import pygame

import render
import tiles

ЧИСТА, МРЪСНА = "pokrivka", "pokrivka_mrasna"


def _данни():
    try:
        with open(os.path.join(tiles.ПАПКА, "data", "pokrivki.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


class ПокривкиКлиентМиксин:
    def _покр_начало(self):
        self.покр_д = _данни()
        self.покривки_кл = {}
        self.покр_и = 0                  # Tab: кой цвят да изтъче
        self._покр_кеш = {}

    def _покр_цветове(self):
        return list(self.покр_д.get("цветове", {"сива": None}))

    # ---------- рисуване ----------
    def _покр_картинка(self, маса, цвят, мръсна):
        """Масата с покривка: картинката от assets/(hd/)<маса>_pokrivka.png, боядисана; мръсната - с петна."""
        ключ = (маса, цвят, мръсна)
        if ключ in self._покр_кеш:
            return self._покр_кеш[ключ]
        име = {"masa_obyad": "table", "table_right": "table_right"}.get(маса, маса)
        осн = слой = None
        hd = False
        for папка in ("hd", ""):
            п = os.path.join(tiles.ПАПКА_КАРТИНКИ, папка, име + "_pokrivka.png")
            if not os.path.exists(п) and име == "table_right":
                п = os.path.join(tiles.ПАПКА_КАРТИНКИ, папка, "table_pokrivka.png")
            if os.path.exists(п):
                осн = pygame.image.load(п)
                сл = п.replace(".png", "_boya.png")
                слой = pygame.image.load(сл) if os.path.exists(сл) else None
                hd = папка == "hd"
                break
        к = None
        if осн is not None:
            if pygame.display.get_surface():
                осн = осн.convert_alpha()
                слой = слой.convert_alpha() if слой else None
            к = render._боядисай(осн, слой, self.покр_д.get("цветове", {}).get(цвят))
            if мръсна:                                    # петна от вино и мазнина
                к = к.copy()
                ш, в = к.get_size()
                rnd = __import__("random").Random(hash(ключ) & 0xffff)
                for _ in range(max(3, ш * в // 900)):
                    x, y = rnd.randrange(ш // 6, ш - ш // 6), rnd.randrange(в // 8, в // 2)
                    if к.get_at((x, y)).a > 200:
                        pygame.draw.ellipse(к, (70, 40, 30), (x, y, rnd.randint(4, 9), rnd.randint(3, 6)))
            if hd:                                        # подробна (128 на плочка): рисува се остра
                import zoom
                к = zoom.остър(к)
            else:
                цел = self.картинки.get(маса)
                if цел is not None and цел.get_size() != к.get_size():
                    к = pygame.transform.scale(к, цел.get_size())
        self._покр_кеш[ключ] = к
        return к

    def подготви_покривки(self):
        """Масите с покривка се рисуват с нея (о["_img"]); останалите - както си са."""
        маси = self.покр_д.get("маси", ())
        for о in (self.карта or {}).get("objects", []):
            if о["name"] not in маси:
                continue
            п = self.покривки_кл.get("%s:%d,%d" % (self.моя_карта, о["x"], о["y"]))
            к = self._покр_картинка(о["name"], п[0], bool(п[1])) if п else None
            if к is not None:
                о["_img"] = к
            else:
                о.pop("_img", None)

    # ---------- E ----------
    def _в_торбата_п(self, начало):
        аз = self.персони.get(self.мое_id) or {}
        return [н[0] for н in аз.get("inv", []) if str(н[0]).startswith(начало + ":")]

    def _у_дома_п(self):
        к = self.карта_вътре() if hasattr(self, "карта_вътре") else {}
        дом = к.get("дом")
        мой = self.живот_кл.get("p", {}).get(self.мое_id, []) if hasattr(self, "живот_кл") else []
        return bool(дом and (дом == self.мое_id or (len(мой) > 2 and мой[2] == дом)))

    def _мога_да_тъка(self, аз):
        if not self._до_обект(аз, "stan", 70):
            return False
        if self.моя_карта == "v_shivachnitsa":
            return self.моя_роля() == "шивачка"
        return self._у_дома_п()

    def _маса_до_п(self, аз):
        маси = self.покр_д.get("маси", ())
        най = None
        for о in (self.карта or {}).get("objects", []):
            if о["name"] in маси:
                д = self.плочки.get(о["name"], {"w": 1, "h": 1})
                р = math.hypot((о["x"] + д["w"] / 2.0) * 64 - аз["x"], (о["y"] + д["h"] / 2.0) * 64 - аз["y"])
                if р <= 110 and (най is None or р < най[0]):
                    най = (р, "%s:%d,%d" % (self.моя_карта, о["x"], о["y"]))
        return най[1] if най else None

    def _покривка_e(self, аз):
        if self._мога_да_тъка(аз):
            цв = self._покр_цветове()
            цвят = цв[self.покр_и % len(цв)]
            нужна = self.покр_д.get("вълна", 2)
            return ("E = изтъчи %s покривка (%d вълна)   Tab = друг цвят" % (цвят, нужна), "mini",
                    {"op": "pokr:tkane:" + цвят, "вид": "шиене", "име": "Тъкане: %s покривка" % цвят,
                     "настр": {"плат": "pokrivka", "цвят": self.покр_д.get("цветове", {}).get(цвят)}})
        мръсни = self._в_торбата_п(МРЪСНА)
        if мръсни and (self._у_дома_п() or (self.моя_карта == "selo" and self._до_точка(аз, "кладенец", 110))):
            return ("E = изпери покривката", "send", {"t": "mini", "op": "pokr:peri", "quality": 1})
        маса = self._маса_до_п(аз)
        if маса is None:
            return None
        if self.моя_карта == "krachma" and self.моя_роля() not in self.покр_д.get("кръчма_слагат", ()):
            return None
        if маса in self.покривки_кл:
            мр = self.покривки_кл[маса][1]
            return ("E = махни покривката%s" % (" (мръсна е - изпери я)" if мр else ""), "send",
                    {"t": "mini", "op": "pokr:e", "quality": 1})
        чисти = self._в_торбата_п(ЧИСТА)
        if чисти:
            return ("E = постели %s покривка на масата" % чисти[0].split(":", 1)[1], "send",
                    {"t": "mini", "op": "pokr:e", "quality": 1})
        return None

    def tab_ново(self):
        аз = self.персони.get(self.мое_id)
        if аз and self._мога_да_тъка(аз):
            self.покр_и += 1
            return True
        return super().tab_ново()
