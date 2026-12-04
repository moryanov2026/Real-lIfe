"""Хоро в кръг v2: отпред лица, отзад гърбове, отстрани профил (лицето към центъра)."""
import math, sys
from PIL import Image, ImageOps
ОТПРЕД, ОТЗАД, ПРОФИЛ = '_v4', '_otzad_v4', '_profil_v5'
ПРАГ = 0.93

def зареди(име):
    к = [Image.open('kadri4/%s_%d.png' % (име, k)) for k in range(6)]
    if име.endswith(ОТПРЕД) and '_otzad' not in име and '_profil' not in име:
        к[5] = ImageOps.mirror(к[3])          # 6-ти кадър отпред = огледален 4-ти
    return к

def кръг(ids, изход, мащаб=0.9, кадри_общо=240):
    N = len(ids)
    размах = 178 * мащаб
    rx = N * размах / (2 * math.pi); ry = rx * 0.68
    W = int(2 * rx + 260 * мащаб) // 2 * 2; H = int(2 * ry + 430 * мащаб) // 2 * 2
    cx, cy = W / 2, ry + 290 * мащаб * 0.8
    сурови, кеш = {}, {}
    def кадър(име, k, огледален, м):
        ключ = (име, k, огледален, round(м, 2))
        if ключ not in кеш:
            if име not in сурови: сурови[име] = зареди(име)
            f = сурови[име][k]
            if огледален: f = ImageOps.mirror(f)
            кеш[ключ] = f.resize((max(1, int(f.width * м)), max(1, int(f.height * м))), Image.LANCZOS)
        return кеш[ключ]
    out = []
    СТЪПКА = [1, 1, 1, 0, -1, 0]                 # вдясно, вдясно, вдясно, вдигнат крак, назад, вдигнат крак
    ход = 0
    for т in range(кадри_общо):
        k = т % 6
        ход += СТЪПКА[k]
        ъгъл0 = -ход * 2 * math.pi / 160
        c = Image.new('RGBA', (W, H), (110, 140, 90, 255))
        хора = []
        for i, ид in enumerate(ids):
            а = ъгъл0 + i * 2 * math.pi / N
            x = cx + rx * math.cos(а); y = cy + ry * math.sin(а)
            с, к_ = math.sin(а), math.cos(а)
            if abs(к_) > ПРАГ:                    # отстрани -> профил, гледа към центъра
                име, огл = ид + ПРОФИЛ, к_ > 0
            elif с > 0:                          # близо до нас -> гърбом (гледат към центъра)
                име, огл = ид + ОТЗАД, False
            else:                                # отсреща -> с лице към нас
                име, огл = ид + ОТПРЕД, False
            м = мащаб * (0.8 + 0.2 * (с + 1) / 2)
            хора.append((y, x, име, огл, м))
        for y, x, име, огл, м in sorted(хора):
            f = кадър(име, k, огл, м)
            c.alpha_composite(f, (int(x - f.width / 2), int(y + 160 * м - f.height)))
        out.append(c.convert('RGB'))
    out[0].save(изход, save_all=True, append_images=out[1:], duration=160, loop=0)
    return out

if __name__ == '__main__':
    o = кръг(sys.argv[2].split(','), sys.argv[1])
    w = o[0].width // 2; h = o[0].height // 2
    s = Image.new('RGB', (w*4, h*2))
    for j, t in enumerate([0, 20, 40, 60, 80, 100, 130, 170]):
        s.paste(o[t].resize((w, h)), ((j % 4) * w, (j // 4) * h))
    s.save('/tmp/krag2_kadri.jpg')
