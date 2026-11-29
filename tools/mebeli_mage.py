# Мебели от картинки (Mage): изрязва предметите от белия фон, пикселизира ги с палитрата на играта
# и ги записва с точния размер на клетките (assets/<име>.png и двойно assets/hd/<име>.png).
# Пускане от папката "Real Life":
#   python tools/mebeli_mage.py <картинка> <име>:<ширина в клетки>[:<макс. височина в клетки>][:огледало] ...
# Предметите на картинката се взимат отляво надясно (по един за всяко име).
# Пример: python tools/mebeli_mage.py raw_art/mebeli/stol.png chair_down:1 chair_up:1 chair_left:1 chair_right:1:2:огледало
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ТУК, "heroi_hd"))
from pix import пикселизирай            # noqa: E402
from izrezhi import фон                 # noqa: E402

КОРЕН = os.path.dirname(ТУК)
КЛЕТКА = 64


def предмети(път, праг=215):
    """Изрязаните предмети (RGBA) отляво надясно."""
    a = np.array(Image.open(път).convert("RGB"))
    ф = фон(a, праг)
    lab, n = ndimage.label(ф)
    ръб = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    маска = ~np.isin(lab, list(ръб))                          # фонът е свързан с ръба на картинката
    маска = ndimage.binary_opening(маска, iterations=1)
    lab2, n2 = ndimage.label(маска)
    размери = ndimage.sum(маска, lab2, range(1, n2 + 1))
    if not n2:
        return []
    голям = max(размери)
    части = []
    for и in range(n2):
        if размери[и] < голям * 0.08:                          # трохи и надписи
            continue
        м = ndimage.binary_fill_holes(lab2 == и + 1)
        бяло = ф & м                                            # бели дупки вътре (между краката) - прозрачни
        дл, дн = ndimage.label(бяло)
        if дн:
            дразм = ndimage.sum(бяло, дл, range(1, дн + 1))
            for д in range(дн):
                if дразм[д] > 30:
                    м[дл == д + 1] = False
        ys, xs = np.where(м)
        rgba = np.dstack([a, м * 255]).astype(np.uint8)
        части.append((xs.min(), Image.fromarray(rgba).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))))
    return [ч for _, ч in sorted(части, key=lambda ч: ч[0])]


def запиши(im, име, ширина, макс_височина=None, огледало=False):
    """Вписва предмета в ширина x клетки (без да надхвърля макс_височина клетки) и го пикселизира."""
    if огледало:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    стара = os.path.join(КОРЕН, "assets", име + ".png")           # старата картинка се пази веднъж
    пазя = os.path.join(КОРЕН, "raw_art", "stari_mebeli", име + ".png")
    if os.path.exists(стара) and not os.path.exists(пазя):
        os.makedirs(os.path.dirname(пазя), exist_ok=True)
        Image.open(стара).save(пазя)
    вр = os.path.join("/tmp" if os.path.isdir("/tmp") else КОРЕН, "_mebel_%s.png" % име)
    for к, папка in ((1, "assets"), (2, os.path.join("assets", "hd"))):
        ш = ширина * КЛЕТКА * к
        в = round(im.height * ш / im.width)
        if макс_височина and в > макс_височина * КЛЕТКА * к:   # твърде висок: свиваме го на височина
            в = int(макс_височина * КЛЕТКА * к)
        im.resize((im.width, round(im.width * в / ш)), Image.LANCZOS).save(вр)
        out = пикселизирай(вр, в)
        if out.width != ш:
            out = out.resize((ш, в), Image.NEAREST)
        os.makedirs(os.path.join(КОРЕН, папка), exist_ok=True)
        out.save(os.path.join(КОРЕН, папка, име + ".png"))
    print(име, "ok")


def главна(аргументи):
    път, описания = аргументи[0], аргументи[1:]
    части = предмети(път)
    if len(части) < len(описания):
        print("Внимание: на картинката има %d предмета, а са поискани %d" % (len(части), len(описания)))
    for и, оп in enumerate(описания):
        п = оп.split(":")
        име, ширина = п[0], int(п[1])
        макс = float(п[2]) if len(п) > 2 and п[2] not in ("", "огледало") else None
        огледало = "огледало" in п
        if и < len(части):
            запиши(части[и], име, ширина, макс, огледало)


if __name__ == "__main__":
    главна(sys.argv[1:])
