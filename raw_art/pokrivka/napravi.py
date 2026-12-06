# Масите с покривка: от картината от Mage -> същия размер като масата в играта + слой за боядисване.
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, '/home/claude/shuba')
from izrezhi import кадри_от

def впиши(k, w, h, отгоре=False):
    м = min(w / k.width, h / k.height)
    нw, нh = max(1, round(k.width * м)), max(1, round(k.height * м))
    kk = k.resize((нw, нh), Image.LANCZOS)
    a = np.array(kk); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); kk = Image.fromarray(a)
    c = Image.new('RGBA', (w, h))
    c.paste(kk, ((w - нw) // 2, 0 if отгоре else h - нh), kk)
    return c

def слой(im):
    a = np.array(im).astype(float)
    R, G, B, A = [a[..., i] for i in range(4)]
    sat = a[..., :3].max(-1) - a[..., :3].min(-1); lum = (R + G + B) / 3
    плат = (A > 128) & (sat <= 26) & (lum >= 85) & (lum <= 236)
    lab, n = nd.label(плат)
    if n:
        s = nd.sum(плат, lab, range(1, n + 1)); плат = np.isin(lab, [i + 1 for i, v in enumerate(s) if v >= 0.05 * s.max()])
    med = np.median(lum[плат]) if плат.any() else 150
    o = np.zeros(a.shape, np.uint8)
    g = np.clip(lum / med * 128, 0, 255)
    o[..., 0] = o[..., 1] = o[..., 2] = g
    o[..., 3] = np.where(плат, 255, 0)
    return Image.fromarray(o)

def боядисай(осн, сл, ц):
    b = np.array(осн).astype(float); l = np.array(сл).astype(float)
    col = np.clip(l[..., :3] * np.array(ц) / 255 * 2, 0, 255); al = l[..., 3:4] / 255
    o = b.copy(); o[..., :3] = b[..., :3] * (1 - al) + col * al
    return Image.fromarray(o.astype(np.uint8))

if __name__ == '__main__':
    import os
    задачи = [('table_big_cut.png', 'table_big_pokrivka', 256, 119)]
    if os.path.exists('table_big_v_cut.png'): задачи.append(('table_big_v_cut.png', 'table_big_v_pokrivka', 128, 256))
    if os.path.exists('table_cut.png'): задачи.append(('table_cut.png', 'table_pokrivka', 124, 128))
    if os.path.exists('table_right_cut.png'): задачи.append(('table_right_cut.png', 'table_right_pokrivka', 64, 64))
    for изт, име, w, h in задачи:
        k = Image.open(изт).convert('RGBA')
        im = впиши(k, w, h)
        if w == 124:
            c = Image.new('RGBA', (128, 128)); c.paste(im, (2, 0)); im = c
        im.save(име + '.png'); слой(im).save(име + '_boya.png')
    # преглед
    цв = [None, (120, 84, 58), (122, 58, 50), (70, 84, 108), (96, 100, 70), (150, 118, 66)]
    редове = []
    for изт, име, w, h in задачи:
        im = Image.open(име + '.png'); сл = Image.open(име + '_boya.png')
        редове.append([im if c is None else боядисай(im, сл, c) for c in цв])
    W = max(r[0].width for r in редове); H = sum(r[0].height + 8 for r in редове)
    o = Image.new('RGBA', ((W + 8) * len(цв), H), (90, 140, 90, 255)); y = 0
    for r in редове:
        for i, im in enumerate(r): o.alpha_composite(im, (i * (W + 8), y))
        y += r[0].height + 8
    o = o.resize((o.width * 2, o.height * 2), Image.NEAREST); o.save('/tmp/elek/pokr.png')
