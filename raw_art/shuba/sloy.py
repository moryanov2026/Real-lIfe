# Слой за боядисване: къде е шубата (алфа = колко се боядисва) и сянката й (сиво, средата = 128).
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HD=176
def sloy_kletka(a):
    R,G,B,A=[a[...,i] for i in range(4)]
    sat=np.max(a[...,:3],-1)-np.min(a[...,:3],-1); lum=(R+G+B)/3
    coat=(A>128)&(sat<=42)&(lum>=78)&((R-B)<48)
    lab,n=nd.label(coat)
    if n==0: return np.zeros(a.shape[:2]+(4,),np.uint8)
    s=nd.sum(coat,lab,range(1,n+1)); keep=[i+1 for i,v in enumerate(s) if v>=0.12*s.max()]
    coat=np.isin(lab,keep)
    med=np.median(lum[coat])
    loc=nd.uniform_filter(lum,3); dev=np.abs(lum-loc)
    fur=np.clip((lum-(med+14))/22,0,1)
    fur=np.maximum(fur, np.clip((nd.uniform_filter(dev,5)-9)/8,0,1)*(lum>med-5))
    fur=nd.uniform_filter(fur,2)
    w=np.where(coat,1-fur,0)
    out=np.zeros(a.shape[:2]+(4,),np.uint8)
    g=np.clip(lum/med*128,0,255)
    out[...,0]=out[...,1]=out[...,2]=g
    out[...,3]=np.clip(w*255,0,255)
    return out
def sloy(path):
    a=np.array(Image.open(path).convert('RGBA')).astype(float)
    o=np.zeros(a.shape,np.uint8)
    for y in range(0,a.shape[0],HD):
        for x in range(0,a.shape[1],HD):
            o[y:y+HD,x:x+HD]=sloy_kletka(a[y:y+HD,x:x+HD])
    return Image.fromarray(o)
def boyadisai(base,layer,c):
    b=np.array(base).astype(float); l=np.array(layer).astype(float)
    col=np.clip(l[...,:3]*np.array(c)/255*2,0,255); al=l[...,3:4]/255
    o=b.copy(); o[...,:3]=b[...,:3]*(1-al)+col*al
    return Image.fromarray(o.astype(np.uint8))
if __name__=='__main__':
    for n in ['walk','sit','dance','dig','hug']:
        sloy('selyanin_shuba_%s.png'%n).save('selyanin_shuba_%s_boya.png'%n)
    cols=[(120,84,58),(122,58,50),(70,84,108),(96,100,70),(150,118,66)]
    rows=[]
    for n,r,c in [('walk',0,0),('walk',2,3),('sit',0,3),('dance',0,2),('dig',0,5),('hug',0,3)]:
        base=Image.open('selyanin_shuba_%s.png'%n).crop((c*HD,r*HD,(c+1)*HD,(r+1)*HD)); lay=Image.open('selyanin_shuba_%s_boya.png'%n).crop((c*HD,r*HD,(c+1)*HD,(r+1)*HD))
        rows.append([base]+[boyadisai(base,lay,cc) for cc in cols])
    o=Image.new('RGBA',(HD*6,HD*6),(118,150,84,255))
    for i,row in enumerate(rows):
        for j,im in enumerate(row): o.alpha_composite(im,(i*HD,j*HD))
    o.save('/tmp/elek/vsichki.png')
