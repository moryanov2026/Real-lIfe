import json, os, sys
from PIL import Image, ImageDraw
м=json.load(open('data/maps/selo.json')); т=json.load(open('data/tiles.json'))
W,H=м['width'],м['height']; С=64
im=Image.new('RGBA',(W*С,H*С),(90,140,70,255))
def img(n):
    p='assets/%s.png'%n
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None
кеш={}
под=м.get('floor')
if под:
    for y in range(H):
        for x in range(W):
            n=под[y][x]
            if n not in кеш: кеш[n]=img(n)
            if кеш[n]: im.alpha_composite(кеш[n].resize((С,С)),(x*С,y*С))
заети=set()
for о in sorted(м['objects'],key=lambda o:o['y']):
    д=т.get(о['name'],{}); w,h=д.get('w',1),д.get('h',1)
    if д.get('solid'):
        for yy in range(о['y'],о['y']+h):
            for xx in range(о['x'],о['x']+w): заети.add((xx,yy))
    i=img(о['name'])
    if i:
        im.alpha_composite(i,(о['x']*С, max(0,(о['y']+h)*С-i.height)))
d=ImageDraw.Draw(im)
for (x,y) in заети: d.rectangle((x*С+2,y*С+2,x*С+С-3,y*С+С-3),outline=(255,0,0,160),width=3)
for x in range(0,W,5): d.text((x*С+4,4),str(x),fill='white')
for y in range(0,H,5): d.text((4,y*С+4),str(y),fill='white')
for y in range(H):
    for x in range(W): d.point((x*С,y*С),fill='black')
im=im.resize((W*24,H*24))
d=ImageDraw.Draw(im)
for x in range(W): d.line((x*24,0,x*24,H*24),fill=(0,0,0,50))
for y in range(H): d.line((0,y*24,W*24,y*24),fill=(0,0,0,50))
for x in range(0,W,2): d.text((x*24+2,2),str(x),fill='yellow')
for y in range(0,H,2): d.text((2,y*24+2),str(y),fill='yellow')
im.save('_proba/selo_karta.png')
print(W,H)
