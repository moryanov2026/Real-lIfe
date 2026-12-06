from izrezhi import кадри_от
from PIL import Image
import numpy as np
L=кадри_от('hodi_L.png'); R=кадри_от('hodi_R.png')
hodi=[L[0],L[1],R[0],R[1],L[2],L[3],R[2],R[3]]
L=кадри_от('pase_L.png'); R=кадри_от('pase_R.png')
pase=[L[0],L[1],R[0],R[1],L[2],L[3],R[2],R[3]]
FW,FH=256,160
мащаб=200/np.median([k.width for k in hodi])
def лист(кадри, x0):
    л=Image.new('RGBA',(FW*8,FH))
    for i,k in enumerate(кадри):
        w,h=round(k.width*мащаб),round(k.height*мащаб)
        kk=k.resize((w,h),Image.LANCZOS)
        al=np.array(kk)[...,3]; kk.putalpha(Image.fromarray(np.where(al>120,255,0).astype(np.uint8)))
        л.paste(kk,(i*FW+x0, FH-4-h),kk)
    return л
hodi_л=лист(hodi, 24); pase_л=лист(pase, 24)
hodi_л.save('krava_hodi.png'); pase_л.save('krava_pase.png')
p=Image.new('RGBA',(FW*8,FH*2),(100,150,80,255)); p.alpha_composite(hodi_л,(0,0)); p.alpha_composite(pase_л,(0,FH)); p.resize((FW*4,FH)).save('/tmp/kr.png')
# gifs
for име,л,d in (('hodi',hodi_л,120),('pase',pase_л,200)):
    fr=[]
    for i in range(8):
        b=Image.new('RGBA',(FW,FH),(100,150,80,255)); b.alpha_composite(л.crop((i*FW,0,i*FW+FW,FH))); fr.append(b.convert('P',palette=Image.ADAPTIVE))
    fr[0].save('/tmp/krava_%s.gif'%име,save_all=True,append_images=fr[1:],duration=d,loop=0)
