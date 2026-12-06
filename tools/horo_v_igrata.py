"""Хорото в играта (Claude, 05.12.2026): от изрязаните кадри raw_art/horo/kadri/<id>/ прави
assets/hd/persons/<id>_dance.png - 3 реда x 8 кадъра по 176x176:
ред 1 = отпред (лице), ред 2 = отзад (гръб), ред 3 = в профил надясно (наляво = огледало).
Ръстът и мястото на краката се взимат от листа за ходене (<id>_walk.png), за да е същият човек.
Пускане от папката "Real Life":  python tools\\horo_v_igrata.py [id ...]   (без id = всички)"""
import os
import sys

import numpy as np
from PIL import Image

HD = 176
ИЗГЛЕДИ = ("otpred", "otzad", "profil")


def кутия(img):
    a = np.array(img)[..., 3] > 40
    ys, xs = np.where(a)
    return xs.min(), ys.min(), xs.max(), ys.max()


def направи(корен, пид):
    кадри = os.path.join(корен, "raw_art", "horo", "kadri", пид)
    hd = os.path.join(корен, "assets", "hd", "persons")
    walk = Image.open(os.path.join(hd, пид + "_walk.png")).convert("RGBA")
    _, горе, _, долу = кутия(walk.crop((0, 0, HD, HD)))          # ръстът му, когато стои отпред
    ръст = долу - горе
    оп = Image.open(os.path.join(кадри, "otpred_0.png")).convert("RGBA")
    _, г, _, д = кутия(оп)
    мащаб = ръст / max(1, д - г)
    лист = Image.new("RGBA", (8 * HD, 3 * HD))
    for р, изглед in enumerate(ИЗГЛЕДИ):
        for к in range(8):
            img = Image.open(os.path.join(кадри, "%s_%d.png" % (изглед, к))).convert("RGBA")
            w, h = max(1, round(img.width * мащаб)), max(1, round(img.height * мащаб))
            img = img.resize((w, h), Image.LANCZOS)
            img.putalpha(img.getchannel("A").point(lambda a: 255 if a > 120 else 0))
            земя = h - round(2 * мащаб)                               # кадрите са подравнени по земята
            клетка = Image.new("RGBA", (HD, HD))
            клетка.paste(img, (HD // 2 - w // 2, долу + 1 - земя), img)   # paste реже каквото излиза
            лист.paste(клетка, (к * HD, р * HD))
    лист.save(os.path.join(hd, пид + "_dance.png"))


if __name__ == "__main__":
    корен = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    иде = sys.argv[1:] or sorted(os.listdir(os.path.join(корен, "raw_art", "horo", "kadri")))
    for пид in иде:
        направи(корен, пид)
        print(пид, "ok")
