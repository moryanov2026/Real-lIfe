"""Хоро в кръг по новите кадри (8 на изглед): kadri/<герой>/{otpred,otzad,profil}_0..7.png"""
import math, sys, os
from PIL import Image, ImageOps
ПАПКА = sys.argv[3] if len(sys.argv) > 3 else 'v6/kadri'
ПРАГ = 0.93
ПРИПОКРИВ = 0.86
ДЪЛБОЧИНА = 0.5
ПЕРСП = 0.08
СТЪПКА = [1, 1, 1, 0, -1, 0, 0, 0]
import numpy as np
ДЕЦА = {'dete_m1','dete_m2','dete_zh1','vancho','goshko','mimi'}
УЧ = {'uchenik_m1','uchenik_m2','uchenik_zh1','uchenik_zh2'}
def ръст(h): return 0.72 if h in ДЕЦА else 0.88 if h in УЧ else 1.0
def размах_на(h):
    '''от длан до длан (отпред, кадър 0), в пиксели на кадъра'''
    a = np.array(Image.open(f'{ПАПКА}/{h}/otpred_0.png'))[..., 3] > 0
    ys, xs = np.where(a); y0, y1 = ys.min(), ys.max(); H = y1 - y0
    ред = a[int(y0 + 0.38 * H):int(y0 + 0.62 * H)]
    кол = np.where(ред.any(0))[0]
    return кол.max() - кол.min()
def кръг(ids, изход, мащаб=0.5, кадри_общо=240):
    N = len(ids)
    сп = [размах_на(h) * ръст(h) * мащаб * ПРИПОКРИВ for h in ids]   # 0.97: дланите леко се застъпват = хванати
    # ъгъл между съседи според половин размах на двамата
    стъпки = [(сп[i] + сп[(i + 1) % N]) / 2 for i in range(N)]
    обиколка = sum(стъпки)
    rx = обиколка / (2 * math.pi); ry = rx * ДЪЛБОЧИНА
    ъгли = [0.0]
    for i in range(N - 1): ъгли.append(ъгли[-1] + стъпки[i] / обиколка * 2 * math.pi)
    W = int(2 * rx + 260 * мащаб) // 2 * 2; H = int(2 * ry + 430 * мащаб) // 2 * 2
    cx, cy = W / 2, ry + 290 * мащаб * 0.8
    кеш = {}
    def кадър(h, изглед, k, огл, м):
        ключ = (h, изглед, k, огл, round(м, 2))
        if ключ not in кеш:
            f = Image.open(f'{ПАПКА}/{h}/{изглед}_{k}.png')
            if огл: f = ImageOps.mirror(f)
            кеш[ключ] = f.resize((max(1, int(f.width * м)), max(1, int(f.height * м))), Image.LANCZOS)
        return кеш[ключ]
    out = []; ход = 0
    for т in range(кадри_общо):
        k = т % 8; ход += СТЪПКА[k]
        ъ0 = -ход * 2 * math.pi / 160
        c = Image.new('RGBA', (W, H), (110, 140, 90, 255)); хора = []
        for i, h in enumerate(ids):
            а = ъ0 + ъгли[i]
            x = cx + rx * math.cos(а); y = cy + ry * math.sin(а); с, к_ = math.sin(а), math.cos(а)
            if abs(к_) > ПРАГ: изглед, огл = 'profil', к_ > 0
            elif с > 0: изглед, огл = 'otzad', False
            else: изглед, огл = 'otpred', False
            м = мащаб * ръст(h) * (1 - ПЕРСП + ПЕРСП * (с + 1) / 2)
            хора.append((y, x, h, изглед, огл, м))
        for y, x, h, изглед, огл, м in sorted(хора):
            f = кадър(h, изглед, k, огл, м)
            c.alpha_composite(f, (int(x - f.width / 2), int(y + 150 * мащаб - f.height)))
        out.append(c.convert('RGB'))
    out[0].save(изход, save_all=True, append_images=out[1:], duration=150, loop=0)
    return out
if __name__ == '__main__':
    o = кръг(sys.argv[2].split(','), sys.argv[1])
    w, h = o[0].size; s = Image.new('RGB', (w * 2, h))
    s.paste(o[0], (0, 0)); s.paste(o[90], (w, 0)); s.save('/tmp/krag6.jpg')
