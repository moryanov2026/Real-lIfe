from PIL import Image
from izrezhi import кадри_от
from list import клетка, HD
def sc(src_stand):
    return 161/src_stand.height
SL=кадри_от('sedi_L.png'); SR=кадри_от('sedi_R.png'); GL=кадри_от('sedi_gras_L.png'); GR=кадри_от('sedi_gras_R.png'); ST=кадри_от('sedi_strana_L.png')
m1=sc(SL[0]); m2=sc(GL[0]); m3=sc(ST[0])
rows=[[(SL[0],m1),(SL[1],m1),(SR[0],m1),(SR[1],m1)],
      [(GL[0],m2),(GL[2],m2),(GR[1],m2),(GL[2],m2)],
      [(ST[2],m3),(ST[3],m3),(ST[2],m3),(ST[3],m3)]]
sh=Image.new('RGBA',(HD*4,HD*3))
for r,row in enumerate(rows):
    for c,(k,m) in enumerate(row):
        sh.paste(клетка(k,round(k.height*m)),(c*HD,r*HD))
sh.save('selyanin_shuba_sit.png')
bg=Image.new('RGBA',sh.size,(118,150,84,255)); bg.alpha_composite(sh); bg.save('/tmp/elek/sh_sit.png')
