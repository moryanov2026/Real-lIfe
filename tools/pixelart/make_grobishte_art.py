# Гробището (Claude, 30.11.2026): гробовете (дървен кръст, железен кръст, каменен паметник), тревата, свещта,
# цветята, кандилото; параклисът и свещникът. Светлината е отгоре вляво. Пускане: python tools/pixelart/make_grobishte_art.py
import os
from PIL import Image, ImageDraw

ПАПКА = os.path.join(os.path.dirname(__file__), "..", "..")
ИЗХОД = os.path.join(ПАПКА, "assets", "grobishte")
os.makedirs(ИЗХОД, exist_ok=True)
ТЪМНО = (40, 30, 26, 255)
ПРЪСТ = [(132, 98, 66, 255), (110, 80, 54, 255), (88, 62, 42, 255), (66, 46, 32, 255)]      # светло -> тъмно
ДЪРВО = [(170, 124, 80, 255), (140, 98, 60, 255), (110, 74, 44, 255), (78, 52, 32, 255)]
ЖЕЛЯЗО = [(150, 156, 168, 255), (108, 114, 126, 255), (72, 76, 88, 255), (44, 46, 56, 255)]
КАМЪК = [(206, 202, 192, 255), (172, 168, 158, 255), (136, 132, 124, 255), (96, 92, 88, 255)]
ТРЕВА = [(120, 168, 70, 255), (88, 136, 52, 255), (62, 104, 40, 255)]


def нов(w=64, h=64):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def могила(d, x0=12, x1=52, y0=40, y1=60):
    """Насипът пръст: овал, отгоре по-светъл."""
    d.ellipse([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=ТЪМНО)
    d.ellipse([x0, y0, x1, y1], fill=ПРЪСТ[2])
    d.ellipse([x0 + 2, y0 + 1, x1 - 4, y1 - 5], fill=ПРЪСТ[1])
    d.ellipse([x0 + 6, y0 + 2, x1 - 12, y1 - 11], fill=ПРЪСТ[0])
    for (x, y) in ((20, 50), (31, 47), (42, 53), (26, 55), (38, 44)):         # бучки
        d.point((x, y), fill=ПРЪСТ[3])


def кръст(d, тонове, cx=32, връх=6, долу=50, ръка_y=16, ширина=4, рамо=12):
    т = тонове
    d.rectangle([cx - ширина // 2 - 1, връх - 1, cx + ширина // 2, долу], fill=ТЪМНО)          # контур
    d.rectangle([cx - рамо - 1, ръка_y - 1, cx + рамо, ръка_y + ширина], fill=ТЪМНО)
    d.rectangle([cx - ширина // 2, връх, cx + ширина // 2 - 1, долу - 1], fill=т[1])
    d.rectangle([cx - рамо, ръка_y, cx + рамо - 1, ръка_y + ширина - 1], fill=т[1])
    d.line([cx - ширина // 2, връх, cx - ширина // 2, долу - 1], fill=т[0])                   # светло вляво
    d.line([cx - рамо, ръка_y, cx + рамо - 1, ръка_y], fill=т[0])
    d.line([cx + ширина // 2 - 1, връх + 1, cx + ширина // 2 - 1, долу - 1], fill=т[2])       # сянка вдясно
    d.line([cx - рамо, ръка_y + ширина - 1, cx + рамо - 1, ръка_y + ширина - 1], fill=т[2])


def дървен():
    im, d = нов()
    могила(d)
    кръст(d, ДЪРВО)
    d.rectangle([29, 22, 34, 27], fill=ДЪРВО[3]); d.rectangle([30, 23, 33, 26], fill=(220, 206, 170, 255))   # табелката
    for y in (10, 30, 40):                                                    # жилки
        d.point((31, y), fill=ДЪРВО[2])
    return im


def железен():
    im, d = нов()
    могила(d)
    кръст(d, ЖЕЛЯЗО, ширина=4, рамо=12)
    for (x, y) in ((32, 6), (20, 18), (44, 18)):                                # кованите краища (трилистник)
        d.ellipse([x - 3, y - 3, x + 2, y + 2], fill=ТЪМНО)
        d.ellipse([x - 2, y - 2, x + 1, y + 1], fill=ЖЕЛЯЗО[1])
        d.point((x - 1, y - 1), fill=ЖЕЛЯЗО[0])
    d.ellipse([26, 12, 38, 24], outline=ЖЕЛЯЗО[2])                               # пръстенът
    d.ellipse([25, 11, 39, 25], outline=ТЪМНО)
    return im


def каменен():
    im, d = нов()
    d.rectangle([11, 40, 53, 60], fill=ТЪМНО)                                    # плочата
    d.rectangle([12, 41, 52, 59], fill=КАМЪК[1])
    d.rectangle([12, 41, 52, 43], fill=КАМЪК[0])
    d.rectangle([12, 57, 52, 59], fill=КАМЪК[2])
    d.rectangle([15, 46, 49, 55], fill=ПРЪСТ[1])                                 # пръстта с цветя вътре
    d.rounded_rectangle([18, 6, 46, 44], radius=8, fill=ТЪМНО)                  # паметникът
    d.rounded_rectangle([19, 7, 45, 43], radius=7, fill=КАМЪК[1])
    d.rounded_rectangle([19, 7, 31, 43], radius=7, fill=КАМЪК[0])
    d.rectangle([25, 8, 31, 43], fill=КАМЪК[1])
    d.rectangle([42, 12, 45, 43], fill=КАМЪК[2])
    d.rectangle([23, 22, 41, 36], fill=КАМЪК[2]); d.rectangle([24, 23, 40, 35], fill=КАМЪК[0])      # надписът
    for y in (26, 29, 32):
        d.line([26, y, 38, y], fill=КАМЪК[3])
    d.rectangle([31, 10, 32, 19], fill=КАМЪК[3]); d.rectangle([28, 13, 35, 14], fill=КАМЪК[3])    # кръстче
    return im


def трева():
    im, d = нов()
    import random
    сл = random.Random(5)
    for _ in range(46):
        x, y = сл.randrange(12, 52), сл.randrange(42, 60)
        ц = сл.choice(ТРЕВА)
        d.line([x, y, x + сл.choice((-1, 0, 1)), y - сл.randint(3, 7)], fill=ц)
    for (x, y) in ((16, 44), (47, 50), (24, 58)):
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(236, 220, 90, 255))       # глухарчета
    return im


def свещ():
    im, d = нов(16, 24)
    d.rectangle([5, 9, 10, 23], fill=ТЪМНО); d.rectangle([6, 10, 9, 22], fill=(240, 220, 150, 255))
    d.line([6, 10, 6, 22], fill=(255, 244, 200, 255))
    d.ellipse([4, 1, 11, 9], fill=(255, 180, 60, 255)); d.ellipse([6, 3, 9, 8], fill=(255, 245, 180, 255))
    return im


def цветя():
    im, d = нов(32, 20)
    for i, (x, ц) in enumerate(((6, (220, 60, 60)), (14, (250, 220, 90)), (22, (220, 120, 200)), (28, (240, 240, 240)))):
        d.line([x, 19, x + (i % 2) - 1, 8], fill=ТРЕВА[1])
        d.ellipse([x - 3, 3 + i % 2 * 2, x + 3, 9 + i % 2 * 2], fill=ТЪМНО)
        d.ellipse([x - 2, 4 + i % 2 * 2, x + 2, 8 + i % 2 * 2], fill=ц + (255,))
    return im


def кандило(запалено):
    im, d = нов(16, 20)
    d.polygon([(3, 6), (12, 6), (11, 18), (4, 18)], fill=ТЪМНО)
    d.polygon([(4, 7), (11, 7), (10, 17), (5, 17)], fill=(170, 40, 40, 255) if запалено else (90, 40, 40, 255))
    d.line([4, 7, 5, 17], fill=(210, 90, 80, 255))
    d.rectangle([5, 2, 10, 6], fill=ЖЕЛЯЗО[2])
    if запалено:
        d.ellipse([6, 9, 9, 13], fill=(255, 220, 120, 255))
    return im


def параклис():
    im, d = нов(128, 128)
    бяло = [(236, 232, 220, 255), (210, 204, 190, 255), (176, 168, 152, 255)]
    керем = [(196, 92, 60, 255), (164, 70, 46, 255), (122, 50, 34, 255)]
    d.rectangle([22, 56, 106, 124], fill=ТЪМНО); d.rectangle([23, 57, 105, 123], fill=бяло[1])
    d.rectangle([23, 57, 60, 123], fill=бяло[0]); d.rectangle([96, 57, 105, 123], fill=бяло[2])
    d.polygon([(14, 60), (64, 18), (114, 60)], fill=ТЪМНО); d.polygon([(18, 58), (64, 22), (110, 58)], fill=керем[1])
    d.polygon([(18, 58), (64, 22), (64, 58)], fill=керем[0])
    for y in range(30, 58, 6):
        d.line([64 - (y - 22) * 46 // 36, y, 64 + (y - 22) * 46 // 36, y], fill=керем[2])
    d.rectangle([61, 2, 66, 24], fill=ТЪМНО); d.rectangle([54, 8, 73, 13], fill=ТЪМНО)       # кръстът на покрива
    d.rectangle([62, 3, 65, 23], fill=(220, 180, 70, 255)); d.rectangle([55, 9, 72, 12], fill=(220, 180, 70, 255))
    d.rounded_rectangle([52, 84, 76, 124], radius=10, fill=ТЪМНО)                # вратата
    d.rounded_rectangle([54, 86, 74, 124], radius=9, fill=ДЪРВО[2]); d.line([64, 88, 64, 123], fill=ДЪРВО[3])
    d.ellipse([32, 74, 44, 90], fill=ТЪМНО); d.ellipse([34, 76, 42, 88], fill=(90, 120, 170, 255))   # прозорче
    d.ellipse([84, 74, 96, 90], fill=ТЪМНО); d.ellipse([86, 76, 94, 88], fill=(70, 96, 140, 255))
    return im


def свещник():
    im, d = нов()
    d.rectangle([22, 30, 42, 62], fill=ТЪМНО); d.rectangle([23, 31, 41, 61], fill=ЖЕЛЯЗО[1])
    d.line([23, 31, 23, 61], fill=ЖЕЛЯЗО[0]); d.line([41, 31, 41, 61], fill=ЖЕЛЯЗО[2])
    d.rectangle([14, 22, 50, 31], fill=ТЪМНО); d.rectangle([15, 23, 49, 30], fill=(200, 176, 120, 255))   # пясъкът
    for x in (19, 26, 33, 40, 46):
        d.rectangle([x - 1, 10, x + 1, 24], fill=(240, 224, 160, 255))
        d.ellipse([x - 2, 5, x + 2, 11], fill=(255, 190, 70, 255)); d.point((x, 8), fill=(255, 248, 200, 255))
    return im


def табела():
    """Табелката по пътя: стрелка надясно с кръстче."""
    im, d = нов()
    d.rectangle([29, 26, 34, 62], fill=ТЪМНО); d.rectangle([30, 27, 33, 61], fill=ДЪРВО[2]); d.line([30, 27, 30, 61], fill=ДЪРВО[1])
    d.polygon([(8, 12), (46, 12), (58, 22), (46, 32), (8, 32)], fill=ТЪМНО)
    d.polygon([(9, 13), (45, 13), (56, 22), (45, 31), (9, 31)], fill=ДЪРВО[1])
    d.line([9, 13, 45, 13], fill=ДЪРВО[0])
    d.rectangle([24, 15, 27, 29], fill=ТЪМНО); d.rectangle([19, 19, 32, 22], fill=ТЪМНО)
    return im


def място():
    return Image.new("RGBA", (64, 64), (0, 0, 0, 0))


for име, ф in (("grob_darven", дървен), ("grob_zhelezen", железен), ("grob_kamak", каменен), ("grob_treva", трева),
               ("grob_svesht", свещ), ("grob_tsvetya", цветя), ("grob_kandilo", lambda: кандило(True)),
               ("grob_kandilo_ugasnalo", lambda: кандило(False))):
    ф().save(os.path.join(ИЗХОД, име + ".png"))
параклис().save(os.path.join(ПАПКА, "assets", "paraklis.png"))
свещник().save(os.path.join(ПАПКА, "assets", "svetilnik.png"))
табела().save(os.path.join(ПАПКА, "assets", "tabela_grob.png"))
място().save(os.path.join(ПАПКА, "assets", "grob_mesto.png"))
print("ok")
