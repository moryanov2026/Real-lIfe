# Клиентът: кафето навсякъде (клавиш C), пазаруването в магазина и надценката на магазинерите.
# Сървърната част е kafe.py (кафето) и magazin.py (надценката, купуването).
import pygame

КАФЕ = ("kafe", "kafe_zahar")


class КафеКлиентМиксин:
    # ---------- торбата ----------
    def _в_торбата_к(self, предмет):
        аз = self.персони.get(self.мое_id) or {}
        return sum(н[1] for н in аз.get("inv", []) if н[0] == предмет)

    def _кафе_тук(self, аз):
        """Мога ли да си сваря кафе тук (у дома или до масата за обяд)."""
        к = self.карта_вътре() if hasattr(self, "карта_вътре") else {}
        дом = к.get("дом")
        мой = self.живот_кл.get("p", {}).get(self.мое_id, []) if hasattr(self, "живот_кл") else []
        if дом and (дом == self.мое_id or (len(мой) > 2 and мой[2] == дом)):
            return True
        return bool(self._до_обект(аз, "masa_obyad", 90))

    def кафе_подсказка(self, аз):
        if not аз or not self._кафе_тук(аз):
            return ""
        if self._в_торбата_к("chashka_mrasna") and not self._в_торбата_к("chashka"):
            return "C = измий чашките" if self.карта_вътре().get("дом") else ""
        if self._в_торбата_к("kafe_zarna") and self._в_торбата_к("chashka"):
            return "C = свари кафе"
        return ""

    def кафе_c(self):
        """C: свари си кафе (избор: със или без захар) или измий мръсните чашки."""
        аз = self.персони.get(self.мое_id)
        if not аз or not self.връзка:
            return
        if self._в_торбата_к("chashka_mrasna") and not self._в_торбата_к("chashka"):
            self.връзка.прати({"t": "mini", "op": "kafe:mii", "quality": 1})
            return
        if not self._в_торбата_к("kafe_zarna") or not self._в_торбата_к("chashka"):
            self.известие = ("За кафе трябват кафе на зърна и чиста чашка в торбата (от магазина)",
                             __import__("time").perf_counter() + 2.5)
            return
        import gotvene
        избор = [("kafe", "Кафе без захар", False)]
        if self._в_торбата_к("zahar"):
            избор.append(("kafe_zahar", "Кафе със захар", False))
        self.готвене = gotvene.Готвене(избор)
        self._кафе_вън = True

    def кафе_резултат(self, резултат):
        """Вика се, когато мини играта свърши. True = изпратено (беше кафе извън кръчмата)."""
        if not getattr(self, "_кафе_вън", False):
            return False
        self._кафе_вън = False
        if резултат and self.връзка:
            self.връзка.прати({"t": "mini", "op": "kafe:vari", "quality": резултат["quality"],
                               "extra": {"item": резултат["item"]}})
        return True

    # ---------- магазинът: купуваш сам (не си магазинер) ----------
    def _маг_стоки(self):
        return [к for к in self.магазин.get("stock", {})]

    def магазин_купи_e(self, аз):
        if self.моя_карта != "magazin" or self.моя_роля() in ("продавач", "касиер"):
            return None
        стоки = self._маг_стоки()
        if not стоки:
            return None
        к = стоки[getattr(self, "маг_и", 0) % len(стоки)]
        име = self.магазин.get("names", {}).get(к, к)
        има = self.магазин["stock"].get(к, 0)
        цена = self.магазин.get("prices", {}).get(к, 0)
        if not има:
            return "%s - няма (свършило)   Tab = друго" % име
        return ("E = купи %s за %d лв (има %d)   Tab = друго" % (име.lower(), цена, има), "send",
                {"t": "mini", "op": "kafe:kupi:" + к, "quality": 1})

    def tab_ново(self):
        if self.моя_карта == "magazin" and self.моя_роля() not in ("продавач", "касиер"):
            self.маг_и = getattr(self, "маг_и", 0) + 1
            return True
        return super().tab_ново()

    # ---------- магазинерите: надценката ----------
    def отвори_надценка(self):
        self.надценка_пр = {"ред": 0}

    def клавиш_надценка(self, к):
        п = self.надценка_пр
        стоки = self._маг_стоки()
        if к in (pygame.K_ESCAPE, pygame.K_e, pygame.K_n):
            self.надценка_пр = None
        elif к in (pygame.K_DOWN, pygame.K_s) and стоки:
            п["ред"] = (п["ред"] + 1) % len(стоки)
        elif к in (pygame.K_UP, pygame.K_w) and стоки:
            п["ред"] = (п["ред"] - 1) % len(стоки)
        elif к in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d) and стоки and self.връзка:
            ст = стоки[п["ред"]]
            н = self.магазин.get("markup", {}).get(ст, 30) + (5 if к in (pygame.K_RIGHT, pygame.K_d) else -5)
            self.магазин.setdefault("markup", {})[ст] = н          # веднага (сървърът ще потвърди)
            self.връзка.прати({"t": "mini", "op": "kafe:nadcenka:" + ст, "quality": 1, "extra": {"n": н}})

    def нарисувай_надценка(self, екран):
        п = self.надценка_пр
        стоки = self._маг_стоки()
        ш, в = екран.get_size()
        кутия = pygame.Rect(0, 0, 620, 90 + 34 * max(1, len(стоки)))
        кутия.center = (ш // 2, в // 2)
        фон = pygame.Surface(кутия.size, pygame.SRCALPHA)
        фон.fill((40, 30, 22, 240))
        екран.blit(фон, кутия)
        pygame.draw.rect(екран, (170, 130, 80), кутия, 3, border_radius=6)
        екран.blit(self.голям.render("Цените в магазина", True, (250, 225, 160)), (кутия.x + 20, кутия.y + 8))
        ръчни = set(self.магазин.get("manual", []))
        for р, ст in enumerate(стоки):
            y = кутия.y + 52 + р * 34
            if р == п["ред"]:
                pygame.draw.rect(екран, (95, 72, 50), (кутия.x + 10, y - 3, кутия.w - 20, 30), border_radius=4)
            име = self.магазин.get("names", {}).get(ст, ст)
            н = self.магазин.get("markup", {}).get(ст, 30)
            текст = "%-28s доставна %.1f лв   надценка %3d%%   -> %d лв   (има %d)%s" % (
                име[:28], self.магазин.get("cost", {}).get(ст, 0), н, self.магазин.get("prices", {}).get(ст, 0),
                self.магазин.get("stock", {}).get(ст, 0), "  ✎" if ст in ръчни else "")
            екран.blit(self.малък.render(текст, True, (240, 230, 210)), (кутия.x + 20, y + 4))
        помощ = "↑↓ стока   ←→ надценка -/+ 5%   ✎ = сложена от играч (остава и за NPC-тата)   Esc = затвори"
        екран.blit(self.малък.render(помощ, True, (200, 190, 170)), (кутия.x + 20, кутия.bottom - 26))
