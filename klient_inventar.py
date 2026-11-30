# Клиентът: прозорецът на торбата (клавиш I). Сървърната част е inventar.py.
import pygame

import render

МЕСТА = 8


class ИнвентарКлиентМиксин:
    def отвори_инвентар(self):
        self.инвентар_пр = {"ред": 0}

    def _моята_торба(self):
        аз = self.персони.get(self.мое_id) or {}
        return аз.get("inv", []), аз.get("hold", "")

    def _инв_прати(self, оп, и=-1):
        if self.връзка:
            self.връзка.прати({"t": "mini", "op": "inv:" + оп, "quality": 1, "extra": {"i": и}})

    def клавиш_инвентар(self, к):
        торба, _ = self._моята_торба()
        п = self.инвентар_пр
        if к in (pygame.K_ESCAPE, pygame.K_i):
            self.инвентар_пр = None
        elif к in (pygame.K_RIGHT, pygame.K_d):
            п["ред"] = (п["ред"] + 1) % МЕСТА
        elif к in (pygame.K_LEFT, pygame.K_a):
            п["ред"] = (п["ред"] - 1) % МЕСТА
        elif к in (pygame.K_DOWN, pygame.K_s):
            п["ред"] = (п["ред"] + 4) % МЕСТА
        elif к in (pygame.K_UP, pygame.K_w):
            п["ред"] = (п["ред"] - 4) % МЕСТА
        elif к == pygame.K_SPACE:
            self._инв_прати("sloji")                 # носеното в ръцете -> в торбата
        elif к == pygame.K_RETURN and п["ред"] < len(торба):
            self._инв_прати("vzemi", п["ред"])       # от торбата в ръцете
        elif к == pygame.K_y and п["ред"] < len(торба):
            self._инв_прати("yazh", п["ред"])
        elif к == pygame.K_x and п["ред"] < len(торба):
            self._инв_прати("hvarli", п["ред"])

    def _нарисувай_инвентар(self, екран):
        торба, ръце = self._моята_торба()
        ш, в = екран.get_size()
        кутия = pygame.Rect(0, 0, 560, 350)
        кутия.center = (ш // 2, в // 2)
        фон = pygame.Surface(кутия.size, pygame.SRCALPHA)
        фон.fill((40, 30, 22, 240))
        екран.blit(фон, кутия)
        pygame.draw.rect(екран, (170, 130, 80), кутия, 3, border_radius=6)
        екран.blit(self.голям.render("Торбата", True, (250, 225, 160)), (кутия.x + 20, кутия.y + 8))
        т = self.шрифт.render("В ръцете: %s" % (self._име_нещо(ръце) if ръце else "нищо"), True, (230, 220, 200))
        екран.blit(т, (кутия.right - т.get_width() - 20, кутия.y + 22))
        for и in range(МЕСТА):
            x = кутия.x + 24 + (и % 4) * 130
            y = кутия.y + 74 + (и // 4) * 104
            място = pygame.Rect(x, y, 118, 92)
            избрано = и == self.инвентар_пр["ред"]
            pygame.draw.rect(екран, (90, 70, 50) if избрано else (60, 46, 34), място, border_radius=6)
            pygame.draw.rect(екран, (255, 210, 90) if избрано else (110, 85, 60), място, 2, border_radius=6)
            if и < len(торба):
                екран.blit(render.картинка_предмет(торба[и], 32), (място.centerx - 16, място.y + 10))
                име = self._име_нещо(торба[и])
                н = self.малък.render(име[:16], True, (240, 230, 210))
                екран.blit(н, (място.centerx - н.get_width() // 2, място.y + 56))
        for р, помощ in enumerate(("←→↑↓ избери    Space = сложи носеното в торбата    Enter = вземи в ръцете",
                                   "Y = изяж / изпий    X = изхвърли    I = затвори")):
            н = self.малък.render(помощ, True, (200, 190, 170))
            екран.blit(н, (кутия.x + 20, кутия.bottom - 46 + р * 20))
