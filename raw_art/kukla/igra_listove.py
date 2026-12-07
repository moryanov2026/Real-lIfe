"""Листовете за играта (assets/hd/persons) от новите части + слоевете риза и потури.

python igra_listove.py [id ...]   (без id - всички герои от geroi_igra/geroi.json)
За всеки герой:  <id>_walk/sit/dance/hug.png
За мъжете, юношата, дядото и момчето още:  <id>_poturi_<вид>.png + _boya.png и <id>_riza_<вид>.png + _boya.png
Слоят е само това, което дрехата променя (ръцете отгоре вече са сметнати). Боята е сивият плат:
играта го умножава по цвета x2 (render._боядисай), затова средното сиво 128 = точно цвета.
"""
import json, os, sys
import numpy as np
from PIL import Image
from geroi import лист_на, HD
from drehi_mage import облечи, ръце, боядисай
import kaval as кавал
import rakavi as ракави

ИЗХОД = sys.argv[1] if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]) else "igra_persons"
ВИДОВЕ = {                                   # вид -> редовете (пози) и колко кадъра на ред
    "walk": (("hodi_otpred", "hodi_otzad", "hodi_strana"), 8),
    "sit": (("sedi_otpred", "sedi_otzad", "sedi_strana"), 4),
    "dance": (("horo_otpred", "horo_otzad", "horo_strana"), 8),
    "hug": (("pregrashta_otpred", "pregrashta_strana"), 4),
    "play": (("sviri",), 8),                 # свири на кавал - само героите от СВИРЯТ
}
СВИРЯТ = {"muzikant"}
МЪЖКИ = ("poturi", "riza")                     # редът на обличане: първо потурите, после ризата отгоре
С_ДРЕХИ = {"m_slab": МЪЖКИ, "m_pulen": МЪЖКИ, "m_mus": МЪЖКИ, "yunosha": МЪЖКИ, "dyado": МЪЖКИ, "momche": МЪЖКИ,
           "zh_slab": ("sukman",), "zh_pulna": ("sukman",), "devoyka": ("sukman",), "baba": ("sukman",), "momiche": ("sukman",)}
ДРЕХИ = ("poturi", "riza", "sukman")


def кадри(лист):
    n = лист.width // HD
    return [лист.crop((i * HD, 0, (i + 1) * HD, HD)) for i in range(n)]


def _ширина(к):
    a = np.array(к)[..., 3] > 0
    xs = np.nonzero(a.any(0))[0]
    return xs.max() - xs.min() if len(xs) else 0


def _разкрач(к, отстрани):
    """Колко са разтворени краката (за да е първият кадър - стоенето - с краката заедно)."""
    a = np.array(к)[..., 3] > 0
    ys = np.nonzero(a.any(1))[0]
    if not len(ys):
        return 0
    y1 = ys.max(); h = y1 - ys.min()
    лента = a[y1 - int(h * 0.2):y1 + 1]
    xs = np.nonzero(лента.any(0))[0]
    ш = xs.max() - xs.min() if len(xs) else 0
    if отстрани:
        return ш
    cx = (xs.min() + xs.max()) // 2 if len(xs) else a.shape[1] // 2
    def дъно(част):
        r = np.nonzero(част.any(1))[0]
        return r.max() if len(r) else 0
    return abs(дъно(лента[:, :cx]) - дъно(лента[:, cx:])) * 3 + ш * 0.3


def избор(вид, кк, поза=""):
    """Кои кадри от позата влизат в реда на играта."""
    n = len(кк)
    if вид == "walk":                         # отпред/отзад: последните кадри на Mage са полу-профил
        n = min(n, {"hodi_otpred": 5, "hodi_otzad": 6}.get(поза, n))
    if вид == "play":                         # свири: кадри 4-7 (ръкавът е на ръката), напред-назад
        return [min(i, n - 1) for i in (3, 4, 5, 6, 6, 5, 4, 3)]
    if вид == "walk":                         # първият кадър е стоенето: краката заедно
        с = min(range(n), key=lambda i: _разкрач(кк[i], поза.endswith("strana")))
        return [(с + i) % n for i in range(8)]
    if вид == "dance":
        return [i % n for i in range(8)]
    if вид == "sit":                          # стои, сяда, седи, седи
        return [0, round((n - 1) * 0.4), max(0, n - 2), n - 1]
    ш = [_ширина(к) for к in кк]               # прегръдка: стои, разтваря ръце, прегръща
    a = int(np.argmax(ш[:max(2, n - 1)]))
    след = list(range(a + 1, n))
    c = min(след, key=lambda i: ш[i]) if след else n - 1
    return [0, a, (a + c) // 2 if c > a else a, c]


def дреха_кадри(дреха, тяло, поза, n):
    п = f"drehi_mage/{дреха}/{тяло}/listove/{поза}.png"
    if not os.path.exists(п):
        return None
    с, б = Image.open(п).convert("RGBA"), Image.open(п[:-4] + "_boya.png").convert("L")
    return [(с.crop((i * HD, 0, (i + 1) * HD, HD)), б.crop((i * HD, 0, (i + 1) * HD, HD))) for i in range(n)]


def слой(преди, след, след_ц):
    """Слоят на дрехата (сив) и боята (само платът, в сивото за играта)."""
    a0, a1, a2 = (np.array(x).astype(int) for x in (преди, след, след_ц))
    м = np.abs(a1 - a0).sum(-1) > 0
    L = np.zeros_like(a1); L[м] = a1[м]
    плат = м & (np.abs(a2 - a1)[..., :3].sum(-1) > 30)
    B = np.zeros_like(a1)
    яр = a1[..., :3].mean(-1) / 255.0
    сиво = np.clip(яр / 0.72 * 127.5, 0, 255)
    B[..., 0] = B[..., 1] = B[..., 2] = сиво
    B[..., 3] = np.where(плат, a1[..., 3], 0)
    return Image.fromarray(L.astype(np.uint8)), Image.fromarray(B.astype(np.uint8))


def без_длани(L, B):
    """Свири: Mage рисува сиви "ръце" в средата на ризата - запълваме ги с най-близкия плат."""
    from scipy import ndimage as nd
    a, b = np.array(L).astype(int), np.array(B)
    al = a[..., 3] > 0
    mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
    тъмно = al & (a[..., :3].mean(-1) < 125) & (mx - mn < 40)
    плат = al & (a[..., :3].mean(-1) > 150) & (mx - mn < 40)
    xs = np.nonzero(al.any(0))[0]
    if not len(xs) or not плат.any():
        return L, B
    x0, x1 = xs.min(), xs.max()
    lab, n = nd.label(nd.binary_dilation(тъмно, iterations=1) & al)
    м = np.zeros_like(al)
    for i, sl in enumerate(nd.find_objects(lab), 1):
        cx = (sl[1].start + sl[1].stop) / 2
        if (lab[sl] == i).sum() >= 8 and x0 + (x1 - x0) * 0.25 < cx < x0 + (x1 - x0) * 0.75 \
                and sl[1].stop - sl[1].start < (x1 - x0) * 0.4:
            м |= lab == i
    if not м.any():
        return L, B
    _, (iy, ix) = nd.distance_transform_edt(~плат, return_indices=True)
    a[м] = a[iy[м], ix[м]]; b[м] = b[iy[м], ix[м]]
    return Image.fromarray(a.astype(np.uint8)), Image.fromarray(b)


def запълни_дупки(L, B, тяло=None, длани=None):
    """Дупките в слоя на дрехата (през тях се вижда тялото) стават плат от най-близкото място.
    Деколтето (горе в средата) остава отворено."""
    from scipy import ndimage as nd
    l, b = np.array(L), np.array(B)
    дм = l[..., 3] > 0
    if not дм.any():
        return L, B
    затв = nd.binary_closing(np.pad(дм, 4), iterations=2)[4:-4, 4:-4]
    д = (nd.binary_fill_holes(затв) | затв) & ~дм
    ys, xs = np.nonzero(дм)
    y0, h = ys.min(), ys.max() - ys.min()
    if длани is not None:                         # дланите пред дрехата са дупки нарочно - не ги пипаме
        д &= ~nd.binary_dilation(длани, iterations=1)
    if тяло is not None:                          # прорезите на раменете (отворени навън): в горната половина
        т = np.array(тяло)[..., 3] > 0
        з2 = nd.binary_closing(np.pad(дм, 8), iterations=5)[8:-8, 8:-8] & ~дм & т
        з2[y0 + int(h * 0.45):] = False
        д |= з2
    цх, ш = (xs.min() + xs.max()) / 2, xs.max() - xs.min()
    д[y0:y0 + int(h * 0.2), max(0, int(цх - ш * 0.18)):int(цх + ш * 0.18) + 1] = False
    if not д.any():
        return L, B
    _, (iy, ix) = nd.distance_transform_edt(~дм, return_indices=True)
    l[д] = l[iy[д], ix[д]]; b[д] = b[iy[д], ix[д]]
    return Image.fromarray(l), Image.fromarray(b)


def направи(пид, г):
    тяло = г["тяло"]
    листове = {}                              # (име, слой) -> Image
    for вид, (пози, бр) in ВИДОВЕ.items():
        if вид == "play" and (пид not in СВИРЯТ or not os.path.exists(f"{тяло}/listove/sviri.png")):
            continue
        кав = кавал.маска(тяло) if вид == "play" else None
        out = {к: Image.new("RGBA", (бр * HD, len(пози) * HD)) for к in
               [""] + [д + к for д in ДРЕХИ for к in ("", "_boya")]}
        for р, поза in enumerate(пози):
            кк = кадри(лист_на(г, поза))
            гола = кадри(Image.open(f"{тяло}/listove/{поза}.png").convert("RGBA"))
            глави = json.load(open(f"{тяло}/listove/info.json"))["глави"].get(поза, [])
            дд = {д: дреха_кадри(д, тяло, поза, len(кк)) for д in С_ДРЕХИ.get(тяло, ())}
            for j, i in enumerate(избор(вид, кк, поза)):
                к = кк[i]
                out[""].paste(к, (j * HD, р * HD))
                р_м = ръце(np.array(гола[i]))
                from kukla import части as _ч
                _a = np.array(кк[i]); _ys = np.nonzero(_a[..., 3].any(1))[0]
                дл = _ч(_a)["кожа"]                   # дланите (кожата под гърдите)
                if len(_ys):
                    дл[:_ys.min() + int((_ys.max() - _ys.min()) * 0.33)] = False
                from scipy import ndimage as _nd    # само дланите: долните ~11 пиксела на всяко парче кожа
                _lab, _n = _nd.label(дл)
                _out = np.zeros_like(дл)
                for _j, _sl in enumerate(_nd.find_objects(_lab), 1):
                    _к = _lab == _j
                    _к[:max(0, _sl[0].stop - 11)] = False
                    _out |= _к
                дл = _out
                if вид != "play":                     # дланите не са над гърдите (раменете не са длани)
                    _ys = np.nonzero(np.array(гола[i])[..., 3].any(1))[0]
                    if len(_ys):
                        р_м[:_ys.min() + int((_ys.max() - _ys.min()) * 0.28)] = False
                if кав is not None:                  # свири: ръкавите покриват ръцете, остават само дланите на кавала
                    from scipy import ndimage as _nd
                    р_м = р_м & _nd.binary_dilation(кав[:, i * HD:(i + 1) * HD], iterations=4)
                for д in С_ДРЕХИ.get(тяло, ()):
                    if not дд.get(д) or i >= len(дд[д]):
                        continue
                    с, б = дд[д][i]
                    след = облечи(к, с, р_м, дреха=д)
                    след_ц = облечи(к, боядисай(с, б, (255, 0, 255)), р_м, дреха=д)
                    L, B = слой(к, след, след_ц)
                    if д == "riza" and i < len(глави):  # яката не стига над брадичката (лицето остава)
                        x0, y0, x1, y1 = глави[i]
                        for im_ in (L, B):
                            a_ = np.array(im_); a_[:max(0, y1 - 1), max(0, x0 - 1):x1 + 2] = 0
                            im_.paste(Image.fromarray(a_))
                        o_ = np.array(след); k_ = np.array(к)
                        o_[:max(0, y1 - 1), max(0, x0 - 1):x1 + 2] = k_[:max(0, y1 - 1), max(0, x0 - 1):x1 + 2]
                        след = Image.fromarray(o_)
                    if кав is None:
                        if д in ("poturi", "riza"):      # дланите на тялото са пред дрехата
                            for im_ in (L, B):
                                a_ = np.array(im_); a_[дл] = 0; im_.paste(Image.fromarray(a_))
                        L, B = запълни_дупки(L, B, к if д == "riza" else None, дл)
                        if д == "sukman" and i < len(глави):   # сукманът е без ръкави: ръцете са отгоре
                            ръ_, длн_ = ракави.ръце_и_длани(гола[i], глави[i])
                            м_ = ръ_ | длн_
                            for im_ in (L, B):
                                a_ = np.array(im_); a_[м_] = 0; im_.paste(Image.fromarray(a_))
                        if д == "riza" and i < len(глави):   # ръкавите - по ръката на тялото
                            ръ_, длн_ = ракави.ръце_и_длани(гола[i], глави[i])
                            L, B = ракави.само_тялото_на_ризата(L, B, ръ_)
                            L, B = ракави.нарисувай_ръкави(L, B, кк[i], ръ_, длн_)
                            for im_ in (L, B):
                                a_ = np.array(im_); a_[длн_] = 0; im_.paste(Image.fromarray(a_))
                        след = к.copy(); след.alpha_composite(L)
                    if кав is not None:              # кавалът и дланите остават пред дрехата
                        м_ = кав[:, i * HD:(i + 1) * HD]
                        for im_ in (L, B):
                            a_ = np.array(im_); a_[м_] = 0; im_.paste(Image.fromarray(a_))
                        o_ = np.array(след); o_[м_] = np.array(к)[м_]; след = Image.fromarray(o_)
                    out[д].paste(L, (j * HD, р * HD))
                    out[д + "_boya"].paste(B, (j * HD, р * HD))
                    к = след                       # ризата отива върху потурите
        for к, im in out.items():
            if к and not np.array(im)[..., 3].any():
                continue
            име = f"{пид}_{вид}.png" if not к else f"{пид}_{к.replace('_boya', '')}_{вид}{'_boya' if 'boya' in к else ''}.png"
            im.save(os.path.join(ИЗХОД, име))


if __name__ == "__main__":
    герои = json.load(open("geroi_igra/geroi.json", encoding="utf-8"))
    os.makedirs(ИЗХОД, exist_ok=True)
    ids = [a for a in sys.argv[1:] if a in герои] or list(герои)
    for пид in ids:
        направи(пид, герои[пид])
        print(пид, flush=True)
