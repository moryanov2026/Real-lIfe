# Дрехи от Mage като отделен слой (paper doll).
# 1. В Mage тялото се "облича" (лист 4x2, същите кадри), платът е светлосив, шевиците цветни.
# 2. Тук изрязваме фигурите, нагласяме всяка върху същия кадър на тялото (ръст, крака, глава)
#    и взимаме само дрехата: сивия плат и шевиците (без кожа, без панталон и обувки).
# 3. Записваме слоя: drehi_mage/<дреха>/<тяло>/<поза>.png (8 кадъра по 176) и маска за боята.
# Употреба: python3 drehi_mage.py sukman zh_slab hodi_otpred
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from sglobi import осем_кадъра, център_глава, HD

ПАПКА = "drehi_mage"


def _кутия(a):
    ys, xs = np.nonzero(a[..., 3] > 0)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def нагласи(облечен, тяло_кадър):
    """Облечената фигура от Mage -> в кадъра на тялото (176x176): същият ръст, краката долу, главата по средата."""
    т = np.array(тяло_кадър)
    tx0, ty0, tx1, ty1 = _кутия(т)
    о = облечен
    oa = np.array(о)
    ox0, oy0, ox1, oy1 = _кутия(oa)
    о = о.crop((ox0, oy0, ox1, oy1))
    мащаб = (ty1 - ty0) / о.height
    w, h = max(1, round(о.width * мащаб)), max(1, round(о.height * мащаб))
    оо = о.resize((w, h), Image.LANCZOS)
    al = np.array(оо)[..., 3]
    оо.putalpha(Image.fromarray(np.where(al > 120, 255, 0).astype(np.uint8)))
    # главата на тялото (горните 15%)
    т_гл = т[ty0: ty0 + max(4, (ty1 - ty0) * 15 // 100), :, 3] > 0
    xs = np.nonzero(т_гл.any(0))[0]
    тц = (xs.min() + xs.max()) / 2
    оц = център_глава(оо)
    c = Image.new("RGBA", (HD, HD))
    c.paste(оо, (int(round(тц - оц)), ty1 - h), оо)
    return c


def _кожа(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    rr = np.maximum(r, 1)
    return (a[..., 3] > 0) & (r > 140) & (g / rr > 0.52) & (g / rr < 0.88) & (b / rr > 0.35) & (b / rr < 0.78) & (r > g) & (g > b)


def ръце(a, h=None):
    """Ръцете: парчетата кожа, които са дълги надолу (не шията и деколтето)."""
    к = _кожа(a)
    ys = np.nonzero(a[..., 3].any(1))[0]
    h = h or (ys.max() - ys.min())
    горе = ys.min() + int(h * 0.15)                 # без главата
    к[:горе] = False
    lab, n = nd.label(к)
    out = np.zeros_like(к)
    for i, sl in enumerate(nd.find_objects(lab), 1):
        if sl[0].stop - sl[0].start > h * 0.12:
            out |= lab == i
    return out


def само_дрехата(к):
    """Маската на дрехата: всичко от тялото между раменете и подгъва (плат, шевици, деколте), без ръцете.
    Където ръката от Mage е пред дрехата, дупката се запълва с плат (ръката на тялото идва отгоре)."""
    a = np.array(к)
    ai = a.astype(int)
    al = a[..., 3] > 0
    нас = ai[..., :3].max(-1) - ai[..., :3].min(-1)
    яр = ai[..., :3].mean(-1)
    кожа = _кожа(a)
    плат = al & (нас < 28) & (яр > 105)
    шевица = al & (нас >= 45) & ~кожа
    ys = np.nonzero(al.any(1))[0]
    y0, h = ys.min(), ys.max() - ys.min()
    лента = np.zeros_like(al)
    лента[y0 + int(h * 0.14): y0 + int(h * 0.82)] = True
    основа = (плат | шевица) & лента
    lab, n = nd.label(основа)
    if n > 1:
        р = nd.sum(основа, lab, range(1, n + 1))
        основа = np.isin(lab, [i + 1 for i, x in enumerate(р) if x >= max(30, р.max() * 0.05)])
    # всеки ред: от най-левия до най-десния плат (така влизат и деколтето, и шевиците, и контурът)
    м = np.zeros_like(al)
    for y in np.nonzero(основа.any(1))[0]:
        xs = np.nonzero(основа[y])[0]
        м[y, xs.min(): xs.max() + 1] = True
    м = nd.binary_dilation(м, iterations=1) & al & лента
    редове = м.copy()                                   # редовете на дрехата (заедно с ръката пред нея)
    р_ = nd.binary_dilation(ръце(a, h), iterations=2) & al   # ръцете + контурът им
    м &= ~р_
    # където ръката от Mage е пред дрехата - плат (ръката на тялото идва отгоре)
    дупка = редове & р_
    if дупка.any() and (м & плат).any():
        _, (iy, ix) = nd.distance_transform_edt(~(м & плат), return_indices=True)
        a[дупка, :3] = a[iy[дупка], ix[дупка], :3]
        a[дупка, 3] = 255
        м = м | дупка
    к.paste(Image.fromarray(a))
    боя = м & ((нас < 28) | дупка) & ~_кожа(a)
    return м, боя


def направи(дреха, тяло, поза):
    кадри = осем_кадъра(f"{ПАПКА}/{дреха}/{тяло}", поза)
    тяло_лист = Image.open(f"{тяло}/listove/{поза}.png").convert("RGBA")
    n = тяло_лист.width // HD
    слой = Image.new("RGBA", (HD * n, HD))
    боя_лист = Image.new("L", (HD * n, HD))
    for i in range(min(n, len(кадри))):
        тк = тяло_лист.crop((i * HD, 0, (i + 1) * HD, HD))
        к = нагласи(кадри[i], тк)
        м, боя = само_дрехата(к)
        a = np.array(к).copy()
        a[..., 3] = np.where(м, 255, 0)
        слой.paste(Image.fromarray(a.astype(np.uint8)), (i * HD, 0))
        боя_лист.paste(Image.fromarray((боя * 255).astype(np.uint8)), (i * HD, 0))
    # платът - еднакво светъл във всички пози (Mage понякога го прави по-тъмен)
    sa = np.array(слой).astype(float); бм = np.array(боя_лист) > 128
    if бм.any():
        ср = np.median(sa[бм][:, :3].mean(-1))
        sa[бм, :3] = np.clip(sa[бм, :3] * (СВЕТЛО / ср), 0, 255)
        слой = Image.fromarray(sa.astype(np.uint8))
    os.makedirs(f"{ПАПКА}/{дреха}/{тяло}/listove", exist_ok=True)
    слой.save(f"{ПАПКА}/{дреха}/{тяло}/listove/{поза}.png")
    боя_лист.save(f"{ПАПКА}/{дреха}/{тяло}/listove/{поза}_boya.png")
    return слой


def облечи(кадър_тяло, слой, ръце_маска=None):
    """Тялото + дрехата + ръцете на тялото отгоре (където са пред дрехата)."""
    out = кадър_тяло.copy()
    сa = np.array(слой)
    дм = сa[..., 3] > 0
    if дм.any():
        # бельото на тялото, което се подава извън дрехата (в нейните редове) - става плат от дрехата
        from kukla import части
        т0 = np.array(кадър_тяло)
        ys = np.nonzero(дм.any(1))[0]
        редове = np.zeros_like(дм); редове[ys.min(): ys.max() + 1] = True
        бельо = части(т0)["потник"] & ~дм & редове
        if бельо.any():
            вът = nd.binary_erosion(дм, iterations=3)
            if not вът.any():
                вът = дм
            _, (iy, ix) = nd.distance_transform_edt(~вът, return_indices=True)
            сa = сa.copy()
            сa[бельо] = сa[iy[бельо], ix[бельо]]
            слой = Image.fromarray(сa)
    out.alpha_composite(слой)
    т_ = np.array(кадър_тяло)
    р = ръце(т_) if ръце_маска is None else ръце_маска
    р = nd.binary_fill_holes(nd.binary_closing(р, iterations=2))
    р = nd.binary_dilation(р, iterations=1) & (т_[..., 3] > 0) & (т_[..., :3].astype(int).mean(-1) < 200)   # с контура
    дм_ = np.array(слой)[..., 3] > 0
    # тънките парченца от дрехата върху кожата (ръба на ръкавната дупка) - кожата е отгоре
    от_кожа = _кожа(т_) & дм_ & ~nd.binary_opening(дм_, iterations=2)
    р = (р | от_кожа) & дм_
    if р.any():
        o = np.array(out); t = np.array(кадър_тяло)
        o[р] = t[р]
        out = Image.fromarray(o)
    return out


def боядисай(слой, боя, цвят):
    """Сивият плат става в избрания цвят (запазва светлото и сянката), шевиците остават."""
    a = np.array(слой).astype(float)
    м = np.array(боя) > 128
    яр = a[..., :3].mean(-1) / 255.0
    ц = np.array(цвят, float)
    нов = np.clip(ц[None, None, :] * (яр[..., None] / 0.72), 0, 255)
    a[..., :3] = np.where(м[..., None], нов, a[..., :3])
    return Image.fromarray(a.astype(np.uint8))


if __name__ == "__main__":
    направи(sys.argv[1], sys.argv[2], sys.argv[3])
    print("готово")


# ---- Вариант 2: Mage рисува САМО дрехата (без тяло) на мястото на тялото ----
# Образецът (тялото) е направен от листа на тялото: всеки кадър 176 -> 352 (x2),
# поставен в клетка 336x384 на (кол*336-8, ред*384+16). Затова клетката от Mage
# се връща в кадъра 176 направо, а после се донагласява по тялото.
def _лист_от_половини(L, R):
    """Двете снимки (800x914, всяка = половин лист 672x768) -> целият лист 1344x768."""
    лист = Image.new("RGB", (1344, 768), (255, 255, 255))
    for i, p in enumerate((L, R)):
        a = np.array(Image.open(p).convert("RGB"))
        a[:14] = 255; a[-24:] = 255; a[:, :14] = 255; a[:, -24:] = 255
        лист.paste(Image.fromarray(a).resize((672, 768), Image.LANCZOS), (i * 672, 0))
    return лист


def _без_фон(im):
    a = np.array(im.convert("RGBA"))
    ai = a.astype(int)
    бяло = (ai[..., :3].min(-1) > 236)
    lab, n = nd.label(~бяло)
    if n:
        р = nd.sum(~бяло, lab, range(1, n + 1))
        гол = int(np.argmax(р)) + 1
        обекти = nd.find_objects(lab)
        g = обекти[гол - 1]
        пази = [гол]
        for i, sl in enumerate(обекти, 1):     # дребните парчета вътре в дрехата (шевици), без линии отстрани
            if i != гол and sl[0].start >= g[0].start and sl[0].stop <= g[0].stop and sl[1].start >= g[1].start and sl[1].stop <= g[1].stop:
                пази.append(i)
        м = np.isin(lab, пази)
    else:
        м = ~бяло
    м = nd.binary_fill_holes(м)
    # големите бели дупки вътре (ръкавната дупка, деколтето) - прозрачни; дребните бели точки остават
    lb, nb = nd.label(м & бяло)
    if nb:
        рр = nd.sum(м & бяло, lb, range(1, nb + 1))
        м &= ~np.isin(lb, [i + 1 for i, x in enumerate(рр) if x > 25])
    a[..., 3] = np.where(м, 255, 0)
    return Image.fromarray(a)


def вътрешност(a):
    """Тъмната вътрешна страна на дрехата (през деколтето и ръкавните отвори) - става прозрачна."""
    ai = a.astype(int)
    al = a[..., 3] > 0
    нас = ai[..., :3].max(-1) - ai[..., :3].min(-1)
    яр = ai[..., :3].mean(-1)
    ys = np.nonzero(al.any(1))[0]
    if not len(ys):
        return np.zeros_like(al)
    y0, h = ys.min(), ys.max() - ys.min()
    тъмно = al & (нас < 25) & (яр > 55) & (яр < 120)
    тъмно[y0 + int(h * 0.30):] = False                     # само горе (деколте, ръкавни отвори)
    lab, n = nd.label(тъмно)
    out = np.zeros_like(al)
    for i, sl in enumerate(nd.find_objects(lab), 1):
        if (lab[sl] == i).sum() >= 12:
            out |= lab == i
    return out


СВЕТЛО = 175           # средната яркост на сивия плат
ГОРЕ, ДОЛУ_ДР = 0.19, 0.68      # дрехата: от раменете (19% от ръста) до под коляното (68%)


def нагласи_по_тялото(a, т, горе=ГОРЕ, долу=ДОЛУ_ДР, ред_дял=0.35):
    """Дрехата (176x176, RGBA) -> върху тялото: горе на раменете, долу под коляното, по средата на торса."""
    ys, xs = np.nonzero(a[..., 3] > 0)
    if not len(ys):
        return a
    dx0, dy0, dx1, dy1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    ty = np.nonzero(т[..., 3].any(1))[0]
    ty0, ty1 = ty.min(), ty.max() + 1
    H = ty1 - ty0
    цел_горе, цел_долу = ty0 + горе * H, ty0 + долу * H
    м = (цел_долу - цел_горе) / (dy1 - dy0)
    im = Image.fromarray(a).crop((dx0, dy0, dx1, dy1))
    w, h = max(1, round(im.width * м)), max(1, round(im.height * м))
    im = im.resize((w, h), Image.LANCZOS)
    al = np.array(im)[..., 3]
    im.putalpha(Image.fromarray(np.where(al > 120, 255, 0).astype(np.uint8)))
    # средата на торса на тялото в редовете на дрехата (без ръцете - най-широкото парче)
    ред = int(цел_горе + (цел_долу - цел_горе) * ред_дял)
    xs_т = np.nonzero(т[ред, :, 3] > 0)[0]
    if len(xs_т):
        lab, n = nd.label(т[ред, :, 3] > 0)
        гол = np.argmax(np.bincount(lab[lab > 0])) if n else 0
        xs_т = np.nonzero(lab == гол)[0] if n else xs_т
        тц = (xs_т.min() + xs_т.max()) / 2
    else:
        тц = HD / 2
    if РАЗПЪНИ:                                       # по-широко тяло -> по-широка дреха (по потника)
        from kukla import части
        п = части(np.array(т))["потник"]
        w_т, w_д = [], []
        ia = np.array(im)[..., 3] > 0
        for f in (0.15, 0.25, 0.35, 0.45):
            rr = int(цел_горе + (цел_долу - цел_горе) * f)
            xs_п = np.nonzero(п[rr])[0]
            xs_д = np.nonzero(ia[int(h * f)])[0]
            if len(xs_п) > 3 and len(xs_д) > 3:
                w_т.append(xs_п.max() - xs_п.min() + 1); w_д.append(xs_д.max() - xs_д.min() + 1)
        if w_т:
            к = float(np.median(np.array(w_т) / np.array(w_д)))
            if к > 1.05:
                к = min(к, 1.6)
                w = max(1, round(w * к))
                im = im.resize((w, h), Image.NEAREST)
    dred = np.nonzero(np.array(im)[int(h * ред_дял), :, 3] > 0)[0]
    дц = (dred.min() + dred.max()) / 2 if len(dred) else w / 2
    c = Image.new("RGBA", (HD, HD))
    c.paste(im, (int(round(тц - дц)), int(round(цел_горе))), im)
    return np.array(c)


РАЗПЪНИ = True
РЕД_ДЯЛ = {"pregrashta_strana": 0.06}   # по кой ред се центрира дрехата (отстрани ръцете пречат)


def направи_само(дреха, тяло, поза):
    п = f"{ПАПКА}/{дреха}/{тяло}/samo"
    лист = _лист_от_половини(f"{п}/{поза}_L.png", f"{п}/{поза}_R.png")
    тяло_лист = Image.open(f"{тяло}/listove/{поза}.png").convert("RGBA")
    n = тяло_лист.width // HD
    слой = Image.new("RGBA", (HD * n, HD))
    боя_лист = Image.new("L", (HD * n, HD))
    for i in range(min(n, 8)):
        x, y = (i % 4) * 336 - 8, (i // 4) * 384 + 16
        клетка = лист.crop((x, y, x + 352, y + 352)).resize((HD, HD), Image.LANCZOS)
        к = _без_фон(клетка)
        a = np.array(к)
        a[..., 3] = np.where(a[..., 3] > 0, 255, 0)
        вън = вътрешност(a)
        a[вън, 3] = 0
        a = нагласи_по_тялото(a, np.array(тяло_лист.crop((i * HD, 0, (i + 1) * HD, HD))), ред_дял=РЕД_ДЯЛ.get(поза, 0.35))
        ai = a.astype(int)
        нас = ai[..., :3].max(-1) - ai[..., :3].min(-1)
        боя = (a[..., 3] > 0) & (нас < 28) & (ai[..., :3].mean(-1) > 90)
        слой.paste(Image.fromarray(a), (i * HD, 0))
        боя_лист.paste(Image.fromarray((боя * 255).astype(np.uint8)), (i * HD, 0))
    # платът - еднакво светъл във всички пози (Mage понякога го прави по-тъмен)
    sa = np.array(слой).astype(float); бм = np.array(боя_лист) > 128
    if бм.any():
        ср = np.median(sa[бм][:, :3].mean(-1))
        sa[бм, :3] = np.clip(sa[бм, :3] * (СВЕТЛО / ср), 0, 255)
        слой = Image.fromarray(sa.astype(np.uint8))
    os.makedirs(f"{ПАПКА}/{дреха}/{тяло}/listove", exist_ok=True)
    слой.save(f"{ПАПКА}/{дреха}/{тяло}/listove/{поза}.png")
    боя_лист.save(f"{ПАПКА}/{дреха}/{тяло}/listove/{поза}_boya.png")
    return слой
