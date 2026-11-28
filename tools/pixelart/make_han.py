# Ханът (Claude, 28.11.2026): външните стълби към горния етаж на кръчмата и леглата.
# Пускане от папката "Real Life":   python tools/pixelart/make_han.py
#   assets/stalbi.png          дървени стълби до стената на кръчмата, 1x2 (64x192)
#   assets/leglo.png           оправено легло: бял чаршаф, черга на червени ивици, възглавница, 1x2 (64x160)
#   assets/leglo_razbito.png   разхвърляно легло (след нощувка - чистачът го оправя)
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import пр, повърхност, M, OUT, PLASTER, WOOD, WOOD2, RED, обща
import pygame

ЧЕРГА = M('#ff8a70', '#d8322e', '#a01e1e', '#681414')
ЖЪЛТО = M('#fff09a', '#f2cc2e', '#c89a18', '#8a660c')


def стълби():
    cv = Canvas(64, 192)
    for x in (6, 54):                                             # подпори
        пр(cv, x - 3, 40, x + 3, 188, WOOD2, 1)
    for к in range(9):                                            # стъпалата нагоре-наляво
        y = 180 - к * 17
        пр(cv, 4, y, 60, y + 6, WOOD, 1.5 + к * 0.01)
    for к in range(0, 150, 2):                                    # перилото
        cv.plot(58, 40 + к, WOOD2[2], 2, 999)
        if к % 30 == 0:
            пр(cv, 56, 40 + к, 60, 46 + к, WOOD2, 2.1)
    пр(cv, 2, 20, 62, 44, WOOD2, 1.2)                             # площадката горе с вратичка
    пр(cv, 16, 0, 48, 36, M('#c99460', '#9a6232', '#70421e', '#482612'), 1.3)
    return повърхност(finish(cv, OUT, inner=False))


def легло(разхвърляно=False):
    cv = Canvas(64, 160)
    пр(cv, 4, 30, 60, 48, WOOD2, 1)                               # таблата
    пр(cv, 6, 44, 58, 150, WOOD, 1.1)                             # рамката
    пр(cv, 10, 46, 54, 146, PLASTER, 1.2)                         # чаршафът
    if разхвърляно:
        сл = random.Random(4)
        ellipse(cv, 26, 60, 12, 7, PLASTER, 1.6)                  # смачкана възглавница
        poly(cv, [(8, 96), (40, 84), (58, 108), (50, 140), (14, 132)], ЧЕРГА, 1.5)   # чергата - накриво
        for к in range(5):
            x0, y0 = 14 + к * 7, 92 + к * 9
            for t in range(18):
                cv.plot(x0 + t, y0 - t // 3, ЖЪЛТО[1], 1.6, 980)
        for _ in range(6):
            cv.plot(сл.randrange(12, 52), сл.randrange(50, 80), PLASTER[3], 1.7, 981)
    else:
        ellipse(cv, 32, 60, 18, 8, PLASTER, 1.6)                  # възглавницата
        пр(cv, 8, 84, 56, 146, ЧЕРГА, 1.5)                        # чергата - изпъната
        for y in range(90, 146, 10):
            for x in range(8, 56):
                cv.plot(x, y, ЖЪЛТО[1], 1.6, 980)
    return повърхност(finish(cv, OUT, inner=False))


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    for име, ф in (("stalbi", стълби), ("leglo", легло), ("leglo_razbito", lambda: легло(True))):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
        print("assets/%s.png" % име)


if __name__ == "__main__":
    главна()
