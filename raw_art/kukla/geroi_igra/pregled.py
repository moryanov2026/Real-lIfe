import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFont
from geroi import лист_на
Г = json.load(open("geroi_igra/geroi.json", encoding="utf-8"))
имена = json.load(open("geroi_igra/imena.json", encoding="utf-8")) if os.path.exists("geroi_igra/imena.json") else {}
шр = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
КЛ_W, КЛ_H, НА_РЕД = 210, 200, 8
ключове = list(Г)
редове = (len(ключове) + НА_РЕД - 1) // НА_РЕД
out = Image.new("RGBA", (КЛ_W * НА_РЕД, КЛ_H * редове), (235, 230, 220, 255))
d = ImageDraw.Draw(out)
for n, к in enumerate(ключове):
    x, y = (n % НА_РЕД) * КЛ_W, (n // НА_РЕД) * КЛ_H
    for j, п in enumerate(("hodi_otpred", "hodi_strana")):
        л = лист_на(Г[к], п, само=0).crop((0, 0, 176, 176))
        bb = л.getbbox()
        л = л.crop((max(0, (bb[0] + bb[2]) // 2 - 50), 0, min(176, (bb[0] + bb[2]) // 2 + 50), 176))
        out.alpha_composite(л, (x + 4 + j * 102, y))
    t = имена.get(к, к)
    d.text((x + КЛ_W // 2, y + 186), t, font=шр, fill=(30, 30, 30), anchor="mm")
out.save("geroi_igra/vsichki_geroi.png"); print(out.size)
