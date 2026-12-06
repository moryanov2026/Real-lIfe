"""Изрязва 6-те кадъра на хорото (2 реда по 3) от картинка на Mage -> kadri/<id>_<n>.png (RGBA, обща земя)."""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage

def изрежи(път, ид, папка, КОЛ=3):
    im = np.array(Image.open(път).convert('RGB')).astype(int); H, W, _ = im.shape
    bg = (im.min(axis=2) > 222) & ((im.max(axis=2) - im.min(axis=2)) < 20)
    lab, n = ndimage.label(bg)
    ръб = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sz = ndimage.sum(bg, lab, range(1, n + 1))
    вън = np.isin(lab, list(ръб)) | np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 700])
    os.makedirs(папка, exist_ok=True)
    кадри = []
    for р in range(2):
        for к in range(КОЛ):
            x0, x1, y0, y1 = к * W // КОЛ, (к + 1) * W // КОЛ, р * H // 2, (р + 1) * H // 2
            f = ~вън[y0:y1, x0:x1]
            f = ndimage.binary_opening(f, iterations=1)
            l2, n2 = ndimage.label(f); s2 = ndimage.sum(f, l2, range(1, n2 + 1))
            if not n2:
                continue
            голям = max(s2)
            f = np.isin(l2, [i + 1 for i, s in enumerate(s2) if s > 0.2 * голям])
            rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); rgba[..., :3] = im[y0:y1, x0:x1]; rgba[..., 3] = f * 255
            кадри.append(Image.fromarray(rgba))
    # обща земя и център по главата/тялото: подравни по долния край и по средата на горната половина
    out = []
    for к in кадри:
        b = к.getbbox(); a = np.array(к)[..., 3] > 0
        ys, xs = np.where(a)
        горе = ys < (b[1] + (b[3] - b[1]) * 0.35)        # глава и рамене
        cx = int(xs[горе].mean())
        out.append((к, cx, b[3], b[1]))
    ширина = max(max(cx - к.getbbox()[0], к.getbbox()[2] - cx) for к, cx, _, _ in out) * 2 + 10
    височина = max(дол - гор for _, _, дол, гор in out) + 10
    for i, (к, cx, дол, гор) in enumerate(out):
        c = Image.new('RGBA', (ширина, височина))
        c.alpha_composite(к, (ширина // 2 - cx, височина - 2 - дол))
        c.save(os.path.join(папка, '%s_%d.png' % (ид, i)))
    return len(out), ширина, височина

if __name__ == '__main__':
    print(изрежи(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv)>4 else 3))
