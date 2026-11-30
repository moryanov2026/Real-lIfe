# Конят и каруцата (Claude, 30.11.2026): отстрани (надясно; наляво се обръща), отпред и отзад, по 2 кадъра ходене.
# Пускане: python tools/pixelart/make_kon.py  ->  assets/kon/kon_<изглед>_<кадър>.png, karutsa_<изглед>.png
import os
from PIL import Image, ImageDraw

ПАПКА = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "kon")
os.makedirs(ПАПКА, exist_ok=True)
ТЪМНО = (40, 26, 20, 255)
КОЗИНА = [(176, 112, 62, 255), (146, 88, 46, 255), (112, 64, 34, 255)]    # светло -> тъмно (дорест кон)
ГРИВА = (52, 34, 26, 255)
КОПИТО = (60, 50, 46, 255)
ДЪРВО = [(170, 124, 80, 255), (136, 96, 58, 255), (96, 66, 40, 255)]


def крак(d, x, y0, y1, тон, напред=0, дебел=8):
    d.line([x, y0, x + напред, y1 - 3], fill=ТЪМНО, width=дебел + 2)
    d.line([x, y0, x + напред, y1 - 3], fill=тон, width=дебел)
    d.rectangle([x + напред - дебел // 2, y1 - 5, x + напред + дебел // 2, y1], fill=ТЪМНО)
    d.rectangle([x + напред - дебел // 2 + 1, y1 - 4, x + напред + дебел // 2 - 1, y1 - 1], fill=КОПИТО)


def отстрани(кадър):
    im = Image.new("RGBA", (96, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    к = 3 if кадър else -3
    крак(d, 24, 40, 70, КОЗИНА[2], -к)                       # задните крака (далечните - по-тъмни)
    крак(d, 62, 40, 70, КОЗИНА[2], к)
    d.polygon([(14, 26), (4, 30), (2, 52), (8, 54), (16, 34)], fill=ТЪМНО)          # опашката
    d.polygon([(13, 28), (5, 32), (4, 50), (8, 52), (15, 34)], fill=ГРИВА)
    d.polygon([(58, 26), (70, 6), (84, 8), (78, 38), (62, 40)], fill=ТЪМНО)          # шията (дебела)
    d.polygon([(60, 27), (71, 8), (82, 10), (76, 36), (63, 38)], fill=КОЗИНА[1])
    d.polygon([(60, 27), (71, 8), (75, 9), (66, 30)], fill=КОЗИНА[0])
    d.ellipse([10, 20, 78, 50], fill=ТЪМНО)                    # тялото
    d.ellipse([11, 21, 77, 49], fill=КОЗИНА[1])
    d.ellipse([14, 22, 66, 38], fill=КОЗИНА[0])
    d.polygon([(70, 2), (90, 10), (95, 20), (90, 25), (80, 20), (72, 14)], fill=ТЪМНО)   # главата
    d.polygon([(71, 4), (89, 11), (93, 19), (89, 23), (80, 18), (73, 13)], fill=КОЗИНА[0])
    d.polygon([(88, 18), (93, 19), (89, 23)], fill=КОЗИНА[2])                         # муцуната
    d.point((81, 10), fill=ТЪМНО); d.point((82, 10), fill=ТЪМНО)                       # окото
    d.polygon([(72, 3), (73, -2), (77, 4)], fill=ТЪМНО)                                # ухото
    d.line([69, 7, 60, 26], fill=ГРИВА, width=4)                                        # гривата
    d.line([71, 4, 66, 10], fill=ГРИВА, width=3)
    d.line([78, 12, 90, 22], fill=(90, 50, 30, 255))                                    # юздата
    крак(d, 30, 40, 70, КОЗИНА[1], к)                          # близките крака
    крак(d, 68, 40, 70, КОЗИНА[1], -к)
    return im


def отпред(кадър):
    im = Image.new("RGBA", (48, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    к = 2 if кадър else 0
    крак(d, 16, 38, 70 - к, КОЗИНА[1]); крак(d, 32, 38, 70 - (2 - к), КОЗИНА[1])
    d.ellipse([8, 22, 40, 50], fill=ТЪМНО); d.ellipse([9, 23, 39, 49], fill=КОЗИНА[1]); d.ellipse([11, 24, 30, 40], fill=КОЗИНА[0])
    d.rounded_rectangle([16, 2, 32, 34], radius=6, fill=ТЪМНО); d.rounded_rectangle([17, 3, 31, 33], radius=5, fill=КОЗИНА[0])
    d.rectangle([22, 3, 26, 30], fill=(236, 226, 210, 255))               # бялата ивица на челото
    d.point((19, 12), fill=ТЪМНО); d.point((29, 12), fill=ТЪМНО)
    d.polygon([(16, 4), (14, 0), (19, 3)], fill=ТЪМНО); d.polygon([(32, 4), (34, 0), (29, 3)], fill=ТЪМНО)
    d.rectangle([19, 28, 29, 33], fill=КОЗИНА[2])
    return im


def отзад(кадър):
    im = Image.new("RGBA", (48, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    к = 2 if кадър else 0
    крак(d, 16, 40, 70 - к, КОЗИНА[2]); крак(d, 32, 40, 70 - (2 - к), КОЗИНА[2])
    d.ellipse([6, 18, 42, 52], fill=ТЪМНО); d.ellipse([7, 19, 41, 51], fill=КОЗИНА[1]); d.ellipse([10, 20, 28, 38], fill=КОЗИНА[0])
    d.line([24, 30, 24, 56], fill=ТЪМНО, width=6); d.line([24, 30, 24, 55], fill=ГРИВА, width=4)          # опашката
    d.rounded_rectangle([18, 2, 30, 22], radius=5, fill=ТЪМНО); d.rounded_rectangle([19, 3, 29, 21], radius=4, fill=ГРИВА)
    return im


def каруца_отстрани():
    im = Image.new("RGBA", (64, 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([4, 14, 54, 34], fill=ТЪМНО); d.rectangle([5, 15, 53, 33], fill=ДЪРВО[1])
    d.rectangle([5, 15, 53, 18], fill=ДЪРВО[0])
    for x in (16, 30, 44):
        d.line([x, 15, x, 33], fill=ДЪРВО[2])
    d.line([54, 26, 64, 24], fill=ТЪМНО, width=3)                          # ока към коня
    d.ellipse([16, 26, 42, 52], fill=ТЪМНО); d.ellipse([18, 28, 40, 50], fill=ДЪРВО[2]); d.ellipse([21, 31, 37, 47], fill=ДЪРВО[0])
    d.ellipse([26, 36, 32, 42], fill=ТЪМНО)
    for (x, y) in ((29, 31), (29, 46), (21, 39), (37, 39)):
        d.line([29, 39, x, y], fill=ТЪМНО)
    for (x, y, ц) in ((12, 10, (220, 60, 50)), (22, 8, (236, 200, 80)), (40, 10, (120, 160, 70))):        # товарът
        d.ellipse([x - 5, y - 4, x + 5, y + 6], fill=ТЪМНО); d.ellipse([x - 4, y - 3, x + 4, y + 5], fill=ц + (255,))
    return im


def каруца_изправо():
    im = Image.new("RGBA", (56, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 10, 48, 34], fill=ТЪМНО); d.rectangle([9, 11, 47, 33], fill=ДЪРВО[1]); d.rectangle([9, 11, 47, 15], fill=ДЪРВО[0])
    for x in (4, 44):
        d.rectangle([x, 22, x + 8, 46], fill=ТЪМНО); d.rectangle([x + 1, 23, x + 7, 45], fill=ДЪРВО[2])
    for (x, ц) in ((18, (220, 60, 50)), (28, (236, 200, 80)), (38, (120, 160, 70))):
        d.ellipse([x - 5, 3, x + 5, 13], fill=ТЪМНО); d.ellipse([x - 4, 4, x + 4, 12], fill=ц + (255,))
    return im


for кадър in (0, 1):
    отстрани(кадър).save(os.path.join(ПАПКА, "kon_side_%d.png" % кадър))
    отпред(кадър).save(os.path.join(ПАПКА, "kon_down_%d.png" % кадър))
    отзад(кадър).save(os.path.join(ПАПКА, "kon_up_%d.png" % кадър))
каруца_отстрани().save(os.path.join(ПАПКА, "karutsa_side.png"))
каруца_изправо().save(os.path.join(ПАПКА, "karutsa_front.png"))
print("ok")
