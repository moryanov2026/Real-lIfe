# Сглобява листовете на едно тяло от кадрите от Mage.
# Употреба: python3 sglobi.py m_pulen
# Резултат: <тяло>/listove/<поза>.png (8 кадъра по 176x176 в ред) и <тяло>/listove/_vsichki.gif
#
# Как работи:
# 1. Всяка поза е заснета на две половини: _L (кадри 1,2,5,6) и _R (кадри 3,4,7,8).
# 2. Изрязваме фигурите от белия фон (izrezhi.py).
# 3. ЕДИН мащаб за цялото тяло: взимаме ръста от първия кадър на ходенето отпред.
#    Така седналият човек е по-нисък, а не разтеглен до пълен ръст.
# 4. Краката стъпват на един и същ ред (ДОЛУ), тялото е центрирано по главата.
import sys, os, json
import numpy as np
from PIL import Image
from izrezhi import кадри_от, фигури_от
from kukla import части
from scipy import ndimage as nd

HD = 176
ДОЛУ = 173
# колко висок (в пиксели) е всеки вид тяло в играта, когато стои прав
РЪСТОВЕ = {"m_pulen": 161, "m_slab": 161, "m_mus": 163, "zh_slab": 153, "zh_pulna": 151,
           "yunosha": 152, "devoyka": 146, "momche": 120, "momiche": 118, "dyado": 150, "baba": 142}
ПОЗИ = ["hodi_otpred", "hodi_otzad", "hodi_strana", "sedi_otpred", "sedi_otzad", "sedi_strana",
        "horo_otpred", "horo_otzad", "horo_strana", "kopae", "pregrashta_otpred", "pregrashta_strana"]


def осем_кадъра(папка, поза):
    """Връща кадрите в правилния ред (горният ред отляво надясно, после долният).
    Фигурите се намират сами, затова работи и когато Mage е направил 3 или 6 колони."""
    L, R = f"{папка}/{поза}_L.png", f"{папка}/{поза}_R.png"
    if not (os.path.exists(L) and os.path.exists(R)):
        return None
    lг, lд = фигури_от(L)
    rг, rд = фигури_от(R)
    кадри = lг + rг + lд + rд
    кадри = кадри[:8]
    # лоши.json: {"тяло": {"поза": [7, 8]}} - номерата (от 1) на кадрите, които да се махнат
    if os.path.exists("лоши.json"):
        лоши = json.load(open("лоши.json", encoding="utf-8")).get(os.path.basename(папка.rstrip("/")), {}).get(поза, [])
        кадри = [к for i, к in enumerate(кадри, 1) if i not in лоши]
    return кадри


def център_глава(k):
    """Хоризонталният център на главата (горните 15% от фигурата)."""
    a = np.array(k)[..., 3] > 0
    горе = a[: max(4, k.height * 15 // 100)]
    xs = np.where(горе.any(axis=0))[0]
    return (xs.min() + xs.max()) / 2 if len(xs) else k.width / 2


def клетка(k, мащаб):
    w, h = max(1, round(k.width * мащаб)), max(1, round(k.height * мащаб))
    kk = k.resize((w, h), Image.LANCZOS)
    al = np.array(kk)[..., 3]
    kk.putalpha(Image.fromarray(np.where(al > 120, 255, 0).astype(np.uint8)))
    c = Image.new('RGBA', (HD, HD))
    x = int(round(HD / 2 - център_глава(k) * мащаб))
    y = ДОЛУ + 1 - h
    c.paste(kk, (x, max(0, y)), kk)
    return c


def рамка_глава(кл, ръст):
    """Рамката на плешивата глава [x0, y0, x1, y1] - там се слагат косата, мустаците, шапката.
    Главата = парчето кожа около най-горната точка на кожата, високо около 15% от ръста."""
    ч = части(np.array(кл))
    кожа = ч["кожа"]
    ys, xs = np.nonzero(кожа)
    if not len(ys):
        return None
    # най-горната кожа, която не е вдигната ръка: търсим отгоре надолу първия ред, широк поне 6 пиксела
    for y0 in range(ys.min(), ys.max()):
        if кожа[y0].sum() >= 6:
            break
    h = int(round(ръст * 0.15))
    лента = np.zeros_like(кожа); лента[y0:y0 + h] = кожа[y0:y0 + h]
    lab, n = nd.label(лента)
    ид = np.bincount(lab[y0][lab[y0] > 0]).argmax() if (lab[y0] > 0).any() else 1
    гy, гx = np.nonzero(lab == ид)
    x0, x1, y1 = int(гx.min()), int(гx.max()) + 1, int(гy.max()) + 1
    ширина = ръст * 0.17                         # обичайната ширина на главата
    if x1 - x0 > ширина * 1.4:                    # хванали сме и ръцете (вдигната мотика) - стесни около темето
        тeме = np.nonzero(кожа[y0:y0 + 4].any(0))[0]
        ц = (тeме.min() + тeме.max()) / 2 if len(тeме) else (x0 + x1) / 2
        x0, x1 = int(ц - ширина / 2), int(ц + ширина / 2 + 1)
    return [x0, int(y0), x1, y1]


def сглоби(папка):
    тяло = os.path.basename(папка.rstrip('/'))
    ръст = РЪСТОВЕ.get(тяло, 160)
    основа = осем_кадъра(папка, "hodi_otpred")
    if not основа:
        print("няма ходене отпред"); return
    мащаб = ръст / основа[0].height
    os.makedirs(f"{папка}/listove", exist_ok=True)
    инфо, кадри_gif, глави = {}, [], {}
    for поза in ПОЗИ:
        к = осем_кадъра(папка, поза)
        if not к:
            print("липсва", поза); continue
        лист = Image.new('RGBA', (HD * len(к), HD))
        гл = []
        for i, k in enumerate(к):
            кл = клетка(k, мащаб)
            лист.paste(кл, (i * HD, 0))
            гл.append(рамка_глава(кл, ръст))
            фон = Image.new('RGBA', (HD, HD), (235, 230, 220, 255)); фон.alpha_composite(кл)
            кадри_gif.append(фон.resize((HD * 2, HD * 2), Image.NEAREST))
        лист.save(f"{папка}/listove/{поза}.png")
        инфо[поза] = len(к)
        глави[поза] = гл
    json.dump({"тяло": тяло, "ръст": ръст, "мащаб": round(мащаб, 4), "кадър": HD, "пози": инфо, "глави": глави},
              open(f"{папка}/listove/info.json", "w"), ensure_ascii=False, indent=1)
    if кадри_gif:
        кадри_gif[0].save(f"{папка}/listove/_vsichki.gif", save_all=True, append_images=кадри_gif[1:],
                          duration=140, loop=0)
    print(тяло, "мащаб", round(мащаб, 3), "пози", len(инфо))


if __name__ == "__main__":
    for п in sys.argv[1:]:
        сглоби(п)
