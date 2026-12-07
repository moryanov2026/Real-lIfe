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


def избор(вид, кк, поза=""):
    """Кои кадри от позата влизат в реда на играта."""
    n = len(кк)
    if вид == "walk":                         # отпред/отзад: последните кадри на Mage са полу-профил
        n = min(n, {"hodi_otpred": 5, "hodi_otzad": 6}.get(поза, n))
    if вид == "play":                         # свири: кадри 4-7 (ръкавът е на ръката), напред-назад
        return [min(i, n - 1) for i in (3, 4, 5, 6, 6, 5, 4, 3)]
    if вид in ("walk", "dance"):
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
