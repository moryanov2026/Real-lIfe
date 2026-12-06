# Редактор за наместване на перуките (косите) върху главата - с мишка.
# Пускане: двоен клик на kosi_redaktor.bat
#
#   Влачене с левия бутон (върху човечето или голямата глава) - местиш перуката
#   Колелцето на мишката - по-голяма / по-малка
#   Бутоните вдясно - перука, поза, тяло, лице, цвят, кадър, анимация, нулиране, ЗАПИС
#   (и клавиши: стрелки, [ ], K, Tab, B, L, C, R, S, Space=анимация, Esc)
# Поправката важи за перуката и посоката (отпред/отстрани/отзад) - за ВСИЧКИ тела.
import json, os
import pygame
from PIL import Image
import kosa_mage
import lica
from geroi import лист_на, ПЕРУКИ
from glava import ЦВЕТОВЕ_КОСА

ТЕЛА = [т for т in ["zh_slab", "zh_pulna", "devoyka", "m_pulen", "m_slab", "m_mus", "yunosha", "dyado", "baba"] if os.path.exists(f"{т}/listove/info.json")]   # перуките - само на жените
ПОЗИ = ["hodi_otpred", "hodi_strana", "hodi_otzad", "horo_otpred", "sedi_strana", "kopae"]
ЛИЦА = [None] + sorted(f[:-len("_otpred.png")] for f in os.listdir("lica")
                       if f.endswith("_otpred.png") and os.path.exists("lica/" + f.replace("_otpred", "_otzad")))
ВИДОВЕ = list(ПЕРУКИ)
ЦВЕТОВЕ = list(ЦВЕТОВЕ_КОСА)
МАЛЪК, ГОЛЯМ = 3, 7          # увеличение: цялото човече и главата


def посока_на(поза):
    return "отзад" if "otzad" in поза else ("отстрани" if "strana" in поза or поза == "kopae" else "отпред")


def към_pygame(im):
    return pygame.image.frombuffer(im.tobytes(), im.size, "RGBA").convert_alpha()


class Бутон:
    def __init__(self, x, y, w, h, текст, действие):
        self.r, self.текст, self.действие = pygame.Rect(x, y, w, h), текст, действие


def main():
    pygame.init()
    екран = pygame.display.set_mode((1180, 700))
    pygame.display.set_caption("Real Life - наместване на косите")
    шрифт = pygame.font.SysFont("arial", 18)
    малък = pygame.font.SysFont("arial", 15)
    с = {"тяло": 0, "поза": 0, "вид": 0, "лице": min(1, len(ЛИЦА) - 1), "цвят": 1, "кадър": 0,
         "анимация": False, "съобщ": "", "режим": "коса"}
    кеш = {}

    def поправка():
        пос = посока_на(ПОЗИ[с["поза"]])
        if с["режим"] == "лице" and ЛИЦА[с["лице"]]:       # наместване на лицето (главата от Mage)
            return lica.НАГЛАСЯНЕ_ЛИЦА.setdefault(ЛИЦА[с["лице"]], {}).setdefault(пос, {"dx": 0, "dy": 0, "m": 1.0})
        вид = ПЕРУКИ[ВИДОВЕ[с["вид"]]]
        return kosa_mage.НАГЛАСЯНЕ.setdefault(вид, {}).setdefault(пос, {"dx": 0, "dy": 0, "m": 1.0})

    def слой():
        return lica.ред_на_слоевете(ТЕЛА[с["тяло"]], ПОЗИ[с["поза"]], с["кадър"] % 8)

    def смени_слой():
        р = lica.РЕДОВЕ[(lica.РЕДОВЕ.index(слой()) + 1) % len(lica.РЕДОВЕ)]
        lica.СЛОЕВЕ.setdefault(ТЕЛА[с["тяло"]], {}).setdefault(ПОЗИ[с["поза"]], {})[str(с["кадър"] % 8)] = р
        с["съобщ"] = ""

    def картинка():
        п = поправка()
        ключ = (с["тяло"], с["поза"], с["вид"], с["лице"], с["цвят"], с["кадър"], п["dx"], п["dy"], п["m"],
                json.dumps(kosa_mage.РЪЧНИ, sort_keys=True), json.dumps(lica.НАГЛАСЯНЕ_ЛИЦА, sort_keys=True),
                json.dumps(lica.СЛОЕВЕ, sort_keys=True))
        if ключ not in кеш:
            г = {"тяло": ТЕЛА[с["тяло"]], "коса": ВИДОВЕ[с["вид"]], "цвят_коса": ЦВЕТОВЕ[с["цвят"]], "кожа": "средна"}
            if ЛИЦА[с["лице"]]:
                г["лице"] = ЛИЦА[с["лице"]]
            лист = лист_на(г, ПОЗИ[с["поза"]], само=с["кадър"])
            n = лист.width // 176
            i = с["кадър"] % n
            к = лист.crop((i * 176, 0, i * 176 + 176, 176))
            тяло, поза = ТЕЛА[с["тяло"]], ПОЗИ[с["поза"]]
            сур = json.load(open(f"{тяло}/listove/info.json"))["глави"][поза][:n]
            цял = Image.open(f"{тяло}/listove/{поза}.png").convert("RGBA")
            info = kosa_mage.оправи_рамки([цял.crop((j * 176, 0, j * 176 + 176, 176)) for j in range(n)], сур, тяло, поза)[i]
            if len(кеш) > 60:
                кеш.clear()
            кеш[ключ] = (к, info, n)
        return кеш[ключ]

    def смени(ключ, d, брой):
        с[ключ] = (с[ключ] + d) % брой
        с["съобщ"] = ""

    def запис():
        json.dump(kosa_mage.НАГЛАСЯНЕ, open(kosa_mage.НАГЛ_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(kosa_mage.РЪЧНИ, open(kosa_mage.РЪЧНИ_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(lica.НАГЛАСЯНЕ_ЛИЦА, open(lica.ЛИЦА_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(lica.СЛОЕВЕ, open(lica.СЛОЕВЕ_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        с["съобщ"] = "Записано (коси, рамки, лица, слоеве)"

    X = 830
    бутони = []
    редове = [("Перука", "вид", len(ВИДОВЕ)), ("Поза", "поза", len(ПОЗИ)), ("Тяло", "тяло", len(ТЕЛА)),
              ("Лице", "лице", len(ЛИЦА)), ("Цвят", "цвят", len(ЦВЕТОВЕ)), ("Кадър", "кадър", 8)]
    for i, (име, ключ, брой) in enumerate(редове):
        y = 30 + i * 46
        бутони.append(Бутон(X, y, 40, 36, "◀", lambda k=ключ, b=брой: смени(k, -1, b)))
        бутони.append(Бутон(X + 290, y, 40, 36, "▶", lambda k=ключ, b=брой: смени(k, 1, b)))
    y0 = 30 + len(редове) * 46 + 10
    бутони.append(Бутон(X, y0, 160, 40, "Анимация", lambda: с.update(анимация=not с["анимация"])))
    бутони.append(Бутон(X + 170, y0, 160, 40, "Нулирай", lambda: поправка().update(dx=0, dy=0, m=1.0)))
    def режим():
        с["режим"] = {"коса": "лице", "лице": "глава", "глава": "коса"}[с["режим"]]
    бутони.append(Бутон(X, y0 + 100, 330, 40, "Режим: коса / лице / рамка", режим))
    бутони.append(Бутон(X, y0 + 150, 330, 40, "Слоеве (този кадър)", смени_слой))
    бутони.append(Бутон(X, y0 + 50, 75, 40, "−", lambda: поправка().update(m=round(поправка()["m"] - 0.01, 3))))
    бутони.append(Бутон(X + 85, y0 + 50, 75, 40, "+", lambda: поправка().update(m=round(поправка()["m"] + 0.01, 3))))
    бутони.append(Бутон(X + 170, y0 + 50, 160, 40, "ЗАПИШИ", запис))

    влачи, начало, начални = None, None, None
    време, часовник = 0, pygame.time.Clock()
    работи = True
    while работи:
        к, глава, n = картинка()
        x0, y0г, x1, y1 = глава
        цг = ((x0 + x1) // 2, (y0г + y1) // 2 + 4)
        ГЛ_ЗОНА = pygame.Rect(570 - 0, 30, 240, 0)   # само за ширина
        ляво = pygame.Rect(10, 30, 176 * МАЛЪК, 176 * МАЛЪК)
        дясно = pygame.Rect(560, 30, 250, 330)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                работи = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for б in бутони:
                    if б.r.collidepoint(e.pos):
                        б.действие(); break
                else:
                    if ляво.collidepoint(e.pos) or дясно.collidepoint(e.pos):
                        влачи = МАЛЪК if ляво.collidepoint(e.pos) else ГОЛЯМ
                        начало, начални = e.pos, (поправка()["dx"], поправка()["dy"])
                        начална_глава = list(картинка()[1])
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                влачи = None
            elif e.type == pygame.MOUSEMOTION and влачи:
                if с["режим"] in ("коса", "лице"):        # косата - по 1/4 пиксел, лицето - по цял
                    ddx = round((e.pos[0] - начало[0]) / влачи * 4) / 4
                    ddy = round((e.pos[1] - начало[1]) / влачи * 4) / 4
                else:                                   # главата - по цял пиксел
                    ddx = round((e.pos[0] - начало[0]) / влачи); ddy = round((e.pos[1] - начало[1]) / влачи)
                if с["режим"] == "лице":
                    ddx, ddy = round(ddx), round(ddy)
                if с["режим"] in ("коса", "лице"):
                    п = поправка()
                    п["dx"] = начални[0] + ddx
                    п["dy"] = начални[1] + ddy
                else:                                   # местим рамката на главата за ТОЗИ кадър
                    г = начална_глава
                    kosa_mage.РЪЧНИ.setdefault(ТЕЛА[с["тяло"]], {}).setdefault(ПОЗИ[с["поза"]], {})[
                        str(с["кадър"] % 8)] = [г[0] + ddx, г[1] + ddy, г[2] + ddx, г[3] + ddy]
            elif e.type == pygame.MOUSEWHEEL:
                п = поправка(); п["m"] = round(п["m"] + 0.01 * e.y, 3)
            elif e.type == pygame.KEYDOWN:
                п = поправка()
                стъпка = 1 if (pygame.key.get_mods() & pygame.KMOD_SHIFT) or с["режим"] == "лице" else 0.25
                клав = {pygame.K_LEFT: ("dx", -стъпка), pygame.K_RIGHT: ("dx", стъпка), pygame.K_UP: ("dy", -стъпка), pygame.K_DOWN: ("dy", стъпка)}
                if e.key == pygame.K_ESCAPE: работи = False
                elif e.key in клав: п[клав[e.key][0]] = round(п[клав[e.key][0]] + клав[e.key][1], 2)
                elif e.key == pygame.K_LEFTBRACKET: п["m"] = round(п["m"] - 0.01, 3)
                elif e.key == pygame.K_RIGHTBRACKET: п["m"] = round(п["m"] + 0.01, 3)
                elif e.key == pygame.K_r: п.update(dx=0, dy=0, m=1.0)
                elif e.key == pygame.K_k: смени("вид", 1, len(ВИДОВЕ))
                elif e.key == pygame.K_TAB: смени("поза", 1, len(ПОЗИ))
                elif e.key == pygame.K_b: смени("тяло", 1, len(ТЕЛА))
                elif e.key == pygame.K_l: смени("лице", 1, len(ЛИЦА))
                elif e.key == pygame.K_c: смени("цвят", 1, len(ЦВЕТОВЕ))
                elif e.key == pygame.K_SPACE: с["анимация"] = not с["анимация"]
                elif e.key == pygame.K_s: запис()
                elif e.key == pygame.K_m: режим()
                elif e.key == pygame.K_o: смени_слой()
        време += часовник.tick(30)
        if с["анимация"] and време > 160:
            време = 0; с["кадър"] = (с["кадър"] + 1) % n
        к, глава, n = картинка()
        екран.fill((58, 74, 52))
        екран.blit(към_pygame(к.resize((176 * МАЛЪК, 176 * МАЛЪК), Image.NEAREST)), ляво.topleft)
        if с["режим"] == "глава":
            gx0, gy0, gx1, gy1 = глава
            pygame.draw.rect(екран, (255, 220, 80), (ляво.x + gx0 * МАЛЪК, ляво.y + gy0 * МАЛЪК,
                                                     (gx1 - gx0) * МАЛЪК, (gy1 - gy0) * МАЛЪК), 2)
        # голямата глава
        x0, y0г, x1, y1 = глава
        цx, цy = (x0 + x1) // 2, y0г + (y1 - y0г) // 2 + 6
        изр = к.crop((цx - 18, y0г - 9, цx + 18, y0г + 38))
        pygame.draw.rect(екран, (44, 56, 40), дясно)
        екран.blit(към_pygame(изр.resize((36 * ГОЛЯМ, 47 * ГОЛЯМ), Image.NEAREST)), (дясно.x - 1, дясно.y))
        # бутони и надписи
        имена = {"вид": ВИДОВЕ[с["вид"]], "поза": f"{ПОЗИ[с['поза']]} ({посока_на(ПОЗИ[с['поза']])})",
                 "тяло": ТЕЛА[с["тяло"]], "лице": ЛИЦА[с["лице"]] or "старото",
                 "цвят": ЦВЕТОВЕ[с["цвят"]], "кадър": f"{с['кадър'] % n + 1} от {n}"}
        for i, (име, ключ, _) in enumerate(редове):
            y = 30 + i * 46
            екран.blit(шрифт.render(f"{име}: {имена[ключ]}", True, (240, 236, 220)), (X + 50, y + 8))
        мишка = pygame.mouse.get_pos()
        for б in бутони:
            pygame.draw.rect(екран, (110, 140, 96) if б.r.collidepoint(мишка) else (86, 110, 76), б.r, border_radius=6)
            т = шрифт.render(б.текст, True, (255, 250, 235))
            екран.blit(т, т.get_rect(center=б.r.center))
        п = поправка()
        обяснение = {"коса": "(влачиш косата - за тази перука и посока)",
                     "лице": "(влачиш лицето, колелцето - размер; за това лице и посока)" if ЛИЦА[с["лице"]] else "(избери лице!)",
                     "глава": "(влачиш жълтата рамка на главата - само за този кадър)"}[с["режим"]]
        инфо = [f"РЕЖИМ: {с['режим'].upper()}   " + обяснение,
                f"СЛОЕВЕ в този кадър: {слой()}   (бутон 'Слоеве' или O)",
                f"Наляво/надясно: {п['dx']:+.2f}    Нагоре/надолу: {п['dy']:+.2f}    Размер: {п['m']:.2f}   (стрелки ¼ пиксел, Shift+стрелка - 1)",
                "Влачи с мишката (върху човечето или голямата глава). Колелцето - размер.",
                "M - смяна на режима.  Слоеве: кирка отпред / коса отпред / глава отпред.",
                "Накрая ЗАПИШИ (или S) - пазят се косите, лицата, рамките и слоевете."]
        for i, т in enumerate(инфо):
            екран.blit(малък.render(т, True, (230, 226, 210)), (10, 562 + i * 22))
        if с["съобщ"]:
            екран.blit(шрифт.render(с["съобщ"], True, (255, 220, 140)), (X, y0 + 200))
        pygame.display.flip()
        if os.environ.get("SNIMKA"):
            pygame.image.save(екран, "kosi_redaktor_snimka.png"); работи = False
    pygame.quit()


if __name__ == "__main__":
    main()
