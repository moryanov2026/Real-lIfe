"""Изрязва трите изгледа (отпред, отстрани, отзад) от картинката-лист на героя."""
import numpy as np
from collections import deque
from PIL import Image
from scipy import ndimage


def фон(im, праг=172):
    a = im.astype(int)
    светло = a.min(axis=2) > праг                 # и сивите сенки по земята
    сиво = (a.max(axis=2) - a.min(axis=2)) < (26 if праг < 220 else 12)
    return светло & сиво


def изрежи(път, ред=0, праг=172):
    im = np.array(Image.open(път).convert('RGB'))
    h, w, _ = im.shape
    bg = фон(im, праг)
    # фонът, свързан с ръба
    етикети, _ = ndimage.label(bg)
    ръб = set(np.unique(np.concatenate([етикети[0], етикети[-1], етикети[:, 0], етикети[:, -1]]))) - {0}
    вън = np.isin(етикети, list(ръб))
    a = im.astype(int)
    бяло = (a.min(axis=2) > 228) & ((a.max(axis=2) - a.min(axis=2)) < 14)   # затворени бели петна (между краката и тоягата)
    бе, n_б = ndimage.label(бяло & ~вън)
    if n_б:
        размери = ndimage.sum(np.ones_like(бе), бе, range(1, n_б + 1))
        големи = [i + 1 for i, р in enumerate(размери) if р > 0.0004 * h * w]
        вън |= np.isin(бе, големи)
    фигура = ~вън
    фигура = ndimage.binary_opening(фигура, iterations=1)
    сл = ndimage.binary_dilation(фигура, iterations=6)          # части на един герой (тояга, ръка) - заедно
    ет, n = ndimage.label(сл)
    части = []
    for i in range(1, n + 1):
        ys, xs = np.where((ет == i) & фигура)
        if len(ys) < 0.004 * h * w:
            continue                                            # надписи, трохи
        части.append((ys.min(), ys.max(), xs.min(), xs.max(), i))
    # надписи и дребни неща (много по-малки от героите) - вън
    if части:
        най = max((ч[1] - ч[0]) * (ч[3] - ч[2]) for ч in части)
        части = [ч for ч in части if (ч[1] - ч[0]) * (ч[3] - ч[2]) > 0.3 * най]
    # редове по вертикалата
    части.sort(key=lambda т: т[0])
    редове = []
    for ч in части:
        if редове and ч[0] < редове[-1][-1][1] - 50:
            редове[-1].append(ч)
        else:
            редове.append([ч])
    избрани = sorted(редове[min(ред, len(редове) - 1)], key=lambda т: т[2])
    rgba = np.dstack([im, фигура * 255]).astype(np.uint8)
    маски = []
    for y0, y1, x0, x1, i in избрани:
        маски.append((ет == i) & фигура)
    while len(маски) < 3:                                       # слепени изгледи: режем по най-тясната колона
        и = max(range(len(маски)), key=lambda к: np.ptp(np.where(маски[к].any(axis=0))[0]))
        м = маски[и]
        xs = np.where(м.any(axis=0))[0]
        a, b = xs.min(), xs.max()
        колони = м.sum(axis=0)
        вътре = range(a + (b - a) // 4, b - (b - a) // 4)
        x = min(вътре, key=lambda x: колони[x])
        лява, дясна = м.copy(), м.copy()
        лява[:, x:] = False
        дясна[:, :x] = False
        маски[и:и + 1] = [лява, дясна]
    резултат = []
    for м in маски[:3]:
        ys, xs = np.where(м)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        парче = rgba[y0:y1 + 1, x0:x1 + 1].copy()
        парче[..., 3] = м[y0:y1 + 1, x0:x1 + 1] * 255
        резултат.append(Image.fromarray(парче, 'RGBA'))
    return резултат


if __name__ == '__main__':
    import sys
    for и, п in enumerate(изрежи(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)):
        print(п.size)
