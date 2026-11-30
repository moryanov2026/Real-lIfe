# Седнал отстрани - нарисуван (от Mage или от ученик), вместо изкривения от heroi_hd.py.
# Пускане от папката "Real Life":  python tools\heroi_hd\sedi_mage.py [id ...]
# Взима raw_art\sedi\mage\<id>.jpg (или raw_art\sedi\<id>_uchenik.png), маха белия фон, смалява до кадъра
# и слага седналия в реда "отстрани" на assets\hd\persons\<id>_sit.png (гледа надясно; наляво го обръща играта).
# Записва кои герои са с нарисувано сядане в data\sedi_otstrani.json (играта тогава не избутва краката им).
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

КОРЕН = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ВИСОЧИНА = 0.73          # седналият е толкова пъти по-нисък от правия
ЦВЕТОВЕ = 48


ГУМА = {"kovach": (767, 480, 1344, 768)}      # x1, y1, x2, y2 в оригинала: чукът до ковача


def изрежи(път, гума=None, сила=5):
    """Фигурата без белия (или сивия) фон: най-голямото петно + всичко, което го докосва."""
    im = Image.open(път).convert("RGB")
    а = np.array(im).astype(int)
    фон = np.median(np.concatenate([а[:6].reshape(-1, 3), а[:, :6].reshape(-1, 3), а[:, -6:].reshape(-1, 3)]), axis=0)
    м = np.abs(а - фон).sum(axis=2) > 40
    тъмно, н = ndimage.label(а.sum(axis=2) <= 60)                      # черни ленти по края (снимка на екрана)
    краища = set(np.unique(np.concatenate([тъмно[0], тъмно[-1], тъмно[:, 0], тъмно[:, -1]]))) - {0}
    if краища:
        м &= ~np.isin(тъмно, list(краища))
    if гума:
        м[гума[1]:гума[3], гума[0]:гума[2]] = False
    груб = ndimage.binary_opening(м, iterations=сила)                    # тънките неща (дръжка на чук) се откъсват
    лаб, н = ndimage.label(груб)
    if not н:
        raise ValueError("празна картинка: " + път)
    размери = ndimage.sum(груб, лаб, range(1, н + 1))
    главно = ndimage.binary_dilation(лаб == int(np.argmax(размери)) + 1, iterations=сила + 1)
    м = ndimage.binary_fill_holes(м & главно)
    лаб, н = ndimage.label(м)
    размери = ndimage.sum(м, лаб, range(1, н + 1))
    м = лаб == int(np.argmax(размери)) + 1
    ys, xs = np.where(м)
    rgba = np.dstack([np.array(im), (м * 255).astype(np.uint8)])
    return Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1], "RGBA")


def направи(пид, източник):
    лист_път = os.path.join(КОРЕН, "assets", "hd", "persons", пид + "_sit.png")
    ходи = Image.open(os.path.join(КОРЕН, "assets", "hd", "persons", пид + "_walk.png")).convert("RGBA")
    Г = ходи.height // 3
    стои = ходи.crop((0, 2 * Г, Г, 3 * Г)).getbbox()            # правият отстрани: колко е висок, къде са краката
    висок = стои[3] - стои[1]
    долу = стои[3]
    фиг = изрежи(източник, ГУМА.get(пид))
    в = int(round(висок * ВИСОЧИНА))
    ш = max(1, int(round(фиг.width * в / фиг.height)))
    малко = фиг.resize((ш, в), Image.BOX)
    алфа = np.array(малко)[..., 3]
    rgb = малко.convert("RGB").quantize(colors=ЦВЕТОВЕ, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
    готово = Image.fromarray(np.dstack([np.array(rgb), np.where(алфа > 128, 255, 0).astype(np.uint8)]), "RGBA")
    лист = Image.open(лист_път).convert("RGBA")
    for к in range(4):                                            # и 4-те кадъра: вече е седнал
        кадър = Image.new("RGBA", (Г, Г))
        x = (Г - ш) // 2 + 6                                      # гърбът малко зад средата, коленете напред
        кадър.alpha_composite(готово, (max(0, x), долу - в))
        лист.paste(кадър, (к * Г, 2 * Г))
    лист.save(лист_път)
    return ш, в


if __name__ == "__main__":
    папка = os.path.join(КОРЕН, "raw_art", "sedi")
    кои = sys.argv[1:] or sorted({os.path.splitext(f)[0] for f in os.listdir(os.path.join(папка, "mage"))} |
                                 {f[:-len("_uchenik.png")] for f in os.listdir(папка) if f.endswith("_uchenik.png")})
    сп_път = os.path.join(КОРЕН, "data", "sedi_otstrani.json")
    try:
        with open(сп_път, encoding="utf-8") as f:
            списък = json.load(f)
    except (OSError, ValueError):
        списък = []
    for пид in кои:
        уч = os.path.join(папка, пид + "_uchenik.png")
        mg = os.path.join(папка, "mage", пид + ".jpg")
        източник = уч if os.path.exists(уч) else mg
        print(пид, направи(пид, източник), "от", os.path.basename(източник), flush=True)
        if пид not in списък:
            списък.append(пид)
    with open(сп_път, "w", encoding="utf-8") as f:
        json.dump(sorted(списък), f, ensure_ascii=False, indent=1)
