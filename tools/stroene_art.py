# Картинките за строенето в Новия край от Mage (Claude, 30.11.2026).
# Пускане от папката "Real Life":   python tools/stroene_art.py
#   raw_art/kirpich/chasti.jpg   (6 части: стена, стена с врата, стена с прозорец, керемиди, колче, табела)
#   raw_art/kirpich/kokoshki.jpg (3 части: кокошки в гнездо, ясла със сено, под от пръст)
# Пише assets/<име>.png и ги записва в data/tiles.json (стените са като wall.png: 64x96, лице + ръб отгоре).
import json
import os
import sys

from PIL import Image

КОРЕН = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(КОРЕН, "tools", "heroi_hd"))
sys.path.insert(0, os.path.join(КОРЕН, "tools"))
from pix import пикселизирай             # noqa: E402
import kirpich_mage                      # noqa: E402

ВР = os.path.join(КОРЕН, "_proba", "_stroene.png")


def пиксели(im, ш, в, цветове=40):
    """Вписва im точно в ш x в пиксела (разтяга леко) и го пикселизира със собствени цветове."""
    im.resize((ш * 6, в * 6), Image.LANCZOS).save(ВР)
    px = пикселизирай(ВР, в, палитра=False).resize((ш, в), Image.NEAREST)
    алфа = px.getchannel("A")
    px = px.convert("RGB").quantize(цветове, method=Image.MEDIANCUT).convert("RGBA")
    px.putalpha(алфа)
    return px


def на_клетка(im, в, ш=64):
    """Тесен предмет (колче, табела): с височина в, в средата на клетка ш широка, долу."""
    шир = max(4, round(im.width * в / im.height))
    px = пиксели(im, шир, в)
    out = Image.new("RGBA", (ш, max(в, 64)))
    out.alpha_composite(px, ((ш - шир) // 2, out.height - в))
    return out


def запиши(im, име, плочка):
    im.save(os.path.join(КОРЕН, "assets", име + ".png"))
    ПЛОЧКИ[име] = плочка
    print("assets/%s.png" % име, im.size)


тп = os.path.join(КОРЕН, "data", "tiles.json")
ПЛОЧКИ = json.load(open(тп, encoding="utf-8"))
части = kirpich_mage.предмети(os.path.join(КОРЕН, "raw_art", "kirpich", "chasti.jpg"))
if len(части) >= 6:
    стена, врата, прозорец, керемиди, колче, табела = части[:6]
    запиши(пиксели(стена, 64, 96), "stena_kirpich", {"layer": "object", "w": 1, "h": 1, "solid": True})
    запиши(пиксели(врата, 64, 96), "vrata_kirpich", {"layer": "object", "w": 1, "h": 1, "solid": False})
    запиши(пиксели(прозорец, 64, 96), "prozorec_kirpich", {"layer": "object", "w": 1, "h": 1, "solid": True})
    ш, в = стена.size                                         # ръбът отгоре: измазаната стена отпред
    запиши(пиксели(стена.crop((int(ш * 0.12), int(в * 0.3), int(ш * 0.8), int(в * 0.68))), 64, 64),
           "stena_kirpich_top", {"layer": "object", "w": 1, "h": 1, "solid": True})
    ш, в = керемиди.size                                      # керемидите: средата на парчето покрив
    запиши(пиксели(керемиди.crop((int(ш * 0.3), int(в * 0.28), int(ш * 0.7), int(в * 0.68))), 64, 64),
           "pokriv_keremidi", {"layer": "object", "w": 1, "h": 1, "solid": False})
    запиши(на_клетка(колче, 46), "kolche", {"layer": "object", "w": 1, "h": 1, "solid": False})
    запиши(на_клетка(табела, 60), "tabela_parcel", {"layer": "object", "w": 1, "h": 1, "solid": True})
път = os.path.join(КОРЕН, "raw_art", "kirpich", "kokoshki.jpg")
if os.path.exists(път):
    части = kirpich_mage.предмети(път)
    if len(части) >= 3:
        кокошки, ясла, пръст = части[:3]
        запиши(пиксели(кокошки, 64, round(64 * кокошки.height / кокошки.width)), "kokoshki",
               {"layer": "object", "w": 1, "h": 1, "solid": True})
        запиши(пиксели(ясла, 128, round(128 * ясла.height / ясла.width)), "yasla",
               {"layer": "object", "w": 2, "h": 1, "solid": True})
        ш, в = пръст.size
        запиши(пиксели(пръст.crop((int(ш * 0.25), int(в * 0.25), int(ш * 0.75), int(в * 0.75))), 64, 64), "pod_prust",
               {"layer": "floor", "w": 1, "h": 1, "solid": False})
json.dump(ПЛОЧКИ, open(тп, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
