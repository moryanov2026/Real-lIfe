# Ръкавите на ризата се рисуват по ръката на тялото (а не от Mage), за да вървят заедно с дланта.
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from drehi_mage import _кожа


def ръце_и_длани(гола, глава):
    """Маски на ръцете (без дланите) и на дланите от голото тяло. глава = (x0,y0,x1,y1)."""
    a = np.array(гола)
    кожа = _кожа(a) | (nd.binary_closing(_кожа(a), iterations=1) & (a[..., 3] > 0))
    x0, y0, x1, y1 = глава
    шг = x1 - x0; цх = (x0 + x1) / 2
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    кожа[:y1 + 2] = False                                     # глава
    кожа &= ~((np.abs(xx - цх) < шг * 0.45) & (yy < y1 + 12))  # шия
    lab, n = nd.label(кожа)
    ръце = np.zeros_like(кожа); длани = np.zeros_like(кожа)
    for i, sl in enumerate(nd.find_objects(lab), 1):
        к = lab == i
        if к.sum() < 25:
            continue
        ys, xs = np.nonzero(к)
        d0 = (xs - цх) ** 2 + (ys - y1) ** 2                  # рамото: най-близо до шията
        k0 = np.argmin(d0); sx, sy = xs[k0], ys[k0]
        d = np.hypot(xs - sx, ys - sy); k1 = np.argmax(d); ex, ey = xs[k1], ys[k1]
        дл = np.hypot(xs - ex, ys - ey) <= 9
        длани[ys[дл], xs[дл]] = True
        ръце[ys[~дл], xs[~дл]] = True
    return ръце, длани


def само_тялото_на_ризата(L, B, ръце):
    """Маха ръкавите на Mage: остава торсът (дебелата част) на ризата."""
    l, b = np.array(L), np.array(B)
    дм = l[..., 3] > 0
    if not дм.any():
        return L, B
    торс = nd.binary_opening(дм, iterations=6)
    lab, n = nd.label(торс)
    if n:
        голям = np.argmax(nd.sum(торс, lab, range(1, n + 1))) + 1
        торс = lab == голям
    торс = nd.binary_dilation(торс, iterations=3) & дм
    махни = дм & ~торс
    l[махни] = 0; b[махни] = 0
    return Image.fromarray(l), Image.fromarray(b)


def нарисувай_ръкави(L, B, гола, ръце, длани):
    """Ръкав = ръката (без дланта), малко по-дебел; сянката е от ръката; на края - маншет с шевица."""
    l, b, g = np.array(L), np.array(B), np.array(гола).astype(float)
    if not ръце.any():
        return L, B
    дм = l[..., 3] > 0
    плат = дм & (b[..., 3] > 0)
    if плат.any():
        цв = np.median(l[плат][:, :3], axis=0)
        бс = np.median(b[плат][:, 0])
    else:
        цв, бс = np.array([205, 205, 200]), 128
    р = nd.binary_dilation(ръце, iterations=1) & ~длани
    lum = g[..., :3].mean(-1)
    ср = np.median(lum[ръце]) if ръце.any() else 128
    s = np.clip(0.97 + (lum - ср) / max(ср, 1) * 0.9, 0.55, 1.15)
    ръб = р & ~nd.binary_erosion(р, iterations=1)
    s = np.where(ръб, 0.5, s)
    # маншет: ивица до дланта
    маншет = р & nd.binary_dilation(длани, iterations=3) & ~ръб
    шевици = l[дм & (b[..., 3] == 0)][:, :3] if (дм & (b[..., 3] == 0)).any() else np.array([[190, 40, 40], [220, 180, 60]])
    шевици = шевици[(шевици.max(1) - шевици.min(1)) > 60] if len(шевици) else шевици
    if not len(шевици):
        шевици = np.array([[190, 40, 40], [220, 180, 60], [60, 120, 60]])
    for y, x in zip(*np.nonzero(р)):
        if маншет[y, x]:
            c = шевици[(x * 7 + y * 3) % len(шевици)]
            l[y, x] = [c[0], c[1], c[2], 255]; b[y, x] = 0
        else:
            k = s[y, x]
            l[y, x] = [min(255, цв[0] * k), min(255, цв[1] * k), min(255, цв[2] * k), 255]
            v = int(min(255, бс * k)); b[y, x] = [v, v, v, 255]
    return Image.fromarray(l), Image.fromarray(b)
