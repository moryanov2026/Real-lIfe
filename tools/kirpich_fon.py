# Фоновете на мини игрите на кирпичаря от картинките в Mage (Claude, 30.11.2026).
# Пускане от папката "Real Life":   python tools/kirpich_fon.py
#   raw_art/kirpich/fon_gazene.jpg -> assets/kirpich/fon_gazene.png (320x180)
#   raw_art/kirpich/fon_kalapi.jpg -> assets/kirpich/fon_kalapi.png (320x180)
# Без общата палитра (зелените върби ставаха кафяви): 64 собствени цвята за всеки фон.
import os
import sys

from PIL import Image

КОРЕН = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(КОРЕН, "tools", "heroi_hd"))
from pix import пикселизирай             # noqa: E402

for име in ("fon_gazene", "fon_kalapi"):
    път = os.path.join(КОРЕН, "raw_art", "kirpich", име + ".jpg")
    if not os.path.exists(път):
        continue
    im = Image.open(път).convert("RGB")
    в = round(im.width * 9 / 16)                                  # 16:9
    вр = os.path.join(КОРЕН, "_proba", "_fon.png")
    im.crop((0, (im.height - в) // 2, im.width, (im.height - в) // 2 + в)).save(вр)
    px = пикселизирай(вр, 180, палитра=False).resize((320, 180), Image.NEAREST)
    px = px.convert("RGB").quantize(64, method=Image.MEDIANCUT).convert("RGBA")
    os.makedirs(os.path.join(КОРЕН, "assets", "kirpich"), exist_ok=True)
    px.save(os.path.join(КОРЕН, "assets", "kirpich", име + ".png"))
    print("assets/kirpich/%s.png" % име)

# Предметите в мини игрите (един ред на картинката, отляво надясно): име и широчина в пикселите на сцената.
sys.path.insert(0, os.path.join(КОРЕН, "tools"))
import kirpich_mage                      # noqa: E402

ПРЕДМЕТИ = (("korito", 170), ("kraka", 56), ("kalap", 46), ("kalap_pulen", 46), ("kofa", 34))
път = os.path.join(КОРЕН, "raw_art", "kirpich", "predmeti_igri.jpg")
if os.path.exists(път):
    for (име, ш), ч in zip(ПРЕДМЕТИ, kirpich_mage.предмети(път)):
        в = max(4, round(ч.height * ш / ч.width))
        вр = os.path.join(КОРЕН, "_proba", "_predmet.png")
        ч.resize((ч.width, round(ч.width * в / ш)), Image.LANCZOS).save(вр)
        px = пикселизирай(вр, в, палитра=False).resize((ш, в), Image.NEAREST)   # тъмното дърво с палитрата става лилаво
        алфа = px.getchannel("A")
        px = px.convert("RGB").quantize(32, method=Image.MEDIANCUT).convert("RGBA")
        px.putalpha(алфа)
        px.save(os.path.join(КОРЕН, "assets", "kirpich", име + ".png"))
        print("assets/kirpich/%s.png" % име, px.size)
