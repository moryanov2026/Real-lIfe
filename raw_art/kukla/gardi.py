# Плъзгач "гърди" за женските тела (като в The Sims, но скромно).
#   гърди(кадър, ниво, глава, посока, наляво=False)
#   ниво: 0 = без промяна, 1 = малки, 2 = средни, 3 = по-големи
#   посока: "отпред" (сенки и светлини върху потника),
#           "отстрани" (потникът леко се издува напред), "отзад" (нищо)
# Работи само върху сивия потник, затова не пипа ръцете и кожата.
import numpy as np
from PIL import Image


def маска_потник(a):
    rgb = a[..., :3].astype(int)
    мак, мин = rgb.max(-1), rgb.min(-1)
    lum = rgb.mean(-1)
    return (a[..., 3] > 0) & (мак - мин < 22) & (lum > 85) & (lum < 215)


def гърди(кадър, ниво, глава, посока="отпред", наляво=False):
    if ниво <= 0 or посока == "отзад":
        return кадър
    a = np.array(кадър.convert("RGBA")).astype(float)
    м = маска_потник(a)
    м[: глава[3]] = False                      # само под брадичката
    редове = np.nonzero(м.sum(1) >= 6)[0]       # редове, където наистина има потник
    if len(редове) < 8:
        return кадър
    # най-дългият непрекъснат блок от редове = потникът
    блокове = np.split(редове, np.nonzero(np.diff(редове) > 2)[0] + 1)
    блок = max(блокове, key=len)
    горе, долу = блок[0], блок[-1]
    м[: горе] = False; м[долу + 1 :] = False
    ys, xs = np.nonzero(м)
    шир = np.percentile(xs, 95) - np.percentile(xs, 5)
    by = горе + 0.40 * (долу - горе)           # линия на гърдите
    out = a.copy()

    if посока == "отпред":
        цx = (глава[0] + глава[2]) / 2
        r = шир * (0.10 + 0.02 * ниво)
        yy, xx = np.mgrid[: a.shape[0], : a.shape[1]]
        множ = np.ones(a.shape[:2])
        for стр in (-1, 1):
            bx = цx + стр * шир * 0.22
            d = np.hypot(xx - bx, (yy - by) * 1.15) / r
            светло = np.exp(-((xx - bx + стр * r * 0.15) ** 2 + (yy - by + r * 0.35) ** 2) / (2 * (r * 0.45) ** 2))
            сянка = (d > 0.8) & (d < 1.2) & (yy > by + r * 0.3) & (np.abs(xx - bx) < r * 0.95)
            множ += 0.10 * ниво * светло
            множ[сянка] -= 0.07 + 0.05 * ниво
        out[м, :3] = np.clip(a[м, :3] * множ[м, None], 0, 255)

    else:                                       # отстрани: издуване напред
        r = (долу - горе) * (0.16 + 0.03 * ниво)
        for y in range(int(by - r), int(by + r) + 1):
            if y < 0 or y >= a.shape[0]:
                continue
            ред = np.nonzero(м[y])[0]
            if not len(ред):
                continue
            t = (y - by) / r
            d = int(round(ниво * 0.9 * np.sqrt(max(0, 1 - t * t)) * (1.15 if t > 0 else 0.85)))
            if d <= 0:
                continue
            плътни = np.nonzero(a[y, :, 3] > 0)[0]
            lum = a[y, :, :3].mean(-1)
            if not наляво:
                o = ред.max()                             # от потника надясно до празното
                while o + 1 < a.shape[1] and a[y, o + 1, 3] > 0 and o - ред.max() < 3:
                    o += 1
                if o - ред.max() >= 3:                    # ръка точно отпред: не пипаме реда
                    continue
                x_k = o - 4 + int(np.argmin(lum[o - 4 : o + 1]))   # контурът = най-тъмният
                x_e = x_k - 1
                ръб = a[y, x_e + 1 : x_e + 1 + (o - x_e) + 3].copy()
                out[y, x_e + 1 : x_e + 1 + d] = a[y, x_e - 1]
                края = min(a.shape[1], x_e + 1 + d + len(ръб))
                out[y, x_e + 1 + d : края] = ръб[: края - (x_e + 1 + d)]
            else:
                o = ред.min()
                while o - 1 >= 0 and a[y, o - 1, 3] > 0 and ред.min() - o < 3:
                    o -= 1
                if ред.min() - o >= 3:
                    continue
                x_k = o + int(np.argmin(lum[o : o + 5]))
                x_e = x_k + 1
                ръб = a[y, max(0, o - 3) : x_e].copy()
                out[y, x_e - d : x_e] = a[y, x_e + 1]
                s = x_e - d - len(ръб)
                if s >= 0:
                    out[y, s : x_e - d] = ръб
    return Image.fromarray(out.astype(np.uint8))


if __name__ == "__main__":
    import json
    инфо = json.load(open("zh_slab/listove/info.json"))
    редове = []
    for поза, пос in (("hodi_otpred", "отпред"), ("hodi_strana", "отстрани")):
        лист = Image.open(f"zh_slab/listove/{поза}.png")
        гл = инфо["глави"][поза][0]
        k = лист.crop((0, 0, 176, 176))
        ред = Image.new("RGBA", (176 * 4, 176), (235, 230, 220, 255))
        for н in range(4):
            ред.alpha_composite(гърди(k, н, гл, пос), (н * 176, 0))
        редове.append(ред)
    out = Image.new("RGBA", (176 * 4, 352))
    out.paste(редове[0], (0, 0)); out.paste(редове[1], (0, 176))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save("gardi_proba.png"); print("gardi_proba.png")
