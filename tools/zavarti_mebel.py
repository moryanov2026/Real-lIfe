"""Прави изправен (вертикален) вариант на мебел, гледана отгоре, от хоризонталния ѝ образ.
Горната плоскост се завърта на 90 градуса, а отдолу остава само късата предна страна с два крака.
Употреба: python tools/zavarti_mebel.py <хоризонтален> <вертикален> <дял_плот> [ляво|дясно|център]"""
import sys, os
from PIL import Image

def изправи(im, дял, кл, вис_кл, място, ширина=0):
    w, h = im.size
    гр = int(round(h * дял))
    к = кл // 64
    # плотът без скосените (перспективни) краища: само колоните, плътни отгоре до долу
    a = im.getchannel('A')
    кол = [x for x in range(w) if a.getpixel((x, 2 * к)) > 128 and a.getpixel((x, гр - 1)) > 128]
    x0, x1 = min(кол), max(кол) + 1
    плот = im.crop((x0, 0, x1, гр))
    ръб = im.getpixel((w // 2, гр + (h - гр) // 3))                 # тъмният цвят на предния ръб
    долу = im.crop((0, гр, w, h))
    дол_в = h - гр
    дължина = вис_кл - дол_в - к                                     # колко дълга е изправената плоскост
    if ширина:                                                       # по-широка изправена маса (да стига до пейките)
        гр = ширина * к
    плот = плот.rotate(90, expand=True).resize((гр, дължина), Image.NEAREST)
    # тъмна рамка около плота
    рам = Image.new('RGBA', (гр, дължина), (0, 0, 0, 0))
    for xx in range(гр):
        for yy in list(range(к)) + list(range(дължина - к, дължина)):
            рам.putpixel((xx, yy), ръб)
    for yy in range(дължина):
        for xx in list(range(к)) + list(range(гр - к, гр)):
            рам.putpixel((xx, yy), ръб)
    плот.alpha_composite(рам)
    пол = max(1, гр // 2)
    лента = Image.new('RGBA', (гр, дол_в))
    лента.alpha_composite(долу.crop((x0, 0, x0 + пол, дол_в)), (0, 0))
    лента.alpha_composite(долу.crop((x1 - (гр - пол), 0, x1, дол_в)), (пол, 0))
    out = Image.new('RGBA', (кл, вис_кл))
    x = {'ляво': к, 'дясно': кл - гр - к, 'център': (кл - гр) // 2}[място]
    out.alpha_composite(плот, (x, к))
    out.alpha_composite(лента, (x, к + дължина))
    return out

if __name__ == '__main__':
    src, dst, дял = sys.argv[1], sys.argv[2], float(sys.argv[3])
    място = sys.argv[4] if len(sys.argv) > 4 else 'център'
    ширина = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    for к, папка in ((1, 'assets/'), (2, 'assets/hd/')):
        im = Image.open(папка + src + '.png').convert('RGBA')
        изправи(im, дял, 64 * к, 128 * к, място, ширина).save(папка + dst + '.png')
    print(dst, 'ok')
