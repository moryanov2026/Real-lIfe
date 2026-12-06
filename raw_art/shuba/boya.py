import numpy as np
from PIL import Image
from scipy import ndimage as nd
HD=176
def _cell(a,c):
    R,G,B,A=a[...,0],a[...,1],a[...,2],a[...,3]
    sat=np.max(a[...,:3],-1)-np.min(a[...,:3],-1); lum=(R+G+B)/3
    coat=(A>128)&(sat<=42)&(lum>=78)&((R-B)<48)
    if coat.sum()<20: return a
    med=np.median(lum[coat])
    loc=nd.uniform_filter(lum,3); dev=np.abs(lum-loc)
    s=np.clip(lum/med,0.4,1.3)[...,None]
    col=np.clip(c*s,0,255)
    fur=np.clip((lum-(med+14))/22,0,1)
    fur=np.maximum(fur, np.clip((nd.uniform_filter(dev,5)-9)/8,0,1)*(lum>med-5))
    w=nd.uniform_filter(fur,2)[...,None]
    cream=np.array([228,218,194],float)*np.clip(lum/(med+25),0.75,1.05)[...,None]
    col=col*(1-w)+cream*w
    out=a.copy(); out[coat,:3]=col[coat]; return out
def boyadisai(im,color):
    a=np.array(im.convert('RGBA')).astype(float); c=np.array(color,float)
    for y in range(0,a.shape[0],HD):
        for x in range(0,a.shape[1],HD):
            a[y:y+HD,x:x+HD]=_cell(a[y:y+HD,x:x+HD],c)
    return Image.fromarray(a.astype(np.uint8))
if __name__=='__main__':
    w=Image.open('selyanin_shuba_walk.png')
    cols=[None,(120,84,58),(122,58,50),(70,84,108),(96,100,70)]
    o=Image.new('RGBA',(176*3*len(cols),176),(118,150,84,255))
    for i,c in enumerate(cols):
        im=w if c is None else boyadisai(w,c)
        for j,r in enumerate([0,2,1]):
            f=im.crop((0,r*176,176,(r+1)*176)); o.alpha_composite(f,((i*3+j)*176,0))
    o.save('/tmp/elek/boya.png')
    o.crop((176*3,0,176*9,176)).resize((176*12,352),Image.NEAREST).save('/tmp/elek/boya_z.png')
