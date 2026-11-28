# Ябълката по сезоните (Claude, 28.11.2026, по снимката на учителя): нисък дебел ствол, който се разделя
# на три клона (левият е нисък и дълъг), широка закръглена корона, червено-жълти ябълки.
# Пускане от папката "Real Life":   python tools/pixelart/make_yabalka.py
#   assets/darvo_zima.png    голи клони със сняг
#   assets/darvo_prolet.png  светли листа и бял-розов цвят
#   assets/darvo_lyato.png   гъсти листа, малки зелени ябълки
#   assets/darvo_esen.png    узрели червени ябълки, жълтеещи листа, ябълки на земята
#   (2x1 клетки, 128x160; играта сменя дърветата в селото според сезона - klient_novo.py)
import math
import os
import random
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
from pix import *
from make_selo import M, OUT, LEAF, обща
import pygame

КОРА = M('#9a8070', '#6e5648', '#4c3a32', '#30241e')
ЛИСТА_ПРОЛЕТ = M('#d6f4a0', '#9ed664', '#68a840', '#3e7a2a')
ЛИСТА_ЕСЕН = M('#ffe48a', '#e8b040', '#c07a24', '#8a4a14')
ЯБЪЛКА = M('#ffb08a', '#e8402e', '#b02022', '#701418')
ЯБЪЛКА_Ж = M('#fff09a', '#f2c040', '#d09020', '#8a5a10')
ЗЕЛЕНА = M('#f4ffb0', '#d0ec70', '#a0c044', '#6a8a28')
ЦВЯТ = M('#ffffff', '#fbe4ec', '#f0b4c8', '#c07890')
СНЯГ = M('#ffffff', '#eef4fc', '#cdd8ea', '#9aa8c0')
СЯНКА = M('#4a8a2e', '#3e7426', '#2e5a1e', '#1e4014')
ЛИСТ_СВ = M('#c8ec7a', '#86c848', '#5a9a34', '#3a6e26')       # откъм светлината (горе вляво)
ЛИСТ = M('#9ad25a', '#62aa3c', '#3e7e2e', '#26562a')
ЛИСТ_Т = M('#6eaa44', '#43803a', '#2c5e30', '#1c4026')         # отдолу и отзад
ПРОЛЕТ_СВ = M('#e4f8b0', '#b2e278', '#7cb44c', '#4e8434')
ЕСЕН_СВ = M('#f0e078', '#bcc850', '#86a03a', '#567028')


def повърхност(пиксели):
    """Като в make_selo, но с точните цветове (листата остават зелени)."""
    s = pygame.Surface((len(пиксели[0]), len(пиксели)), pygame.SRCALPHA)
    for y, ред in enumerate(пиксели):
        for x, ц in enumerate(ред):
            if ц:
                s.set_at((x, y), ц)
    return s


def в_короната(x, y, запас=1.0):
    return ((x - 64) / (58.0 * запас)) ** 2 + ((y - 58) / (44.0 * запас)) ** 2 < 1


def клони(cv, сл, гол):
    """Стволът и клоните (като на снимката). Връща краищата на клонките (за листа, цвят, сняг)."""
    капсули = []
    capsule(cv, (62, 156), (64, 112), 9, 7, КОРА, 1)
    for x, y in ((54, 156), (72, 156)):                          # корени
        ellipse(cv, x, y, 6, 3, КОРА, 1.01)
    главни = [((64, 112), (28, 84), 6, 4), ((64, 112), (60, 66), 6, 4), ((64, 112), (98, 80), 5, 4)]
    краища = []

    def клон(a, b, r0, r1, ниво, z):
        capsule(cv, a, b, r0, r1, КОРА, z)
        капсули.append((a, b))
        if ниво == 0:
            краища.append(b)
            return
        dx, dy = b[0] - a[0], b[1] - a[1]
        дълж = math.hypot(dx, dy)
        ъгъл = math.atan2(dy, dx)
        for завой in (-0.55, 0.45):
            а2 = ъгъл + завой + сл.uniform(-0.2, 0.2)
            д2 = дълж * сл.uniform(0.55, 0.75)
            c = (b[0] + math.cos(а2) * д2, b[1] + math.sin(а2) * д2)
            while not в_короната(*c, запас=0.95) and д2 > 3:      # клонките не излизат от короната
                д2 *= 0.8
                c = (b[0] + math.cos(а2) * д2, b[1] + math.sin(а2) * д2)
            клон(b, c, r1, max(1, r1 - 1), ниво - 1, z + 0.01)

    for a, b, r0, r1 in главни:
        клон(a, b, r0, r1, 4 if гол else 2, 1.1)
    return краища, капсули


def корона(cv, сл, светли=ЛИСТ_СВ, гъсто=1.0, z=2):
    """Широка закръглена корона от много малки туфи листа (като на снимката).
    Отзад и отдолу вдясно - тъмни туфи, отпред и горе вляво - светли."""
    туфи = []
    for _ in range(int(140 * гъсто)):
        x, y = сл.uniform(6, 122), сл.uniform(12, 104)
        if в_короната(x, y):
            туфи.append((x, y, сл.uniform(6, 9)))
    for (x, y, r) in туфи:                                           # задният слой: тъмен
        ellipse(cv, x, y + 2, r, r * 0.8, ЛИСТ_Т, z)
    туфи.sort(key=lambda т: (т[0] - т[1]))                           # отпред: от долу вдясно към горе вляво
    for и, (x, y, r) in enumerate(туфи):
        светлина = ((64 - x) / 58.0 + (58 - y) / 44.0) / 2              # -1 долу вдясно .. 1 горе вляво
        мат = светли if светлина > 0.25 else ЛИСТ if светлина > -0.35 else ЛИСТ_Т
        if сл.random() < 0.5:
            ellipse(cv, x, y, r * 0.75, r * 0.6, мат, z + 0.1 + и * 0.0005)
    for _ in range(int(70 * гъсто)):                                 # отделни листенца по ръба
        а = сл.uniform(0, 2 * math.pi)
        x, y = 64 + math.cos(а) * сл.uniform(48, 60), 58 + math.sin(а) * сл.uniform(36, 46)
        if y < 108:
            cv.plot(int(x), int(y), ЛИСТ[1] if y < 58 else ЛИСТ[2], z + 0.4, 963)


def плодове(cv, сл, мат, брой, r, z=3, жълти=0.0):
    точки = []
    while len(точки) < брой:
        x, y = сл.uniform(10, 118), сл.uniform(18, 100)
        if в_короната(x, y, 0.92) and all(math.hypot(x - a, y - b) > r * 2.2 for a, b in точки):
            точки.append((x, y))
    for (x, y) in точки:
        м = ЯБЪЛКА_Ж if сл.random() < жълти else мат
        ellipse(cv, x, y, r, r, м, z + сл.random() * 0.01)
        if r >= 2.5:
            cv.plot(int(x), int(y - r), hx('#5a3a20'), z + 0.05, 964)      # дръжката


def ябълка(сезон):
    сл = random.Random(17)
    cv = Canvas(128, 160)
    ellipse(cv, 64, 157, 44 if сезон != "зима" else 30, 5, СНЯГ if сезон == "зима" else СЯНКА, 0.5)
    краища, капсули = клони(cv, сл, сезон == "зима")
    if сезон == "зима":
        for (a, b) in капсули:                                       # сняг по горната страна на клоните
            if abs(b[0] - a[0]) > abs(b[1] - a[1]) * 0.6:
                for к in range(0, 11):
                    t = к / 10.0
                    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    cv.plot(int(x), int(y) - 3, СНЯГ[0], 2, 965)
                    cv.plot(int(x), int(y) - 2, СНЯГ[1], 2, 965)
        for x, y in краища:                                          # тънки клонки (по 1 пиксел)
            for _ in range(3):
                а = сл.uniform(-2.6, -0.5)
                д = сл.uniform(5, 11)
                for к in range(int(д)):
                    xx, yy = x + math.cos(а) * к, y + math.sin(а) * к
                    if в_короната(xx, yy, 1.02):
                        cv.plot(int(xx), int(yy), КОРА[2], 1.9, 969)
            cv.plot(int(x), int(y) - 2, СНЯГ[0], 2.1, 965)
        for к in range(3):                                           # една забравена ябълка
            pass
        ellipse(cv, 40, 66, 2.5, 2.5, M('#c87a60', '#8a3a2a', '#5e2218', '#3a120c'), 2.2)
    elif сезон == "пролет":
        корона(cv, сл, ПРОЛЕТ_СВ, 0.7)
        for _ in range(240):                                         # цветовете: бели, с розово отдолу
            x, y = int(сл.uniform(8, 120)), int(сл.uniform(12, 100))
            if в_короната(x, y, 0.97):
                cv.plot(x, y, ЦВЯТ[0], 3, 966)
                cv.plot(x + 1, y, ЦВЯТ[0], 3, 966)
                cv.plot(x, y + 1, ЦВЯТ[1], 3, 966)
                cv.plot(x + 1, y + 1, ЦВЯТ[2], 3, 966)
                if сл.random() < 0.25:
                    cv.plot(x, y - 1, ЦВЯТ[1], 3, 966)
        for _ in range(10):                                          # венчелистчета на земята
            cv.plot(int(сл.uniform(30, 100)), int(сл.uniform(152, 159)), ЦВЯТ[1], 0.6, 968)
    elif сезон == "лято":
        корона(cv, сл, ЛИСТ_СВ, 1.0)
        плодове(cv, сл, ЗЕЛЕНА, 20, 2.5)
    else:                                                            # есен: узрели ябълки
        корона(cv, сл, ЕСЕН_СВ, 1.0)
        for _ in range(26):
            x, y = сл.uniform(10, 118), сл.uniform(14, 100)
            if ((x - 64) / 58.0) ** 2 + ((y - 58) / 46.0) ** 2 < 1:
                ellipse(cv, x, y, 3.2, 2.6, ЛИСТА_ЕСЕН, 2.5 + сл.random() * 0.05)
        плодове(cv, сл, ЯБЪЛКА, 30, 3.0, жълти=0.2)
        for x in (36, 58, 90, 100):                                  # паднали ябълки
            ellipse(cv, x, 154 + (x % 3), 3, 2.6, ЯБЪЛКА, 0.7)
    return повърхност(finish(cv, OUT, inner=False))


def главна():
    pygame.init()
    pygame.display.set_mode((1, 1))
    папка = os.path.join(обща.ИГРА, "assets")
    сезони = (("zima", "зима"), ("prolet", "пролет"), ("lyato", "лято"), ("esen", "есен"))
    картинки = []
    for име, сезон in сезони:
        s = ябълка(сезон)
        pygame.image.save(s, os.path.join(папка, "darvo_%s.png" % име))
        картинки.append(s)
        print("assets/darvo_%s.png" % име)
    лист = pygame.Surface((128 * 4 + 50, 170), pygame.SRCALPHA)   # за преглед и за Piskel
    лист.fill((108, 174, 60))
    for и, s in enumerate(картинки):
        лист.blit(s, (10 + и * 138, 5))
    pygame.image.save(pygame.transform.scale(лист, (лист.get_width() * 3, лист.get_height() * 3)),
                      os.path.join(обща.ИГРА, "art_src", "yabalka_sezoni.png"))
    print("art_src/yabalka_sezoni.png")


if __name__ == "__main__":
    главна()
