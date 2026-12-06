from PIL import Image
from izrezhi import кадри_от
from list import ред, HD
F=кадри_от('horo_napred_L.png')+кадри_от('horo_napred_R.png')
B=кадри_от('horo_nazad_L.png')+кадри_от('horo_nazad_R.png')
S=кадри_от('horo_strana_L.png')+кадри_от('horo_strana_R.png')
def r(fr,ръст=161):
    # ръстът е от главата до петата на изправения кадър -> скала по най-високия
    import numpy as np
    m=ръст/max(k.height for k in fr)
    from list import клетка
    л=Image.new('RGBA',(HD*len(fr),HD))
    for i,k in enumerate(fr):
        a=np.array(k)[...,3]>0; up=a[:k.height//2]; xs=np.where(up.any(0))[0]; c=(xs.min()+xs.max())/2
        л.paste(клетка(k,round(k.height*m),център=c),(i*HD,0))
    return л
sh=Image.new('RGBA',(HD*8,HD*3))
for i,fr in enumerate([F,B,S]): sh.paste(r(fr),(0,i*HD))
sh.save('selyanin_shuba_dance.png')
bg=Image.new('RGBA',sh.size,(118,150,84,255)); bg.alpha_composite(sh); bg.save('/tmp/elek/sh_dance.png')
