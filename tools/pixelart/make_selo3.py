# Рисува реката и новите места в селото (Claude, 28.11.2026): реката (и замръзнала), кейовете за
# риболов, тръстиката, воденицата с колелото, пекарната, кошарата с овцете (и остригани), колибката с кучето.
# Пускане от папката "Real Life":   python tools/pixelart/make_selo3.py
#   assets/reka.png, reka_led.png     вода / лед, 1x1
#   assets/kei.png                    дървен кей над водата, 1x1 (по него се стъпва)
#   assets/trastika.png               тръстика на отсрещния бряг, 1x1
#   assets/vodenitsa.png              воденицата 3x2, assets/vodenichno_kolelo.png - колелото във водата 1x1
#   assets/pekarna.png                пекарната 4x3 (глинена фурна, комин, табела с хляб)
#   assets/koshara.png, koshara_ostrigani.png   кошарата 4x2 с 4 овце (рунтави / остригани)
#   assets/kolibka.png                колибката с кучето 1x1
# Светлина горе вляво.
import math
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import (пр, повърхност, покрив, M, OUT, STONE, PLASTER, ROOF, WOOD, WOOD2, LEAF, WATER, RED, обща)
import pygame

ВОДА = ((76, 140, 186), (96, 164, 206), (130, 190, 224), (60, 116, 160))
ЛЕД = ((196, 224, 240), (218, 238, 250), (240, 250, 255), (170, 200, 222))
ГЛИНА = M('#f0b080', '#cc8050', '#9a5832', '#6a3a1e')
ВЪЛНА = M('#ffffff', '#f2eee4', '#d8d0c0', '#aaa292')
ОГОЛЕНА = M('#f6f0e6', '#e4d8c8', '#c4b4a0', '#94846e')
КУЧЕ = M('#e8b878', '#c08848', '#8e5e2c', '#5e3a18')


def вода(лед=False, семе=1):
    сл = random.Random(семе)
    ц = ЛЕД if лед else ВОДА
    s = pygame.Surface((64, 64))
    s.fill(ц[1])
    for y in range(0, 64, 8):                                   # ивици (без преливане)
        if (y // 8) % 2:
            pygame.draw.rect(s, ц[0], (0, y, 64, 4))
    for _ in range(7):                                         # вълнички / пукнатини
        x, y = сл.randrange(4, 54), сл.randrange(4, 60)
        if лед:
            pygame.draw.line(s, ц[3], (x, y), (x + сл.randrange(-8, 9), y + сл.randrange(3, 9)))
        else:
            pygame.draw.line(s, ц[2], (x, y), (x + 6, y))
            pygame.draw.line(s, ц[2], (x + 7, y - 1), (x + 9, y - 1))
    return s


def кей():
    s = вода(семе=5)
    for x in (10, 50):
        pygame.draw.rect(s, WOOD2[3][:3], (x, 40, 5, 24))       # колове
    for y in range(0, 44, 8):
        pygame.draw.rect(s, WOOD[1][:3], (4, y, 56, 7))         # дъски
        pygame.draw.line(s, WOOD[3][:3], (4, y + 7), (59, y + 7))
        pygame.draw.line(s, WOOD[0][:3], (4, y), (59, y))
    pygame.draw.rect(s, OUT[:3], (4, 0, 56, 44), 1)
    return s


def тръстика():
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    сл = random.Random(3)
    for _ in range(9):
        x = сл.randrange(6, 58)
        h = сл.randrange(24, 52)
        pygame.draw.line(s, (90, 130, 50), (x, 63), (x + сл.randrange(-3, 4), 63 - h), 2)
        if сл.random() < 0.6:
            pygame.draw.rect(s, (120, 80, 40), (x - 2, 63 - h - 2, 4, 9))   # кафявите шишарки
    return s


def воденица():
    cv = Canvas(192, 192)
    пр(cv, 8, 70, 184, 190, STONE, 1)                            # каменна основа
    сл = random.Random(6)
    for y in range(74, 190, 14):
        for x in range(8, 184):
            cv.plot(x, y, STONE[3], 1.1, 986)
    пр(cv, 20, 100, 180, 190, WOOD2, 1.5)                        # дървен горен етаж
    for x in range(24, 180, 10):
        for y in range(100, 190):
            cv.plot(x, y, WOOD2[3], 1.55, 987)
    покрив(cv, 0, 192, 104, 30, 2)
    пр(cv, 30, 150, 60, 190, M('#4a3020', '#3a2418', '#2a1a10', '#1a0e08'), 1.6)   # вратата
    пр(cv, 110, 124, 138, 144, M('#e8f6ff', '#b8dcf0', '#80b4d4', '#507c9c'), 1.6)   # прозорче
    for к in range(16):                                           # улей за водата към колелото
        пр(cv, 150 + к * 2, 120 + к, 152 + к * 2, 124 + к, WOOD, 2.2)
    return повърхност(finish(cv, OUT, inner=False))


def колело():
    s = pygame.Surface((64, 112), pygame.SRCALPHA)
    s.blit(вода(семе=9), (0, 48))
    pygame.draw.circle(s, WOOD2[3][:3], (32, 56), 30)
    pygame.draw.circle(s, WOOD[1][:3], (32, 56), 28, 5)
    for к in range(8):
        а = к * math.pi / 4
        pygame.draw.line(s, WOOD[2][:3], (32, 56), (32 + int(math.cos(а) * 26), 56 + int(math.sin(а) * 26)), 3)
        pygame.draw.rect(s, WOOD[0][:3], (30 + int(math.cos(а) * 27), 54 + int(math.sin(а) * 27), 5, 5))
    pygame.draw.circle(s, (60, 60, 70), (32, 56), 5)
    for x in range(8, 58, 6):                                     # пръски
        s.set_at((x, 88), (230, 245, 255))
    return s


def пекарна():
    cv = Canvas(256, 224)
    пр(cv, 8, 80, 248, 220, PLASTER, 1)
    покрив(cv, 0, 256, 86, 30, 2)
    пр(cv, 196, 10, 220, 60, STONE, 1.8)                          # комин
    ellipse(cv, 210, 6, 12, 7, M('#f4f2ee', '#dedad2', '#c0bab0', '#948e84'), 3)
    ellipse(cv, 222, -4, 9, 5, M('#f4f2ee', '#dedad2', '#c0bab0', '#948e84'), 3)
    пр(cv, 100, 150, 140, 220, WOOD2, 1.5)                        # вратата
    for x in range(104, 140, 9):
        for y in range(150, 220):
            cv.plot(x, y, WOOD2[3], 1.55, 987)
    ellipse(cv, 196, 196, 40, 30, ГЛИНА, 2)                       # глинената фурна отпред
    пр(cv, 156, 196, 236, 220, ГЛИНА, 2)
    ellipse(cv, 196, 204, 14, 12, M('#3a2a24', '#2a1e1a', '#1c1412', '#0e0a08'), 2.1)
    ellipse(cv, 196, 210, 10, 5, M('#fff6b0', '#ffd048', '#f88a24', '#d43c1a'), 2.2)   # жарта
    пр(cv, 24, 120, 72, 150, M('#e8f6ff', '#b8dcf0', '#80b4d4', '#507c9c'), 1.5)   # витрина
    for к, x in enumerate((32, 48, 62)):                          # хлябове на витрината
        ellipse(cv, x, 142, 7, 5, M('#ffe0a0', '#f0b864', '#c06a24', '#8a4618'), 1.6)
    пр(cv, 80, 96, 176, 116, WOOD, 2.5)                           # табела
    ellipse(cv, 128, 106, 14, 7, M('#ffe0a0', '#f0b864', '#c06a24', '#8a4618'), 2.6)
    return повърхност(finish(cv, OUT, inner=False))


def кошара(остригани=False):
    cv = Canvas(256, 160)
    for x in range(8, 250, 30):                                   # оградата
        poly(cv, [(x - 4, 156), (x - 4, 96), (x, 90), (x + 4, 96), (x + 4, 156)], WOOD, 1)
    пр(cv, 4, 104, 252, 110, WOOD2, 1.5)
    пр(cv, 4, 134, 252, 140, WOOD2, 1.5)
    poly(cv, [(150, 100), (150, 40), (250, 40), (250, 100)], WOOD2, 0.8)   # навесът отзад
    poly(cv, [(140, 44), (200, 14), (256, 44)], ROOF, 0.9)
    ellipse(cv, 200, 96, 30, 10, M('#f8e8a0', '#e8d070', '#c0a040', '#8a7020'), 0.95)   # сеното
    сл = random.Random(2)
    for к, (x, y) in enumerate(((40, 124), (86, 118), (128, 128), (196, 122))):
        мат = ОГОЛЕНА if остригани else ВЪЛНА
        rx, ry = (14, 9) if остригани else (19, 13)
        for (a, b) in ((x - 8, y + 6), (x + 8, y + 6)):          # краката
            пр(cv, a - 1, y, a + 2, b + 8, M('#5a4a40', '#3e322c', '#2a221e', '#1a1412'), 2)
        ellipse(cv, x, y - 2, rx, ry, мат, 2.2 + к * 0.01)
        if not остригани:
            for _ in range(6):
                ellipse(cv, x + сл.uniform(-14, 14), y - 2 + сл.uniform(-8, 6), 5, 4, мат, 2.25 + к * 0.01)
        ellipse(cv, x + rx + 2, y - 6, 6, 5, M('#5a4a40', '#3e322c', '#2a221e', '#1a1412'), 2.3 + к * 0.01)   # главата
        cv.plot(x + rx + 4, y - 7, WHITE if False else hx('#ffffff'), 2.4 + к * 0.01, 990 + к)
    return повърхност(finish(cv, OUT, inner=False))


def колибка():
    cv = Canvas(64, 96)
    poly(cv, [(4, 56), (32, 28), (60, 56)], ROOF, 2)
    пр(cv, 8, 54, 56, 90, WOOD, 1)
    ellipse(cv, 32, 80, 11, 13, M('#3a2a20', '#2a1e16', '#1c140e', '#100a06'), 1.1)
    ellipse(cv, 30, 90, 18, 6, КУЧЕ, 2.5)                          # кучето лежи отпред
    ellipse(cv, 46, 86, 7, 6, КУЧЕ, 2.6)
    ellipse(cv, 50, 82, 3, 4, M('#8e5e2c', '#5e3a18', '#3e2410', '#22140a'), 2.7)   # ухото
    cv.plot(48, 85, OUT, 2.8, 991)
    cv.plot(53, 88, OUT, 2.8, 991)
    return повърхност(finish(cv, OUT, inner=False))


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    for име, ф in (("reka", вода), ("reka_led", lambda: вода(True)), ("kei", кей), ("trastika", тръстика),
                   ("vodenitsa", воденица), ("vodenichno_kolelo", колело), ("pekarna", пекарна),
                   ("koshara", кошара), ("koshara_ostrigani", lambda: кошара(True)), ("kolibka", колибка)):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
        print("assets/%s.png" % име)


if __name__ == "__main__":
    главна()
