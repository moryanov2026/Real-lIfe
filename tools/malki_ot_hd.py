"""Малките (64 px) картинки на герой от HD листовете му (Claude, 01.12.2026).
Пускане от папката "Real Life":  python tools\\malki_ot_hd.py <id> [id ...]
Чете assets\\hd\\persons\\<id>_walk.png и _dance.png (кадри 176x176),
пише assets\\persons\\<id>.png (64x64), <id>_walk.png (512x256: долу, горе, дясно, ляво) и <id>_dance.png (512x64 или 512x192 за хорото с 3 реда).
Малките се ползват, когато HD графиката е изключена."""
import os
import sys

from PIL import Image

HD, МАЛЪК = 176, 64


def смали(кадър):
    к = кадър.resize((МАЛЪК, МАЛЪК), Image.BOX)
    алфа = к.getchannel("A").point(lambda a: 255 if a > 110 else 0)
    к.putalpha(алфа)
    return к


def направи(корен, пид):
    hd = os.path.join(корен, "assets", "hd", "persons")
    изход = os.path.join(корен, "assets", "persons")
    walk = Image.open(os.path.join(hd, пид + "_walk.png")).convert("RGBA")
    dance = Image.open(os.path.join(hd, пид + "_dance.png")).convert("RGBA")
    малък = Image.new("RGBA", (8 * МАЛЪК, 4 * МАЛЪК))
    for р in range(3):                                  # отпред, отзад, отстрани (надясно)
        for k in range(8):
            к = смали(walk.crop((k * HD, р * HD, (k + 1) * HD, (р + 1) * HD)))
            малък.paste(к, (k * МАЛЪК, р * МАЛЪК))
            if р == 2:                                  # наляво = огледало
                малък.paste(к.transpose(Image.FLIP_LEFT_RIGHT), (k * МАЛЪК, 3 * МАЛЪК))
    малък.save(os.path.join(изход, пид + "_walk.png"))
    малък.crop((0, 0, МАЛЪК, МАЛЪК)).save(os.path.join(изход, пид + ".png"))
    редове = max(1, dance.height // HD)                 # хоро: 1 ред (старо) или 3 реда (отпред, отзад, профил)
    т = Image.new("RGBA", (8 * МАЛЪК, редове * МАЛЪК))
    for р in range(редове):
        for k in range(8):
            т.paste(смали(dance.crop((k * HD, р * HD, (k + 1) * HD, (р + 1) * HD))), (k * МАЛЪК, р * МАЛЪК))
    т.save(os.path.join(изход, пид + "_dance.png"))


if __name__ == "__main__":
    корен = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for пид in sys.argv[1:]:
        направи(корен, пид)
        print(пид, "ok")
