# Умните NPC-та - клиентът (Claude, 30.11.2026): мислите над главите и прозорецът F8 (само за компютъра със сървъра).
# Сървърът е umni_npc.py. В прозореца: трите начина (вкл/изкл), адресите и моделите, таваните, проверка на връзката
# и списъкът с NPC-тата - на кои да мисли модел (местен / облак) и на кои правилата.
import math

import pygame

РЕЖИМ_ЦВЯТ = {"правила": (120, 150, 110), "местен": (90, 140, 210), "облак": (200, 140, 70)}
РЕЖИМ_ИМЕ = {"правила": "Правила", "местен": "Местен модел", "облак": "Облак"}


class УмниКлиентМиксин:
    def _ум(self):
        return getattr(self, "умни_кл", {}) or {}

    def _ум_прати(self, оп, **доп):
        if self.връзка:
            self.връзка.прати({"t": "mini", "op": оп, "quality": 1, "extra": доп})

    # ---------- клавиши, мишка, текст ----------
    def умни_клавиш(self, к):
        уп = getattr(self, "умни_панел", None)
        if уп is None:
            if к == pygame.K_F8:
                self.умни_панел = {"избран": 0, "отм": 0, "пише": None, "текст": ""}
                self._ум_прати("umni_panel")
                return True
            return False
        if уп["пише"]:
            if к == pygame.K_RETURN:
                режим, поле = уп["пише"]
                if поле == "таван":
                    try:
                        self._ум_прати("umni_tavan", режим=режим, брой=int(уп["текст"] or 0))
                    except ValueError:
                        pass
                else:
                    self._ум_прати("umni_adres", режим=режим, **{поле: уп["текст"]})
                уп["пише"] = None
            elif к == pygame.K_ESCAPE:
                уп["пише"] = None
            elif к == pygame.K_BACKSPACE:
                уп["текст"] = уп["текст"][:-1]
            return True
        npc = self._ум().get("panel", {}).get("npc", [])
        if к in (pygame.K_ESCAPE, pygame.K_F8):
            self.умни_панел = None
        elif к in (pygame.K_DOWN, pygame.K_s) and npc:
            уп["избран"] = min(len(npc) - 1, уп["избран"] + 1)
        elif к in (pygame.K_UP, pygame.K_w) and npc:
            уп["избран"] = max(0, уп["избран"] - 1)
        elif к in (pygame.K_SPACE, pygame.K_RETURN) and npc:
            self._ум_прати("umni_npc", пид=npc[min(уп["избран"], len(npc) - 1)][0])
        elif к == pygame.K_1:
            self._ум_прати("umni_vkl", какво="правила")
        elif к == pygame.K_2:
            self._ум_прати("umni_vkl", какво="местен")
        elif к == pygame.K_3:
            self._ум_прати("umni_vkl", какво="облак")
        return True

    def умни_текст(self, знаци):
        уп = getattr(self, "умни_панел", None)
        if уп is None or not уп["пише"]:
            return уп is not None
        уп["текст"] = (уп["текст"] + знаци)[:120]
        return True

    def умни_клик(self, позиция):
        уп = getattr(self, "умни_панел", None)
        if уп is None:
            return False
        к = getattr(self, "_ум_к", 1.0)
        x, y = позиция[0] / к, позиция[1] / к
        for rect, д in getattr(self, "_ум_бутони", []):
            if rect.collidepoint(x, y):
                if д[0] == "затвори":
                    self.умни_панел = None
                elif д[0] == "вкл":
                    self._ум_прати("umni_vkl", какво=д[1])
                elif д[0] == "npc":
                    уп["избран"] = д[1]
                    self._ум_прати("umni_npc", пид=д[2])
                elif д[0] == "пиши":
                    уп["пише"], уп["текст"] = (д[1], д[2]), д[3]
                elif д[0] == "адрес":
                    self._ум_прати("umni_adres", режим="местен", адрес=д[1])
                elif д[0] == "провери":
                    self._ум_прати("umni_proveri", режим=д[1])
                elif д[0] == "всички":
                    for р in self._ум().get("panel", {}).get("npc", []):
                        self._ум_прати("umni_npc", пид=р[0], режим=д[1])
                return True
        return True

    def умни_спира(self):
        return getattr(self, "умни_панел", None) is not None

    # ---------- мислите над главите ----------
    def нарисувай_мисли(self, свят, рисувани, кам_x, кам_y):
        мисли = self._ум().get("thoughts", {})
        if not мисли:
            return
        шр = self._шр(12)
        for п in рисувани:
            м = мисли.get(п.get("id"))
            if not м or п.get("away"):
                continue
            текст, от = м
            редове, ред = [], ""
            for дума in текст.split():
                if шр.size((ред + " " + дума).strip())[0] > 200 and ред:
                    редове.append(ред)
                    ред = дума
                else:
                    ред = (ред + " " + дума).strip()
            редове.append(ред)
            редове = редове[:3]
            ш = max(шр.size(р)[0] for р in редове) + 16
            в = len(редове) * шр.get_linesize() + 10
            x = int(п["x"]) - кам_x - ш // 2
            y = int(п["y"]) - кам_y - 140 - в + int(2 * math.sin(pygame.time.get_ticks() / 400))
            pygame.draw.rect(свят, (250, 246, 232), (x, y, ш, в), border_radius=8)
            pygame.draw.rect(свят, РЕЖИМ_ЦВЯТ.get(от, (120, 120, 120)), (x, y, ш, в), 2, border_radius=8)
            for и, р in enumerate((6, 10)):                                     # мехурчетата на мисълта
                pygame.draw.circle(свят, (250, 246, 232), (x + ш // 2 - 6 + и * 4, y + в + 5 + и * 7), р // 2 + 1)
            for и, р in enumerate(редове):
                свят.blit(шр.render(р, True, (50, 40, 30)), (x + 8, y + 5 + и * шр.get_linesize()))

    # ---------- прозорецът ----------
    def нарисувай_умни(self, екран, ш, в):
        уп = getattr(self, "умни_панел", None)
        if уп is None:
            return
        if pygame.time.get_ticks() - уп.get("пинг", 0) > 2500:                   # сървърът праща данните, докато е отворен
            уп["пинг"] = pygame.time.get_ticks()
            self._ум_прати("umni_panel")
        к = self._игри_к(ш, в) if hasattr(self, "_игри_к") else 1.0
        self._ум_к = к
        лш, лв = int(ш / к), int(в / к)
        платно = pygame.Surface((лш, лв), pygame.SRCALPHA) if к > 1.01 else екран
        self._ум_рисувай(платно, лш, лв, уп)
        if к > 1.01:
            екран.blit(pygame.transform.smoothscale(платно, (ш, в)), (0, 0))

    def _ум_б(self, екран, rect, текст, д, цвят=(70, 100, 70), размер=13):
        pygame.draw.rect(екран, цвят, rect, border_radius=5)
        т = self._побери(текст, размер, True, (255, 250, 235), rect.w - 8)
        екран.blit(т, т.get_rect(center=rect.center))
        self._ум_бутони.append((rect, д))

    def _ум_рисувай(self, екран, ш, в, уп):
        self._ум_бутони = []
        п = self._ум().get("panel")
        пш, пв = min(860, ш - 30), min(520, в - 60)
        панел = pygame.Rect((ш - пш) // 2, 30, пш, пв)
        фон = pygame.Surface(панел.size, pygame.SRCALPHA)
        фон.fill((30, 34, 44, 250))
        екран.blit(фон, панел.topleft)
        pygame.draw.rect(екран, (120, 150, 200), панел, 3, border_radius=6)
        екран.blit(self._шр(20, True).render("Умните NPC-та (F8)", True, (200, 220, 255)), (панел.x + 12, панел.y + 8))
        self._ум_б(екран, pygame.Rect(панел.right - 100, панел.y + 8, 88, 24), "Затвори", ("затвори",), (100, 64, 40))
        if not п:
            т = "Чакам данни от сървъра... (прозорецът работи само на компютъра, на който е пуснат сървърът)"
            екран.blit(self._шр(14).render(т, True, (230, 220, 200)), (панел.x + 14, панел.y + 60))
            return
        y = панел.y + 44
        for и, р in enumerate(("правила", "местен", "облак")):            # трите начина
            x = панел.x + 14 + и * ((пш - 28) // 3)
            кутия = pygame.Rect(x, y, (пш - 28) // 3 - 8, 112)
            pygame.draw.rect(екран, (44, 50, 64), кутия, border_radius=6)
            pygame.draw.rect(екран, РЕЖИМ_ЦВЯТ[р], кутия, 2, border_radius=6)
            вкл = п["on"].get(р)
            self._ум_б(екран, pygame.Rect(x + 6, y + 6, кутия.w - 12, 24), "%d. %s: %s" % (и + 1, РЕЖИМ_ИМЕ[р], "ВКЛ" if вкл else "изкл"),
                       ("вкл", р), РЕЖИМ_ЦВЯТ[р] if вкл else (80, 76, 72))
            шр = self._шр(12)
            if р == "правила":
                for j, ред in enumerate(("Дневник, мнения, цел за деня,", "мисъл вечер. Без интернет.",
                                         "Моделите също ползват дневника.")):
                    екран.blit(шр.render(ред, True, (220, 225, 230)), (x + 8, y + 38 + j * 16))
                continue
            адр = п["addr"].get(р, "")
            self._ум_б(екран, pygame.Rect(x + 6, y + 36, кутия.w - 12, 20), "Адрес: " + (адр or "-"), ("пиши", р, "адрес", адр), (60, 66, 84), 11)
            мод = п["model"].get(р, "")
            self._ум_б(екран, pygame.Rect(x + 6, y + 60, кутия.w - 12, 20), "Модел: " + (мод or "(първия)"), ("пиши", р, "модел", мод), (60, 66, 84), 11)
            self._ум_б(екран, pygame.Rect(x + 6, y + 84, (кутия.w - 18) // 2, 20),
                       "Днес %d / %d" % (п["used"].get(р, 0), п["cap"].get(р, 0)), ("пиши", р, "таван", str(п["cap"].get(р, 0))), (60, 66, 84), 11)
            self._ум_б(екран, pygame.Rect(x + 12 + (кутия.w - 18) // 2, y + 84, (кутия.w - 18) // 2, 20), "Провери", ("провери", р), (70, 90, 120), 11)
            if р == "местен":
                for j, а in enumerate(п.get("choices", [])[:2]):
                    self._ум_б(екран, pygame.Rect(x + 6 + j * ((кутия.w - 12) // 2), y + 116, (кутия.w - 16) // 2, 18),
                               "LM Studio" if "1234" in а else "Ollama" if "11434" in а else а, ("адрес", а), (52, 58, 74), 11)
            if р == "облак" and not п.get("key"):
                екран.blit(шр.render("Няма ключ: data/umni_kluch.json", True, (255, 170, 120)), (x + 8, y + 118))
        y += 140
        екран.blit(self._шр(12).render("Състояние: " + п.get("status", ""), True, (200, 210, 160)), (панел.x + 14, y))
        y += 20
        if уп["пише"]:
            pygame.draw.rect(екран, (250, 246, 232), (панел.x + 14, y, пш - 28, 24), border_radius=4)
            екран.blit(self._шр(13).render("%s %s: %s_   (Enter = запази, Esc = отказ)" % (РЕЖИМ_ИМЕ[уп["пише"][0]], уп["пише"][1], уп["текст"]),
                                           True, (40, 30, 20)), (панел.x + 20, y + 4))
            y += 28
        # списъкът с NPC-тата
        npc = п.get("npc", [])
        for и, р in enumerate(("правила", "местен", "облак")):
            self._ум_б(екран, pygame.Rect(панел.right - 14 - (3 - и) * 112, y, 106, 20), "Всички: " + РЕЖИМ_ИМЕ[р], ("всички", р), РЕЖИМ_ЦВЯТ[р], 11)
        екран.blit(self._шр(13, True).render("NPC-тата (↑↓, Space = смени как мисли)", True, (230, 230, 240)), (панел.x + 14, y + 2))
        y += 26
        списък = pygame.Rect(панел.x + 14, y, int(пш * 0.48), панел.bottom - y - 10)
        ред_в = 20
        видими = max(1, списък.h // ред_в)
        избран = min(уп["избран"], max(0, len(npc) - 1))
        уп["отм"] = max(0, min(уп["отм"], избран, max(0, len(npc) - видими)))
        if избран >= уп["отм"] + видими:
            уп["отм"] = избран - видими + 1
        for и, р in enumerate(npc[уп["отм"]:уп["отм"] + видими]):
            ни = уп["отм"] + и
            rect = pygame.Rect(списък.x, списък.y + и * ред_в, списък.w, ред_в - 2)
            pygame.draw.rect(екран, (70, 80, 100) if ни == избран else (40, 44, 56), rect, border_radius=3)
            pygame.draw.rect(екран, РЕЖИМ_ЦВЯТ.get(р[3]), (rect.right - 96, rect.y + 2, 92, rect.h - 4), border_radius=3)
            екран.blit(self._побери(РЕЖИМ_ИМЕ.get(р[3], р[3]), 11, True, (255, 255, 255), 88), (rect.right - 92, rect.y + 3))
            екран.blit(self._побери("%s (%s)" % (р[1], р[2]), 12, False, (235, 235, 240), rect.w - 106), (rect.x + 6, rect.y + 2))
            self._ум_бутони.append((rect, ("npc", ни, р[0])))
        if npc:
            р = npc[избран]
            x = списък.right + 14
            ширина = панел.right - 14 - x
            yy = списък.y
            екран.blit(self._побери(р[1], 15, True, (255, 230, 170), ширина), (x, yy))
            yy += 22
            yy = self._ум_ред(екран, "Цел днес%s: %s" % ((" (" + РЕЖИМ_ИМЕ.get(р[5], р[5]) + ")") if р[5] else "", р[4] or "-"), x, yy, ширина)
            yy += 6
            екран.blit(self._шр(13, True).render("Дневник:", True, (200, 210, 230)), (x, yy))
            yy += 18
            for з in reversed(р[6]):
                yy = self._ум_ред(екран, "• " + з, x, yy, ширина)
            if not р[6]:
                екран.blit(self._шр(12).render("още нищо", True, (170, 170, 180)), (x, yy))

    def _ум_ред(self, екран, текст, x, y, ширина):
        шр = self._шр(12)
        ред = ""
        for дума in str(текст).split():
            if шр.size((ред + " " + дума).strip())[0] > ширина and ред:
                екран.blit(шр.render(ред, True, (225, 225, 230)), (x, y))
                y += шр.get_linesize()
                ред = дума
            else:
                ред = (ред + " " + дума).strip()
        if ред:
            екран.blit(шр.render(ред, True, (225, 225, 230)), (x, y))
            y += шр.get_linesize()
        return y
