import numpy as np
from PIL import Image
from izrezhi import кадри_от
from list import клетка, HD
L=кадри_от('pregradka_L.png'); R=кадри_от('pregradka_R.png')
rows=[[L[0],L[1],R[0],R[1]],[L[2],L[3],R[2],R[3]]]
sh=Image.new('RGBA',(HD*4,HD*2))
for r,row in enumerate(rows):
    m=161/row[0].height
    for c,k in enumerate(row):
        a=np.array(k)[...,3]>0; low=a[int(k.height*0.75):]; xs=np.where(low.any(0))[0]; cx=(xs.min()+xs.max())/2
        sh.paste(клетка(k,round(k.height*m),център=cx),(c*HD,r*HD))
sh.save('selyanin_shuba_hug.png')
bg=Image.new('RGBA',sh.size,(118,150,84,255)); bg.alpha_composite(sh); bg.save('/tmp/elek/sh_hug.png')
# иконката 32x32
im=Image.open('ikona_shuba.png').convert('RGB')
from izrezhi import кадри_от as k2
ik=k2('ikona_shuba.png',1,1)[0]
w,h=ik.size; s=30/max(w,h)
ik=ik.resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS)
a=np.array(ik); a[...,3]=np.where(a[...,3]>110,255,0); ik=Image.fromarray(a)
c=Image.new('RGBA',(32,32)); c.paste(ik,((32-ik.width)//2,(32-ik.height)//2),ik); c.save('shuba_ikona32.png')
c.resize((256,256),Image.NEAREST).save('/tmp/elek/ik.png')
