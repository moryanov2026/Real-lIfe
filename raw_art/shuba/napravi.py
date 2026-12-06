import numpy as np
from PIL import Image
from izrezhi import кадри_от
from list import ред, клетка, HD
K={}
for n in ['otpred_L','otpred_R','otzad_L','otzad_R','profil_L','profil_R','sedi_L','sedi_R']:
    try: K[n]=кадри_от(n+'.png')
    except Exception as e: print(n,e)
f=K['otpred_L'][:3]+K['otpred_R'][:2]
napred=[f[0],f[1],f[2],f[3],f[4],f[1],f[2],f[3]]
nazad=K['otzad_L']+K['otzad_R']
s=K['profil_L'][1:]+K['profil_R']+[K['otpred_R'][2]]
s=s[:8]
walk=Image.new('RGBA',(HD*8,HD*3))
walk.paste(ред(napred,161),(0,0)); walk.paste(ред(nazad,161),(0,HD)); walk.paste(ред(s,160,'тяло'),(0,2*HD))
walk.save('selyanin_shuba_walk.png')
bg=Image.new('RGBA',walk.size,(118,150,84,255)); bg.alpha_composite(walk); bg.save('/tmp/elek/sh_walk.png')
