# Клиентът: папката на кмета (E в кметството, когато си кмет). Сървърът е kmet_papka.py.
#   ↑↓ избери документ   1 2 3 = решението (подпиши / откажи / ...)   P = смени пазарния ден   Esc = затвори
import pygame

ДНИ_П = ["понеделник", "вторник", "сряда", "четвъртък", "петък", "събота", "неделя"]


class КметКлиентМиксин:
    def отвори_папка(self):
        self.папка_пр = {"ред": 0}

    def _папка(self):
        return getattr(self, "папка_кл", {}) or {}

    def клавиш_папка(self, к):
        д = self._папка().get("docs", [])
        п = self.папка_пр
        if к in (pygame.K_ESCAPE, pygame.K_e):
            self.папка_пр = None
        elif к in (pygame.K_DOWN, pygame.K_s) and д:
            п["ред"] = (п["ред"] + 1) % len(д)
        elif к in (pygame.K_UP, pygame.K_w) and д:
            п["ред"] = (п["ред"] - 1) % len(д)
        elif к in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_KP1, pygame.K_KP2, pygame.K_KP3) and д and self.връзка:
            и = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}[к]
            док = д[min(п["ред"], len(д) - 1)]
            if и < len(док["options"]):
                self.връзка.прати({"t": "mini", "op": "podpishi", "quality": 1, "extra": {"id": док["id"], "i": и}})
                п["ред"] = 0
        elif к == pygame.K_p and self.връзка:
            self.връзка.прати({"t": "mini", "op": "pazaren_den", "quality": 1})

    def _нарисувай_папка(self, екран):
        пк = self._папка()
        д = пк.get("docs", [])
        ш, в = екран.get_size()
        кутия = pygame.Rect(0, 0, min(ш - 40, 1000), min(в - 60, 600))
        кутия.center = (ш // 2, в // 2)
        фон = pygame.Surface(кутия.size, pygame.SRCALPHA)
        фон.fill((238, 228, 200, 248))                                   # хартия
        екран.blit(фон, кутия)
        pygame.draw.rect(екран, (110, 80, 50), кутия, 3, border_radius=6)
        екран.blit(self.голям.render("Папката на кмета", True, (70, 40, 20)), (кутия.x + 20, кутия.y + 10))
        доверие = пк.get("trust", 60)
        x0 = кутия.right - 330
        екран.blit(self.шрифт.render("Доверие на хората: %d" % доверие, True, (60, 40, 20)), (x0, кутия.y + 14))
        pygame.draw.rect(екран, (180, 170, 150), (x0, кутия.y + 40, 300, 10))
        pygame.draw.rect(екран, (80, 170, 80) if доверие >= 50 else (220, 150, 50) if доверие >= 30 else (200, 60, 50),
                         (x0, кутия.y + 40, int(300 * доверие / 100), 10))
        к = self.кметство
        ред = "Фонд: %d лв   Данъци: %d%%   Пазарен ден: %s" % (к.get("fund", 0), int(100 * пк.get("tax", 1.0)),
                                                             ДНИ_П[к.get("market_day", 2) % 7])
        if пк.get("building"):
            ред += "   Строи се: %s (още %d дни)" % (пк["building"]["name"], max(0, пк["building"]["days"]))
        elif к.get("project"):
            ред += "   Следващ проект: %s (%d лв)" % (к["project"]["name"], к["project"]["goal"])
        екран.blit(self.малък.render(ред, True, (60, 40, 20)), (кутия.x + 22, кутия.y + 66))
        ляво = pygame.Rect(кутия.x + 16, кутия.y + 92, 330, кутия.h - 140)
        pygame.draw.rect(екран, (226, 214, 184), ляво, border_radius=4)
        if not д:
            екран.blit(self.шрифт.render("Няма документи за подпис.", True, (90, 70, 50)), (ляво.x + 10, ляво.y + 10))
        избран = min(self.папка_пр["ред"], len(д) - 1) if д else -1
        for и, док in enumerate(д[:14]):
            y = ляво.y + 6 + и * 30
            if и == избран:
                pygame.draw.rect(екран, (250, 236, 190), (ляво.x + 4, y - 2, ляво.w - 8, 28), border_radius=4)
            цвят = (190, 50, 40) if док["days"] <= 0 else (60, 40, 20)
            екран.blit(self.малък.render(док["title"][:42], True, цвят), (ляво.x + 10, y + 4))
        if д:                                                            # избраният документ
            док = д[избран]
            x, y = ляво.right + 24, ляво.y + 4
            екран.blit(self.шрифт.render(док["title"], True, (40, 25, 10)), (x, y))
            срок = "Срок: днес!" if док["days"] <= 0 else "Срок: още %d дни" % док["days"]
            екран.blit(self.малък.render(срок, True, (190, 50, 40) if док["days"] <= 0 else (90, 70, 50)), (x, y + 30))
            for н, р in enumerate(self._пренеси(док["text"], кутия.right - x - 20)):
                екран.blit(self.шрифт.render(р, True, (50, 35, 20)), (x, y + 60 + н * 26))
            for н, оп in enumerate(док["options"]):
                yy = y + 170 + н * 40
                pygame.draw.rect(екран, (250, 240, 210), (x, yy, кутия.right - x - 24, 34), border_radius=6)
                pygame.draw.rect(екран, (150, 110, 70), (x, yy, кутия.right - x - 24, 34), 2, border_radius=6)
                екран.blit(self.шрифт.render("%d  %s" % (н + 1, оп), True, (50, 30, 15)), (x + 12, yy + 6))
            pygame.draw.line(екран, (90, 60, 40), (x, кутия.bottom - 90), (x + 220, кутия.bottom - 90), 1)
            екран.blit(self.малък.render("подпис на кмета", True, (120, 100, 80)), (x + 60, кутия.bottom - 86))
        помощ = "↑↓ документ    1 2 3 = решение (подпис)    P = смени пазарния ден    E / Esc = затвори"
        екран.blit(self.малък.render(помощ, True, (90, 70, 50)), (кутия.x + 20, кутия.bottom - 30))

    def _пренеси(self, текст, ширина):
        думи, редове, ред = текст.split(), [], ""
        for дума in думи:
            проба = (ред + " " + дума).strip()
            if self.шрифт.size(проба)[0] > ширина and ред:
                редове.append(ред)
                ред = дума
            else:
                ред = проба
        if ред:
            редове.append(ред)
        return редове[:4]
