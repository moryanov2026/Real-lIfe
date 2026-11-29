# Играта (клиентът) за хана и Книгата на селото (H) - 28.11.2026. main.Игра го наследява.
import datetime
import json
import math
import os

import pygame

import sklad
import tiles
import tsarkva

ИМЕНА_ИГРИ = {"рязане": "рязане", "добави": "добавяне", "кипване": "варене", "бъркане": "бъркане", "запържване": "пържене",
              "сипи": "сипване", "печене": "печене", "лютеница": "бъркане на лютеницата", "наливане": "наливане",
              "канелка": "наливане от бъчвата", "хляб": "рязане на хляба", "боядисване": "боядисване"}


def _данни(име):
    try:
        with open(os.path.join(tiles.ПАПКА, "data", име), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


class Ново4КлиентМиксин:
    РАЗДЕЛИ_К = ("Рецепти", "Хора", "Празници", "Постижения", "Майстори", "Училище", "Природа", "Слава", "Клавиши")

    def _ново4_начало(self):
        self.хан, self.постижения = {}, {}
        self.хан_данни4 = _данни("han.json")
        self.пост_данни4 = _данни("postizheniya.json")
        self.книга_данни = _данни("kniga.json")
        self.пр_данни4 = _данни("praznitsi.json")
        self.книга = None                         # H: {"раздел", "ред"}
        self._стълби = None

    def _ново4_състояние(self, с):
        self.хан = с.get("inn", self.хан)
        self.постижения = с.get("achievements", self.постижения)
        село = self.карти.get("selo")
        построен = bool(self.хан.get("built"))
        if село and построен != self._стълби and self.хан:
            self._стълби = построен
            for о in село["objects"]:
                if (о["x"], о["y"]) == (16, 3) and о["name"] in ("stalbi", "stroezh"):
                    о["name"] = "stalbi" if построен else "stroezh"

    # ---------- подсказките ----------
    def _нови4_e(self, аз, роля):
        х = self.хан
        if self.моя_карта == "selo" and self._до_точка(аз, "хан_стълби", 90) and х and not х.get("built"):
            нужно = self.хан_данни4.get("дърва", 20)
            if not х.get("ordered"):
                if роля == "собственик":
                    return "E = поръчай горен етаж - хан със стаи (%d лв)" % self.хан_данни4.get("цена", 150)
                return "Тук ще е ханът - собственикът го поръчва"
            if роля == "дърводелец":
                return "E = вложи дърва в хана (%d/%d)" % (х.get("wood", 0), нужно)
            return "Дърводелецът строи хана (%d/%d дърва)" % (х.get("wood", 0), нужно)
        if self.моя_карта == "krachma" and роля in self.хан_данни4.get("настаняват", []):
            for пид, етап in х.get("guests", {}).items():
                п = self.персони.get(пид)
                if етап == "чака" and п and п.get("map") == "krachma" and math.hypot(п["x"] - аз["x"], п["y"] - аз["y"]) <= 110:
                    return "E = настани %s в хана (%d лв нощувка)" % (п["name"], self.хан_данни4.get("стая", 10))
        if self.моя_карта == "han" and роля in self.хан_данни4.get("оправят", []):
            for (x, y, кой, оправено) in х.get("beds", []):
                if not оправено and not кой and self._близо(аз, (x, y), 80):
                    return ("E = оправи леглото", "mini", {"op": "leglo", "вид": "легло", "име": "Оправяне на легло"})
            if any(not б[3] for б in х.get("beds", [])):
                return "Има разхвърляни легла - иди до тях"
        return None

    # ---------- H: Книгата на селото ----------
    def отвори_книга(self):
        self.книга = {"раздел": 0, "ред": 0}
        self.покажи_склад = self.покажи_пазар = False
        self.тетрадка = None

    def клавиш_книга(self, к):
        к_ = self.книга
        if к in (pygame.K_ESCAPE, pygame.K_h):
            self.книга = None
        elif к in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d, pygame.K_TAB):
            к_["раздел"] = (к_["раздел"] + (-1 if к in (pygame.K_LEFT, pygame.K_a) else 1)) % len(self.РАЗДЕЛИ_К)
            к_["ред"] = 0
        elif к in (pygame.K_UP, pygame.K_w):
            к_["ред"] = max(0, к_["ред"] - 3)
        elif к in (pygame.K_DOWN, pygame.K_s):
            к_["ред"] = min(max(0, len(self._редове_книга()) - 5), к_["ред"] + 3)

    def _име_ден(self, име):
        """Кога е именият ден на човек с това име (по първата дума)."""
        думи = име.replace(",", " ").split()
        for запис in self.пр_данни4.get("именни_дни", []):
            if any(д in запис.get("имена", []) for д in думи):
                return self._дата_запис(запис)
        return None

    def _дата_запис(self, запис):
        година = datetime.date.today().year
        if "дата" in запис:
            м, д = map(int, запис["дата"].split("-"))
            return datetime.date(година, м, д)
        if "великден" in запис:
            return tsarkva.великден(година) + datetime.timedelta(days=запис["великден"])
        return None

    def _редове_книга(self):
        """[(текст, цвят, удебелен)] за текущия раздел."""
        р = self.книга["раздел"]
        КАФ, ЗЛ, СВ, СИВО = (70, 40, 20), (150, 60, 30), (60, 50, 40), (140, 130, 120)
        редове = []
        if р == 0:
            предмети = self.меню.get("предмети", {})
            for к, д in предмети.items():
                продукти = [self.склад_данни["продукти"][п]["име"].lower() for п in sklad.нужни(к, self.склад_данни, self.рецепти)
                            if п in self.склад_данни.get("продукти", {})]
                стъпки = [ИМЕНА_ИГРИ.get(с.get("игра"), с.get("игра", "")) for с in self.рецепти.get(к, [])]
                if к in getattr(self, "заключени_кл", []):
                    н = д.get("ниво", {})
                    редове.append(("%s - още не е научена: %s ниво %d%s" % (д.get("име", к), н.get("умение", ""), н.get("ниво", 0),
                                   " или рецептата от пътник в хана" if н.get("град") else ""), (140, 130, 120), True))
                    continue
                редове.append(("%s - %d лв" % (д.get("име", к), д.get("цена", 0)), ЗЛ, True))
                if продукти:
                    редове.append(("  продукти: " + ", ".join(продукти), СВ, False))
                if стъпки:
                    редове.append(("  стъпки: " + " → ".join(стъпки), СВ, False))
                if self.книга_данни.get("ястия", {}).get(к):
                    редове.append(("  " + self.книга_данни["ястия"][к], КАФ, False))
            оставени = self.хан.get("recipes", [])
            редове.append(("Рецепти от града (оставят ги пътниците в хана): %d/%d" % (len(оставени), len(self.хан_данни4.get("рецепти", []))), ЗЛ, True))
            for рц in self.хан_данни4.get("рецепти", []):
                if рц["име"] in оставени:
                    редове.append(("  %s (от %s): %s" % (рц["име"], рц["от"], рц["текст"]), СВ, False))
                else:
                    редове.append(("  ??? - още никой не я е оставил", СИВО, False))
        elif р == 1:
            for пид, о in sorted(self.описания.items(), key=lambda т: т[1].get("role", "")):
                д = _данни(os.path.join("persons", пид + ".json"))
                ден = self._име_ден(о.get("name", ""))
                любимо = self.меню.get("предмети", {}).get(д.get("likes", {}).get("food", ""), {}).get("име", "")
                редове.append(("%s - %s%s" % (о.get("name", пид), о.get("role", ""),
                                               (", имен ден: %d.%02d" % (ден.day, ден.month)) if ден else ""), ЗЛ, True))
                черти = ", ".join(д.get("traits", []))
                if черти or любимо:
                    редове.append(("  %s%s" % (черти, ("; обича: " + любимо.lower()) if любимо else ""), СВ, False))
                жр = self.живот_ред_книга(пид) if hasattr(self, "живот_ред_книга") else None
                if жр:
                    редове.append((жр, (40, 90, 40), False))
                if self.книга_данни.get("хора", {}).get(пид):
                    редове.append(("  " + self.книга_данни["хора"][пид], КАФ, False))
            if hasattr(self, "починали_редове"):
                редове += self.починали_редове()
        elif р == 2:
            празници = []
            for п in self.пр_данни4.get("празници", []):
                д = self._дата_запис(п)
                if д:
                    празници.append((д, п))
            for д, п in sorted(празници, key=lambda т: т[0]):
                редове.append(("%d.%02d - %s" % (д.day, д.month, п.get("име", "")), ЗЛ, True))
                текст = self.книга_данни.get("празници", {}).get(п.get("име", "")) or п.get("текст", "")
                if текст:
                    редове.append(("  " + текст, СВ, False))
        elif р == 3:
            отключени = self.постижения.get("unlocked", {})
            броячи = self.постижения.get("counters", {})
            всички = self.пост_данни4.get("постижения", [])
            редове.append(("Отключени: %d от %d" % (len(отключени), len(всички)), ЗЛ, True))
            for п in всички:
                if п["id"] in отключени:
                    редове.append(("★ %s - %s  (%s)" % (п["име"], п.get("описание", ""), отключени[п["id"]]), (40, 120, 40), True))
                else:
                    редове.append(("☆ %s - %s  (%d/%d)" % (п["име"], п.get("описание", ""), min(броячи.get(п["брояч"], 0), п.get("трябва", 1)),
                                                         п.get("трябва", 1)), СИВО, False))
        elif р == 4:
            редове = self.редове_майстори()
        elif р == 5:
            редове = self.редове_училище()
        elif р == 6:
            редове = self.редове_природа()
        elif р == 7 and hasattr(self, "редове_слава"):
            редове = self.редове_слава()               # славата на заведенията (klient_novo6.py)
        else:
            for клавиш, какво in self.книга_данни.get("клавиши", []):
                редове.append(("%s\t%s" % (клавиш, какво), СВ, False))
        return редове

    def _нарисувай_книга(self, екран):
        ш, в = екран.get_size()
        кутия = pygame.Rect(0, 0, min(ш - 30, 920), min(в - 40, 480))
        кутия.center = (ш // 2, в // 2)
        фон = pygame.Surface(кутия.size, pygame.SRCALPHA)
        фон.fill((236, 220, 180, 248))                         # старинна хартия
        екран.blit(фон, кутия)
        pygame.draw.rect(екран, (110, 60, 30), кутия, 4, border_radius=8)
        pygame.draw.rect(екран, (180, 50, 40), кутия.inflate(-12, -12), 1, border_radius=6)
        екран.blit(self.голям.render("Книгата на селото", True, (110, 50, 20)), (кутия.x + 24, кутия.y + 10))
        x = кутия.x + 24
        общо = sum(self.шрифт.size(име)[0] + 22 for име in self.РАЗДЕЛИ_К)
        разстояние = 22 if общо <= кутия.width - 40 else max(6, 22 - (общо - кутия.width + 40) // len(self.РАЗДЕЛИ_К) - 1)
        шр_раздели = self.шрифт if общо - 16 * len(self.РАЗДЕЛИ_К) <= кутия.width - 40 else self.малък
        for и, име in enumerate(self.РАЗДЕЛИ_К):
            т = шр_раздели.render(име, True, (170, 40, 30) if и == self.книга["раздел"] else (100, 80, 60))
            екран.blit(т, (x, кутия.y + 62))
            if и == self.книга["раздел"]:
                pygame.draw.line(екран, (170, 40, 30), (x, кутия.y + 86), (x + т.get_width(), кутия.y + 86), 2)
            x += т.get_width() + разстояние
        редове = self._редове_книга()
        y = кутия.y + 98
        for текст, цвят, удебелен in редове[self.книга["ред"]:]:
            шр = self.шрифт if удебелен else self.малък
            if "\t" in текст:                                    # две колони (клавишите)
                клавиш, какво = текст.split("\t", 1)
                екран.blit(self.малък.render(клавиш, True, (150, 60, 30)), (кутия.x + 24, y))
                екран.blit(self.малък.render(какво, True, цвят), (кутия.x + 160, y))
                y += self.малък.get_height() + 6
                continue
            while шр.size(текст)[0] > кутия.width - 50 and len(текст) > 10:   # пренасяне
                и = текст.rfind(" ", 0, int(len(текст) * (кутия.width - 50) / шр.size(текст)[0]))
                if и <= 0:
                    break
                екран.blit(шр.render(текст[:и], True, цвят), (кутия.x + 24, y))
                y += шр.get_height() + 2
                текст = "    " + текст[и + 1:]
            екран.blit(шр.render(текст, True, цвят), (кутия.x + 24, y))
            y += шр.get_height() + 4
            if y > кутия.bottom - 40:
                break
        екран.blit(self.малък.render("←→ раздел   ↑↓ прелистване   H = затвори", True, (110, 80, 50)), (кутия.x + 24, кутия.bottom - 26))
