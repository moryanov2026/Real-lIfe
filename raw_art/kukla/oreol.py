# Маха светлия ореол около фигурите (остатък от белия фон на Mage).
# Пиксел по ръба (до прозрачното), който е почти бял/сив и по-светъл от съседите си навътре,
# става прозрачен. Повтаря се 2 пъти.
import numpy as np
from PIL import Image


def махни_ореол(кадър, пъти=2):
    a = np.array(кадър.convert("RGBA")).copy()
    for _ in range(пъти):
        α = a[..., 3] > 0
        празно = ~α
        до_празно = np.zeros_like(α)
        до_празно[1:] |= празно[:-1]; до_празно[:-1] |= празно[1:]
        до_празно[:, 1:] |= празно[:, :-1]; до_празно[:, :-1] |= празно[:, 1:]
        rgb = a[..., :3].astype(int)
        lum = rgb.mean(-1)
        сив = (rgb.max(-1) - rgb.min(-1)) < 40
        ръб = α & до_празно & сив & (lum > 150)
        if not ръб.any():
            break
        a[ръб, 3] = 0
    return Image.fromarray(a)


if __name__ == "__main__":
    к = Image.open("zh_slab/listove/horo_otpred.png").crop((0, 0, 176, 176))
    out = Image.new("RGBA", (352, 176), (58, 74, 52, 255))
    out.alpha_composite(к, (0, 0)); out.alpha_composite(махни_ореол(к), (176, 0))
    out.resize((704, 352), Image.NEAREST).save("/tmp/oreol.png")
