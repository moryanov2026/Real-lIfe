# Клиентът: ловът (ловецът в гората: E = мини играта "Лов"; на пазара: E = продай плячката). Сървърът е lov.py.
import json
import os

import tiles


class ЛовКлиентМиксин:
    def _лов_д(self):
        if not hasattr(self, "_лов_данни_кл"):
            try:
                with open(os.path.join(tiles.ПАПКА, "data", "lov.json"), encoding="utf-8") as f:
                    self._лов_данни_кл = json.load(f)
            except (OSError, ValueError):
                self._лов_данни_кл = {}
        return self._лов_данни_кл

    def _лов_e(self, аз):
        """Подсказката за лова (None = нищо)."""
        д = self._лов_д()
        плячка = аз.get("loot") or {}
        if плячка and self.моя_карта == "selo" and self._до_точка(аз, "пазар", 110):
            return ("E = продай плячката на пазара (%s)" % self._плячка_име(плячка), "send",
                    {"t": "mini", "op": "lov_prodai", "quality": 1})
        if self.мое_id != д.get("ловец") or self.моя_карта != "gora":
            return None
        if not any(self._близо(аз, м, 140) for м in д.get("места", [])):
            return None
        return ("E = ловувай с пушката (6 патрона)", "mini", {"op": "lov", "вид": "лов", "име": "Лов", "настр": {}})

    def _плячка_име(self, плячка):
        return ", ".join("%d %s" % (н, self._име_продукт(к).lower()) for к, н in плячка.items())
