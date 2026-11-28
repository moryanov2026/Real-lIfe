# Вътрешностите на къщите и работилниците (Claude, 28.11.2026): мебелите, които липсваха.
# Пускане от папката "Real Life":   python tools/pixelart/make_vatre.py
#   assets/oven.png          селска фурна от глина (1x1, 64x96)
#   assets/mill.png          воденичен камък с улей (1x1, 64x80)
#   assets/ognishte.png      ковашкото огнище с мях (1x1, 64x112)
#   assets/nakovalnya.png    наковалня върху пън (1x1, 64x72)
#   assets/stan.png          тъкачен стан (1x1, 64x112)
#   assets/chin.png          ученически чин с мастилница (1x1, 64x72)
#   assets/cherna_duska.png  черна дъска на стената (2x1, 128x96)
#   assets/tezgyah.png       дърводелски тезгях с инструменти (2x1, 128x88)
#   assets/chuval.png        чували с брашно/жито (1x1, 64x72)
#   assets/rafti_ikona.png   икона с кандило (за къщите) (1x1, 64x96)
#   assets/carpet_cherga.png черга на червени ивици (под, 64x64 - слага се като под)
#   училището: rafti_knigi, globus, akvarium, instrumenti, zname, lostove, gim_kon, topki, carpet_tepih (тепих в салона)
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import пр, повърхност, M, OUT, PLASTER, WOOD, WOOD2, RED, STONE, обща
import pygame

ГЛИНА = M('#f0b080', '#d0844c', '#a85a30', '#743818')
ЖЕЛЯЗО = M('#c8ccd4', '#8a909c', '#5a606c', '#343842')
ТУХЛА = M('#e0906a', '#b8603e', '#8a3e26', '#5a2416')
ОГЪН = M('#fff4a0', '#ffc040', '#f0702a', '#b83018')
КОЖА = M('#c89060', '#9a6234', '#6e4020', '#482814')
ЧЕРНО = M('#5a6a5a', '#3a4a3e', '#2a362c', '#1a221c')
ПЛАТНО = M('#fffaf0', '#f0e6d0', '#d0c2a4', '#a89878')
ЧУВАЛ = M('#f0e0b8', '#d4bc88', '#ac9460', '#7a6640')
ЗЛАТО = M('#fff09a', '#f2cc2e', '#c89a18', '#8a660c')
ЗЕЛЕНО = M('#9ad25a', '#5aa83a', '#3a7a2a', '#245218')
СИНЬО = M('#9ad0f0', '#4a90c8', '#2e6aa0', '#1c4470')


def фурна():
    cv = Canvas(64, 96)
    пр(cv, 4, 60, 60, 94, STONE, 1)                                 # каменна основа
    ellipse(cv, 32, 58, 28, 30, ГЛИНА, 2, mask=lambda x, y: y < 66)  # глинен купол
    ellipse(cv, 32, 58, 12, 12, M('#3a2010', '#2a1608', '#1a0e04', '#0e0602'), 3, mask=lambda x, y: y < 64)   # устата
    for к in range(6):
        cv.plot(26 + к * 2, 60, ОГЪН[к % 3], 4, 999)
        cv.plot(27 + к * 2, 62, ОГЪН[1 + к % 2], 4, 999)
    пр(cv, 18, 64, 46, 68, WOOD2, 3)                                # лопатата на ръба
    пр(cv, 28, 20, 36, 30, ТУХЛА, 1.5)                              # комин
    return повърхност(finish(cv, OUT, inner=False))


def мелница():
    cv = Canvas(64, 80)
    пр(cv, 6, 50, 58, 78, WOOD2, 1)                                 # дървената каса
    ellipse(cv, 32, 48, 26, 9, STONE, 2)                            # долният камък
    ellipse(cv, 32, 42, 24, 8, STONE, 3)                            # горният камък
    ellipse(cv, 32, 41, 4, 2, M('#5e584c', '#4a443a', '#3a342c', '#2a241e'), 4)
    poly(cv, [(20, 6), (44, 6), (36, 30), (28, 30)], WOOD, 2.5)     # улеят с житото
    for к in range(9):
        cv.plot(24 + к * 2, 8 + к % 3, ЗЛАТО[к % 3], 2.6, 999)
    пр(cv, 46, 36, 50, 46, WOOD, 4)                                 # дръжката
    return повърхност(finish(cv, OUT, inner=False))


def огнище():
    cv = Canvas(64, 112)
    пр(cv, 6, 40, 58, 110, ТУХЛА, 1)                                # тухлената пещ
    for y in range(46, 108, 8):                                     # фугите
        for x in range(6, 58):
            cv.plot(x, y, ТУХЛА[3], 1.1, 998)
    пр(cv, 14, 60, 50, 84, M('#2a1608', '#1a0e04', '#100802', '#080402'), 2)
    for к in range(14):                                             # жарта
        ellipse(cv, 18 + к * 2.3, 78 - (к % 4), 3, 4 + к % 3, ОГЪН, 3)
    пр(cv, 18, 0, 46, 42, ТУХЛА, 0.8)                               # комин
    poly(cv, [(46, 74), (62, 66), (62, 90), (46, 84)], КОЖА, 4)      # мехът
    пр(cv, 58, 62, 62, 94, WOOD2, 4.5)
    return повърхност(finish(cv, OUT, inner=False))


def наковалня():
    cv = Canvas(64, 72)
    ellipse(cv, 32, 62, 18, 6, WOOD, 1)                             # пънът
    пр(cv, 14, 44, 50, 62, WOOD2, 1.2)
    poly(cv, [(6, 26), (50, 26), (58, 32), (50, 36), (12, 36)], ЖЕЛЯЗО, 3)   # наковалнята с рог
    пр(cv, 22, 36, 42, 46, ЖЕЛЯЗО, 2.8)
    пр(cv, 16, 44, 48, 48, ЖЕЛЯЗО, 2.9)
    capsule(cv, (36, 12), (52, 22), 2, 2, WOOD, 4)                  # чукът
    пр(cv, 30, 8, 40, 16, ЖЕЛЯЗО, 4.2)
    return повърхност(finish(cv, OUT, inner=False))


def стан():
    cv = Canvas(64, 112)
    for x in (6, 54):
        пр(cv, x, 10, x + 6, 110, WOOD2, 1)
    пр(cv, 4, 8, 60, 16, WOOD, 1.2)
    пр(cv, 10, 20, 54, 72, ПЛАТНО, 2)                              # тъканта с шевица
    for y in range(24, 70, 8):
        for x in range(12, 52):
            if (x // 4 + y // 8) % 3 == 0:
                cv.plot(x, y, RED[1], 2.1, 997)
                cv.plot(x, y + 1, RED[2], 2.1, 997)
    for x in range(12, 52, 2):                                     # нишките отдолу
        for y in range(72, 92):
            cv.plot(x, y, ПЛАТНО[2], 1.5, 996)
    пр(cv, 6, 90, 58, 96, WOOD, 3)                                  # вътълът
    пр(cv, 8, 100, 56, 104, WOOD, 3)
    return повърхност(finish(cv, OUT, inner=False))


def чин():
    cv = Canvas(64, 72)
    for x in (8, 52):
        пр(cv, x, 40, x + 4, 70, WOOD2, 1)
    poly(cv, [(4, 30), (60, 30), (60, 42), (4, 42)], WOOD, 2)       # наклонената плоскост
    пр(cv, 12, 32, 30, 40, PLASTER, 2.5)                            # тетрадката
    for y in (34, 37):
        for x in range(14, 28):
            cv.plot(x, y, СИНЬО[2], 2.6, 998)
    ellipse(cv, 46, 33, 4, 3, M('#4a5a8a', '#2e3a6a', '#1c2448', '#10162e'), 3)   # мастилница
    capsule(cv, (48, 32), (54, 22), 1, 1, M('#ffffff', '#dddddd', '#aaaaaa', '#777777'), 3.5)    # перото
    пр(cv, 6, 54, 58, 60, WOOD2, 1.5)                               # пейката
    return повърхност(finish(cv, OUT, inner=False))


def дъска():
    cv = Canvas(128, 96)
    пр(cv, 6, 10, 122, 70, WOOD2, 1)                                # рамката
    пр(cv, 10, 14, 118, 66, ЧЕРНО, 2)
    сл = random.Random(3)
    for x in range(18, 60, 2):                                      # "а б в" и сметка с тебешир
        cv.plot(x, 26 + (x // 6) % 2, PLASTER[0], 3, 999)
    for к, (x, y) in enumerate([(20, 40), (32, 40), (44, 40), (70, 30), (82, 30), (94, 30), (70, 46), (82, 46), (94, 46)]):
        for d in range(6):
            cv.plot(x + d, y + (d if к % 2 else 0) // 2, PLASTER[0], 3, 999)
    пр(cv, 14, 70, 118, 74, WOOD, 2)                                # поличката с тебешира
    пр(cv, 30, 68, 40, 70, PLASTER, 3)
    return повърхност(finish(cv, OUT, inner=False))


def тезгях():
    cv = Canvas(128, 88)
    for x in (10, 112):
        пр(cv, x, 50, x + 6, 86, WOOD2, 1)
    пр(cv, 4, 40, 124, 54, WOOD, 2)                                 # плотът
    пр(cv, 10, 70, 118, 74, WOOD2, 1.5)
    пр(cv, 20, 30, 60, 40, WOOD, 3)                                 # дъска за рендосване
    poly(cv, [(30, 24), (46, 24), (48, 30), (28, 30)], WOOD2, 3.5)   # рендето
    пр(cv, 36, 20, 40, 24, ЖЕЛЯЗО, 3.6)
    capsule(cv, (74, 36), (94, 24), 2, 2, WOOD2, 3)                 # теслата
    poly(cv, [(92, 18), (102, 22), (98, 30)], ЖЕЛЯЗО, 3.2)
    for к in range(12):                                             # стърготини
        cv.plot(60 + к * 3, 38 + к % 2, ЗЛАТО[к % 2], 2.5, 999)
    пр(cv, 104, 26, 120, 40, ЖЕЛЯЗО, 3)                             # менгемето
    return повърхност(finish(cv, OUT, inner=False))


def чували():
    cv = Canvas(64, 72)
    for (cx, cy, rx, ry, z) in ((20, 50, 15, 20, 1), (44, 52, 15, 18, 2), (32, 36, 13, 18, 3)):
        ellipse(cv, cx, cy, rx, ry, ЧУВАЛ, z)
        пр(cv, cx - 5, cy - ry - 2, cx + 5, cy - ry + 3, ЧУВАЛ, z + 0.1)
    for x in range(26, 38):
        cv.plot(x, 30, RED[1], 3.2, 999)
    return повърхност(finish(cv, OUT, inner=False))


def икона():
    cv = Canvas(64, 96)
    пр(cv, 16, 8, 48, 50, ЗЛАТО, 1)                                 # иконата
    пр(cv, 20, 12, 44, 46, M('#c8402a', '#a02a1a', '#7a1a10', '#4a0e08'), 1.5)
    ellipse(cv, 32, 22, 7, 7, ЗЛАТО, 2)                             # ореол
    ellipse(cv, 32, 24, 4, 5, M('#ffd8b0', '#f0b080', '#c88a5a', '#8a5a30'), 2.5)
    poly(cv, [(24, 46), (40, 46), (38, 30), (26, 30)], СИНЬО, 2.4)
    пр(cv, 10, 52, 54, 58, WOOD2, 2)                                # рафтът
    capsule(cv, (32, 58), (32, 70), 1, 1, ЖЕЛЯЗО, 2.2)              # кандилото
    ellipse(cv, 32, 74, 6, 4, RED, 3)
    cv.plot(32, 70, ОГЪН[0], 4, 999)
    return повърхност(finish(cv, OUT, inner=False))


def черга():
    s = pygame.Surface((64, 64))
    цветове = ['#a01e1e', '#d8322e', '#f2cc2e', '#d8322e', '#2e6a2e', '#d8322e', '#f4ecd8', '#d8322e']
    for y in range(64):
        ц = hx(цветове[(y // 4) % len(цветове)])
        for x in range(64):
            т = ц if (x + y) % 16 else tuple(max(0, к - 30) for к in ц)
            s.set_at((x, y), към_палитра(т))
    return s


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    for име, ф in (("oven", фурна), ("mill", мелница), ("ognishte", огнище), ("nakovalnya", наковалня),
                   ("stan", стан), ("chin", чин), ("cherna_duska", дъска), ("tezgyah", тезгях),
                   ("chuval", чували), ("rafti_ikona", икона), ("carpet_cherga", черга)):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
        print("assets/%s.png" % име)


# ---------- училището: библиотека, кабинети, салон, директор (28.11.2026) ----------
def рафт_книги():
    cv = Canvas(64, 112)
    пр(cv, 4, 6, 60, 110, WOOD2, 1)
    сл = random.Random(7)
    цветове = (RED, СИНЬО, ЗЕЛЕНО, ЗЛАТО, M('#c8a0c8', '#9a6a9a', '#6a4a6a', '#3e2a3e'), КОЖА)
    for рафт in range(4):
        y = 12 + рафт * 24
        пр(cv, 6, y + 20, 58, y + 23, WOOD, 2)
        x = 8
        while x < 54:
            ш = сл.randint(3, 5)
            в = сл.randint(13, 19)
            пр(cv, x, y + 20 - в, x + ш, y + 20, сл.choice(цветове), 3)
            x += ш + 1
    return повърхност(finish(cv, OUT, inner=False))


def глобус():
    cv = Canvas(64, 96)
    пр(cv, 24, 84, 40, 92, WOOD2, 1)                                # стойката
    пр(cv, 30, 60, 34, 86, WOOD2, 1.2)
    ellipse(cv, 32, 40, 20, 20, СИНЬО, 2)                           # морето
    for (x, y, rx, ry) in ((26, 34, 7, 5), (38, 44, 6, 7), (30, 50, 4, 3)):   # сушата
        ellipse(cv, x, y, rx, ry, ЗЕЛЕНО, 2.5)
    capsule(cv, (14, 22), (50, 58), 1, 1, ЗЛАТО, 3)                 # оста
    return повърхност(finish(cv, OUT, inner=False))


def аквариум():
    cv = Canvas(64, 96)
    пр(cv, 6, 60, 58, 94, WOOD2, 1)                                 # шкафчето
    пр(cv, 4, 22, 60, 62, M('#d8f0f8', '#a8d8ec', '#78b8d8', '#4a8ab0'), 2)   # водата
    for x in range(8, 58, 3):
        cv.plot(x, 58, ЗЛАТО[2], 2.1, 990)                         # пясък
    ellipse(cv, 22, 40, 6, 3, M('#ffb070', '#f08a2a', '#c06018', '#803c10'), 3)   # рибки
    ellipse(cv, 42, 32, 5, 3, ЗЛАТО, 3)
    capsule(cv, (50, 58), (48, 36), 2, 1, ЗЕЛЕНО, 2.6)              # водорасло
    return повърхност(finish(cv, OUT, inner=False))


def инструменти():
    cv = Canvas(64, 112)
    пр(cv, 4, 90, 60, 96, WOOD2, 1)                                 # поличката
    ellipse(cv, 18, 78, 13, 11, M('#f0d8b0', '#d8b080', '#a8804a', '#704e24'), 2)   # тъпанът
    пр(cv, 6, 76, 30, 80, RED, 2.2)
    poly(cv, [(38, 30), (52, 30), (54, 70), (36, 70)], WOOD, 2)     # гъдулката
    capsule(cv, (45, 10), (45, 32), 2, 2, WOOD2, 2.1)
    for x in (42, 45, 48):
        for y in range(14, 68, 2):
            cv.plot(x, y, ЗЛАТО[0], 2.3, 999)
    capsule(cv, (8, 20), (26, 60), 2, 2, WOOD, 3)                   # кавалът
    return повърхност(finish(cv, OUT, inner=False))


def знаме():
    cv = Canvas(64, 128)
    пр(cv, 10, 6, 14, 124, WOOD2, 1)                                # пръта
    ellipse(cv, 12, 122, 8, 4, WOOD2, 1.1)
    for и, мат in enumerate((M('#ffffff', '#f2eee6', '#d8d0c0', '#aca492'), ЗЕЛЕНО, RED)):   # бяло, зелено, червено
        poly(cv, [(14, 10 + и * 12), (56, 14 + и * 12), (56, 26 + и * 12), (14, 22 + и * 12)], мат, 2)
    return повърхност(finish(cv, OUT, inner=False))


def лостове():
    cv = Canvas(64, 128)
    for x in (6, 54):
        пр(cv, x, 6, x + 5, 126, WOOD2, 1)
    for y in range(14, 122, 10):
        пр(cv, 8, y, 56, y + 3, WOOD, 2)
    return повърхност(finish(cv, OUT, inner=False))


def гимнастически_кон():
    cv = Canvas(64, 80)
    for x in (12, 48):
        пр(cv, x, 42, x + 5, 78, WOOD2, 1)
    ellipse(cv, 32, 34, 28, 10, КОЖА, 2)
    for x in (24, 38):
        пр(cv, x, 18, x + 3, 28, WOOD, 3)
    return повърхност(finish(cv, OUT, inner=False))


def топки():
    cv = Canvas(64, 80)
    пр(cv, 8, 36, 56, 78, WOOD2, 1)                                 # кошът
    for x in range(10, 56, 6):
        for y in range(38, 78, 4):
            cv.plot(x, y, WOOD[3], 1.1, 998)
    for (x, y, мат) in ((20, 30, RED), (36, 26, СИНЬО), (48, 32, ЗЛАТО), (28, 18, ЗЕЛЕНО)):
        ellipse(cv, x, y, 9, 9, мат, 2 + y / 100)
    return повърхност(finish(cv, OUT, inner=False))


def тепих():
    s = pygame.Surface((64, 64))
    for y in range(64):
        for x in range(64):
            ц = hx('#4a7ab8') if (x // 8 + y // 8) % 2 else hx('#3e6aa4')
            if x in (0, 63) or y in (0, 63):
                ц = hx('#2e4e80')
            s.set_at((x, y), към_палитра(ц))
    return s


def главна_училище():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    for име, ф in (("rafti_knigi", рафт_книги), ("globus", глобус), ("akvarium", аквариум), ("instrumenti", инструменти),
                   ("zname", знаме), ("lostove", лостове), ("gim_kon", гимнастически_кон), ("topki", топки),
                   ("carpet_tepih", тепих)):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
        print("assets/%s.png" % име)


if __name__ == "__main__":
    главна()
    главна_училище()
