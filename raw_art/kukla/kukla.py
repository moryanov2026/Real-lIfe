# Paper doll проба: тяло (Mage) + дрехи като слоеве (по маските на тялото) + главата на героя.
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HD = 176

def части(a):
    R, G, B, A = [a[..., i].astype(int) for i in range(4)]
    lum = (R + G + B) / 3; sat = a[..., :3].max(-1).astype(int) - a[..., :3].min(-1)
    тяло = A > 128
    кожа = тяло & (R > G + 30) & (R > 120) & (sat > 45)
    потник = тяло & (sat < 26) & (lum >= 72) & (lum < 200)
    гащи = тяло & (sat < 22) & (lum < 66) & (lum > 22)
    обувки = тяло & (R > G) & (G > B) & (lum < 95) & (sat >= 14) & ~кожа
    def най(м, мин=0.0):
        lab, n = nd.label(м)
        if not n:
            return м
        s = nd.sum(м, lab, range(1, n + 1))
        return np.isin(lab, [i + 1 for i, v in enumerate(s) if v >= max(1, мин * s.max()) and (мин or v == s.max())])
    потник = най(потник); гащи = най(гащи, 0.15)
    # гащите: запълни светлите петна (отблясъците) между тъмното
    гащи = nd.binary_fill_holes(nd.binary_closing(гащи, iterations=2)) & тяло & ~кожа & ~потник & ~обувки
    # главата: кожата над горния ръб на потника (редът, където потникът е поне 10 пиксела широк)
    ys = np.nonzero(потник.sum(1) >= 10)[0]
    рамо = ys.min() if len(ys) else 60
    yk = np.nonzero(кожа.any(1))[0]
    глава = np.zeros_like(кожа)
    if len(yk):
        темe = yk.min()
        xs = np.nonzero(кожа[темe:темe + 12].any(0))[0]               # широчината на главата - от темето
        x0, x1 = xs.min() - 2, xs.max() + 3
        глава[:рамо + 2, x0:x1] = кожа[:рамо + 2, x0:x1]
    рамене = кожа & ~глава & (np.arange(HD)[:, None] < рамо + 3)     # кожата на раменете (под презрамките)
    lab, n = nd.label(кожа & ~глава)
    ръце = np.zeros_like(кожа); длани = np.zeros_like(кожа); лакът = np.zeros_like(кожа)
    for i in range(1, n + 1):
        м = lab == i
        if м.sum() < 25:
            continue
        yy = np.nonzero(м.any(1))[0]
        ръце |= м
        длани |= м & (np.arange(HD)[:, None] > yy.max() - 11)
        лакът |= м & (np.arange(HD)[:, None] < yy.min() + (yy.max() - yy.min()) * 0.5)
    # горният ред на гащите = поясът
    yg = np.nonzero(гащи.any(1))[0]
    пояс = np.zeros_like(гащи)
    if len(yg):
        пояс[yg.min() - 1:yg.min() + 8] = (гащи | потник)[yg.min() - 1:yg.min() + 8]
    return dict(рамене=рамене, кожа=кожа, глава=глава, ръце=ръце, длани=длани, горе_ръка=лакът, потник=потник, гащи=гащи,
                обувки=обувки, пояс=пояс, тяло=тяло, lum=lum, рамо=рамо)

def ramp(c):
    c = np.array(c, float); return [c * 0.55 + np.array([6, 4, 12]), c * 0.78, c, np.minimum(255, c * 1.1 + 10)]

def боя(out, a, маска, цвят, ч):
    if not маска.any():
        return
    lum = ч["lum"]; ref = np.percentile(lum[маска], 60)
    s = lum / max(ref, 1)
    t = ramp(цвят); idx = np.digitize(s, [0.72, 0.9, 1.08])
    for k in range(4):
        m = маска & (idx == k)
        out[m, :3] = t[k].astype(np.uint8)
    # тъмен контур там, където дрехата граничи с фона
    кр = маска & ~nd.binary_erosion(маска, iterations=1) & nd.binary_dilation(~ч["тяло"], iterations=1)
    out[кр, :3] = (t[0] * 0.8).astype(np.uint8)

def кант(out, маска, цветове=((196, 158, 72), (84, 110, 72), (216, 206, 182))):
    вътр = nd.binary_erosion(маска, iterations=2); ръб = маска & ~вътр
    ys, xs = np.nonzero(ръб)
    for y, x in zip(ys, xs):
        out[y, x, :3] = цветове[(x + 2 * y) % 3]

def облечи(a, облекло, глава=None):
    ч = части(a)
    out = a.copy()
    if "риза" in облекло:
        ръкав = ч["ръце"] & ~ч["длани"]
        if облекло.get("ръкав") == "къс":
            ръкав &= ч["горе_ръка"]
        боя(out, a, ч["потник"] | ч["рамене"] | ръкав, облекло["риза"], ч)
    if "потури" in облекло:
        боя(out, a, ч["гащи"], облекло["потури"], ч)
    if "пояс" in облекло:
        боя(out, a, ч["пояс"], облекло["пояс"], ч)
    if "елек" in облекло:
        м = ч["потник"] & ~ч["пояс"]
        ys, xs = np.nonzero(м)
        if len(xs):
            cx = int(np.median(xs)); м = м.copy(); м[:, cx - 4:cx + 4] = False      # отпред е разтворен
        боя(out, a, м, облекло["елек"], ч); кант(out, м)
    if глава is not None:
        глава_слой(out, ч, глава)
    return out

def глава_слой(out, ч, г):
    """г: RGBA главата на героя (от стария му лист), брадичката - на брадичката на тялото."""
    гл = ч["глава"]
    ys, xs = np.nonzero(гл)
    if not len(ys):
        return
    брадичка, cx = ys.max(), int(np.median(xs))
    out[гл] = 0                                                    # плешивата глава се маха
    gy, gx = np.nonzero(г[..., 3] > 128)
    гб = gy.max(); gcx = int(np.median(gx))
    dy, dx = брадичка - гб, cx - gcx
    for y, x in zip(gy, gx):
        yy, xx = y + dy, x + dx
        if 0 <= yy < HD and 0 <= xx < HD:
            out[yy, xx] = г[y, x]
