# Мини игра "Лов" (30.11.2026): ловецът с пушката на поляната в гората. gotvene.Стъпка я наследява.
#   A / D  - мести мерника наляво / надясно (той се люлее нагоре-надолу, докато дишаш)
#   S      - стреля (6 патрона). Улучи глиган, сърна или заек, докато тичат през поляната.
# Картинките (фонът и животните) са от mage.space, пикселизирани: assets/lov/.
import math
import os

import pygame

import tiles

ШИР, ВИС, ПИКСЕЛ = 960, 540, 3
ЗЛАТНО, СВЕТЛО, БЯЛО = (255, 230, 150), (230, 220, 200), (255, 252, 240)
ДЕЙСТВИЕ = (pygame.K_s, pygame.K_SPACE)
СТРЕЛИ = 6                       # патрони
ПОЛЕТ = 0.15                     # за колко секунди куршумът стига мерника
# вид: (шанс да се появи, скорост от-до в пиксели/с на сцената 320x180, редът (долният ръб), спира да пасе)
ЖИВОТНИ = {"zaek": (0.45, (80, 115), (150, 168), 0.25),
           "sarna": (0.30, (60, 85), (140, 160), 0.45),
           "gligan": (0.25, (45, 65), (148, 166), 0.35)}
ИМЕНА = {"zaek": "заек", "sarna": "сърна", "gligan": "глиган"}
_ЛИСТОВЕ = {}


def _лист(име):
    """Кадрите на животното (4, гледа надясно) и огледалните (наляво)."""
    if име not in _ЛИСТОВЕ:
        път = tiles.намери_картинка(os.path.join("lov", име + ".png"))
        if not път:
            return None
        л = pygame.image.load(път)
        л = л.convert_alpha() if pygame.display.get_surface() else л
        ш = л.get_width() // 4
        надясно = [л.subsurface((к * ш, 0, ш, л.get_height())).copy() for к in range(4)]
        _ЛИСТОВЕ[име] = (надясно, [pygame.transform.flip(к, True, False) for к in надясно])
    return _ЛИСТОВЕ[име]


class ЛовИгри:
    def _начало_лов(self):
        self.мерник_x, self.посока_м = 160.0, 0
        self.т_лов, self.до_ново = 0.0, 1.0
        self.стрели, self.летят, self.животни = СТРЕЛИ, [], []
        self.улов = {"zaek": 0, "sarna": 0, "gligan": 0}
        self.презаредено = 0.0
        self.доп["улов"] = self.улов
        self.обяснение = ["Лов с пушката", "A и D местят мерника (той се люлее, докато дишаш). S = стреляй.",
                          "6 патрона. Целѝ се малко пред тичащото животно. Пасящите са по-лесни."]

    def _клавиш_лов(self, с):
        if с.type == pygame.KEYDOWN:
            if с.key == pygame.K_a:
                self.посока_м = -1
            elif с.key == pygame.K_d:
                self.посока_м = 1
            elif с.key in ДЕЙСТВИЕ and self.стрели > 0 and self.презаредено <= 0:
                self.стрели -= 1
                self.презаредено = 0.7                          # презарежда
                self.летят.append({"x": self.мерник_x, "y": self._мерник_y(), "т": 0.0})
        elif с.type == pygame.KEYUP and с.key in (pygame.K_a, pygame.K_d):
            if (с.key == pygame.K_a and self.посока_м < 0) or (с.key == pygame.K_d and self.посока_м > 0):
                self.посока_м = 0

    def _мерник_y(self):
        return 146 + 13 * math.sin(self.т_лов * 2.1 / max(0.8, self.по_бавно)) + 4 * math.sin(self.т_лов * 5.3)

    def _ново_животно(self):
        видове = list(ЖИВОТНИ)
        вид = self.сл.choices(видове, weights=[ЖИВОТНИ[в][0] for в in видове])[0]
        шанс, скорост, ред, пасе = ЖИВОТНИ[вид]
        надясно = self.сл.random() < 0.5
        л = _лист(вид)
        ш = л[0][0].get_width() if л else 40
        self.животни.append({"вид": вид, "x": -ш if надясно else 320.0, "долу": self.сл.uniform(*ред),
                             "v": self.сл.uniform(*скорост) / max(0.8, self.по_бавно) * (1 if надясно else -1),
                             "пасе_при": self.сл.uniform(80, 240) if self.сл.random() < пасе else None,
                             "пасе": 0.0, "паднал": None, "кадър": 0.0})

    def _кутия(self, ж):
        л = _лист(ж["вид"])
        ш, в = (л[0][0].get_width(), л[0][0].get_height()) if л else (40, 30)
        return pygame.Rect(int(ж["x"]), int(ж["долу"] - в), ш, в)

    def _обнови_лов(self, dt):
        self.т_лов += dt
        self.презаредено -= dt
        self.мерник_x = max(8.0, min(312.0, self.мерник_x + self.посока_м * 150 * dt))
        self.до_ново -= dt
        if self.до_ново <= 0 and self.т_лов < 38:
            self._ново_животно()
            self.до_ново = self.сл.uniform(1.2, 3.0)
        for ж in self.животни:
            if ж["паднал"] is not None:
                ж["паднал"] += dt
                continue
            if ж["пасе_при"] is not None and abs(ж["x"] - ж["пасе_при"]) < 4 and ж["пасе"] == 0.0:
                ж["пасе"] = self.сл.uniform(0.8, 1.6)            # спира да пасе
                ж["пасе_при"] = None
            if ж["пасе"] > 0:
                ж["пасе"] = max(0.0001, ж["пасе"] - dt)
                if ж["пасе"] <= 0.0001:
                    ж["пасе"] = -1.0
                continue
            ж["x"] += ж["v"] * dt
            ж["кадър"] += dt * abs(ж["v"]) / 9.0
        for с in self.летят:
            с["т"] += dt
            if с["т"] >= ПОЛЕТ and not с.get("готова"):                # стрелата стига мерника: улучи ли?
                с["готова"] = True
                for ж in sorted(self.животни, key=lambda ж: -ж["долу"]):
                    if ж["паднал"] is None and self._кутия(ж).inflate(-6, -6).collidepoint(с["x"], с["y"]):
                        ж["паднал"], с["улучи"] = 0.0, ж["вид"]
                        self.улов[ж["вид"]] += 1
                        break
        self.летят = [с for с in self.летят if с["т"] < 0.9]
        self.животни = [ж for ж in self.животни if -70 < ж["x"] < 330 and (ж["паднал"] is None or ж["паднал"] < 1.5)]
        if (self.стрели == 0 and not [с for с in self.летят if not с.get("готова")]) or self.т_лов > 42:
            брой = sum(self.улов.values())
            self.текст_край = ("Улови: " + ", ".join("%d %s" % (н, ИМЕНА[в]) for в, н in self.улов.items() if н)) if брой \
                else "Нищо не улови..."
            self._готово(min(1.0, 0.3 + 0.2 * брой) if брой else 0.0)

    def _фон_лов(self, п):
        път = tiles.намери_картинка(os.path.join("lov", "gora_fon.png"))
        if not hasattr(self, "_лов_фон"):
            self._лов_фон = pygame.image.load(път) if път else None
        if self._лов_фон:
            п.blit(self._лов_фон, (0, 0))
        else:
            п.fill((110, 170, 90))

    def _пиксели_лов(self, п):
        for ж in sorted(self.животни, key=lambda ж: ж["долу"]):     # по-далечните първо
            л = _лист(ж["вид"])
            к = self._кутия(ж)
            if not л:
                pygame.draw.ellipse(п, (120, 80, 50), к)
                continue
            кадри = л[0] if ж["v"] > 0 else л[1]
            if ж["паднал"] is not None:                              # улучено: ляга в тревата
                кд = кадри[0]
                if ж["паднал"] > 0.15:
                    кд = pygame.transform.scale(кд, (кд.get_width(), max(1, int(кд.get_height() * 0.55))))
                п.blit(кд, (к.x, ж["долу"] - кд.get_height()))
                continue
            кд = кадри[0] if ж["пасе"] > 0 else кадри[int(ж["кадър"]) % 4]
            п.blit(кд, к.topleft)
        for с in self.летят:                                        # изстрелът: блясък и прах, където удари
            if с["т"] < 0.08:
                pygame.draw.circle(п, (255, 240, 190), (int(с["x"]), int(с["y"])), 3)
            elif not с.get("улучи") and с["т"] < 0.6:
                for к in range(3):
                    п.set_at((int(с["x"]) - 2 + к * 2, int(с["y"]) - int(с["т"] * 10) + к % 2), (200, 190, 160))
        mx, my = int(self.мерник_x), int(self._мерник_y())               # мерникът
        цвят = (255, 240, 120) if self.презаредено <= 0 else (170, 160, 120)
        pygame.draw.circle(п, цвят, (mx, my), 6, 1)
        for dx, dy in ((-9, 0), (5, 0), (0, -9), (0, 5)):
            pygame.draw.line(п, цвят, (mx + dx, my + dy), (mx + dx + (4 if dx else 0), my + dy + (4 if dy else 0)))
        for и in range(СТРЕЛИ):                                      # патроните
            x = 8 + и * 6
            pygame.draw.rect(п, (200, 150, 60) if и < self.стрели else (70, 60, 50), (x, 164, 3, 8))
            pygame.draw.rect(п, (150, 110, 70) if и < self.стрели else (60, 50, 44), (x, 162, 3, 2))

    def _надписи_лов(self, екран):
        if self.етап != "игра":
            return
        улов = ", ".join("%d %s" % (н, ИМЕНА[в]) for в, н in self.улов.items() if н) or "още нищо"
        self._текст(екран, "Патрони: %d   Улов: %s" % (self.стрели, улов), 26, БЯЛО, (ШИР // 2, 92), True)

    def _рисувай_лов(self, екран):
        self._прости_пиксели(екран, lambda п: (self._фон_лов(п), self._пиксели_лов(п)), self._надписи_лов)
