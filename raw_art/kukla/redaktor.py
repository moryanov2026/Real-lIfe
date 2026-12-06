# Редактор на герои (проба, като в The Sims) - пуска се отделно: python redaktor.py
# Стрелки нагоре/надолу - избор на ред; наляво/надясно - смяна на стойността;
# Tab - смяна на позата; S - запис в герой.json; Esc - изход.
import json, os, sys
import pygame
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from geroi import лист_на, ПЕРУКИ, МЪЖКИ_ПЕРУКИ, ДЕТСКИ_ПЕРУКИ, МЪЖЕ_С_ЛИЦА, ЖЕНИ_С_ПЕРУКИ
from kozha import ТОНОВЕ
from glava import ЦВЕТОВЕ_КОСА, ЦВЕТОВЕ_ПЛАТ, ЦВЕТОВЕ_ОЧИ

ТЕЛА = [т for т in ["m_pulen", "m_slab", "m_mus", "zh_slab", "zh_pulna", "yunosha", "devoyka",
                    "momche", "momiche", "dyado", "baba"] if os.path.exists(f"{т}/listove/info.json")]
ИМЕНА_ТЕЛА = {"m_pulen": "мъж пълен", "m_slab": "мъж слаб", "m_mus": "мъж мускулест", "zh_slab": "жена слаба",
              "zh_pulna": "жена пълна", "yunosha": "юноша", "devoyka": "девойка", "momche": "момче",
              "momiche": "момиче", "dyado": "дядо", "baba": "баба"}
ПОЗИ = ["hodi_otpred", "hodi_strana", "hodi_otzad", "horo_otpred", "sedi_strana", "kopae", "pregrashta_otpred"]

РЕДОВЕ = [  # (ключ, надпис, възможни стойности)
    ("тяло", "Тяло", ТЕЛА),
    ("лице", "Лице", [None, "bulgarka", "sivoochka", "zagorelka", "chernokosa", "chicho", "mlad", "mazh2", "mazh3", "mazh4", "mazh5", "mazh6", "mazh7", "mazh8", "dyado", "dyado2", "dyado3", "dyado4", "baba", "baba2", "baba3", "momche", "momiche"]),
    ("кожа", "Кожа", list(ТОНОВЕ)),
    ("пълнота", "Пълнота", [0.9, 0.95, 1.0, 1.05, 1.1]),
    ("ръст", "Ръст", [0.94, 0.97, 1.0, 1.03, 1.06]),
    ("гърди", "Гърди (жени)", [0, 1, 2, 3]),
    ("коса", "Коса", [None] + [к for к in ПЕРУКИ if os.path.exists(f"kosi/{ПЕРУКИ[к]}_otpred.png")]),
    ("цвят_коса", "Цвят на косата", list(ЦВЕТОВЕ_КОСА)),
    ("очи", "Очи", list(ЦВЕТОВЕ_ОЧИ)),
    ("вежди", "Вежди", ["обикновени", "гъсти"]),
    ("мустаци", "Мустаци", [None, "нови", "тънки", "обикновени", "дълги"]),
    ("брада", "Брада", [None, "нова", "къса", "дълга"]),
    ("забрадка", "Забрадка", [None] + list(ЦВЕТОВЕ_ПЛАТ)),
    ("шапка", "Шапка", [None, "калпак", "сламена"]),
    ("горнище", "Горнище", [None] + list(ЦВЕТОВЕ_ПЛАТ)),
    ("долнище", "Долнище", [None] + list(ЦВЕТОВЕ_ПЛАТ)),
    ("пояс", "Пояс", [None] + list(ЦВЕТОВЕ_ПЛАТ)),
    ("пола", "Пола", [None] + list(ЦВЕТОВЕ_ПЛАТ)),
    ("престилка", "Престилка", [None] + list(ЦВЕТОВЕ_ПЛАТ)),
    ("елек", "Елек", [None] + list(ЦВЕТОВЕ_ПЛАТ)),
]


import random

ЖЕНСКИ_ТЕЛА = {"zh_slab", "zh_pulna", "devoyka", "momiche", "baba"}
ДЕЦА = {"momche", "momiche"}
СТАРИ = {"dyado", "baba"}
СВЕТЛИ_ПЛАТОВЕ = [ц for ц in ЦВЕТОВЕ_ПЛАТ if ц not in ("черна", "кафява")]


def случаен_герой():
    """Случаен селянин с разумни правила (клавиш R в редактора)."""
    т = random.choice(ТЕЛА)
    жена, дете, стар = т in ЖЕНСКИ_ТЕЛА, т in ДЕЦА, т in СТАРИ
    г = {"тяло": т, "кожа": random.choice(list(ТОНОВЕ)),
         "пълнота": random.choice([0.95, 1.0, 1.0, 1.05]), "ръст": random.choice([0.97, 1.0, 1.0, 1.03]),
         "цвят_коса": random.choice(["сива", "бяла"]) if стар else random.choice(["черна", "кафява", "кестенява", "руса", "червена"]),
         "очи": random.choice(list(ЦВЕТОВЕ_ОЧИ)), "вежди": random.choice(["обикновени", "гъсти"]),
         "горнище": random.choice(["бяла", "бяла", "жълта", "синя"]),   # предимно светли ризи
         "пояс": random.choice([None, "червена", "зелена", "синя"])}
    def коси_за(тяло):                       # прическите, които стават на това тяло
        return [к for к in ПЕРУКИ if os.path.exists(f"kosi/{ПЕРУКИ[к]}_otpred.png") and тяло in
                (ДЕТСКИ_ПЕРУКИ[к] if к in ДЕТСКИ_ПЕРУКИ else МЪЖЕ_С_ЛИЦА if к in МЪЖКИ_ПЕРУКИ else ЖЕНИ_С_ПЕРУКИ)] or [None]
    if жена:
        г.update(коса=random.choice(коси_за(т)), гърди=0 if т == "momiche" else random.choice([1, 2, 3]),
                 пола=random.choice(СВЕТЛИ_ПЛАТОВЕ), престилка=random.choice([None, None] + СВЕТЛИ_ПЛАТОВЕ),
                 забрадка=random.choice([None, "бяла", "червена"]) if not дете else None)
    else:
        г.update(коса=random.choice(коси_за(т) + [None]),
                 долнище=random.choice(["бяла", "кафява", "синя"]),
                 шапка=random.choice([None, None, "калпак", "сламена"]),
                 елек=random.choice([None, None, "кафява", "червена"]) if not дете else None)
        if not дете and т != "yunosha":
            г.update(мустаци=random.choice([None, "нови", "тънки", "обикновени", "дълги"]),
                     брада=random.choice([None, None, "къса", "дълга"]))
    return г


def надпис(ключ, ст):
    if ст is None:
        return "обичайното за тялото" if ключ == "лице" else "няма"
    if ключ == "тяло":
        return ИМЕНА_ТЕЛА.get(ст, ст)
    if ключ == "гърди":
        return ["плоски", "малки", "средни", "по-големи"][ст]
    if isinstance(ст, float):
        return f"{int(round(ст * 100))}%"
    return str(ст)


def към_pygame(im):
    return pygame.image.fromstring(im.tobytes(), im.size, "RGBA").convert_alpha()


def main():
    pygame.init()
    екран = pygame.display.set_mode((900, 650))
    pygame.display.set_caption("Real Life - редактор на герои")
    шрифт = pygame.font.SysFont("arial", 18)
    малък = pygame.font.SysFont("arial", 16)
    герой = {"тяло": ТЕЛА[0], "кожа": "средна", "пълнота": 1.0, "ръст": 1.0, "гърди": 1, "коса": "мъжка къса",
             "цвят_коса": "кафява", "вежди": "обикновени", "мустаци": None, "брада": None, "забрадка": None}
    if os.path.exists("герой.json"):
        герой.update(json.load(open("герой.json", encoding="utf-8")))
    ред, поза_и, кадър, време = 0, 3, 0, 0
    кеш = {}
    часовник = pygame.time.Clock()

    def кадри():
        ключ = (json.dumps(герой, sort_keys=True, ensure_ascii=False), ПОЗИ[поза_и])
        if ключ not in кеш:
            лист = лист_на(герой, ПОЗИ[поза_и])
            n = лист.width // 176
            кеш[ключ] = [към_pygame(лист.crop((i * 176, 0, i * 176 + 176, 176)).resize((352, 352), Image.NEAREST))
                         for i in range(n)]
        return кеш[ключ]

    работи = True
    while работи:
        for с in pygame.event.get():
            if с.type == pygame.QUIT:
                работи = False
            elif с.type == pygame.KEYDOWN:
                if с.key == pygame.K_ESCAPE:
                    работи = False
                elif с.key == pygame.K_UP:
                    ред = (ред - 1) % len(РЕДОВЕ)
                elif с.key == pygame.K_DOWN:
                    ред = (ред + 1) % len(РЕДОВЕ)
                elif с.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    ключ, _, стойности = РЕДОВЕ[ред]
                    i = стойности.index(герой.get(ключ)) if герой.get(ключ) in стойности else 0
                    i = (i + (1 if с.key == pygame.K_RIGHT else -1)) % len(стойности)
                    герой[ключ] = стойности[i]
                elif с.key == pygame.K_r:
                    герой.clear(); герой.update(случаен_герой())
                elif с.key == pygame.K_TAB:
                    поза_и = (поза_и + 1) % len(ПОЗИ)
                elif с.key == pygame.K_s:
                    json.dump(герой, open("герой.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        време += часовник.tick(30)
        if време > 130:
            време, кадър = 0, кадър + 1
        екран.fill((58, 74, 52))
        pygame.draw.ellipse(екран, (44, 56, 40), (90, 430, 260, 40))
        кк = кадри()
        екран.blit(кк[кадър % len(кк)], (44, 90))
        екран.blit(малък.render(f"поза: {ПОЗИ[поза_и]}   (Tab)", True, (220, 220, 200)), (40, 615))
        for i, (ключ, име, _) in enumerate(РЕДОВЕ):
            y = 24 + i * 30
            избран = i == ред
            if избран:
                pygame.draw.rect(екран, (96, 120, 84), (450, y - 4, 420, 28), border_radius=6)
            екран.blit(шрифт.render(име, True, (240, 236, 220)), (465, y))
            ст = "◀ " + надпис(ключ, герой.get(ключ)) + " ▶" if избран else надпис(ключ, герой.get(ключ))
            екран.blit(шрифт.render(ст, True, (255, 220, 140) if избран else (200, 200, 190)), (660, y))
        екран.blit(малък.render("↑↓ избор  ←→ промяна  R случаен  S запис  Esc изход", True, (200, 200, 190)), (465, 615))
        pygame.display.flip()
        if os.environ.get("SNIMKA"):          # само снимка на екрана (за проба)
            pygame.image.save(екран, "redaktor_snimka.png"); работи = False
    pygame.quit()


if __name__ == "__main__":
    main()
