# Рисува шивачницата, кметството, училището, дърводелницата, гората (бор и пън), моста
# и обществените проекти (чешма, пейка, фенер, табела "строеж"). Claude, 28.11.2026.
# Пускане от папката "Real Life":   python tools/pixelart/make_selo4.py
#   assets/shivachnitsa.png 4x3 (витрина с носии и шевици), kmetstvo.png 4x3 (знаме, часовник),
#   uchilishte.png 4x3 (звънец, табла), darvodelnitsa.png 4x2 (навес, трупи, тезгях с трион),
#   bor.png / bor_pan.png 1x1 (бор / пън), most.png 2x2 (дървен мост над реката),
#   cheshma.png, peyka.png (2x1), fener.png, stroezh.png, stroezh2.png (2x1)
import math
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import (пр, повърхност, покрив, прозорец, врата, M, OUT, STONE, PLASTER, ROOF, WOOD, WOOD2, LEAF, WATER, RED, BLUE, обща)
from make_selo3 import вода
import pygame

ИГЛИ = M('#7ec070', '#3e8a4a', '#24643a', '#143e26')
ЖЪЛТО = M('#fff09a', '#f2cc2e', '#c89a18', '#8a660c')
ЗЕЛЕНО = M('#9ee08a', '#3c9a4a', '#2a7036', '#184a22')
ЖЕЛЯЗО = M('#a8a8b4', '#76768a', '#4e4e60', '#2c2c3a')


def сграда(ш, в, мат=PLASTER, покрив_мат=ROOF):
    cv = Canvas(ш, в)
    пр(cv, 8, 80, ш - 8, в - 4, мат, 1)
    покрив(cv, 0, ш, 86, 30, 2, покрив_мат)
    return cv


def шивачница():
    cv = сграда(256, 224)
    пр(cv, 24, 120, 120, 190, M('#e8f6ff', '#b8dcf0', '#80b4d4', '#507c9c'), 1.5)   # витрината
    for к, x in enumerate((44, 72, 100)):                         # носии на витрината
        poly(cv, [(x - 10, 186), (x - 7, 136), (x + 7, 136), (x + 10, 186)], (RED if к % 2 == 0 else BLUE), 1.6)
        пр(cv, x - 7, 136, x + 7, 150, PLASTER, 1.65)
        for y in range(152, 184, 6):
            cv.plot(x - 4, y, ЖЪЛТО[1], 1.7, 990)
            cv.plot(x + 3, y + 3, ЗЕЛЕНО[1], 1.7, 990)
        ellipse(cv, x, 130, 5, 5, M('#f8d8b8', '#e8b890', '#c89070', '#9a6a50'), 1.7)
    врата(cv, 160, 140, 48, 80, 1.5)
    пр(cv, 70, 92, 186, 112, WOOD, 2.5)                            # табела с ножица и игла
    for к in range(8):
        cv.plot(110 + к, 98 + к // 2, ЖЕЛЯЗО[1], 2.6, 991)
        cv.plot(110 + к, 106 - к // 2, ЖЕЛЯЗО[1], 2.6, 991)
    for x in range(140, 160):                                     # шевица по табелата
        cv.plot(x, 100 + (x % 4), RED[1], 2.6, 992)
    return повърхност(finish(cv, OUT, inner=False))


def кметство():
    cv = сграда(256, 256, STONE)
    пр(cv, 104, 20, 152, 84, STONE, 1.8)                         # кулата с часовника
    poly(cv, [(98, 24), (128, 0), (158, 24)], ROOF, 2.8)
    ellipse(cv, 128, 50, 14, 14, PLASTER, 2.9)
    cv.plot(128, 42, OUT, 3, 993); cv.plot(128, 46, OUT, 3, 993); cv.plot(131, 50, OUT, 3, 993)
    for x in range(24, 236, 52):                                  # колони
        пр(cv, x, 110, x + 10, 252, PLASTER, 1.4)
    for x in (52, 156):
        прозорец(cv, x, 130, 36, 50, 1.5)
    врата(cv, 104, 168, 48, 84, 1.5)
    пр(cv, 214, 18, 217, 110, ЖЕЛЯЗО, 3)                          # пилонът
    for к, мат in enumerate((M('#ffffff', '#f2eee4', '#d8d0c0', '#aaa292'), ЗЕЛЕНО, RED)):   # знамето
        пр(cv, 217, 20 + к * 8, 247, 28 + к * 8, мат, 3.1)
    return повърхност(finish(cv, OUT, inner=False))


def училище():
    cv = сграда(256, 240, M('#fff0c8', '#f2dca0', '#d8bc78', '#ac9050'))
    for x in (28, 92, 164):
        прозорец(cv, x, 120, 40, 50, 1.5)
    врата(cv, 208, 150, 36, 86, 1.5)
    пр(cv, 116, 6, 140, 40, WOOD2, 2.8)                           # камбанката отгоре
    poly(cv, [(110, 10), (128, -4), (146, 10)], ROOF, 2.9)
    poly(cv, [(122, 20), (134, 20), (138, 34), (118, 34)], M('#ffe090', '#e0a83a', '#a8741c', '#6a4810'), 3)
    пр(cv, 24, 196, 196, 216, M('#3a4a3a', '#2a3a2a', '#1c281c', '#101810'), 1.6)   # черната дъска отпред
    for x in range(34, 186, 14):                                   # тебешир: 2+2=4
        cv.plot(x, 204, hx('#ffffff'), 1.7, 994)
    return повърхност(finish(cv, OUT, inner=False))


def дърводелница():
    cv = Canvas(256, 192)
    for x in (10, 128, 246):
        пр(cv, x - 5, 60, x + 5, 188, WOOD2, 1)
    покрив(cv, 0, 256, 66, 20, 2)
    сл = random.Random(3)
    for к in range(5):                                            # купчина трупи вляво
        y = 170 - (к // 3) * 14
        x = 24 + (к % 3) * 22 + (к // 3) * 11
        ellipse(cv, x, y, 10, 10, M('#e8c08a', '#c8925a', '#9a6a3a', '#6a4422'), 1.5 + к * 0.01)
        ellipse(cv, x, y, 5, 5, M('#f8e0b0', '#e8c08a', '#c8925a', '#9a6a3a'), 1.51 + к * 0.01)
    пр(cv, 120, 140, 230, 152, WOOD, 2)                           # тезгяхът
    пр(cv, 126, 152, 132, 186, WOOD2, 1.9)
    пр(cv, 218, 152, 224, 186, WOOD2, 1.9)
    poly(cv, [(150, 140), (196, 120), (200, 126), (154, 146)], ЖЕЛЯЗО, 2.2)   # трионът
    пр(cv, 196, 116, 210, 128, WOOD2, 2.3)
    for к in range(3):                                             # стърготини
        cv.plot(140 + к * 9, 186, hx('#f8e0b0'), 2.4, 995)
    пр(cv, 150, 90, 230, 98, WOOD, 1.2)                           # рафт с готови столчета
    return повърхност(finish(cv, OUT, inner=False))


def бор(пън=False):
    cv = Canvas(64, 176)
    if пън:
        ellipse(cv, 32, 166, 12, 6, M('#e8c08a', '#c8925a', '#9a6a3a', '#6a4422'), 1)
        пр(cv, 21, 152, 43, 166, M('#9a7a5a', '#6e5440', '#4e3a2c', '#30241a'), 0.9)
        ellipse(cv, 32, 152, 11, 4, M('#f8e0b0', '#e8c08a', '#c8925a', '#9a6a3a'), 1.1)
        return повърхност(finish(cv, OUT, inner=False))
    пр(cv, 28, 120, 36, 172, M('#9a7a5a', '#6e5440', '#4e3a2c', '#30241a'), 1)
    for к in range(5):                                            # етажи иглички
        y = 130 - к * 24
        ш = 30 - к * 5
        poly(cv, [(32 - ш, y), (32, y - 34), (32 + ш, y)], ИГЛИ, 2 + к * 0.01)
    return повърхност(finish(cv, OUT, inner=False))


def мост():
    s = pygame.Surface((128, 128), pygame.SRCALPHA)
    s.blit(вода(семе=11), (0, 0)); s.blit(вода(семе=12), (64, 0)); s.blit(вода(семе=13), (0, 64)); s.blit(вода(семе=14), (64, 64))
    for x in range(6, 124, 10):                                    # дъските
        pygame.draw.rect(s, WOOD[1][:3], (x, 0, 9, 128))
        pygame.draw.line(s, WOOD[3][:3], (x + 9, 0), (x + 9, 127))
    for x in (2, 120):                                             # парапетите
        pygame.draw.rect(s, WOOD2[2][:3], (x, 0, 6, 128))
        for y in range(4, 128, 30):
            pygame.draw.rect(s, WOOD2[3][:3], (x - 1, y, 8, 6))
    return s


def чешма():
    cv = Canvas(64, 112)
    пр(cv, 10, 40, 54, 104, STONE, 1)
    poly(cv, [(6, 42), (32, 22), (58, 42)], STONE, 1.5)
    пр(cv, 28, 66, 36, 72, ЖЕЛЯЗО, 2)                             # чучурът
    пр(cv, 31, 72, 33, 92, M('#e8f6ff', '#b8dcf0', '#80b4d4', '#507c9c'), 2.1)   # водата
    ellipse(cv, 32, 100, 22, 6, WATER, 2)
    return повърхност(finish(cv, OUT, inner=False))


def пейка():
    cv = Canvas(128, 80)
    пр(cv, 8, 40, 120, 50, WOOD, 1)
    пр(cv, 8, 20, 120, 30, WOOD, 1.1)
    for x in (16, 108):
        пр(cv, x, 50, x + 6, 76, WOOD2, 0.9)
        пр(cv, x, 24, x + 6, 44, WOOD2, 0.95)
    return повърхност(finish(cv, OUT, inner=False))


def фенер():
    cv = Canvas(64, 192)
    пр(cv, 29, 40, 35, 188, ЖЕЛЯЗО, 1)
    пр(cv, 22, 20, 42, 44, M('#fff6b0', '#ffd048', '#f8a024', '#d46a1a'), 2)
    poly(cv, [(18, 22), (32, 8), (46, 22)], ЖЕЛЯЗО, 2.1)
    for x in (22, 32, 41):
        for y in range(20, 44):
            cv.plot(x, y, ЖЕЛЯЗО[2], 2.2, 996)
    return повърхност(finish(cv, OUT, inner=False))


def строеж(ш=64):
    cv = Canvas(ш, 112)
    пр(cv, ш // 2 - 3, 50, ш // 2 + 3, 108, WOOD2, 1)
    пр(cv, ш // 2 - 26, 28, ш // 2 + 26, 58, WOOD, 2)
    for x in range(ш // 2 - 24, ш // 2 + 24, 8):                 # жълто-черни ивици
        for y in range(30, 36):
            cv.plot(x + (y % 2), y, ЖЪЛТО[1], 2.1, 997)
    for x in range(ш // 2 - 18, ш // 2 + 18, 5):                  # "СТРОЕЖ" - черти
        cv.plot(x, 46, OUT, 2.2, 998)
    if ш > 64:                                                     # купчина тухли
        for к in range(6):
            пр(cv, 6 + (к % 3) * 12, 96 - (к // 3) * 7, 16 + (к % 3) * 12, 102 - (к // 3) * 7,
               M('#e88a6a', '#c05a3e', '#8e3a26', '#5a2216'), 1.5 + к * 0.01)
    return повърхност(finish(cv, OUT, inner=False))


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    for име, ф in (("shivachnitsa", шивачница), ("kmetstvo", кметство), ("uchilishte", училище),
                   ("darvodelnitsa", дърводелница), ("bor", бор), ("bor_pan", lambda: бор(True)), ("most", мост),
                   ("cheshma", чешма), ("peyka", пейка), ("fener", фенер), ("stroezh", строеж),
                   ("stroezh2", lambda: строеж(128))):
        pygame.image.save(ф(), os.path.join(папка, име + ".png"))
        print("assets/%s.png" % име)


if __name__ == "__main__":
    главна()
