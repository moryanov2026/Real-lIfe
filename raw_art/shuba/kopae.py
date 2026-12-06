import numpy as np
from PIL import Image
from izrezhi import кадри_от
from list import клетка, HD
L=кадри_от('kopae_L.png'); R=кадри_от('kopae_R.png')
W=кадри_от('otpred_L.png'); m=161/W[0].height
seq=[L[0],L[1],R[0],L[2],L[3],R[1],R[2],L[2]]
row=Image.new('RGBA',(HD*8,HD))
for i,k in enumerate(seq):
    a=np.array(k)[...,3]>0
    # центрирай по тялото: колоните на долната половина без мотиката (палто + крака = най-широката маса)
    low=a[k.height//2:]
    cols=low.sum(0); xs=np.where(cols>cols.max()*0.25)[0]; c=(xs.min()+xs.max())/2
    row.paste(клетка(k,round(k.height*m),център=c-8),(i*HD,0))
sh=Image.new('RGBA',(HD*8,HD*2)); sh.paste(row,(0,0)); sh.paste(row,(0,HD))
sh.save('selyanin_shuba_dig.png')
bg=Image.new('RGBA',(HD*8,HD),(118,150,84,255)); bg.alpha_composite(row); bg.save('/tmp/elek/sh_dig.png')
print([k.size for k in seq], m)
