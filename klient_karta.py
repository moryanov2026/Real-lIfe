# Картата на света (Claude, 30.11.2026): Z = отвори / затвори. Селото в средата, отдолу гората, вляво от нея
# мината, вдясно - гробището; вдясно от селото - Новият край. Червената точка = ти (мига); жълтите = другите играчи.
# Ако си в сграда, точката е на вратата ѝ и пише къде си. Картите се рисуват веднъж и се пазят (умалени).
import os

import pygame

import render
import tiles

ИМЕНА = {"krachma": "Кръчмата", "magazin": "Магазинът", "tsarkva": "Църквата", "han": "Ханът", "selo": "Селото",
         "gora": "Гората", "mina": "Мината", "novo": "Новият край", "grobishte": "Гробището"}
# къде е всяка карта спрямо селото (в клетки): (x, y) на горния ляв ъгъл
def _подредба(карти):
    с = карти.get("selo", {})
    ш_с, в_с = с.get("width", 64), с.get("height", 31)
    г = карти.get("gora", {})
    м = карти.get("mina", {})
    р = {"selo": (0, 0), "gora": (0, в_с + 2), "novo": (ш_с + 2, 0)}
    if г:
        р["mina"] = (-(м.get("width", 30)) - 2, в_с + 2)
        р["grobishte"] = (г.get("width", 44) + 2, в_с + 2)
    return р


class КартаМиксин:
    def карта_клавиш(self, к):
        if к == pygame.K_z and getattr(self, "екран_вид", None) == "игра":
            self.карта_отворена = not getattr(self, "карта_отворена", False)
            return True
        if getattr(self, "карта_отворена", False) and к == pygame.K_ESCAPE:
            self.карта_отворена = False
            return True
        return False

    def _умалена(self, име, мащаб):
        кеш = self.__dict__.setdefault("_умалени_карти", {})
        к = (име, round(мащаб, 4))
        if к in кеш:
            return кеш[к]
        карта = (getattr(self, "карти", {}) or {}).get(име)
        if not карта or not self.картинки:
            return None
        П = tiles.ПЛОЧКА
        голяма = pygame.Surface((карта["width"] * П, карта["height"] * П))
        голяма.fill((70, 110, 60))
        try:
            render.нарисувай_карта(голяма, карта, self.плочки, self.картинки, 0, 0, [], [])
        except Exception:
            pass
        м = pygame.transform.smoothscale(голяма, (max(1, int(голяма.get_width() * мащаб)), max(1, int(голяма.get_height() * мащаб))))
        кеш[к] = м
        return м

    def нарисувай_карта_голяма(self, екран, ш, в):
        if not getattr(self, "карта_отворена", False):
            return
        к = self._игри_к(ш, в) if hasattr(self, "_игри_к") else 1.0
        if к <= 1.01:
            self.нарисувай_карта_свят(екран, ш, в)
            return
        лш, лв = int(ш / к), int(в / к)
        платно = pygame.Surface((лш, лв), pygame.SRCALPHA)
        self.нарисувай_карта_свят(платно, лш, лв)
        екран.blit(pygame.transform.smoothscale(платно, (ш, в)), (0, 0))

    def нарисувай_карта_свят(self, екран, ш, в):
        if not getattr(self, "карта_отворена", False):
            return
        карти = getattr(self, "карти", {}) or {}
        if "selo" not in карти:
            т = self._шр(18, True).render("Картата се вижда, когато играете в селото.", True, (255, 240, 220))
            екран.blit(т, т.get_rect(center=(ш // 2, в // 2)))
            return
        подр = _подредба(карти)
        мин_x = min(x for x, _ in подр.values())
        мин_y = min(y for _, y in подр.values())
        макс_x = max(x + карти.get(и, {}).get("width", 0) for и, (x, _) in подр.items() if и in карти)
        макс_y = max(y + карти.get(и, {}).get("height", 0) for и, (_, y) in подр.items() if и in карти)
        П = tiles.ПЛОЧКА
        поле = pygame.Rect(20, 40, ш - 40, в - 70)
        мащаб = min(поле.w / ((макс_x - мин_x) * П), поле.h / ((макс_y - мин_y) * П))
        фон = pygame.Surface((ш, в), pygame.SRCALPHA)
        фон.fill((14, 18, 22, 235))
        екран.blit(фон, (0, 0))
        ox = поле.x + (поле.w - (макс_x - мин_x) * П * мащаб) / 2 - мин_x * П * мащаб
        oy = поле.y + (поле.h - (макс_y - мин_y) * П * мащаб) / 2 - мин_y * П * мащаб

        def точка(име, x, y):
            бx, бy = подр[име]
            return int(ox + (бx * П + x) * мащаб), int(oy + (бy * П + y) * мащаб)

        for име in ("selo", "gora", "mina", "grobishte", "novo"):
            if име not in карти or име not in подр:
                continue
            м = self._умалена(име, мащаб)
            if м:
                x, y = точка(име, 0, 0)
                екран.blit(м, (x, y))
                pygame.draw.rect(екран, (230, 210, 160), (x - 1, y - 1, м.get_width() + 2, м.get_height() + 2), 1)
                т = self._шр(14, True).render(ИМЕНА.get(име, име), True, (255, 240, 200))
                фт = pygame.Rect(x + 4, y + 4, т.get_width() + 8, т.get_height() + 2)
                pygame.draw.rect(екран, (20, 16, 12), фт, border_radius=4)
                екран.blit(т, (фт.x + 4, фт.y + 1))
        инфо = getattr(self, "село_инфо", {}) or {}
        входове = инфо.get("входове", {})

        def къде(карта, x, y):
            """Точката на картата на света за човек (x, y в пиксели) на дадена карта."""
            if карта in подр and карта in карти:
                return точка(карта, x, y)
            вход = входове.get(карта) or (входове.get("krachma") if карта == "han" else None)
            if вход:
                return точка("selo", (вход[0] + 0.5) * П, (вход[1] - 0.5) * П)
            for р in ("gora",):                                        # колибата на знахарката е в гората
                г_вх = (карти.get(р, {}) or {}).get("входове", {}).get(карта)
                if г_вх:
                    return точка(р, (г_вх[0] + 0.5) * П, г_вх[1] * П)
            return None

        шр = self._шр(11)                                             # имената на сградите
        for карта, вход in входове.items():
            заглавие = ИМЕНА.get(карта) or (карти.get(карта) or {}).get("заглавие")
            if not заглавие or карта in подр:
                continue
            x, y = точка("selo", (вход[0] + 0.5) * П, (вход[1] - 1) * П)
            т = шр.render(заглавие.replace("Къщата на ", ""), True, (255, 250, 230))
            pygame.draw.rect(екран, (0, 0, 0), (x - т.get_width() // 2 - 2, y - 14, т.get_width() + 4, т.get_height()), border_radius=3)
            екран.blit(т, (x - т.get_width() // 2, y - 14))
        рисувани = self._рисувани() if hasattr(self, "_рисувани") else []
        аз = next((п for п in рисувани if п["id"] == self.мое_id), None)
        for п in рисувани:                                            # другите играчи
            if п.get("ctrl") != "human" or п["id"] == self.мое_id:
                continue
            т = къде(п.get("map", "krachma"), п["x"], п["y"])
            if т:
                pygame.draw.circle(екран, (0, 0, 0), т, 6)
                pygame.draw.circle(екран, (255, 220, 60), т, 4)
                екран.blit(шр.render(п["name"], True, (255, 230, 120)), (т[0] + 6, т[1] - 6))
        if аз:
            т = къде(аз.get("map", "krachma"), аз["x"], аз["y"])
            if т:
                r = 7 + (pygame.time.get_ticks() // 300) % 3
                pygame.draw.circle(екран, (0, 0, 0), т, r + 2)
                pygame.draw.circle(екран, (240, 60, 50), т, r)
                pygame.draw.circle(екран, (255, 255, 255), т, 2)
                където = ИМЕНА.get(аз.get("map")) or (карти.get(аз.get("map")) or {}).get("заглавие") or аз.get("map")
                надпис = self._шр(15, True).render("Ти си тук: %s" % където, True, (255, 255, 255))
                фн = pygame.Rect(т[0] + 12, т[1] - 12, надпис.get_width() + 10, надпис.get_height() + 4)
                if фн.right > ш - 10:
                    фн.x = т[0] - фн.w - 12
                pygame.draw.rect(екран, (150, 30, 30), фн, border_radius=5)
                екран.blit(надпис, (фн.x + 5, фн.y + 2))
        заг = self._шр(20, True).render("Картата на селото и околността", True, (255, 230, 170))
        екран.blit(заг, (20, 10))
        п2 = self._шр(13).render("Z или Esc = затвори   ·   червено = ти, жълто = другите играчи", True, (210, 210, 200))
        екран.blit(п2, (ш - п2.get_width() - 20, 16))
