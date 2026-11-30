# Клиентът: солниците по масите (в кръчмата - сложени от персонала; в къщите - винаги на масата). Сървърът: solnici.py.
import math

import render
import tiles

ПЕРСОНАЛ = ("собственик", "кръчмар", "готвач", "сервитьор", "чистач")


class СолнициКлиентМиксин:
    def _маси(self):
        маси = []
        for о in (self.карта or {}).get("objects", []):
            if о["name"].startswith("table"):
                д = self.плочки.get(о["name"], {"w": 1, "h": 1})
                маси.append((о, д))
        return маси

    def нарисувай_солници(self, свят, кам_x, кам_y):
        солници = getattr(self, "солници_кл", {}) or {}
        в_къща = bool((self.карта or {}).get("дом"))
        if self.моя_карта != "krachma" and not в_къща:
            return
        икона = render.картинка_предмет("solnica", 16)
        for о, д in self._маси():
            if not в_къща and солници.get("%d,%d" % (о["x"], о["y"]), 0) <= 0:
                continue
            x = (о["x"] + д.get("w", 1)) * tiles.ПЛОЧКА - 22 - кам_x     # в десния край на плота
            y = о["y"] * tiles.ПЛОЧКА + 8 - кам_y
            свят.blit(икона, (x, y))

    def _солница_e(self, аз):
        """Подсказките за солницата (None = нищо)."""
        if self.моя_карта != "krachma" or self.моя_роля() not in ПЕРСОНАЛ:
            return None
        солници = getattr(self, "солници_кл", {}) or {}
        if аз.get("hold") == "solnica":
            for о, д in self._маси():
                cx, cy = (о["x"] + д.get("w", 1) / 2.0) * tiles.ПЛОЧКА, (о["y"] + д.get("h", 1) / 2.0) * tiles.ПЛОЧКА
                if math.hypot(cx - аз["x"], cy - аз["y"]) <= 110:
                    if солници.get("%d,%d" % (о["x"], о["y"]), 0) > 0:
                        return "На тази маса вече има солница - иди на друга"
                    return ("E = сложи солницата на масата", "send", {"t": "mini", "op": "solnica_sloji", "quality": 1})
            return "Носиш солница - сложи я на маса без солница"
        if not аз.get("hold") and self._до_обект(аз, "shelf", 70):
            празни = sum(1 for о, д in self._маси() if солници.get("%d,%d" % (о["x"], о["y"]), 0) <= 0)
            if празни:
                return ("E = напълни солница (1 сол от склада) - %d маси са без солница" % празни, "send",
                        {"t": "mini", "op": "solnica_vzemi", "quality": 1})
        return None
