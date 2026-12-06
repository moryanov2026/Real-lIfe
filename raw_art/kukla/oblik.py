# Плъзгачи за тялото (като в The Sims, но с малък обхват):
#   пълнота(кадър, к, глава)  - тялото под главата става по-тясно/широко (к от 0.9 до 1.1)
#   ръст(кадър, к, долу)      - тялото става по-ниско/високо, краката остават на земята (к от 0.94 до 1.06)
# Главата не се разтяга, за да пасват косата и шапките.
import numpy as np
from PIL import Image


def пълнота(кадър, к, глава=None):
    if abs(к - 1) < 0.005:
        return кадър
    w, h = кадър.size
    граница = глава[3] if глава else 0                    # редовете под брадичката
    a = np.array(кадър)
    горе = a[:граница]
    тяло = Image.fromarray(a[граница:])
    a2 = np.array(тяло)
    xs = np.nonzero(a2[..., 3].any(0))[0]
    if not len(xs):
        return кадър
    ц = (глава[0] + глава[2]) / 2 if глава else (xs.min() + xs.max()) / 2
    нова_ш = max(1, round(w * к))
    тяло2 = тяло.resize((нова_ш, тяло.height), Image.NEAREST)
    платно = Image.new("RGBA", (w, тяло.height))
    платно.paste(тяло2, (int(round(ц - ц * к)), 0), тяло2)
    out = Image.new("RGBA", (w, h))
    out.paste(Image.fromarray(горе), (0, 0))
    out.paste(платно, (0, граница), платно)
    return out


def ръст(кадър, к, долу=173):
    if abs(к - 1) < 0.005:
        return кадър
    w, h = кадър.size
    нова_в = max(1, round(h * к))
    k2 = кадър.resize((w, нова_в), Image.NEAREST)
    out = Image.new("RGBA", (w, h))
    out.paste(k2, (0, (долу + 1) - round((долу + 1) * к)), k2)  # краката остават на същия ред
    return out


if __name__ == "__main__":
    import json
    лист = Image.open("m_slab/listove/hodi_otpred.png")
    гл = json.load(open("m_slab/listove/info.json"))["глави"]["hodi_otpred"][0]
    k = лист.crop((0, 0, 176, 176))
    варианти = [(0.9, 1), (1, 1), (1.1, 1), (1, 0.94), (1, 1.06), (1.1, 0.94)]
    out = Image.new("RGBA", (176 * len(варианти), 176), (235, 230, 220, 255))
    for i, (п, р) in enumerate(варианти):
        out.alpha_composite(ръст(пълнота(k, п, гл), р), (i * 176, 0))
    out.save("oblik_proba.png"); print("oblik_proba.png")
