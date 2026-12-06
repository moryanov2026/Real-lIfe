# Клиентът: прозорецът на торбата (клавиш I). Сървърната част е inventar.py.
# До рафт / сандък / лавица прозорецът показва и какво има в него (вдясно).
import pygame

import render

МЕСТА = 16           # 4 x 4 места, във всяко - купчинка от едно и също нещо
КОЛОНИ = 4


class ИнвентарКлиентМиксин:
    def отвори_инвентар(self):
        self.инвентар_пр = {"ред": 0, "страна": "торба", "х_ред": 0}

    def _моята_торба(self):
        аз = self.персони.get(self.мое_id) or {}
        return аз.get("inv", []), аз.get("hold", "")

    def хранилище_тук(self):
        """Рафтът / сандъкът, до който стоя (или None)."""
        аз = self.персони.get(self.мое_id)
        if not аз:
            return None
        точки = self.карта_вътре().get("точки", {}) if hasattr(self, "карта_вътре") else {}
        for х in getattr(self, "хранилища_кл", {}).values():
            if х.get("map") == self.моя_карта and точки.get(х.get("pt")) and self._близо(аз, точки[х["pt"]], 100):
                return х
        return None

    def _инв_прати(self, оп, **доп):
        if self.връзка:
            self.връзка.прати({"t": "mini", "op": "inv:" + оп, "quality": 1, "extra": доп})

    def клавиш_инвентар(self, к):
        торба, _ = self._моята_торба()
        п = self.инвентар_пр
        х = self.хранилище_тук()
        if к in (pygame.K_ESCAPE, pygame.K_i):
            self.инвентар_пр = None
            return
        if к == pygame.K_TAB and х:
            п["страна"] = "хранилище" if п["страна"] == "торба" else "торба"
            return
        if п["страна"] == "хранилище" and х:
            неща = х.get("items", [])
            if к in (pygame.K_DOWN, pygame.K_s):
                п["х_ред"] = min(max(0, len(неща) - 1), п["х_ред"] + 1)
            elif к in (pygame.K_UP, pygame.K_w):
                п["х_ред"] = max(0, п["х_ред"] - 1)
            elif к in (pygame.K_LEFT, pygame.K_a):
                п["страна"] = "торба"
            elif к in (pygame.K_RETURN, pygame.K_v) and п["х_ред"] < len(неща):
                self._инв_прати("sk_vzemi", k=неща[п["х_ред"]][0], all=к == pygame.K_v)
            return
        if к in (pygame.K_RIGHT, pygame.K_d):
            if х and п["ред"] % КОЛОНИ == КОЛОНИ - 1:
                п["страна"] = "хранилище"
            else:
                п["ред"] = (п["ред"] + 1) % МЕСТА
        elif к in (pygame.K_LEFT, pygame.K_a):
            п["ред"] = (п["ред"] - 1) % МЕСТА
        elif к in (pygame.K_DOWN, pygame.K_s):
            п["ред"] = (п["ред"] + КОЛОНИ) % МЕСТА
        elif к in (pygame.K_UP, pygame.K_w):
            п["ред"] = (п["ред"] - КОЛОНИ) % МЕСТА
        elif к == pygame.K_SPACE:
            self._инв_прати("sloji", i=-1)              # носеното в ръцете -> в торбата
        elif к == pygame.K_r and х and п["ред"] < len(торба):
            self._инв_прати("sk_sloji", i=п["ред"])     # купчинката -> на рафта / в сандъка
        elif к == pygame.K_RETURN and п["ред"] < len(торба):
            self._инв_прати("vzemi", i=п["ред"])        # от торбата в ръцете
        elif к == pygame.K_y and п["ред"] < len(торба):
            self._инв_прати("yazh", i=п["ред"])
        elif к == pygame.K_q and п["ред"] < len(торба):
            self._инв_прати("ekip", i=п["ред"])        # Q: екипирай / прибери инструмента (мотиката)
        elif к == pygame.K_x and п["ред"] < len(торба):
            self._инв_прати("hvarli", i=п["ред"])

    @staticmethod
    def _име_в_торбата(н):
        return н[2] if len(н) > 2 else str(н[0])

    def _нарисувай_инвентар(self, екран):
        торба, ръце = self._моята_торба()
        х = self.хранилище_тук()
        п = self.инвентар_пр
        if not х:
            п["страна"] = "торба"
        ш, в = екран.get_size()
        кутия = pygame.Rect(0, 0, 560 + (300 if х else 0), 500)
        кутия.center = (ш // 2, в // 2)
        фон = pygame.Surface(кутия.size, pygame.SRCALPHA)
        фон.fill((40, 30, 22, 240))
        екран.blit(фон, кутия)
        pygame.draw.rect(екран, (170, 130, 80), кутия, 3, border_radius=6)
        екран.blit(self.голям.render("Торбата", True, (250, 225, 160)), (кутия.x + 20, кутия.y + 8))
        т = self.шрифт.render("В ръцете: %s" % (self._име_нещо(ръце) if ръце else "нищо"), True, (230, 220, 200))
        екран.blit(т, (кутия.x + 540 - т.get_width(), кутия.y + 22))
        for и in range(МЕСТА):
            x = кутия.x + 24 + (и % КОЛОНИ) * 130
            y = кутия.y + 64 + (и // КОЛОНИ) * 92
            място = pygame.Rect(x, y, 118, 84)
            избрано = п["страна"] == "торба" and и == п["ред"]
            pygame.draw.rect(екран, (90, 70, 50) if избрано else (60, 46, 34), място, border_radius=6)
            pygame.draw.rect(екран, (255, 210, 90) if избрано else (110, 85, 60), място, 2, border_radius=6)
            if и < len(торба):
                н = торба[и]
                екран.blit(render.картинка_предмет(н[0], 32), (място.centerx - 16, място.y + 8))
                име = self.малък.render(self._име_в_торбата(н)[:17], True, (240, 230, 210))
                екран.blit(име, (място.centerx - име.get_width() // 2, място.y + 52))
                if (self.персони.get(self.мое_id) or {}).get("eq") == н[0]:   # екипирано: в ръката
                    pygame.draw.rect(екран, (120, 220, 120), място, 3, border_radius=6)
                    е = self.малък.render("в ръката", True, (150, 240, 150))
                    екран.blit(е, (място.x + 6, място.y + 4))
                брой = н[1] if len(н) > 1 else 1
                if брой > 1:
                    б = self.шрифт.render("x%d" % брой, True, (255, 230, 140))
                    екран.blit(б, (място.right - б.get_width() - 6, място.y + 4))
        if х:
            self._нарисувай_хранилище(екран, х, pygame.Rect(кутия.x + 560, кутия.y + 50, 280, 380))
        помощ = ["←→↑↓ избери    Space = сложи носеното в торбата    Enter = вземи в ръцете",
                 "Y = изяж / изпий    Q = екипирай (мотиката)    X = изхвърли    I = затвори"]
        if х:
            if self.моя_роля() in х.get("roles", []) or not х.get("roles"):
                помощ = ["Tab = торба / %s    R = сложи купчинката там    Enter = вземи 1 оттам    V = вземи всички" % х["name"].lower(),
                         "Enter (в торбата) = в ръцете    Space = носеното в торбата    Y = изяж    X = изхвърли    I = затвори"]
            else:
                помощ = ["%s не е твой - само гледаш.    Tab = виж" % х["name"],
                         "Enter = в ръцете    Space = носеното в торбата    Y = изяж    X = изхвърли    I = затвори"]
        for р, ред in enumerate(помощ):
            н = self.малък.render(ред, True, (200, 190, 170))
            екран.blit(н, (кутия.x + 20, кутия.bottom - 46 + р * 20))

    def _нарисувай_хранилище(self, екран, х, поле):
        п = self.инвентар_пр
        pygame.draw.rect(екран, (55, 42, 30), поле, border_radius=6)
        pygame.draw.rect(екран, (255, 210, 90) if п["страна"] == "хранилище" else (110, 85, 60), поле, 2, border_radius=6)
        екран.blit(self.шрифт.render(х["name"], True, (250, 225, 160)), (поле.x + 10, поле.y - 26))
        неща = х.get("items", [])
        if not неща:
            екран.blit(self.малък.render("празно", True, (170, 160, 140)), (поле.x + 12, поле.y + 12))
        п["х_ред"] = min(п["х_ред"], max(0, len(неща) - 1))
        for р, (к, брой, име) in enumerate(неща[:9]):
            ред = pygame.Rect(поле.x + 6, поле.y + 6 + р * 41, поле.w - 12, 38)
            if п["страна"] == "хранилище" and р == п["х_ред"]:
                pygame.draw.rect(екран, (95, 72, 50), ред, border_radius=4)
            екран.blit(render.картинка_предмет(к, 32), (ред.x + 4, ред.y + 3))
            екран.blit(self.малък.render(име[:24], True, (240, 230, 210)), (ред.x + 44, ред.y + 11))
            б = self.шрифт.render("x%d" % брой, True, (255, 230, 140))
            екран.blit(б, (ред.right - б.get_width() - 6, ред.y + 8))
