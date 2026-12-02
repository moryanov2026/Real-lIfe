"""Героите в двоен размер (Claude, 29.11.2026): от картинка-лист (отпред, отстрани, отзад) ->
assets/hd/persons/<id>_walk.png (3 реда x 8 кадъра 128x128), _dance.png (8 кадъра), _sit.png (3 реда x 4).
Ръцете се огъват (при рамото не мърдат, китката най-много), полата се люлее, краката пристъпват."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from izrezhi import изрежи
from pix import към_палитра, почисти

КАДЪР = 176                     # по-големи герои: ~1.3 плочки на ръст (беше 128)
# id: ред на листа, накъде гледа изгледът отстрани (л/д), пола, свободни ръце, височина в кадъра
НАСТРОЙКИ = {
    "baba_stana":   dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=151),
    "kovach":       dict(ред=0, гледа="л", пола=False, ръце=True,  висок=162),
    "dyado_kole":   dict(ред=0, гледа="л", пола=False, ръце=False, висок=160),
    "gotvach":      dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=157),
    "znaharka":     dict(ред=0, гледа="д", пола=True,  ръце=False, висок=145),
    "granchar":     dict(ред=0, гледа="л", пола=False, ръце=True,  висок=160),
    "elena":        dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=157),
    "lovets_boris": dict(ред=1, гледа="л", пола=False, ръце=False, висок=162),
    "muzikant":     dict(ред=0, гледа="д", пола=False, ръце=True,  висок=162, фон=240),
    "patnik_niki":  dict(ред=0, гледа="л", пола=False, ръце=False, висок=151),
    "selyanin":     dict(ред=0, гледа="л", пола=False, ръце=False, висок=162),
    "lozar":        dict(ред=0, гледа="л", пола=False, ръце=True,  висок=162),
    "ribar":        dict(ред=0, гледа="л", пола=False, ръце=False, висок=154),
    "vodenichar":   dict(ред=0, гледа="л", пола=False, ръце=True,  висок=160, фон=228),
    "ovchar":       dict(ред=0, гледа="л", пола=True,  ръце=False, висок=162, фон=236, крака_от=0.8),   # бялата ямурлучка: само чисто белият фон
    "chistach":       dict(ред=0, гледа="л", пола=False, ръце=False, висок=160),
    "darvodelets":    dict(ред=0, гледа="л", пола=False, ръце=False, висок=160),
    "direktor":       dict(ред=0, гледа="д", пола=False, ръце=False, висок=162),
    "goshko":         dict(ред=0, гледа="л", пола=False, ръце=True,  висок=128),
    "izkupvach_dimo": dict(ред=0, гледа="л", пола=True,  ръце=False, висок=162, крака_от=0.76),
    "kasier":         dict(ред=0, гледа="д", пола=False, ръце=True,  висок=162),
    "kmet":           dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=154),
    "krachmar":       dict(ред=0, гледа="л", пола=True,  ръце=False, висок=162, крака_от=0.76),
    "otets_nikola":   dict(ред=0, гледа="д", пола=True,  ръце=True,  висок=162),
    "patnik_angel":   dict(ред=0, гледа="д", пола=False, ръце=False, висок=162),
    "patnik_hristo":  dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=162, крака_от=0.8),
    "patnik_kiril":   dict(ред=0, гледа="л", пола=False, ръце=False, висок=160),
    "patnik_nedelya": dict(ред=0, гледа="л", пола=True,  ръце=False, висок=145),
    "pchelar":        dict(ред=0, гледа="л", пола=True,  ръце=False, висок=148),
    "pekar":          dict(ред=0, гледа="л", пола=True,  ръце=False, висок=151),
    "poshtalyon":     dict(ред=0, гледа="л", пола=False, ръце=True,  висок=162),
    "prodavach":      dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=154),
    "servitior":      dict(ред=0, гледа="л", пола=False, ръце=False, висок=160),
    "snabditel":      dict(ред=0, гледа="л", пола=False, ръце=True,  висок=162),
    "sobstvenik":     dict(ред=0, гледа="л", пола=False, ръце=True,  висок=162),
    "targovets_gosho":dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=162, крака_от=0.8),
    "targovka_pena":  dict(ред=0, гледа="л", пола=True,  ръце=False, висок=154),
    "uchitel":        dict(ред=0, гледа="д", пола=True,  ръце=False, висок=154),
    "uchitel_atanas": dict(ред=0, гледа="л", пола=True,  ръце=False, висок=162),
    "uchitel_iliev":  dict(ред=0, гледа="л", пола=True,  ръце=False, висок=162, крака_от=0.74),
    "uchitel_petrova":dict(ред=0, гледа="л", пола=True,  ръце=False, висок=154),   # отстрани гледа наляво (01.12)
    "vancho":         dict(ред=0, гледа="л", пола=False, ръце=True,  висок=125),
    "zvanar":         dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=160),
    "mimi":           dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=122),
    "shivachka":      dict(ред=0, гледа="л", пола=True,  ръце=False, висок=151),
    "kirpichar":      dict(ред=0, гледа="д", пола=False, ръце=True,  висок=160),
    "steklar":        dict(ред=0, гледа="л", пола=False, ръце=True,  висок=162),
    "grobar":         dict(ред=0, гледа="л", пола=True, ръце=True,  висок=160),
    # пораснали деца, ученици в униформа и малки деца (01.12.2026, Mango 4 със стъкларя за образец)
    "jitel_m1":       dict(ред=0, гледа="л", пола=False, ръце=True,  висок=158),
    "jitel_m2":       dict(ред=0, гледа="л", пола=False, ръце=True,  висок=160),
    "jitel_m3":       dict(ред=0, гледа="л", пола=False, ръце=True,  висок=162),
    "jitel_m4":       dict(ред=0, гледа="л", пола=False, ръце=True,  висок=156),
    "jitel_zh1":      dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=152),
    "jitel_zh2":      dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=153),
    "jitel_zh3":      dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=154),
    "jitel_zh4":      dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=150),
    "uchenik_m1":     dict(ред=0, гледа="л", пола=False, ръце=True,  висок=142),
    "uchenik_m2":     dict(ред=0, гледа="л", пола=False, ръце=True,  висок=134),
    "uchenik_zh1":    dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=140),
    "uchenik_zh2":    dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=132),
    "dete_m1":        dict(ред=0, гледа="л", пола=False, ръце=True,  висок=120),
    "dete_m2":        dict(ред=0, гледа="л", пола=False, ръце=True,  висок=116),
    "dete_zh1":       dict(ред=0, гледа="л", пола=True,  ръце=True,  висок=120),
}


def огъни(слой, y_рамо, y_китка, dx):
    а = np.array(слой)
    н = np.zeros_like(а)
    for y in range(а.shape[0]):
        t = min(1.0, max(0.0, (y - y_рамо) / max(1.0, y_китка - y_рамо)))
        t = t * t * (3 - 2 * t)
        н[y] = np.roll(а[y], int(round(dx * t)), axis=0)
    return Image.fromarray(н)


class Изглед:
    def __init__(s, im, вид, н):
        s.im, s.вид, s.н = im, вид, н
        s.w, s.h = im.size
        а = np.array(im)[..., 3] > 0                     # краката: най-долният ред в средата (мотиката, тоягата не се броят)
        среда = а[:, int(s.w * 0.33):int(s.w * 0.70)]
        редове = np.where(среда.sum(axis=1) > 2)[0]
        if len(редове) and редове.max() < s.h - 4:
            im = im.crop((0, 0, s.w, редове.max() + 1))
            s.im, s.h = im, im.size[1]
        s.мащаб = н["висок"] / s.h
        s.маска = np.array(im)[..., 3] > 0
        s.подгъв = s.h - int(0.11 * s.h)
        s.ръце = []
        if н["ръце"] and вид != "side":
            for страна in (-1, 1):
                м = Image.new("L", im.size, 0)
                x_вън, x_вът = (0, 0.25 * s.w) if страна < 0 else (s.w, 0.75 * s.w)
                ImageDraw.Draw(м).polygon([(x_вън, 0.19 * s.h), (x_вът, 0.19 * s.h), (x_вът + страна * -0.01 * s.w, 0.67 * s.h),
                                          (x_вън, 0.67 * s.h)], fill=255)
                s.ръце.append((м, страна))

    def части(s):
        а = np.array(s.im)
        ръце = []
        for м, страна in s.ръце:
            мм = (np.array(м) > 0) & s.маска
            р = np.zeros_like(а)
            р[мм] = а[мм]
            а[мм] = 0
            ръце.append((Image.fromarray(р), страна))
        об = np.zeros_like(а)
        об[s.подгъв:] = а[s.подгъв:]
        а[s.подгъв:] = 0
        return Image.fromarray(а), ръце, об

    def кадър(s, дy=0.0, дx=0.0, ръка=0.0, навън=0.0, крака=(0, 0), пола=0.0, сядане=0.0, крачка=1.0):
        тяло, ръце, об = s.части()
        п = 1 / s.мащаб
        платно = Image.new("RGBA", (s.w + 200, s.h + 60))
        ox, oy = 100, 30
        if s.вид == "side":
            о = Image.fromarray(об).crop((0, s.подгъв, s.w, s.h))
            о = о.resize((max(1, int(о.width * крачка)), о.height), Image.BICUBIC)
            платно.alpha_composite(о, (ox + int((s.w - о.width) / 2), oy + s.подгъв - int(max(крака) * п)))
        else:
            for и, (x0, x1) in enumerate(((0, s.w // 2), (s.w // 2, s.w))):
                ч = np.zeros_like(об)
                ч[:, x0:x1] = об[:, x0:x1]
                платно.alpha_composite(Image.fromarray(ч), (ox, oy - int(крака[и] * п)))
        т = np.array(тяло)
        if пола:
            for y in range(int(s.h * 0.55), s.подгъв):
                к = (y - s.h * 0.55) / (s.подгъв - s.h * 0.55)
                т[y] = np.roll(т[y], int(round(пола * п * к)), axis=0)
        тяло = Image.fromarray(т)
        спад, ox2 = 0, ox
        if сядане:
            кръст = int(s.h * 0.48)
            горе = тяло.crop((0, 0, s.w, кръст))
            долу = тяло.crop((0, кръст, s.w, s.h))
            нова = int(долу.height * (1 - 0.62 * сядане))
            долу = долу.resize((int(s.w * (1 + 0.08 * сядане)), нова), Image.BICUBIC)
            if s.вид == "side":                          # отстрани: коленете излизат напред
                а2 = np.array(долу)
                for r in range(а2.shape[0]):
                    а2[r] = np.roll(а2[r], int(r / max(1, а2.shape[0]) * s.w * 0.35 * сядане), axis=0)
                долу = Image.fromarray(а2)
            тяло = Image.new("RGBA", (s.w + 40, s.h))
            тяло.alpha_composite(долу, (20 - int(s.w * 0.04 * сядане), s.h - нова))
            тяло.alpha_composite(горе, (20, s.h - нова - кръст))
            спад, ox2 = s.h - нова - кръст, ox - 20
        платно.alpha_composite(тяло, (ox2, oy + int(дy * п)))
        for (р, страна) in ръце:
            dx = (ръка * -страна + навън * страна) * п
            платно.alpha_composite(огъни(р, 0.2 * s.h, 0.66 * s.h, dx), (ox, oy + int(дy * п) + спад))
        if дx:
            н = Image.new("RGBA", платно.size)
            н.paste(платно, (int(дx * п), 0), платно)
            платно = н
        return платно

    def ход(s, стъпка, ръка=0.0, пола=0.0):
        """Кадър от ходенето: истински крачки. стъпка от -1 до 1 (кой крак е напред)."""
        п = 1 / s.мащаб
        а = np.array(s.im).copy()
        ръце = []
        for м, страна in s.ръце:
            мм = (np.array(м) > 0) & s.маска
            р = np.zeros_like(а)
            р[мм] = а[мм]
            а[мм] = 0
            ръце.append((Image.fromarray(р), страна))
        със_пола = s.н["пола"] and "крака_от" not in s.н      # дълга дреха до коленете: краката под нея крачат
        yh = int(s.h * s.н.get("крака_от", 0.87 if със_пола else 0.55))   # оттук надолу са краката
        крака = а[yh - 4:].copy()                            # 4 реда застъпване: без процеп между тялото и краката
        а[yh:] = 0
        yh -= 4
        if пола:
            for y in range(int(s.h * 0.55), min(yh, s.h)):
                к = (y - s.h * 0.55) / max(1, (yh - s.h * 0.55))
                а[y] = np.roll(а[y], int(round(пола * п * к)), axis=0)
        платно = Image.new("RGBA", (s.w + 200, s.h + 60))
        ox, oy = 100, 30
        дy = -(1 - abs(стъпка)) * 2.2 * п                     # най-високо, когато краката се разминават
        лх = крака.shape[0]
        if s.вид == "side":
            for знак, тъмен in ((-1, True), (1, False)):
                к = крака.copy()
                if тъмен:
                    к[..., :3] = (к[..., :3] * 0.72).astype(np.uint8)
                if със_пола:                                  # под полата се виждат само стъпалата
                    отм = int(знак * стъпка * 7 * п)
                    ново = np.roll(к, отм, axis=1)
                    вдигни = int(max(0, знак * стъпка) * 2 * п)
                    im = Image.fromarray(ново)
                    платно.alpha_composite(im, (ox, oy + yh + int(дy) - вдигни))
                    continue
                ъгъл = знак * стъпка * 0.46
                ш = np.zeros((лх, s.w + 200, 4), np.uint8)
                ш[:, 100:100 + s.w] = к
                for r in range(лх):
                    ш[r] = np.roll(ш[r], int(round(r * math.tan(ъгъл))), axis=0)
                im = Image.fromarray(ш)
                височ = max(1, int(лх * math.cos(ъгъл)))
                im = im.resize((im.width, височ), Image.BICUBIC)
                платно.alpha_composite(im, (ox - 100, oy + yh + int(дy)))
        else:
            мк = крака[..., 3] > 0
            колони = np.where(мк.any(axis=0))[0]
            cx = int(колони.mean()) if len(колони) else s.w // 2
            for и, (x0, x1) in enumerate(((0, cx), (cx, s.w))):
                ч = np.zeros_like(крака)
                ч[:, x0:x1] = крака[:, x0:x1]
                вдигни = max(0.0, стъпка if и == 0 else -стъпка) * (6 if със_пола else 10) * п
                im = Image.fromarray(ч)
                if со := int(вдигни):
                    if със_пола:
                        платно.alpha_composite(im, (ox, oy + yh + int(дy) - со))
                        continue
                    im = im.resize((im.width, max(1, лх - со)), Image.BICUBIC)
                платно.alpha_composite(im, (ox, oy + yh + int(дy)))
        платно.alpha_composite(Image.fromarray(а), (ox, oy + int(дy)))
        for (р, страна) in ръце:
            платно.alpha_composite(огъни(р, 0.2 * s.h, 0.66 * s.h, ръка * -страна * п), (ox, oy + int(дy)))
        return платно

    def пиксели(s, платно, огледало=False):
        w, h = int(платно.width * s.мащаб), int(платно.height * s.мащаб)
        a = np.array(платно.filter(ImageFilter.MedianFilter(5))).astype(float)
        алфа_ц = np.array(платно.getchannel("A"))
        a[..., :3] *= a[..., 3:] / 255
        малко = np.array(Image.fromarray(a.astype(np.uint8)).resize((w, h), Image.BOX)).astype(float)
        алфа = np.array(Image.fromarray(алфа_ц).resize((w, h), Image.BOX)).astype(float)
        rgb = np.where(алфа[..., None] > 0, малко[..., :3] * 255 / np.maximum(алфа[..., None], 1), 0)
        rgb = към_палитра(np.clip(rgb * 1.04, 0, 255))
        out = np.dstack([rgb, (алфа > 110) * 255]).astype(np.uint8)
        out = почисти(out)
        м = out[..., 3] > 0
        ръб = м & ~(np.roll(м, 1, 0) & np.roll(м, -1, 0) & np.roll(м, 1, 1) & np.roll(м, -1, 1))
        тъмно = към_палитра(out[..., :3].astype(float) * 0.45 + np.array([20, 12, 18]) * 0.55)
        out[ръб, :3] = тъмно[ръб].astype(np.uint8)
        im = Image.fromarray(out, "RGBA")
        дъно, среда = int((30 + s.h) * s.мащаб), int((100 + s.w / 2) * s.мащаб)
        к = Image.new("RGBA", (КАДЪР, КАДЪР))
        к.paste(im, (КАДЪР // 2 - среда, КАДЪР - дъно), im)
        return к.transpose(Image.FLIP_LEFT_RIGHT) if огледало else к


def направи(пид, път, изход):
    н = НАСТРОЙКИ[пид]
    отпред, отстрани, отзад = изрежи(път, н["ред"], н.get("фон", 172))
    из = {"front": Изглед(отпред, "front", н), "back": Изглед(отзад, "back", н), "side": Изглед(отстрани, "side", н)}
    наляво = н["гледа"] == "л"                      # редът "надясно" трябва да гледа надясно
    walk = Image.new("RGBA", (8 * КАДЪР, 3 * КАДЪР))
    for р, в in enumerate(("front", "back", "side")):
        for k in range(8):
            f = k / 8 * 2 * math.pi
            стъпка = math.sin(f)
            пл = из[в].ход(стъпка, ръка=(0 if в == "side" else 3.0 * стъпка), пола=(1.4 if н["пола"] else 0) * стъпка)
            walk.paste(из[в].пиксели(пл, в == "side" and наляво), (k * КАДЪР, р * КАДЪР))
    dance = Image.new("RGBA", (8 * КАДЪР, КАДЪР))
    for k in range(8):
        f = k / 8 * 2 * math.pi
        пл = из["front"].кадър(дy=-abs(math.sin(f)) * 3, дx=1.5 * math.sin(f), навън=3.5, ръка=1.5 * math.sin(f),
                               крака=(max(0, math.sin(f)) * 4, max(0, -math.sin(f)) * 4), пола=(2.5 if н["пола"] else 0.8) * math.sin(f))
        dance.paste(из["front"].пиксели(пл), (k * КАДЪР, 0))
    sit = Image.new("RGBA", (4 * КАДЪР, 3 * КАДЪР))
    for р, в in enumerate(("front", "back", "side")):
        for k in range(4):
            пл = из[в].кадър(дy=(-0.6 if k == 3 else 0), сядане=(0.4, 0.8, 1.0, 1.0)[k])
            sit.paste(из[в].пиксели(пл, в == "side" and наляво), (k * КАДЪР, р * КАДЪР))
    os.makedirs(изход, exist_ok=True)
    walk.save(os.path.join(изход, пид + "_walk.png"))
    dance.save(os.path.join(изход, пид + "_dance.png"))
    sit.save(os.path.join(изход, пид + "_sit.png"))
    return walk, dance, sit


if __name__ == "__main__":
    # Пускане от папката "Real Life":  python tools\heroi_hd\heroi_hd.py [id ...]
    # Взима raw_art\heroi\<id>.png, пише assets\hd\persons\<id>_walk.png, _dance.png, _sit.png.
    # Нов герой: добави ред в НАСТРОЙКИ (накъде гледа отстрани, пола, свободни ръце, височина).
    корен = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    кои = sys.argv[1:] or list(НАСТРОЙКИ)
    for пид in кои:
        направи(пид, os.path.join(корен, "raw_art", "heroi", пид + ".png"), os.path.join(корен, "assets", "hd", "persons"))
        print(пид, "ok", flush=True)
