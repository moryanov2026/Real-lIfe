"""Намира грешни кадри (обърнат на грешна страна или друг човек) и ги заменя с добър кадър от същия изглед."""
import numpy as np, os, json, shutil
from PIL import Image, ImageOps
П='v6/kadri'
def глава(img):
    a=np.array(img.convert('RGBA')); al=a[...,3]>0
    ys,xs=np.where(al); y0,y1=ys.min(),ys.max(); H=y1-y0
    yb=int(y0+0.15*H); row=al[y0:yb]; cols=np.where(row.any(0))[0]
    c=np.array(Image.fromarray(a[y0:yb, cols.min():cols.max()+1]).resize((24,24),Image.BILINEAR)).astype(float)
    return (c[...,:3]*c[...,3:4]/255.).ravel()/255.
def хист(img):
    a=np.array(img.convert('RGBA')); m=a[...,3]>0; c=a[...,:3][m]//32
    h=np.bincount(c[:,0]*64+c[:,1]*8+c[:,2],minlength=512).astype(float); return h/h.sum()
d=lambda a,b: np.abs(a-b).mean()
сим=lambda a,b: np.minimum(a,b).sum()
смени={}
for h in sorted(os.listdir(П)):
    f=lambda v,k: Image.open(f'{П}/{h}/{v}_{k}.png')
    гл={v:[глава(f(v,k)) for k in range(8)] for v in ['otpred','otzad','profil']}
    хс={v:[хист(f(v,k)) for k in range(8)] for v in ['otpred','otzad','profil']}
    def опора(сп):
        M=np.array([[d(a,b) for b in сп] for a in сп]); return сп[M.sum(1).argmin()]
    оп={v:опора(гл[v]) for v in гл}; оп['profil_л']=глава(ImageOps.mirror(f('profil',0)))
    for v in ['otpred','otzad','profil']:
        лоши=set()
        if v in ('otpred','profil'): лоши.add(7)
        for k in range(8):
            ds={kk:d(гл[v][k],vv) for kk,vv in оп.items()}
            if min(ds,key=ds.get)!=v: лоши.add(k)
        # друг човек: цветовете се различават от останалите кадри в изгледа
        sims=[np.median([сим(хс[v][k],хс[v][j]) for j in range(8) if j!=k]) for k in range(8)]
        med=np.median(sims)
        for k in range(8):
            if sims[k] < med-0.12: лоши.add(k)
        добри=[k for k in range(8) if k not in лоши]
        if not добри: print('НЯМА ДОБРИ',h,v); continue
        for k in sorted(лоши):
            з = k-4 if (k-4) in добри else (k+4 if k+4<8 and (k+4) in добри else max([x for x in добри if x<k] or добри))
            shutil.copy(f'{П}/{h}/{v}_{з}.png', f'{П}/{h}/{v}_{k}.png')
            смени.setdefault(h,{}).setdefault(v,{})[k]=з
    # прегръдка: само друг човек
    хп=[хист(f('pregrada',k)) for k in range(6) if os.path.exists(f'{П}/{h}/pregrada_{k}.png')]
    sims=[np.median([сим(хп[k],хп[j]) for j in range(len(хп)) if j!=k]) for k in range(len(хп))]
    med=np.median(sims)
    for k in range(len(хп)):
        if sims[k]<med-0.15: смени.setdefault(h,{}).setdefault('pregrada_съмнителни',[]).append(k)
json.dump(смени,open('v6/kadri_smeneni.json','w'),ensure_ascii=False,indent=1)
print(sum(len(vv) for x in смени.values() for vv in x.values()))
print({h:x.get('pregrada_съмнителни') for h,x in смени.items() if x.get('pregrada_съмнителни')})
