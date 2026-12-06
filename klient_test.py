# Клиентът: тестовият режим (F12). Сървърната част е test_rezhim.py.
# Включва се само на този компютър: файлът data/test_rezhim.json с {"вкл": true} (той не се качва в GitHub)
# и само в "Играй сам". Тогава играта се пази отделно (data/saves/igra_test.json).
import json
import os
import time

import pygame

import tiles

ПЪТ_ВКЛ = os.path.join(tiles.ПАПКА, "data", "test_rezhim.json")
РАЗДЕЛИ = ("Мини игри", "Рецепти", "Места", "Роли", "Торба", "Време")
ВРЕМЕ = (("+1 час", {"min": 60}), ("+3 часа", {"min": 180}), ("До вечерта (20:00)", {"do": 20 * 60}),
         ("Утре сутрин", {"utre": True}))
РЕДА = 14


def тест_включен():
    try:
        with open(ПЪТ_ВКЛ, encoding="utf-8") as f:
            return bool(json.load(f).get("вкл"))
    except (OSError, ValueError, AttributeError):
        return False


class БезопаснаИгра:
    """Обвивка за мини игра в теста: ако нещо гръмне, не спира играта, а казва къде."""
    def __init__(self, игра, име):
        self.игра, self.име = игра, име
        self.грешка = None

    def _пази(self, метод, *а):
        if self.грешка:
            return
        try:
            getattr(self.игра, метод)(*а)
        except Exception as е:                      # тест: показваме грешката, вместо да падне играта
            self.грешка = "%s: %s" % (type(е).__name__, е)
            self.игра.край, self.игра.резултат = True, None

    def клавиш(self, с):
        self._пази("клавиш", с)

    def обнови(self):
        self._пази("обнови")

    def нарисувай(self, екран):
        self._пази("нарисувай", екран)

    def __getattr__(self, име):                    # всичко друго - от самата мини игра
        return getattr(self.__dict__["игра"], име)

    @property
    def край(self):
        return self.грешка is not None or self.игра.край

    @property
    def резултат(self):
        return None if self.грешка else self.игра.резултат


class ТестКлиентМиксин:
    def тест_може(self):
        return bool(getattr(self, "тест_вкл", False) and getattr(self, "сървър", None) is not None
                    and getattr(self.сървър, "тест", False))

    def отвори_тест(self):
        self.тест_пр = {"раздел": 0, "ред": 0}
        self.тест_инфо = getattr(self, "тест_инфо", None)
        if self.връзка:
            self.връзка.прати({"t": "test", "op": "katalog"})

    def _тест_прати(self, **к):
        if self.връзка:
            self.връзка.прати(dict(к, t="test"))

    def _тест_редове(self):
        """[(надпис, действие)] за текущия раздел."""
        р = РАЗДЕЛИ[self.тест_пр["раздел"]]
        инфо = getattr(self, "тест_инфо", None) or {}
        if р == "Мини игри":
            import gotvene
            имена = sorted(н[8:] for н in dir(gotvene.Стъпка) if н.startswith("_начало_"))
            return [(и.capitalize(), ("мини", и)) for и in имена]
        if р == "Рецепти":
            import gotvene
            меню = self.меню.get("предмети", {}) if hasattr(self, "меню") else {}
            return [(меню.get(к, {}).get("име", к), ("рецепта", к)) for к in sorted(gotvene.рецепти(),
                                                                                     key=lambda к: меню.get(к, {}).get("име", к))]
        if р == "Места":
            return [(име, ("място", к)) for к, име in инфо.get("места", [])]
        if р == "Роли":
            хора = sorted(((о.get("role", ""), о.get("name", пид), пид) for пид, о in self.описания.items()
                           if о.get("role") != "бебе"))
            return [("%s - %s" % (роля, име), ("роля", пид)) for роля, име, пид in хора]
        if р == "Торба":
            редове = [("+100 лв", ("пари", 100)), ("Пълна енергия, сит и напоен", ("енергия", 0))]
            return редове + [("%s  (+5)" % име, ("дай", к)) for к, име in инфо.get("предмети", [])]
        return [(надпис, ("време", доп)) for надпис, доп in ВРЕМЕ]

    def клавиш_тест(self, к):
        п = self.тест_пр
        редове = self._тест_редове()
        if к in (pygame.K_ESCAPE, pygame.K_F12):
            self.тест_пр = None
        elif к in (pygame.K_RIGHT, pygame.K_d, pygame.K_TAB):
            п["раздел"], п["ред"] = (п["раздел"] + 1) % len(РАЗДЕЛИ), 0
        elif к in (pygame.K_LEFT, pygame.K_a):
            п["раздел"], п["ред"] = (п["раздел"] - 1) % len(РАЗДЕЛИ), 0
        elif к in (pygame.K_DOWN, pygame.K_s) and редове:
            п["ред"] = (п["ред"] + 1) % len(редове)
        elif к in (pygame.K_UP, pygame.K_w) and редове:
            п["ред"] = (п["ред"] - 1) % len(редове)
        elif к == pygame.K_PAGEDOWN and редове:
            п["ред"] = min(len(редове) - 1, п["ред"] + РЕДА)
        elif к == pygame.K_PAGEUP and редове:
            п["ред"] = max(0, п["ред"] - РЕДА)
        elif к in (pygame.K_RETURN, pygame.K_e) and редове:
            self._тест_направи(*редове[п["ред"]][1])

    def _тест_направи(self, вид, стойност):
        import gotvene
        if вид == "мини":
            self.тест_пр = None
            self._тест_мини = True
            self.готвене = БезопаснаИгра(gotvene.Стъпка("_test", "Проба: " + стойност, вид=стойност), стойност)
        elif вид == "рецепта":
            self.тест_пр = None
            self._тест_мини = True
            self.готвене = БезопаснаИгра(gotvene.Готвене(стойност, self.меню.get("предмети", {}).get(стойност, {}).get("име", стойност)),
                                         стойност)
        elif вид == "място":
            self._тест_прати(op="mesto", map=стойност)
        elif вид == "роля":
            self.тест_пр = None
            if self.връзка:
                self.връзка.прати({"t": "leave_person"})
                self.връзка.прати({"t": "pick", "person": стойност})
        elif вид == "пари":
            self._тест_прати(op="pari", n=стойност)
        elif вид == "енергия":
            self._тест_прати(op="energiya")
        elif вид == "дай":
            self._тест_прати(op="dai", item=стойност, n=5)
        elif вид == "време":
            if "do" in стойност:
                минути = (стойност["do"] - self.минути) % (24 * 60) or 24 * 60
                self._тест_прати(op="vreme", min=минути)
            else:
                self._тест_прати(op="vreme", **стойност)

    def тест_резултат(self, игра):
        """Мини игра от теста свърши: само показва резултата (нищо не се праща на сървъра). True = беше тест."""
        if not getattr(self, "_тест_мини", False):
            return False
        self._тест_мини = False
        if isinstance(игра, БезопаснаИгра) and игра.грешка:
            self.известие = ("ГРЕШКА в мини играта %s: %s" % (игра.име, игра.грешка), time.perf_counter() + 8)
        elif игра.резултат:
            self.известие = ("Тест: %s - качество %d%%" % (игра.резултат.get("item", ""), round(100 * игра.резултат.get("quality", 0))),
                             time.perf_counter() + 4)
        else:
            self.известие = ("Тест: отказ (Esc)", time.perf_counter() + 2)
        return True

    def нарисувай_тест(self, екран):
        п = self.тест_пр
        ш, в = екран.get_size()
        кутия = pygame.Rect(0, 0, 640, 140 + 26 * РЕДА)
        кутия.center = (ш // 2, в // 2)
        фон = pygame.Surface(кутия.size, pygame.SRCALPHA)
        фон.fill((20, 26, 40, 245))
        екран.blit(фон, кутия)
        pygame.draw.rect(екран, (110, 170, 230), кутия, 3, border_radius=6)
        екран.blit(self.голям.render("Тестов режим", True, (170, 215, 255)), (кутия.x + 20, кутия.y + 8))
        екран.blit(self.малък.render("записът е отделен - истинската игра не се пипа", True, (150, 170, 190)),
                   (кутия.right - 20 - self.малък.size("записът е отделен - истинската игра не се пипа")[0], кутия.y + 60))
        x = кутия.x + 20
        for и, р in enumerate(РАЗДЕЛИ):
            т = self.шрифт.render(р, True, (255, 235, 150) if и == п["раздел"] else (180, 190, 210))
            if и == п["раздел"]:
                pygame.draw.rect(екран, (50, 70, 100), (x - 6, кутия.y + 56, т.get_width() + 12, 30), border_radius=4)
            екран.blit(т, (x, кутия.y + 60))
            x += т.get_width() + 22
        редове = self._тест_редове()
        if not редове:
            екран.blit(self.малък.render("зарежда се... (или първо избери персона)", True, (200, 200, 200)), (кутия.x + 24, кутия.y + 100))
        начало = max(0, min(п["ред"] - РЕДА // 2, len(редове) - РЕДА))
        for и, (надпис, _) in enumerate(редове[начало:начало + РЕДА]):
            y = кутия.y + 98 + и * 26
            if начало + и == п["ред"]:
                pygame.draw.rect(екран, (60, 85, 120), (кутия.x + 14, y - 2, кутия.w - 28, 25), border_radius=4)
            екран.blit(self.малък.render(надпис[:70], True, (235, 240, 250)), (кутия.x + 24, y + 2))
        if len(редове) > РЕДА:
            екран.blit(self.малък.render("%d/%d" % (п["ред"] + 1, len(редове)), True, (150, 170, 190)),
                       (кутия.right - 70, кутия.y + 20))
        помощ = "←→ раздел   ↑↓ избор (PgUp/PgDn)   Enter = направи   Esc/F12 = затвори"
        екран.blit(self.малък.render(помощ, True, (170, 185, 205)), (кутия.x + 20, кутия.bottom - 28))
