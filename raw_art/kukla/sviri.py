# Новата поза "свири" (кавал) за едно тяло: python3 sviri.py m_slab <снимка от Mage>
import sys, json, numpy as np
from PIL import Image, ImageDraw
import sglobi as s
тяло, f = sys.argv[1], sys.argv[2]
im = Image.open(f).convert('RGB')
ImageDraw.Draw(im).rectangle((im.width - 18, 0, im.width, im.height), fill=(255, 255, 255))
w = im.width // 2
im.crop((0, 0, w, im.height)).save(f"{тяло}/sviri_L.png")
im.crop((w, 0, im.width, im.height)).save(f"{тяло}/sviri_R.png")
к = s.осем_кадъра(тяло, "sviri")
ръст = s.РЪСТОВЕ.get(тяло, 160)
мащаб = ръст / float(np.median([k.height for k in к]))
лист = Image.new('RGBA', (s.HD * len(к), s.HD)); гл = []
for i, k in enumerate(к):
    кл = s.клетка(k, мащаб); лист.paste(кл, (i * s.HD, 0)); гл.append(s.рамка_глава(кл, ръст))
лист.save(f"{тяло}/listove/sviri.png")
п = f"{тяло}/listove/info.json"; инфо = json.load(open(п))
инфо["пози"]["sviri"] = len(к); инфо["глави"]["sviri"] = гл
json.dump(инфо, open(п, "w"), ensure_ascii=False, indent=1)
print(len(к), гл)
