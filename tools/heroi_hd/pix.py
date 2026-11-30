import os
import json
import numpy as np
from PIL import Image

ПАЛ = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'palitra.json'), encoding='utf-8'))['цветове']])

def към_палитра(rgb):
    r = (rgb[..., None, 0] + ПАЛ[None, None, :, 0]) / 2
    d = (2 + r / 256) * (rgb[..., None, 0] - ПАЛ[..., 0]) ** 2 + 4 * (rgb[..., None, 1] - ПАЛ[..., 1]) ** 2 + (2 + (255 - r) / 256) * (rgb[..., None, 2] - ПАЛ[..., 2]) ** 2
    return ПАЛ[d.argmin(-1)]

def пикселизирай(път, H, палитра=True):
    from PIL import ImageFilter
    im = Image.open(път).convert('RGBA')
    w = max(1, round(im.width * H / im.height))
    мащаб = im.height / H
    размер = int(мащаб // 2) * 2 + 1
    rgb_ = im.convert('RGB')
    if размер > 1:                                           # филтър 1x1 не прави нищо (а на някои компютри гърми)
        rgb_ = rgb_.filter(ImageFilter.MedianFilter(размер))   # тъканта без шум
    im = Image.merge('RGBA', (*rgb_.split(), im.getchannel('A')))
    a = np.array(im).astype(float)
    a[..., :3] *= (a[..., 3:] / 255)                         # премултиплицирано - белият фон не изсветлява ръба
    малко = np.array(Image.fromarray(a.astype(np.uint8)).resize((w, H), Image.BOX)).astype(float)
    алфа = np.array(im.getchannel('A').resize((w, H), Image.BOX)).astype(float)
    rgb = np.where(алфа[..., None] > 0, малко[..., :3] * 255 / np.maximum(алфа[..., None], 1), 0)
    rgb = np.clip(rgb * 1.04, 0, 255)                        # малко повече светлина
    if палитра:
        rgb = към_палитра(rgb)
    out = np.dstack([rgb, (алфа > 110) * 255]).astype(np.uint8)
    out = почисти(out)
    # контур: тъмен вариант на цвета навън по ръба (selective outline)
    м = out[..., 3] > 0
    ръб = м & ~(np.roll(м, 1, 0) & np.roll(м, -1, 0) & np.roll(м, 1, 1) & np.roll(м, -1, 1))
    тъмно = (out[..., :3].astype(float) * 0.45 + np.array([20, 12, 18]) * 0.55)
    if палитра:
        тъмно = към_палитра(тъмно)
    out[ръб, :3] = тъмно[ръб].astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def почисти(out, пъти=2):
    """Самотен пиксел (различен от всички 4 съседа, а 3+ от тях са еднакви) -> като съседите."""
    for _ in range(пъти):
        н = out.copy()
        h, w = out.shape[:2]
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if out[y, x, 3] == 0:
                    continue
                с = [tuple(out[y + dy, x + dx]) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                аз = tuple(out[y, x])
                if аз in с:
                    continue
                най = max(set(с), key=с.count)
                if с.count(най) >= 3 and най[3] > 0:
                    н[y, x] = най
        out = н
    return out
