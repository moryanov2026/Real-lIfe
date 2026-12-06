# Редактор за мъжете: лице, коса, мустаци, брада - и цветът на всяко поотделно.
# Пускане: двоен клик на mazhe_redaktor.bat
#
#   Бутоните вдясно (◀ ▶) - избираш тяло, поза, лице, коса, мустаци, брада, цветове, кожа, кадър
#   Режим "Наместване": влачиш с мишката избраното (коса / мустаци / брада / лице),
#   колелцето - по-голямо / по-малко, стрелките - по малко.
#   ЗАПИШИ (или S) - пази наместването и героя (mazhe/geroi.json).
import json, os
import pygame
from PIL import Image
import kosa_mage
import lica
from geroi import лист_на, МЪЖЕ_С_ЛИЦА, МЪЖКИ_ЛИЦА, МЪЖКИ_ПЕРУКИ, МУСТАЦИ_MAGE, БРАДИ_MAGE, ПЕРУКИ
from glava import ЦВЕТОВЕ_КОСА
from kozha import ТОНОВЕ

ТЕЛА = [т for т in ["m_pulen", "m_slab", "m_mus", "yunosha", "dyado"] if т in МЪЖЕ_С_ЛИЦА and os.path.exists(f"{т}/listove/info.json")]
ПОЗИ = ["hodi_otpred", "hodi_strana", "hodi_otzad", "horo_otpred", "sedi_strana", "kopae"]
ЛИЦА = [None] + sorted(МЪЖКИ_ЛИЦА)
КОСИ = [None] + [к for к in ПЕРУКИ if к in МЪЖКИ_ПЕРУКИ and os.path.exists(f"kosi/{ПЕРУКИ[к]}_otpred.png")]
МУСТАЦИ = [None] + [к for к, в in МУСТАЦИ_MAGE.items() if os.path.exists(f"kosi/{в}_otpred.png")]
БРАДИ = [None] + [к for к, в in БРАДИ_MAGE.items() if os.path.exists(f"kosi/{в}_otpred.png")]
ЦВЕТОВЕ = list(ЦВЕТОВЕ_КОСА)
КОЖИ = list(ТОНОВЕ)
НАМЕСТВАНЕ = [("коса", "коса"), ("мустаци", "мустаци"), ("брада", "брада"), ("лице", None), ("точка на устата", "уста")]
ГЕРОИ_ФАЙЛ = os.path.join("mazhe", "geroi.json")
УВ, ГЛ = 3, 7          # увеличение: цялото човече и главата


def посока_на(поза):
    return "отзад" if "otzad" in поза else ("отстрани" if "strana" in поза or поза == "kopae" else "отпред")


def към_pygame(im):
    return pygame.image.frombuffer(im.tobytes(), im.size, "RGBA").convert_alpha()


class Бутон:
    def __init__(self, x, y, w, h, текст, действие):
        self.r, self.текст, self.действие = pygame.Rect(x, y, w, h), текст, действие


def main():
    pygame.init()
    екран = pygame.display.set_mode((1220, 760))
    pygame.display.set_caption("Real Life - редактор на мъжете")
    шрифт = pygame.font.SysFont("arial", 18)
    малък = pygame.font.SysFont("arial", 15)
    с = {"тяло": 0, "поза": 0, "лице": 1 if len(ЛИЦА) > 1 else 0, "коса": 1, "мустаци": 1, "брада": 0,
         "цвят_коса": ЦВЕТОВЕ.index("кафява") if "кафява" in ЦВЕТОВЕ else 0,
         "цвят_мустаци": ЦВЕТОВЕ.index("кафява") if "кафява" in ЦВЕТОВЕ else 0,
         "цвят_брада": ЦВЕТОВЕ.index("кафява") if "кафява" in ЦВЕТОВЕ else 0,
         "кожа": КОЖИ.index("средна") if "средна" in КОЖИ else 0, "кадър": 0,
         "анимация": False, "нам": 0, "съобщ": ""}
    кеш = {}

    def герой():
        г = {"тяло": ТЕЛА[с["тяло"]], "кожа": КОЖИ[с["кожа"]],
             "цвят_коса": ЦВЕТОВЕ[с["цвят_коса"]], "цвят_мустаци": ЦВЕТОВЕ[с["цвят_мустаци"]],
             "цвят_брада": ЦВЕТОВЕ[с["цвят_брада"]]}
        for ключ, списък in (("лице", ЛИЦА), ("коса", КОСИ), ("мустаци", МУСТАЦИ), ("брада", БРАДИ)):
            if списък[с[ключ]]:
                г[ключ] = списък[с[ключ]]
        return г

    def поправка():
        пос = посока_на(ПОЗИ[с["поза"]])
        име, вид = НАМЕСТВАНЕ[с["нам"]]
        if вид == "уста":                                 # точката на устата не се влачи - само се цъка
            return {"dx": 0, "dy": 0, "m": 1.0}
        if вид is None:                                   # лицето
            л = ЛИЦА[с["лице"]] or "chicho"
            return lica.НАГЛАСЯНЕ_ЛИЦА.setdefault(л, {}).setdefault(пос, {"dx": 0, "dy": 0, "m": 1.0})
        избор = {"коса": (КОСИ, ПЕРУКИ), "мустаци": (МУСТАЦИ, МУСТАЦИ_MAGE), "брада": (БРАДИ, БРАДИ_MAGE)}[вид]
        стойност = избор[0][с[вид]]
        вид = избор[1].get(стойност) if стойност else None
        if not вид:
            return {"dx": 0, "dy": 0, "m": 1.0}             # нищо не е избрано - няма какво да се мести
        return kosa_mage.НАГЛАСЯНЕ.setdefault(вид, {}).setdefault(пос, {"dx": 0, "dy": 0, "m": 1.0})

    def картинка():
        г = герой()
        ключ = (json.dumps(г, sort_keys=True), с["поза"], с["кадър"],
                json.dumps(kosa_mage.НАГЛАСЯНЕ, sort_keys=True), json.dumps(lica.НАГЛАСЯНЕ_ЛИЦА, sort_keys=True),
                json.dumps(lica.УСТА, sort_keys=True))
        if ключ not in кеш:
            лист = лист_на(г, ПОЗИ[с["поза"]], само=с["кадър"])
            n = лист.width // 176
            i = с["кадър"] % n
            к = лист.crop((i * 176, 0, i * 176 + 176, 176))
            тяло, поза = ТЕЛА[с["тяло"]], ПОЗИ[с["поза"]]
            сур = json.load(open(f"{тяло}/listove/info.json"))["глави"][поза][:n]
            цял = Image.open(f"{тяло}/listove/{поза}.png").convert("RGBA")
            рамка = kosa_mage.оправи_рамки([цял.crop((j * 176, 0, j * 176 + 176, 176)) for j in range(n)], сур, тяло, поза)[i]
            if len(кеш) > 60:
                кеш.clear()
            кеш[ключ] = (к, рамка, n, dict(lica.ПОСЛЕДНО))
        с["посл"] = кеш[ключ][3]
        return кеш[ключ][:3]

    def последно():
        return с.get("посл") or {}

    def точка_уста():
        п = последно()
        т = lica.УСТА.get(п.get("лице"), {}).get(п.get("посока")) if п else None
        return (п["x"] + т[0] * п["m"], п["y"] + т[1] * п["m"]) if т else None

    def смени(ключ, d, брой):
        с[ключ] = (с[ключ] + d) % брой
        с["съобщ"] = ""

    def запис():
        json.dump(kosa_mage.НАГЛАСЯНЕ, open(kosa_mage.НАГЛ_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(lica.НАГЛАСЯНЕ_ЛИЦА, open(lica.ЛИЦА_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(lica.УСТА, open(lica.УСТА_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.makedirs("mazhe", exist_ok=True)
        try:
            герои = json.load(open(ГЕРОИ_ФАЙЛ, encoding="utf-8"))
        except Exception:
            герои = []
        герои.append(герой())
        json.dump(герои, open(ГЕРОИ_ФАЙЛ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        с["съобщ"] = f"Записано! (героят е №{len(герои)} в mazhe/geroi.json)"

    X = 830
    редове = [("Тяло", "тяло", ТЕЛА), ("Поза", "поза", ПОЗИ), ("Лице", "лице", ЛИЦА), ("Коса", "коса", КОСИ),
              ("Цвят коса", "цвят_коса", ЦВЕТОВЕ), ("Мустаци", "мустаци", МУСТАЦИ), ("Цвят мустаци", "цвят_мустаци", ЦВЕТОВЕ),
              ("Брада", "брада", БРАДИ), ("Цвят брада", "цвят_брада", ЦВЕТОВЕ), ("Кожа", "кожа", КОЖИ),
              ("Кадър", "кадър", list(range(8))), ("Наместваш", "нам", НАМЕСТВАНЕ)]
    бутони = []
    for i, (име, ключ, списък) in enumerate(редове):
        y = 20 + i * 44
        бутони.append(Бутон(X, y, 40, 36, "◀", lambda k=ключ, b=len(списък): смени(k, -1, b)))
        бутони.append(Бутон(X + 330, y, 40, 36, "▶", lambda k=ключ, b=len(списък): смени(k, 1, b)))
    y0 = 20 + len(редове) * 44 + 6
    бутони.append(Бутон(X, y0, 120, 38, "Анимация", lambda: с.update(анимация=not с["анимация"])))
    бутони.append(Бутон(X + 125, y0, 120, 38, "Нулирай", lambda: поправка().update(dx=0, dy=0, m=1.0)))
    бутони.append(Бутон(X + 250, y0, 120, 38, "ЗАПИШИ", запис))

    def размер(с_):                                   # по-голямо / по-малко (с_ = стъпка)
        п = поправка(); п["m"] = round(max(0.3, min(3.0, п["m"] + с_)), 3)
    бутони.append(Бутон(X, y0 + 44, 120, 38, "Размер −", lambda: размер(-0.02)))
    бутони.append(Бутон(X + 125, y0 + 44, 120, 38, "Размер +", lambda: размер(0.02)))
    бутони.append(Бутон(X + 250, y0 + 44, 120, 38, "Размер 1.00", lambda: поправка().update(m=1.0)))

    влачи, начало, начални = None, None, None
    време, часовник = 0, pygame.time.Clock()
    работи = True
    while работи:
        к, глава, n = картинка()
        ляво = pygame.Rect(10, 20, 176 * УВ, 176 * УВ)
        дясно = pygame.Rect(560, 20, 252, 330)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                работи = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for б in бутони:
                    if б.r.collidepoint(e.pos):
                        б.действие(); break
                else:
                    if НАМЕСТВАНЕ[с["нам"]][1] == "уста" and (ляво.collidepoint(e.pos) or дясно.collidepoint(e.pos)):
                        if ляво.collidepoint(e.pos):
                            fx, fy = (e.pos[0] - ляво.x) / УВ, (e.pos[1] - ляво.y) / УВ
                        else:
                            fx = (глава[0] + глава[2]) // 2 - 18 + (e.pos[0] - дясно.x) / ГЛ
                            fy = глава[1] - 9 + (e.pos[1] - дясно.y) / ГЛ
                        п_ = последно()
                        if п_:
                            lica.запиши_уста(fx, fy, п_)
                            с["съобщ"] = "Точката на устата е сложена (за това лице и посока)"
                        else:
                            с["съобщ"] = "Първо избери лице - точката е за лицето"
                    elif ляво.collidepoint(e.pos) or дясно.collidepoint(e.pos):
                        влачи = УВ if ляво.collidepoint(e.pos) else ГЛ
                        начало, начални = e.pos, (поправка()["dx"], поправка()["dy"])
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                влачи = None
            elif e.type == pygame.MOUSEMOTION and влачи:
                стъпка = 1 if НАМЕСТВАНЕ[с["нам"]][1] is None else 4     # лицето - по цял пиксел
                п = поправка()
                п["dx"] = начални[0] + round((e.pos[0] - начало[0]) / влачи * стъпка) / стъпка
                п["dy"] = начални[1] + round((e.pos[1] - начало[1]) / влачи * стъпка) / стъпка
            elif e.type == pygame.MOUSEWHEEL:
                размер(0.01 * e.y)
            elif e.type == pygame.KEYDOWN:
                п = поправка()
                ст = 1 if (pygame.key.get_mods() & pygame.KMOD_SHIFT) or НАМЕСТВАНЕ[с["нам"]][1] is None else 0.25
                клав = {pygame.K_LEFT: ("dx", -ст), pygame.K_RIGHT: ("dx", ст), pygame.K_UP: ("dy", -ст), pygame.K_DOWN: ("dy", ст)}
                if e.key == pygame.K_ESCAPE: работи = False
                elif e.key in клав: п[клав[e.key][0]] = round(п[клав[e.key][0]] + клав[e.key][1], 2)
                elif e.key == pygame.K_s: запис()
                elif e.key == pygame.K_TAB: смени("поза", 1, len(ПОЗИ))
                elif e.key == pygame.K_SPACE: с["анимация"] = not с["анимация"]
                elif e.key == pygame.K_n: смени("нам", 1, len(НАМЕСТВАНЕ))
                elif e.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS, pygame.K_PAGEUP): размер(0.02 if ст == 1 else 0.005)
                elif e.key in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_PAGEDOWN): размер(-0.02 if ст == 1 else -0.005)
        време += часовник.tick(30)
        if с["анимация"] and време > 160:
            време = 0; с["кадър"] = (с["кадър"] + 1) % n
        к, глава, n = картинка()
        екран.fill((58, 74, 52))
        екран.blit(към_pygame(к.resize((176 * УВ, 176 * УВ), Image.NEAREST)), ляво.topleft)
        x0, y0г, x1, y1 = глава
        цx = (x0 + x1) // 2
        изр = к.crop((цx - 18, y0г - 9, цx + 18, y0г + 38))
        pygame.draw.rect(екран, (44, 56, 40), дясно)
        екран.blit(към_pygame(изр.resize((36 * ГЛ, 47 * ГЛ), Image.NEAREST)), (дясно.x - 1, дясно.y))
        т = точка_уста()
        if т:
            pygame.draw.circle(екран, (255, 40, 40), (int(ляво.x + т[0] * УВ), int(ляво.y + т[1] * УВ)), 4)
            zx = дясно.x + (т[0] - (x0 + x1) // 2 + 18) * ГЛ
            zy = дясно.y + (т[1] - y0г + 9) * ГЛ
            if дясно.collidepoint(zx, zy):
                pygame.draw.circle(екран, (255, 40, 40), (int(zx), int(zy)), 6, 2)
        for i, (име, ключ, списък) in enumerate(редове):
            ст = списък[с[ключ] % len(списък)]
            if ключ == "нам":
                ст = ст[0]
            elif ключ == "кадър":
                ст = f"{с['кадър'] % n + 1} от {n}"
            екран.blit(шрифт.render(f"{име}: {ст if ст is not None else 'няма'}", True, (240, 236, 220)), (X + 50, 20 + i * 44 + 8))
        мишка = pygame.mouse.get_pos()
        for б in бутони:
            pygame.draw.rect(екран, (110, 140, 96) if б.r.collidepoint(мишка) else (86, 110, 76), б.r, border_radius=6)
            т = шрифт.render(б.текст, True, (255, 250, 235))
            екран.blit(т, т.get_rect(center=б.r.center))
        п = поправка()
        инфо = [("ЦЪКНИ върху устата на голямата глава - там отиват мустаците и брадата (червената точка)."
                 if НАМЕСТВАНЕ[с["нам"]][1] == "уста" else "") ,
                f"НАМЕСТВАШ: {НАМЕСТВАНЕ[с['нам']][0].upper()}  ({посока_на(ПОЗИ[с['поза']])})   - сменяш с реда 'Наместваш' или N",
                f"Наляво/надясно: {п['dx']:+.2f}    Нагоре/надолу: {п['dy']:+.2f}    Размер: {п['m']:.2f}",
                "Влачи с мишката. РАЗМЕР: бутоните Размер −/+, колелцето или клавишите + и −. Стрелки - по малко.",
                "Наместването важи за всички мъже в тази посока. Цветовете са за този герой.",
                "ЗАПИШИ (или S) - пази наместването и добавя героя в mazhe/geroi.json."]
        for i, т in enumerate(инфо):
            екран.blit(малък.render(т, True, (230, 226, 210)), (10, 560 + i * 22))
        if с["съобщ"]:
            екран.blit(шрифт.render(с["съобщ"], True, (255, 220, 140)), (10, 700))
        pygame.display.flip()
        if os.environ.get("SNIMKA"):
            pygame.image.save(екран, "mazhe_redaktor_snimka.png"); работи = False
    pygame.quit()


if __name__ == "__main__":
    main()
